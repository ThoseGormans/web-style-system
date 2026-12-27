"""Test the private Phase 3 comparison and the owner's separate local decision."""
from base64 import b64decode
from copy import deepcopy
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
import tempfile
import unittest

from design_html_test import Document
from design_pdf_test import screenshot
import guided_test
import implementation_examples as examples
import phase3_review
from worksheet_io import file_hash


@unittest.skipUnless(find_spec("PIL"), "Pillow is required for the comparison images.")
class ImplementationExamples(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        audit = self.root / "audit"
        audit.mkdir()
        context = dict(page="/calendar", viewId="form", theme="Light", viewport=dict(width=160, height=100))

        def capture(path, color):
            path.write_bytes(screenshot(160, 100, color))
            return dict(image=path.name, imageSha256=file_hash(path), context=dict(context), status="measured")

        before = capture(audit / "before.png", 55)
        reference = capture(self.root / "reference.png", 105)
        actual = capture(self.root / "actual.png", 155)
        receipt = dict(path=reference["image"], sha256=reference["imageSha256"])
        self.seed = dict(approvedPages=[dict(id="preview", context=context, proposed=receipt)],
                         style=dict(rules=[dict(id="rule", description="Booking fields")]))
        box = dict(x=20, y=12, width=100, height=60)
        m = dict(id="space", label="Gap below label", status="match", comparison="within", tolerance=1,
                 current=4, proposed=8, actual=8, expected=8, unit="px", axis="vertical")
        row = dict(rowId="field", ruleId="rule", checkId="form", decision="approved", previewId="preview",
                   referenceSha256=receipt["sha256"], label="Client name", context="Mobile · Filled",
                   measures=[m], status="checked", box=box, referenceBox=box)
        self.before = dict(checks={"form": before}, results=[dict(row, measures=[dict(m, actual=4, status="difference")])])
        self.report = dict(checks={"form": actual}, results=[row], blockers=[], limits=[],
                           coverage={axis: dict(total=1, known=1, checked=1) for axis in examples.audit_examples.COUNTS},
                           changes=[dict(id="space", status="verified")])

    def render(self):
        return examples.render(self.root, self.root / "audit", self.seed, self.before, self.report)

    def test_shows_real_matched_closeups_and_full_captures_and_inert_owner_text(self):
        from PIL import Image
        hostile = '"><script>alert(1)</script>'
        self.report["results"][0]["label"] = hostile
        html = self.render()
        self.assertNotIn(hostile, html)
        doc = Document(html)
        for label in (hostile, "Corrected", "Mobile · Filled", "4 px", "8 px · ± 1 px", "8 px"):
            self.assertIn(label, doc.content)
        self.assertIn("Vertical spacing", [s["aria-label"] for s in doc.tags("svg")])
        images = [img for img in doc.tags("img") if img.get("src")]
        self.assertEqual([img["alt"].split(" · ")[0] for img in images], ["Before", "Approved reference", "Implemented"] * 2)
        for i, img in enumerate(images):
            raw = b64decode(img["src"].split(",")[1])
            self.assertNotIn(b"Local image metadata", raw)
            with Image.open(BytesIO(raw)) as image:
                self.assertEqual(image.size, (110, 70) if i < 3 else (160, 100))
                self.assertEqual(image.getpixel((0, 0)), (55 + (i % 3) * 50, 0, 7 if i < 3 else 0))

    def test_missing_fresh_capture_is_never_filled_in_from_the_audit(self):
        self.report["checks"]["form"] = dict(status="unverified")
        self.report["results"][0]["measures"][0].update(status="unverified", actual=None)
        self.report["changes"][0]["status"] = "unverified"
        self.report["blockers"] = ["The form still needs a comparison."]
        doc = Document(self.render())
        self.assertIn("The form still needs a comparison.", doc.content)
        self.assertIn("Unverified", doc.content)
        self.assertNotIn("Corrected", doc.content)
        self.assertEqual(doc.content.count("No matching image is available."), 2)
        self.assertFalse(any(i["alt"].startswith("Implemented") for i in doc.tags("img")))

    def test_rejects_cross_view_comparison_and_tampered_reference(self):
        self.report["checks"]["form"]["context"]["viewId"] = "different"
        with self.assertRaisesRegex(ValueError, "same view"):
            self.render()
        self.report["checks"]["form"]["context"]["viewId"] = "form"
        (self.root / "reference.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "exact checked"):
            self.render()

    def test_unapproved_change_is_never_presented_as_a_correction(self):
        self.report["changes"][0]["status"] = "unapproved change"
        doc = Document(self.render())
        self.assertIn("Changed outside approval", doc.content)
        self.assertNotIn("Corrected", doc.content)

    def test_keeps_the_reason_for_a_missing_measurement(self):
        gap = dict(id="space", label="Gap below label", gap="The label was hidden.", status="unverified")
        for record in (self.before, self.report):
            record["results"][0]["measures"] = [gap]
        self.report["changes"][0]["status"] = "unverified"
        doc = Document(self.render())
        self.assertIn("Not set · Unverified — The label was hidden.", doc.content)
        self.assertNotIn("Corrected", doc.content)


class ImplementationSummary(unittest.TestCase):
    def setUp(self):
        flow = guided_test.GuidedTests()
        flow.setUp()
        self.addCleanup(flow.doCleanups)
        flow.to_implementation()
        flow.apply("finish", bundle=flow.report("review"))
        self.root, self.state = flow.root, flow.state()
        self.state.update(schema="guided/2", workflowVersion=12)
        path = self.root / examples.REPORT
        path.write_text("Owner report")
        report = self.state["final"]
        report["artifacts"]["visualExamples"] = dict(path=path.name, sha256=file_hash(path))
        self.visual = dict(ready=True, complete=False, results=[], coverage=dict(
            measurements=dict(checked=29, known=30, total=30)))
        report["coverage"]["implementationVisual"] = self.visual

    def test_acceptance_and_adjustment_are_alternatives_with_no_automatic_decision(self):
        before = deepcopy(self.state)
        body, reply = phase3_review.summary(self.root, self.state, [])
        self.assertEqual(self.state, before)
        self.assertIn("Phase 3 " + "█" * 19 + "░ 29/30 · 96.7%", body)
        self.assertIn(examples.REPORT, body)
        self.assertIn("remain unverified", body)
        self.assertEqual(body.split("~~~")[1].strip(), reply)
        self.assertEqual(reply, "I accept the Phase 3 result.")
        self.assertIn("Please adjust", body.split("~~~")[3])
        (self.root / examples.REPORT).write_text("changed")
        with self.assertRaises(ValueError):
            phase3_review.summary(self.root, self.state, [])

    def test_unverified_work_has_only_a_recheck_prompt_and_no_false_percentage(self):
        self.visual["coverage"]["measurements"]["total"] = None
        self.visual.update(ready=False, results=[dict(measures=[dict(status="difference")])])
        body, reply = phase3_review.summary(self.root, self.state, [])
        self.assertIn("total unknown", body)
        self.assertIn("Still different · 1", body)
        self.assertNotIn("%", body.split("total unknown")[0])
        self.assertNotIn("I accept", body)
        self.assertIn("Finish the remaining checks", reply)

    def test_a_ledger_receipt_cannot_accept_the_new_comparison_for_the_owner(self):
        report = self.state["final"]
        report["coverage"]["ownerAcceptance"] = dict(status="accepted", by=self.state["owner"],
            sourceSha256=report["sourceSha256"], scope=report["descriptor"]["releaseScope"],
            at="2026-01-01", messageRef="prior")
        self.assertFalse(phase3_review.accepted(self.state))
        del report["coverage"]["implementationVisual"]
        self.assertTrue(phase3_review.accepted(self.state))

    def test_rejects_misleading_coverage_before_offering_acceptance(self):
        for total in (True, 0, 1.0):
            with self.subTest(total=total):
                self.visual["coverage"]["measurements"] = dict(checked=1, known=1, total=total)
                with self.assertRaisesRegex(ValueError, "coverage"):
                    phase3_review.summary(self.root, self.state, [])
