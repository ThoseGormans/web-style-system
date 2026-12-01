"""Dependency-aware functional checks for the annotated visual PDF helper.

Run with a Python runtime containing reportlab, Pillow and pypdf:
  python -m unittest discover -s tests -p visual_atlas_test.py
"""
from __future__ import annotations

from copy import deepcopy
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

try:
    from PIL import Image, ImageDraw
    from pypdf import PdfReader
    import reportlab
    READY = True
except ImportError:
    READY = False

SCRIPT = Path(__file__).resolve().parents[1] / "skills/web-style-system/scripts/render-visual-atlas.py"
if READY:
    spec = importlib.util.spec_from_file_location("visual_atlas", SCRIPT)
    atlas = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = atlas
    spec.loader.exec_module(atlas)


def fixture(root):
    image = Image.new("RGB", (375, 811), "#fff9ed")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 375, 56), fill="#061b4c")
    draw.text((14, 18), "SYNTHETIC TEST CAPTURE", fill="white")
    draw.rectangle((16, 100, 355, 145), fill="white", outline="#b32d28", width=2)
    draw.text((26, 115), "Synthetic secondary button", fill="#b32d28")
    draw.rectangle((16, 190, 355, 345), fill="white", outline="#7b8398")
    draw.text((26, 204), "Synthetic table specimen", fill="#152342")
    for y in (235, 270, 305):
        draw.line((20, y, 351, y), fill="#ddd6c9")
    image.save(root / "capture.png")
    (root / "source.css").write_text("/* Actual synthetic source syntax. */\n.test-button {\n  color: #b32d28;\n  background: #ffffff;\n  font-size: 16px;\n}\n", encoding="utf-8")
    return {
        "schemaVersion": "1.0", "title": "Synthetic annotated guide - test only", "version": "test.1", "status": "Proposed",
        "project": {"name": "Synthetic fixture", "url": "https://example.invalid/"}, "stylesheet": "source.css",
        "sheets": [{"id": "test-sheet", "title": "Synthetic button and table", "status": "Proposed", "page": "/test", "state": "default", "viewport": {"width": 390, "height": 844}, "image": "capture.png", "notes": ["Artificial pixels used only to test the PDF helper. No site or approved branding was inspected."], "callouts": [{"id": "button", "title": "Secondary button", "ruleId": "R-test-button", "selector": ".test-button", "bounds": {"x": 16, "y": 100 * 844 / 811, "width": 339 * 390 / 375, "height": 45 * 844 / 811}, "styles": {"font-family": "system-ui, sans-serif", "font-size": "16px", "line-height": "20px", "font-weight": "700", "color": "#b32d28", "background-color": "#ffffff"}, "css": ".test-button { color: #b32d28; font-size: 16px; }", "useWhen": "A synthetic test action. This is not a live application button.", "enlarge": True}, {"id": "table", "title": "Table specimen", "ruleId": "R-test-table", "selector": ".test-table", "bounds": {"x": 16, "y": 190 * 844 / 811, "width": 339 * 390 / 375, "height": 155 * 844 / 811}, "styles": {"font-size": "15px", "line-height": "22px", "color": "#152342"}, "css": ".test-table { font-size: 15px; line-height: 22px; }", "enlarge": True}]}]
    }


@unittest.skipUnless(READY, "reportlab, Pillow and pypdf are required")
class VisualAtlasTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(prefix="wss-atlas-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = fixture(self.root)

    def test_css_to_raster_and_pdf_mapping_handles_resampled_capture(self):
        bounds = {"x": 39, "y": 84.4, "width": 195, "height": 422}
        capture = {"x": 0, "y": 0, "width": 390, "height": 844}
        pixel = atlas.css_to_raster(bounds, capture, (375, 811))
        self.assertEqual(pixel, (37, 81, 225, 487))
        mapped = atlas.css_to_pdf(bounds, capture, (40, 50, 300, 650))
        for actual, expected in zip(mapped, (70, 310, 150, 325)):
            self.assertAlmostEqual(actual, expected)

    def test_cropped_css_origin_and_visible_intersection_are_accurate(self):
        capture = {"x": 100, "y": 200, "width": 200, "height": 300}
        bounds = {"x": 120, "y": 230, "width": 100, "height": 150}
        self.assertEqual(atlas.css_to_raster(bounds, capture, (400, 600)), (40, 60, 240, 360))
        self.assertEqual(atlas.css_to_pdf(bounds, capture, (10, 20, 200, 300)), (30, 140, 100, 150))
        partial = {"x": 80, "y": 180, "width": 50, "height": 60}
        self.assertEqual(atlas.css_to_raster(partial, capture, (400, 600)), (0, 0, 60, 80))
        self.assertTrue(atlas.partially_captured(partial, capture))
        self.assertFalse(atlas.partially_captured({"x": 120, "y": 230.00000000000003, "width": 100, "height": 150.3}, capture))
        with self.assertRaisesRegex(ValueError, "intersection"):
            atlas.css_to_pdf({"x": 0, "y": 0, "width": 10, "height": 10}, capture, (10, 20, 200, 300))

    def test_pdf_embeds_images_values_real_css_and_explicit_status(self):
        report = atlas.Atlas(self.data, self.root, css_appendix=True)
        payload = report.build()
        reader = PdfReader(BytesIO(payload))
        content = "\n".join(page.extract_text() for page in reader.pages)
        self.assertIn("Actual raster: 375 x 811 px", content)
        self.assertIn("CSS viewport: 390 x 844", content)
        for required in ["R-test-button", ".test-button", "font-family: system-ui, sans-serif", "font-size: 16px", "line-height: 20px", "font-weight: 700", "color: #b32d28", "background-color: #ffffff", ".test-button {", "font-size: 16px;", "ENLARGED SOURCE CROP", "Proposed"]:
            self.assertIn(required, content)
        self.assertNotIn("&lt;", content)
        self.assertGreater(sum(len(page.images) for page in reader.pages), 2)
        self.assertNotIn("/OpenAction", reader.trailer["/Root"])
        self.assertNotIn("/JavaScript", str(reader.trailer["/Root"].get("/Names", "")))
        self.assertAlmostEqual(float(reader.pages[0].mediabox.width), atlas.PAGE_SIZES["a3"][0], places=2)
        self.assertTrue(all(len(record["callouts"]) <= 5 for record in report.records))

    def test_more_than_five_callouts_and_long_content_are_not_dropped(self):
        self.data["sheets"][0]["callouts"] = []
        for number in range(8):
            self.data["sheets"][0]["callouts"].append({"id": f"call-{number}", "title": f"Callout {number}", "ruleId": f"R-UNIQUE-{number}", "selector": f".test-{number}", "bounds": {"x": 16, "y": 100, "width": 100, "height": 30}, "styles": {f"property-{i:02d}": f"VALUE_{number}_{i:02d}" for i in range(32 if number == 0 else 2)}, "css": "\n".join(f".test-{number}-{i} {{ color: #152342; }}" for i in range(50 if number == 0 else 1))})
        report = atlas.Atlas(self.data, self.root, page_size="a4")
        reader = PdfReader(BytesIO(report.build()))
        content = "\n".join(page.extract_text() for page in reader.pages)
        for number in range(8):
            self.assertIn(f"R-UNIQUE-{number}", content)
        self.assertIn("VALUE_0_31", content)
        self.assertIn(".test-0-49 { color: #152342; }", content)
        self.assertTrue(all(len(record["callouts"]) <= 5 for record in report.records))
        self.assertTrue(any(item["parts"] > 1 for record in report.records for item in record["callouts"]))
        self.assertTrue(all(item["cardPdf"][1] >= 59.9 for record in report.records for item in record["callouts"]))

    def test_reference_is_optional_explicit_and_never_invented(self):
        plain = "\n".join(page.extract_text() for page in PdfReader(BytesIO(atlas.Atlas(self.data, self.root).build())).pages)
        self.assertNotIn("SUPPLIED REFERENCE / RENDERED EXAMPLE", plain)
        self.data["sheets"][0]["reference"] = {"image": "capture.png", "label": "Observed synthetic reference", "viewport": {"width": 390, "height": 844}, "state": "saved", "notes": ["No visual match or approval is claimed."]}
        paired = "\n".join(page.extract_text() for page in PdfReader(BytesIO(atlas.Atlas(self.data, self.root).build())).pages)
        self.assertIn("SUPPLIED REFERENCE / RENDERED EXAMPLE", paired)
        self.assertIn("Observed synthetic reference", paired)
        self.assertIn("No visual match or approval is claimed.", paired)

    def test_input_security_refuses_remote_traversal_secrets_and_nested_values(self):
        for value in ["https://example.invalid/a.png", "../private.png", "C:/private.png", "/private.png", "\\\\host\\private.png"]:
            with self.assertRaises(ValueError):
                atlas.safe_local_path(self.root, value)
        invalid = deepcopy(self.data)
        invalid["password"] = "test-only"
        with self.assertRaisesRegex(ValueError, "Credentials"):
            atlas.validate_manifest(invalid, self.root)
        invalid = deepcopy(self.data)
        invalid["sheets"][0]["callouts"][0]["styles"]["color"] = {"nested": "value"}
        with self.assertRaisesRegex(ValueError, "flat scalar"):
            atlas.validate_manifest(invalid, self.root)
        (self.root / "source.css").write_text("/* password=test-only-not-real */", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "stylesheet"):
            atlas.validate_manifest(self.data, self.root)

    def test_cli_refuses_overwrite_and_help_explains_contract(self):
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps(self.data), encoding="utf-8")
        output = self.root / "guide.pdf"
        output.write_bytes(b"existing-test-document")
        command = [sys.executable, str(SCRIPT), str(manifest), "--out", str(output)]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already exists", result.stderr)
        self.assertEqual(output.read_bytes(), b"existing-test-document")
        help_result = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("imageCssBounds", help_result.stdout)
        self.assertIn("raster pixels are never assumed equal", help_result.stdout)

    def test_page_formats_and_appendix_precondition(self):
        for format_name in ("a4", "letter"):
            report = atlas.Atlas(self.data, self.root, page_size=format_name)
            reader = PdfReader(BytesIO(report.build()))
            self.assertAlmostEqual(float(reader.pages[0].mediabox.width), atlas.PAGE_SIZES[format_name][0], places=2)
        del self.data["stylesheet"]
        with self.assertRaisesRegex(ValueError, "requires a local stylesheet"):
            atlas.Atlas(self.data, self.root, css_appendix=True)

    def test_notes_remain_inline_with_actual_header_geometry(self):
        self.data["notes"] = ["GLOBAL_PROVENANCE_NOTE and native print caveat."]
        sheet = self.data["sheets"][0]
        sheet["notes"] = ["INLINE_SHEET_NOTE " + "wrapped provenance " * 18]
        sheet["callouts"][0]["bounds"] = {"x": -10, "y": 100, "width": 50, "height": 40}
        report = atlas.Atlas(self.data, self.root)
        reader = PdfReader(BytesIO(report.build()))
        page_text = [page.extract_text() for page in reader.pages]
        self.assertIn("GLOBAL_PROVENANCE_NOTE", page_text[0])
        self.assertIn("INLINE_SHEET_NOTE", page_text[1])
        self.assertIn("visible intersection", page_text[1])
        self.assertNotIn("CAPTURE NOTES", "\n".join(page_text))
        self.assertTrue(all(item["cardPdf"][1] >= 59.9 for record in report.records for item in record["callouts"]))
        self.assertTrue(report.records[0]["callouts"][0]["partial"])

    def test_native_pdf_units_are_labeled_without_changing_mapping(self):
        native_image = Image.new("RGB", (612, 792), "white")
        native_image.save(self.root / "native.png")
        sheet = self.data["sheets"][0]
        sheet.update({"coordinateUnits": "pdf-pt", "viewport": {"width": 612, "height": 792}, "image": "native.png"})
        sheet["callouts"][0]["selector"] = "PDF role F3 / no CSS"
        sheet["callouts"][0]["styles"]["font-size"] = "27pt"
        report = atlas.Atlas(self.data, self.root)
        content = "\n".join(page.extract_text() for page in PdfReader(BytesIO(report.build())).pages)
        self.assertIn("PDF page (pt): 612 x 792", content)
        self.assertIn("PDF capture (pt):", content)
        self.assertIn("PDF bounds (pt):", content)
        self.assertIn("PDF role F3 / no CSS", content)
        self.assertIn("font-size: 27pt", content)
        self.assertNotIn("CSS viewport: 612", content)
        sheet["coordinateUnits"] = "device-px"
        with self.assertRaisesRegex(ValueError, "coordinateUnits"):
            atlas.validate_manifest(self.data, self.root)

    def test_specimens_only_prints_actual_control_crops_not_full_context(self):
        sheet = self.data["sheets"][0]
        sheet["presentation"] = "specimens-only"
        sheet["notes"] = ["SPECIMEN_PROVENANCE_NOTE"]
        sheet["reference"] = {"image": "capture.png", "label": "DO_NOT_PRINT_REFERENCE_CONTEXT", "viewport": {"width": 390, "height": 844}, "state": "reference", "notes": ["REFERENCE_CONTEXT_NOTE"]}
        for callout in sheet["callouts"]:
            callout["enlarge"] = False
        report = atlas.Atlas(self.data, self.root)
        reader = PdfReader(BytesIO(report.build()))
        content = "\n".join(page.extract_text() for page in reader.pages)
        self.assertEqual(report.records, [])
        self.assertNotIn("ANNOTATED RENDERED EVIDENCE", content)
        self.assertNotIn("SUPPLIED REFERENCE / RENDERED EXAMPLE", content)
        self.assertNotIn("DO_NOT_PRINT_REFERENCE_CONTEXT", content)
        self.assertNotIn("REFERENCE_CONTEXT_NOTE", content)
        self.assertIn("SPECIMEN_PROVENANCE_NOTE", content)
        for required in ["R-test-button", ".test-button", "R-test-table", ".test-table", "font-size: 16px", "line-height: 22px", "color: #b32d28"]:
            self.assertIn(required, content)
        sizes = [(image.image.width, image.image.height) for page in reader.pages for image in page.images]
        self.assertEqual(len(sizes), 2)
        self.assertNotIn((375, 811), sizes)
        expected = []
        for callout in sheet["callouts"]:
            left, top, right, bottom = atlas.css_to_raster(callout["bounds"], atlas.capture_rect(sheet), (375, 811))
            expected.append((right - left, bottom - top))
        self.assertCountEqual(sizes, expected)

    def test_presentation_enum_preserves_default_annotated_mode(self):
        sheet = self.data["sheets"][0]
        sheet["presentation"] = "invalid"
        with self.assertRaisesRegex(ValueError, "presentation"):
            atlas.validate_manifest(self.data, self.root)
        sheet["presentation"] = "annotated"
        explicit = atlas.Atlas(self.data, self.root)
        explicit.build()
        del sheet["presentation"]
        default = atlas.Atlas(self.data, self.root)
        default.build()
        self.assertEqual(explicit.records, default.records)


if __name__ == "__main__":
    unittest.main()
