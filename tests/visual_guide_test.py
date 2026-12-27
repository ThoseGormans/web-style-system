"""Compare owner-facing standards, gaps and evidence in the offline guide."""
from base64 import b64decode, b64encode
from hashlib import sha256
from importlib.util import find_spec
from io import BytesIO
import unittest

from design_html_test import Document, render
from design_pdf_test import PDF_DEPS, screenshot


def example():
    pair = dict(label="Booking actions", context="New session · Mobile · Focus · 390 × 844",
                current="crop-a", proposed="crop-b", notes=["Exception · Keep the calendar filters."],
                measures=[dict(name="Space between buttons", current="8 px", proposed="12 px",
                               tolerance="± 1 px", axis="horizontal"),
                          dict(name="Field height", current="36 px", proposed="44 px", tolerance="", axis="vertical"),
                          dict(name="Edge", current="Left", proposed="Right", tolerance="", axis="alignment")])
    gap = dict(label="Empty form", context="New session · Tablet · Empty", current=None, proposed="crop-b",
               notes=["Missing the current view."], measures=[])
    return dict(app="Cedar Studio", version="12", status="Proposed", cssSha256="c" * 64,
                summary="Review the form.", styles=[], pages=[], palette=[], decisions=[], gaps=[], exceptions=[],
                visualStandards=[dict(name="Form spacing", use="Apply to new sessions only.", examples=[pair, gap])])


@unittest.skipUnless(find_spec("PIL"), "Optional Pillow required for the captured examples.")
class VisualGuide(unittest.TestCase):
    def setUp(self):
        self.guide = example()
        self.images = {"crop-a": screenshot(480, 100, 60), "crop-b": screenshot(320, 120, 90)}

    def test_navigation_and_checked_pixels_with_untrusted_owner_text(self):
        group = self.guide["visualStandards"][0]
        attack = '"><script>example()</script>'
        group["use"] = attack
        group["examples"][0]["measures"][0]["tolerance"] = attack
        html = render(self.guide, self.images)
        doc = Document(html)
        self.assertIn(attack, doc.content)
        self.assertNotIn(attack, html)
        self.assertEqual(doc.tags("script"), [{}])
        self.assertIn("#standards", [a["href"] for a in doc.tags("a")])
        captures = [img for img in doc.tags("img") if img.get("src")]
        self.assertEqual([b64decode(img["src"].split(",")[1]) for img in captures], list(self.images.values()))
        self.assertEqual([img["alt"].split(" · ")[0] for img in captures], ["Current", "Proposed"])
        self.assertIn("Missing the current view.", doc.content)
        self.assertIn("New session · Tablet · Empty", doc.content)
        self.assertEqual([s["aria-label"] for s in doc.tags("svg") if s.get("role") == "img"],
                         ["Horizontal spacing", "Vertical spacing", "Alignment"])
        css = html.split("<style>")[1].split("</style>")[0]
        digest = b64encode(sha256(css.encode()).digest()).decode()
        self.assertIn(f"style-src 'sha256-{digest}'", html)
        with self.assertRaises(ValueError):
            render(self.guide, {**self.images, "crop-b": b"<svg/>"})

    def test_individual_gaps_do_not_become_proposals_or_tolerances(self):
        gap = "Unverified — no measured baseline."
        self.guide["visualStandards"][0]["examples"][0]["measures"].append(
            dict(name="Text baseline", current="Unknown", proposed="Not set", tolerance=gap, axis=None))
        doc = Document(render(self.guide, self.images))
        self.assertIn(gap, doc.content)
        self.assertIn("Text baseline Unknown Not set " + gap, " ".join(doc.content))

    @unittest.skipUnless(PDF_DEPS, "Optional PDF renderer and reader required.")
    def test_pdf_preserves_the_scope_and_repeats_headers_for_long_comparisons(self):
        from design_pdf import render as pdf
        from pypdf import PdfReader
        pair = self.guide["visualStandards"][0]["examples"][0]
        pair["measures"].extend(dict(name=f"Measurement {n}", current="Small", proposed="Large",
                                     axis=None, tolerance="") for n in range(50))
        reader = PdfReader(BytesIO(pdf(self.guide, self.images)))
        pages = [" ".join(p.extract_text().split()) for p in reader.pages]
        full = " ".join(pages)
        for label in ("Form spacing", "Apply to new sessions only.", pair["context"], "Current Proposed",
                      "Space between buttons 8 px 12 px", "± 1 px", "Measurement 49",
                      "Keep the calendar filters.", "Missing the current view."):
            self.assertIn(label, full)
        self.assertNotIn("Unknown", full)
        self.assertGreaterEqual(sum("Detail Current Proposed" in p for p in pages), 2)
        self.assertEqual([len(p.images) for p in reader.pages if p.images], [2])

    @unittest.skipUnless(PDF_DEPS and find_spec("pdfplumber"), "Optional PDF geometry checks.")
    def test_crops_with_different_dimensions_print_together_at_one_scale(self):
        from design_pdf import render as pdf
        import pdfplumber
        with pdfplumber.open(BytesIO(pdf(self.guide, self.images))) as reader:
            page, = [p for p in reader.pages if p.images]
            left, right = sorted(page.images, key=lambda image: image["x0"])
            self.assertLess(left["x1"], right["x0"])
            self.assertAlmostEqual(left["width"] / 480, right["width"] / 320, places=4)
