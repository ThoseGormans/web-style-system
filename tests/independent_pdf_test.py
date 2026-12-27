"""Exercise the private V12 comparison in HTML and rendered, text-searchable PDF."""
from importlib.util import find_spec
from io import BytesIO
import unittest

import independent_review_test
from results_pdf_test import PDF_DEPS, contents, example_report, readers


@unittest.skipUnless(PDF_DEPS, "Optional ReportLab, Pillow and pypdf are required.")
class IndependentPdfTest(unittest.TestCase):
    def setUp(self):
        sample = independent_review_test.Comparison()
        sample.setUp()
        self.addCleanup(sample.doCleanups)
        self.sample = sample
        self.candidate = "a" * 64
        self.source = "b" * 64
        self.sample.report.update(candidate=self.candidate, sourceSha256=self.source)
        self.sample.original["sourceSha256"] = self.source
        self.sample.report["coverage"]["views"]["total"] = None
        self.sample.report["discrepancies"] = [dict(kind="incorrect-original-pass", status="open",
                                                   rowId="field")]

    def render(self, renderer, **kwargs):
        sample = self.sample
        options = dict(folder=sample.independent, candidate=self.candidate, source_sha256=self.source,
                       approved_scope="Booking form", disposition="simulated")
        options.update(kwargs)
        return renderer(sample.root, sample.seed, sample.original, sample.report, **options)

    def test_identity_and_status_match_for_both_formats(self):
        import independent_review
        from pypdf import PdfReader
        import results_pdf
        html = self.render(independent_review.render)
        pdf = PdfReader(BytesIO(self.render(results_pdf.render_independent)))
        printed = contents(pdf)
        for needle in ("Approved reference", "Independent capture", "Difference missed earlier", self.candidate,
                       self.source, "Booking form", "Simulated - not deployed"):
            self.assertIn(needle, printed)
            self.assertIn(needle, html)
        self.assertIn("Implemented capture", printed)
        self.assertIn("Chrome · 160 × 100 · Scroll (0, 0)", printed)
        self.assertIn("Views 1 1 Unknown", printed)
        self.assertNotIn(str(self.sample.root), printed)
        self.assertNotIn("fresh.png", printed)
        for page in pdf.pages:
            self.assertIn("Simulated - not deployed", page.extract_text())
            self.assertFalse(page.annotations)
        self.assertGreaterEqual(sum(len(p.images) for p in pdf.pages), 6)

    def test_mismatched_receipts_and_unsupported_dispositions_are_refused(self):
        import independent_review
        import results_pdf
        for renderer in (independent_review.render, results_pdf.render_independent):
            with self.assertRaisesRegex(ValueError, "exact candidate and source"):
                self.render(renderer, source_sha256="c" * 64)
            with self.assertRaisesRegex(ValueError, "checked delivery outcome"):
                self.render(renderer, disposition="verified")
            with self.assertRaises(ValueError):
                self.render(renderer, approved_scope="Send this to test@example.invalid")
        (self.sample.independent / "fresh.png").write_bytes(b"unverified")
        with self.assertRaisesRegex(ValueError, "exact comparison image"):
            self.render(results_pdf.render_independent)

    def test_mismatched_condition_does_not_show_earlier_pixels(self):
        from pypdf import PdfReader
        import results_pdf
        self.sample.report["checks"]["form"]["context"]["renderer"] = "Firefox"
        pdf = PdfReader(BytesIO(self.render(results_pdf.render_independent, disposition="blocked")))
        printed = contents(pdf)
        self.assertIn("Delivery was blocked.", printed)
        self.assertIn("Matching image unavailable.", printed)
        self.assertIn("Newly measured difference", printed)
        self.assertEqual(sum(len(page.images) for page in pdf.pages), 2)

    @unittest.skipUnless(find_spec("pdfplumber"), "Optional pdfplumber checks image placement.")
    def test_images_use_the_same_scale_without_crossing_report_margins(self):
        import pdfplumber
        import results_pdf
        with pdfplumber.open(BytesIO(self.render(results_pdf.render_independent))) as doc:
            found = 0
            for page in doc.pages:
                by_top = {}
                for image in page.images:
                    by_top.setdefault(round(image["top"], 2), []).append(image)
                for pictures in by_top.values():
                    self.assertEqual(len(pictures), 3)
                    self.assertEqual(len({round(p["width"], 3) for p in pictures}), 1)
                    self.assertLess(max(p["bottom"] for p in pictures), page.height - 48)
                    self.assertLess(max(p["x1"] for p in pictures), page.width - 24)
                    found += 1
        self.assertEqual(found, 2)

    def test_existing_report_gets_v12_phase_result_only_for_v12(self):
        import owner_workflow
        report = example_report()
        owner = dict(candidate=self.candidate, source=self.source, independent=dict(status="Checked and reconciled"))
        report.update(ownerReview=owner, workflowVersion=12, phaseLabels=owner_workflow.labels(12))
        detail = contents(readers(report)[1])
        self.assertIn("4. Independent Cross-Validation Checked and reconciled", detail)
        self.assertIn(self.source, detail)
        self.assertIn(self.candidate, detail)
        del report["workflowVersion"]
        report.pop("phaseLabels")
        legacy = contents(readers(report)[1])
        report.pop("ownerReview")
        self.assertEqual(legacy, contents(readers(report)[1]))
