"""Verify visual comparison pixels and distinct owner progress states."""
from base64 import b64decode
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
import tempfile
import unittest

import audit_examples
from design_html_test import Document
from design_pdf_test import screenshot
import independent_review
import owner_flow
from worksheet_io import file_hash


def counts(checked, total):
    return dict(checked=checked, total=total, known=total if total is not None else checked)


@unittest.skipUnless(find_spec("PIL"), "Pillow is required for comparison pixels.")
class Comparison(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.independent = self.root / "independent"
        self.independent.mkdir()
        self.context = dict(page="/calendar", viewId="form", theme="Light", viewport=dict(width=160, height=100),
                            renderer="Chrome", engine="Chromium", scroll=dict(x=0, y=0))
        original = self.capture(self.root / "original.png", 55)
        reference = self.capture(self.root / "reference.png", 105)
        actual = self.capture(self.independent / "fresh.png", 155)
        receipt = dict(path=reference["image"], sha256=reference["imageSha256"])
        self.seed = dict(approvedPages=[dict(id="preview", context=self.context, proposed=receipt)],
                         style=dict(rules=[dict(id="rule", description="Booking fields")]))
        box = dict(x=20, y=12, width=100, height=60)
        measure = dict(id="space", label="Gap below label", status="difference", comparison="within", tolerance=1,
                       current=4, proposed=8, actual=4, expected=8, unit="px", axis="vertical")
        row = dict(rowId="field", ruleId="rule", checkId="form", decision="approved", previewId="preview", selector=".field",
                   referenceSha256=receipt["sha256"], label="Client name", context="Mobile · Filled",
                   measures=[measure], status="difference", box=box, referenceBox=box)
        self.original = dict(checks={"form": original},
                             results=[dict(row, measures=[dict(measure, actual=8, status="match")])])
        self.report = dict(checks={"form": actual}, results=[row], blockers=["A gap still differs."], limits=[],
                           coverage={axis: counts(1, 1) for axis in audit_examples.COUNTS})

    def capture(self, path, color):
        path.write_bytes(screenshot(160, 100, color))
        return dict(image=path.name, imageSha256=file_hash(path), context=dict(self.context), status="measured")

    def render(self):
        return independent_review.render(self.root, self.seed, self.original, self.report, folder=self.independent)

    def test_pairs_real_pixels_and_calls_out_difference_missed_earlier(self):
        from PIL import Image
        hostile = '<img src=x onerror=alert(1)>'
        self.report["results"][0]["label"] = hostile
        html = self.render()
        self.assertNotIn(hostile, html)
        self.assertNotIn("fresh.png", html)
        doc = Document(html)
        for label in ("Independent visual check", "Difference missed earlier", "A gap still differs."):
            self.assertIn(label, doc.content)
        self.assertIn("Vertical spacing", [s["aria-label"] for s in doc.tags("svg")])
        images = [item for item in doc.tags("img") if item.get("src")]
        labels = ["Approved reference", "Independent capture", "Earlier capture"]
        self.assertEqual([image["alt"].split(" · ")[0] for image in images], labels * 2)
        for capture, color in zip(images, [105, 155, 55] * 2):
            raw = b64decode(capture["src"].split(",")[1])
            self.assertNotIn(b"Local image metadata", raw)
            with Image.open(BytesIO(raw)) as image:
                self.assertEqual(image.getpixel((0, 0))[0], color)

    def test_context_change_omits_mismatched_capture(self):
        self.report["checks"]["form"]["context"]["renderer"] = "Firefox"
        doc = Document(self.render())
        images = [img for img in doc.tags("img") if img.get("src")]
        self.assertTrue(images)
        self.assertTrue(all(img["alt"].startswith("Independent capture") for img in images))
        self.assertIn("Newly measured difference", doc.content)

    def test_new_occurrence_does_not_reuse_previous_observation(self):
        self.report["results"][0]["selector"] = ".another-field"
        doc = Document(self.render())
        self.assertNotIn("Difference missed earlier", doc.content)
        self.assertIn("Newly measured difference", doc.content)

    def test_unavailable_new_capture_does_not_reuse_earlier_image(self):
        self.report["checks"]["form"] = dict(status="unverified")
        self.report["results"][0]["measures"][0].update(status="unverified", actual=None)
        doc = Document(self.render())
        self.assertFalse(any(img.get("src") for img in doc.tags("img")))
        self.assertIn("Unverified", doc.content)

    def test_tampered_and_external_paths_are_rejected(self):
        (self.independent / "fresh.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "exact comparison"):
            self.render()
        self.report["checks"]["form"]["image"] = "../original.png"
        with self.assertRaises(ValueError):
            self.render()


class OwnerSummary(unittest.TestCase):
    def test_progress_uses_checked_total_and_unknown_is_explicit(self):
        review = dict(nextAction="hold", coverage=dict(measurements=counts(29, 30)))
        self.assertIn("Phase 4 ███████████████████░ 29/30 · 96.7%", independent_review.summary(review))
        review["coverage"]["measurements"] = counts(29, None)
        body = independent_review.summary(review)
        self.assertIn("29 measurements checked · total unknown", body)
        self.assertNotIn("%", body)

    def test_adjustment_and_completion_are_separate(self):
        self.assertIn(independent_review.ADJUST,
                      independent_review.summary(dict(nextAction="hold", ownerAdjustment=True)))
        complete = independent_review.summary(dict(nextAction="ready", ownerAdjustment=True))
        self.assertIn("Release requires a separate decision.", complete)
        self.assertNotIn(independent_review.ADJUST, complete)
        self.assertIn("a separate visual check", independent_review.summary(
            dict(nextAction="start", coverage=None)))

    def test_owner_router_resumes_active_work_and_honors_stops(self):
        state = dict(schema="guided/2", workflowVersion=12, phase=4, step="cross-validation",
                     revision=8, stopped=False, operations={})
        view = dict(step=state["step"], crossValidation=dict(nextAction="capture"))
        self.assertEqual(owner_flow.guide(state, view)["action"], "independent-batch")
        self.assertEqual(owner_flow.guide(dict(state, stopped=True), view)["action"], "stopped")
        view["crossValidation"]["nextAction"] = "ready"
        self.assertEqual(owner_flow.guide(state, view)["action"], "independent-complete")
        view["crossValidation"]["nextAction"] = "hold"
        self.assertEqual(owner_flow.guide(state, view, displayed=True)["action"], "hold")
