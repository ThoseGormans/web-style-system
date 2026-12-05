"""Exercise the two existing renderers used to deliver a Verify comparison in chat."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import visual_atlas_test
from stage1_test import PDF_RASTER
from guided_packages import render_inspection
from worksheet_evidence import _image_receipt
from worksheet_io import file_hash, read_json


@unittest.skipUnless(visual_atlas_test.READY and PDF_RASTER, "Needs local atlas and PDF raster tools")
class VerifyVisualTests(unittest.TestCase):
    def test_report_pages_retain_the_two_distinct_comparisons_and_source_identity(self):
        from PIL import Image, ImageColor, ImageDraw
        from pypdf import PdfReader

        with TemporaryDirectory() as temp:
            root = Path(temp)
            data = visual_atlas_test.fixture(root)
            data["status"] = "Fictional delivery test"
            sheet = data["sheets"][0]
            sheet["status"] = "After this edit"
            sheet["viewport"] = {"width": 375, "height": 811}
            sheet["callouts"] = [sheet["callouts"][0]]
            sheet["callouts"][0]["enlarge"] = False
            sheets = []
            for label, color in [("Approved reference", "#c1e3d1"), ("Before this edit", "#ffccaa")]:
                # Keep the fictional controls present on both sides. Distinct surfaces
                # let us check that the correct source pixels reached each panel.
                image_name = label.split()[0] + ".png"
                with Image.open(root / sheet["image"]) as capture:
                    ImageDraw.floodfill(capture, (0, capture.height - 1), ImageColor.getrgb(color))
                    capture.save(root / image_name)
                pair = deepcopy(sheet)
                pair["id"] = label.split()[0]
                pair["reference"] = dict(label=label, image=image_name, viewport=sheet["viewport"], state=sheet["state"])
                sheets.append(pair)
            data["sheets"] = sheets
            pdf = root / "PAGE-VERIFICATION.pdf"
            pdf.write_bytes(visual_atlas_test.atlas.Atlas(data, root).build())
            inspection = root / "inspection"
            render_inspection(pdf, inspection)
            receipt = read_json(inspection / "inspection.json")
            self.assertEqual(receipt["pdfSha256"], file_hash(pdf))
            page_text = [page.extract_text() for page in PdfReader(pdf).pages]
            for pair in sheets:
                label = pair["reference"]["label"]
                matches = [i for i, text in enumerate(page_text, 1) if label in text and "After this edit" in text]
                self.assertEqual(len(matches), 1)
                number = matches[0]
                self.assertGreater(number, 1)
                raster = inspection / f"page-{number}.png"
                self.assertEqual(receipt["pages"][number - 1]["imageSha256"], file_hash(raster))
                with Image.open(root / pair["reference"]["image"]) as left, Image.open(root / sheet["image"]) as right, Image.open(raster) as page:
                    rgb = page.convert("RGB")
                    y = rgb.height // 2
                    self.assertEqual(rgb.getpixel((rgb.width // 4, y)), left.getpixel((0, left.height - 1)))
                    self.assertEqual(rgb.getpixel((3 * rgb.width // 4, y)), right.getpixel((0, right.height - 1)))
                # A chat-ready report raster must never become a fresh application capture.
                with self.assertRaisesRegex(ValueError, "inspection pages"):
                    _image_receipt(inspection, raster.name, {})
