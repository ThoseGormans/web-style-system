"""Check the exported guide, its internal destinations and its captured pixels."""
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/web-style-system/scripts"))
try:
    from PIL import Image, PngImagePlugin
    from pypdf import PdfReader
    import reportlab
except ImportError:
    PDF_DEPS = False
else:
    import design_pdf
    PDF_DEPS = True


def screenshot(width, height, red, fmt="PNG"):
    # Differentiate rows and sides so missing or duplicated slices are visible.
    strip = Image.new("RGB", (1, height))
    strip.putdata([(red, y // 256, y % 256) for y in range(height)])
    image = strip.resize((width, height), Image.Resampling.NEAREST)
    info = PngImagePlugin.PngInfo()
    info.add_text("Comment", "Local image metadata")
    out = BytesIO()
    image.save(out, fmt, pnginfo=info)
    return out.getvalue()


def fixture():
    images = {"book": screenshot(148, 44, 12), "title": screenshot(278, 79, 160, "JPEG")}
    pages = []
    for name, width, height in (("Desktop", 1280, 800), ("Tablet", 768, 1024), ("Mobile", 390, 844)):
        images[name + "-current"] = screenshot(width, height, 70)
        images[name + "-proposed"] = screenshot(width, height, 110)
        pages.append(dict(id=name, title="Sessions", device=name, width=width, height=height, state="Booked",
                          current=name + "-current", proposed=name + "-proposed", styleIds=["action", "heading"],
                          notes=["Compare the new booking button below the list."]))
    examples = [page["id"] for page in pages]
    guide = dict(
        app="Cedar Studio", version="1.1.2", cssSha256="ade1" * 16, status="Proposed", fictional=True,
        summary="Use deep green for the main action and dark blue for titles.",
        palette=[dict(name="Main action", value="#056855")],
        styles=[
            dict(id="action", name="Primary action", group="Buttons", use="Start a new booking.", status="Retained",
                 values={"background-color": "#056855"}, example="book", pages=examples, exception=None),
            dict(id="heading", name="Page title", group="Type", use="Identify the current page.", status="Approved",
                 values={"font-size": "32px", "line-height": "40px"}, example="title", pages=examples,
                 exception="Keep the compact receipt title."),
        ],
        pages=pages, inventory=[dict(page="Sessions", view="Booked", status="Reviewed", system="Booking")],
        exceptions=["Use the original logo on receipts."], decisions=["Choose a secondary button color."],
        gaps=["The receipt needs a mobile capture."],
    )
    return guide, images


def contents(page):
    return " ".join(page.extract_text().split())


@unittest.skipUnless(PDF_DEPS, "Optional ReportLab, Pillow and pypdf are required.")
class DesignPdfTests(unittest.TestCase):
    def test_printed_styles_and_clickable_register_reach_actual_samples_and_comparisons(self):
        guide, images = fixture()
        reader = PdfReader(BytesIO(design_pdf.render(guide, images)))
        pages = {page.indirect_reference.idnum: contents(page) for page in reader.pages}
        full = " ".join(pages.values())
        for label in ("Visual Design Standards Guide", "Proposed — awaiting approval", "Cedar Studio", "1.1.2",
                      guide["summary"], guide["cssSha256"], "Brand colors", "Main action", "#056855", "Style examples",
                      "Primary action", "Start a new booking.", "Retained", "Approved", "32px", "40px",
                      "Keep the compact receipt title.", "Page and view inventory", "Booking", "Reviewed",
                      "Exceptions", "Outstanding decisions", "Coverage gaps", guide["exceptions"][0],
                      guide["decisions"][0], guide["gaps"][0]):
            self.assertIn(label, full)
        for page in reader.pages:
            self.assertIn("Fictional demonstration", contents(page))
            for font in page["/Resources"]["/Font"].values():
                self.assertIn("/FontFile2", font.get_object()["/FontDescriptor"])
        catalog, = [p for p in reader.pages if "S01 / Primary action" in contents(p)]
        self.assertEqual(sorted(im.image.size for im in catalog.images), [(148, 44), (278, 79)])
        self.assertEqual(next(im for im in catalog.images if im.image.width == 148).image.tobytes(),
                         Image.open(BytesIO(images["book"])).tobytes())
        register, = [p for p in reader.pages if "Select a style," in contents(p)]
        destinations = {a.get_object()["/Dest"][0].idnum for a in register.annotations}
        linked = " ".join(pages[d] for d in destinations)
        for label in ("S01 / Primary action", "S02 / Page title", "P01 / Sessions", "C01 / Sessions",
                      "P02 / Sessions", "C02 / Sessions", "P03 / Sessions", "C03 / Sessions",
                      "Desktop", "Tablet", "Mobile", "390 × 844 px", "Booked", "Current Proposed",
                      guide["pages"][0]["notes"][0]):
            self.assertIn(label, linked)

    def test_tall_screens_keep_every_row_and_do_not_reuse_a_shorter_side(self):
        guide, images = fixture()
        guide["pages"] = guide["pages"][-1:]
        for style in guide["styles"]:
            style["pages"] = ["Mobile"]
        images["Mobile-current"] = screenshot(390, 1324, 70)
        images["Mobile-proposed"] = screenshot(390, 3901, 110)
        reader = PdfReader(BytesIO(design_pdf.render(guide, images)))
        samples, left, right = [], [], []
        for page in reader.pages:
            if "P01 / Sessions" in contents(page):
                samples.append(page.images[0].image.tobytes())
            if "C01 / Sessions" in contents(page):
                for item in page.images:
                    image = item.image
                    (left if image.getpixel((0, 0))[0] == 70 else right).append(image.tobytes())
        self.assertGreater(len(right), len(left))
        self.assertIn("This page has ended.", " ".join(map(contents, reader.pages)))
        for parts, key in ((samples, "Mobile-proposed"), (left, "Mobile-current"), (right, "Mobile-proposed")):
            self.assertEqual(b"".join(parts), Image.open(BytesIO(images[key])).tobytes())

    def test_page_break_uses_a_shared_gap_when_the_two_sides_have_different_line_positions(self):
        guide, images = fixture()
        for side, first_row in (("current", 824), ("proposed", 844)):
            picture = Image.new("RGB", (390, 1688), "white")
            for y in range(first_row, first_row + 20, 2):
                picture.paste("black", (30, y, 330, y + 1))
            stream = BytesIO()
            picture.save(stream, "PNG")
            images["Mobile-" + side] = stream.getvalue()
        reader = PdfReader(BytesIO(design_pdf.render(guide, images)))
        first, = [p for p in reader.pages if "C03 / Sessions" in contents(p) and "Part 1 of 2" in contents(p)]
        cut, = {im.image.height for im in first.images}
        self.assertFalse(824 <= cut <= 864)

    @unittest.skipUnless(find_spec("pdfplumber"), "Optional pdfplumber checks geometry.")
    def test_pairs_align_at_the_top_at_one_scale_and_stay_above_the_footer(self):
        import pdfplumber
        with pdfplumber.open(BytesIO(design_pdf.render(*fixture()))) as pdf:
            comparisons = [page for page in pdf.pages if "Current and proposed" in page.extract_text()]
            self.assertEqual(len(comparisons), 3)
            for page in comparisons:
                left, right = sorted(page.images, key=lambda im: im["x0"])
                self.assertLess(left["x1"], right["x0"])
                self.assertAlmostEqual(left["top"], right["top"], places=2)
                self.assertAlmostEqual(left["width"], right["width"], places=2)
                self.assertLess(max(left["bottom"], right["bottom"]), page.height - 48)

    def test_gaps_and_optional_inventory_do_not_suggest_an_illustration_or_match(self):
        guide, images = fixture()
        guide.update(status="Approved", inventory=[])
        for style in guide["styles"]:
            style["example"] = None
        for page in guide["pages"]:
            page["current"] = None
        reader = PdfReader(BytesIO(design_pdf.render(guide, images)))
        full = " ".join(map(contents, reader.pages))
        self.assertNotIn("awaiting approval", full)
        self.assertNotIn("Page and view inventory", full)
        self.assertIn("No visual example available.", full)
        self.assertIn("No matching current view was supplied.", full)
        self.assertIn("No matched pairs were available.", full)
        self.assertEqual(sum(len(page.images) for page in reader.pages), 3)

    def test_empty_records_keep_the_evidence_limits_together(self):
        guide, _ = fixture()
        guide.update(pages=[], styles=[], inventory=[], palette=[], summary="Coverage is incomplete.")
        pages = PdfReader(BytesIO(design_pdf.render(guide, {}))).pages
        self.assertEqual(len(pages), 2)
        self.assertFalse(any(page.images for page in pages))
        self.assertIn("No brand colors were supplied.", contents(pages[0]))
        for label in ("No styles", "No sample pages", "No matched pairs", "Coverage gaps"):
            self.assertIn(label, contents(pages[1]))

    def test_refuses_external_or_non_image_input(self):
        guide, images = fixture()
        for value in ("https://example.invalid/missing.png", b"<svg></svg>"):
            with self.subTest(value=value), self.assertRaises((OSError, TypeError)):
                design_pdf.render(guide, dict(images, book=value))

    def test_markup_stays_literal_and_long_fields_paginate_to_their_last_words(self):
        guide, images = fixture()
        literal = '<img src="missing.png"/> & <a href="https://example.invalid">Example</a>'
        guide["summary"] = literal
        guide["styles"][0]["group"] = "W" * 1000 + " last group"
        guide["styles"][1]["values"]["font-family"] = "W" * 2000 + " last font"
        guide["inventory"].extend(dict(page=f"Session {i}", view="Open", status="Checked", system="App")
                                  for i in range(88))
        reader = PdfReader(BytesIO(design_pdf.render(guide, images)))
        full = " ".join(map(contents, reader.pages))
        for label in (literal, "last group", "last font", "Session 87"):
            self.assertIn(label, full)
        for page in reader.pages:
            for ref in page.annotations or []:
                self.assertIn("/Dest", ref.get_object())
                self.assertNotIn("/A", ref.get_object())


if __name__ == "__main__":
    unittest.main()
