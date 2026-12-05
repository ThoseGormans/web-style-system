"""Disposable reports for final-byte binding and identical page review reuse."""
import json
from pathlib import Path
import tempfile
import unittest

from stage1_test import PDF_BUILD, PDF_RASTER
import stage1


@unittest.skipUnless(PDF_BUILD and PDF_RASTER, "Requires local PDF and raster backends")
class InspectionCarryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def pdf(self, name, labels):
        from reportlab.pdfgen.canvas import Canvas
        path = self.root / name
        doc = Canvas(str(path), pagesize=(220, 100), invariant=True)
        for label in labels:
            doc.drawString(12, 68, label)
            doc.showPage()
        doc.save()
        return path

    def test_only_previously_inspected_identical_final_rasters_carry(self):
        before = self.pdf("fiction-1.pdf", ["Steady", "Old heading", "Not inspected"])
        earlier = self.root / "first-review"
        stage1.prepare_pdf_inspection(before, 3, earlier)
        receipt = earlier / "inspection.json"
        previous = stage1.read_json(receipt)
        previous["reviewer"] = "Fictional reviewer"
        for row in previous["pages"][:2]:
            row["checks"] = dict.fromkeys(stage1.CHECKS, "pass")
        receipt.write_text(json.dumps(previous), encoding="utf-8")

        after = self.pdf("fiction-2.pdf", ["Steady", "Changed heading", "Not inspected"])
        latest = self.root / "final-review"
        self.assertEqual(stage1.prepare_pdf_inspection(after, 3, latest, before, receipt), 1)
        final_receipt = latest / "inspection.json"
        reviewed = stage1.read_json(final_receipt)
        self.assertEqual(reviewed["pages"][0]["inspectedBy"], "Fictional reviewer")
        self.assertTrue(all(set(p["checks"].values()) == {"pending"} for p in reviewed["pages"][1:]))
        with self.assertRaisesRegex(ValueError, "1/3 pages"):
            stage1.verify_pdf_pages(after, final_receipt, 3)
        reviewed["reviewer"] = "Second fictional reviewer"
        for row in reviewed["pages"][1:]:
            row["checks"] = dict.fromkeys(stage1.CHECKS, "pass")
        final_receipt.write_text(json.dumps(reviewed), encoding="utf-8")
        self.assertEqual(stage1.verify_pdf_pages(after, final_receipt, 3), 3)
        reviewed["pages"][1].update(carriedFromPage=2, inspectedBy="Fictional reviewer")
        final_receipt.write_text(json.dumps(reviewed), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "previously inspected raster"):
            stage1.verify_pdf_pages(after, final_receipt, 3)
        with after.open("ab") as output:
            output.write(b"\n% changed after inspection")
        with self.assertRaisesRegex(ValueError, "different PDF"):
            stage1.verify_pdf_pages(after, final_receipt, 3)

    def test_reuse_needs_both_originals_and_the_actual_old_render(self):
        pdf = self.pdf("fiction.pdf", ["Known page"])
        earlier = self.root / "first-review"
        stage1.prepare_pdf_inspection(pdf, 1, earlier)
        latest = self.root / "other"
        with self.assertRaisesRegex(ValueError, "both"):
            stage1.prepare_pdf_inspection(pdf, 1, latest, previous_pdf=pdf)
        (earlier / "page-1.png").write_bytes(b"changed fixture")
        with self.assertRaisesRegex(ValueError, "differs"):
            stage1.prepare_pdf_inspection(pdf, 1, latest, pdf, earlier / "inspection.json")
        self.assertFalse(latest.exists())
