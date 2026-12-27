"""Exercise the actual offline PDFs with synthetic owner-facing records."""
from io import BytesIO
from importlib.util import find_spec
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/web-style-system/scripts"))
try:
    from PIL import Image
    from pypdf import PdfReader
    import reportlab
except ImportError:
    PDF_DEPS = False
else:
    import results_pdf
    PDF_DEPS = True


def example_report():
    return dict(
        app="Cedar Studio", completed="2026-11-15T12:43:20Z", fictional=True, limited=True,
        limitations=["One field on the invoice form could not be inspected."],
        nextSteps=["Check the remaining field on the invoice form."],
        delivery="This was a practice run. The changes are local.",
        protection="Automatic checks are off. Review changes manually.",
        dashboard="The dashboard shows the latest verification results.",
        metrics=dict(pages=4, views=1, discovered=100, inspected=99, compliant=70,
                     requiresCorrection=29, unverified=1, inaccessible=1, findings=32, resolved=31,
                     remaining=1, exceptions=0, updated=28, pagesAffected=3, componentsUpdated=2,
                     sharedStyleUpdates=5, accessibility=7, responsive=4, outputsUpdated=0, verified=98,
                     verificationCoverage=98, complianceBefore=70.71, complianceAfter=98.99,
                     verifiedUpdates=28, sharedComponents=10, comparable=99),
        timing=dict(phase1=360, phase2=80, phase3=22001, phase4=300, total=22741, reviewAndImplementation=22441),
        styles=dict(sheetsBefore=4, sheetsAfter=3, rulesBefore=180, rulesAfter=124,
                    added=4, modified=50, consolidated=40, removed=20, duplicates=8, conflicts=2),
        categories=[dict(name="Buttons", discovered=60, inspected=60, updated=18, verified=60, findings=19),
                    dict(name="Form fields", discovered=40, inspected=39, updated=10, verified=38, findings=13)],
        severity=[dict(name="High", findings=2, remaining=0), dict(name="Medium", findings=10, remaining=1),
                  dict(name="Low", findings=20, remaining=0)],
        tests=[dict(name="Passed", count=52), dict(name="Failed", count=0), dict(name="Skipped", count=1)],
        visuals=0,
    )


def readers(report, examples=()):
    return [PdfReader(BytesIO(b)) for b in results_pdf.render(report, examples)]


def contents(reader):
    return " ".join(" ".join(page.extract_text().split()) for page in reader.pages)


@unittest.skipUnless(PDF_DEPS, "Optional ReportLab, Pillow and pypdf are required.")
class ResultsPdfTest(unittest.TestCase):
    def test_release_duration_does_not_appear_under_independent_validation(self):
        import owner_workflow
        report = example_report()
        legacy = contents(readers(report)[1])
        self.assertIn("4. Protect and deliver", legacy)
        self.assertNotIn("Cross-Validation", legacy)
        report.update(workflowVersion=12, phaseLabels=owner_workflow.labels(12))
        report["timing"].update(phase4=45, phase5=255)
        detail = contents(readers(report)[1])
        self.assertRegex(detail, r"4\. Independent Cross-Validation Unknown 45 sec 5\. Release and Protect .*4 min 15 sec")
        self.assertNotIn("4. Protect and deliver", detail)

    def test_approved_previews_have_their_own_comparison_labels(self):
        picture = BytesIO()
        Image.new("RGB", (60, 80), "teal").save(picture, "PNG")
        sample = dict(title="Invoice", before=picture.getvalue(), after=picture.getvalue())
        approved = dict(sample, approved=True, differences="The sample date changed.")
        _, detail = readers(dict(example_report(), visuals=2), [sample, approved])
        labels = contents(detail)
        self.assertIn("Before After", labels)
        self.assertIn("Approved Implemented", labels)
        self.assertIn("The sample date changed.", labels)

    def test_one_page_summary_shared_with_detailed_report_and_fonts_embedded(self):
        overview, detail = readers(example_report())
        self.assertEqual(len(overview.pages), 1)
        self.assertEqual(overview.pages[0].extract_text(), detail.pages[0].extract_text())
        first = contents(overview)
        for label in ("Final Results Report", "Executive overview", "Cedar Studio", "15 Nov 2026",
                      "Objects inspected", "Objects updated", "Findings remaining", "70.71%", "98.99%",
                      "Verification coverage", "98%", "Automatic checks are off", "practice run"):
            self.assertIn(label, first)
        all_text = contents(detail)
        for label in ("Application inventory", "Original inconsistencies", "Results by phase", "Before and after",
                      "Changes by category", "Style consolidation", "Visual comparisons", "Testing and verification",
                      "Remaining findings", "Delivery", "Ongoing protection and dashboard", "Next steps",
                      "6 hr 6 min 41 sec", "Verified updates · 28", "Verified objects · 98", "Skipped", "Form fields"):
            self.assertIn(label, all_text)
        for page in detail.pages:
            self.assertIn("Simulated - not deployed", page.extract_text())
            for font in page["/Resources"]["/Font"].values():
                self.assertIn("/FontFile2", font.get_object()["/FontDescriptor"])

    def test_unknown_measurements_have_no_inferred_zero_or_pass(self):
        overview, detail = readers(dict(metrics={"complianceBefore": None, "complianceAfter": None}, limited=True))
        self.assertNotIn("%", contents(overview))
        self.assertIn("Coverage is uncertain.", contents(overview))
        self.assertIn("Unknown", contents(detail))
        self.assertIn("No comparable before and after images", contents(detail))
        self.assertNotIn("0 sec", contents(detail))
        self.assertNotIn("Passed", contents(detail))
        self.assertFalse(any(page.images for page in detail.pages))
        zero, _ = readers(dict(metrics={"complianceBefore": 0, "complianceAfter": None}))
        self.assertIn("Before 0% After Unknown", contents(zero))

    @unittest.skipUnless(find_spec("pdfplumber"), "Optional pdfplumber checks printed image placement.")
    def test_both_sides_stay_together_at_one_scale_with_room_for_the_footer(self):
        import pdfplumber

        def png(width, height):
            output = BytesIO()
            Image.new("RGB", (width, height), "teal").save(output, "PNG")
            return output.getvalue()

        pair = dict(title="Tall example", before=png(270, 820), after=png(285, 810))
        report = dict(example_report(), visuals=1)
        _, pdf = results_pdf.render(report, [pair])
        with pdfplumber.open(BytesIO(pdf)) as document:
            page, = [p for p in document.pages if p.images]
            before, after = sorted(page.images, key=lambda item: item["x0"])
            self.assertLess(before["x1"], after["x0"])
            self.assertAlmostEqual(before["top"], after["top"], places=2)
            self.assertAlmostEqual(before["width"] / 270, after["width"] / 285, places=3)
            self.assertLess(max(before["bottom"], after["bottom"]), page.height - 48)

    def test_long_labels_paginate_and_markup_cannot_load_files_or_links(self):
        def png(color):
            buffer = BytesIO()
            Image.new("RGB", (220, 450), color).save(buffer, "PNG")
            return buffer.getvalue()

        title = '<img src="missing.png"/> & <a href="https://example.invalid">Example</a>'
        example = dict(title=title, before=png("blue"), after=png("red"))
        report = example_report()
        report.update(app="A" * 1200, visuals=1, nextSteps=["W" * 900 + " last action"])
        report["categories"] += [dict(name=f"Test row {i}") for i in range(120)]
        overview, detail = readers(report, [example])
        self.assertEqual(len(overview.pages), 1)
        self.assertIn("Test row 119", contents(detail))
        self.assertIn("last action", contents(detail))
        with_images = [page for page in detail.pages if page.images]
        self.assertEqual(len(with_images), 1)
        page, = with_images
        self.assertEqual(len(page.images), 2)
        self.assertIn(title, " ".join(page.extract_text().split()))
        self.assertIn("Before After", " ".join(page.extract_text().split()))
        self.assertFalse(any(p.annotations for p in detail.pages))
