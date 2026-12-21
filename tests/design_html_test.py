"""Owner-facing design guide content, local navigation and input boundaries."""
from base64 import b64decode, b64encode
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/web-style-system/scripts"))
from design_html import render


class Document(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.elements = []
        self.content = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.content.append(data)

    def tags(self, tag):
        return [attrs for name, attrs in self.elements if name == tag]


class DesignHtmlTest(unittest.TestCase):
    def setUp(self):
        captures = ROOT / "docs/assets/screenshots"
        self.images = {
            "sample": b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="),
            "old": (captures / "before-overview-mobile.jpg").read_bytes(),
            "new": (captures / "after-overview-mobile.jpg").read_bytes(),
        }
        self.style = dict(id="TYPE", group="Typography", name="Page title", status="Selected",
                          use="Use once per page.", values={"font-size": "28px"}, example="sample",
                          pages=["overview"], exception="Compact reports use a smaller heading.")
        self.page = dict(id="overview", title="Studio overview", state="Populated", device="Mobile",
                         width=390, height=844, current="old", proposed="new", styleIds=["TYPE"],
                         notes=["Check the page title.", "Compare the totals."])
        self.guide = dict(app="Cedar & Pine", version="1.2", status="Proposed", cssSha256="a" * 64,
                          summary="Mobile review", fictional=True, date="2026-10-05",
                          palette=[dict(name="Pine", value="#14594C")], styles=[self.style], pages=[self.page],
                          inventory=[dict(page="Overview", view="Populated", system="Studio", status="Reviewed")],
                          exceptions=["Compact reports"], decisions=["Choose the compact size."],
                          gaps=["Desktop capture unavailable."])

    def test_original_images_and_links_survive_offline(self):
        doc = Document(render(self.guide, self.images))
        words = " ".join(doc.content)
        for item in ("Cedar & Pine", "Visual Design Standards Guide", "Awaiting approval", "Fictional demonstration",
                     "28px", self.style["use"], self.style["exception"], "Current", "Proposed",
                     *self.page["notes"], *self.guide["decisions"], *self.guide["gaps"], "Page inventory"):
            self.assertIn(item, words)
        images = [image for image in doc.tags("img") if image.get("src")]
        self.assertEqual([b64decode(img["src"].split(",")[1]) for img in images], list(self.images.values()))
        self.assertTrue(all(img["alt"] for img in images))
        self.assertEqual(doc.tags("rect")[0]["fill"], "#14594C")
        ids = [attrs["id"] for _, attrs in doc.elements if "id" in attrs]
        self.assertEqual(len(ids), len(set(ids)))
        links = [link["href"] for link in doc.tags("a")]
        self.assertIn("VISUAL-DESIGN-GUIDE.pdf", links)
        self.assertGreaterEqual(links.count("#style-0"), 2)
        self.assertGreaterEqual(links.count("#page-0"), 2)
        self.assertTrue(all(href == "VISUAL-DESIGN-GUIDE.pdf" or href in {"#" + key for key in ids} for href in links))

    def test_multiple_groups_keep_every_style_including_missing_evidence(self):
        self.guide["styles"].extend([
            dict(self.style, id="TOTAL", name="Totals", example=None, pages=[]),
            dict(self.style, id="ACTION", group="Buttons", name="Save", example=None, pages=[])])
        self.page["current"] = None
        self.guide.pop("inventory")
        self.guide["status"] = "Approved"
        doc = Document(render(self.guide, self.images))
        self.assertEqual(len(doc.tags("h4")), 3)
        self.assertEqual(doc.content.count("No example image available."), 2)
        self.assertIn("No current image available for comparison.", doc.content)
        self.assertNotIn("Awaiting approval", " ".join(doc.content))
        self.assertFalse(doc.tags("details"))

    def test_text_is_inert_and_only_bundled_assets_are_authorized(self):
        value = '"><script>example()</script><a href="https://invalid.example">'
        self.style.update(name=value, use=value, values={value: value}, group=value)
        self.page.update(title=value, notes=[value])
        self.guide.update(app=value, exceptions=[value], palette=[dict(name=value, value="#123")])
        html = render(self.guide, self.images)
        doc = Document(html)
        self.assertIn(value, doc.content)
        self.assertNotIn(value, html)
        policy = next(tag["content"] for tag in doc.tags("meta") if tag.get("http-equiv") == "Content-Security-Policy")
        self.assertIn("default-src 'none'", policy)
        self.assertNotIn("unsafe-inline", policy)
        for tag in ("style", "script"):
            self.assertEqual(doc.tags(tag), [{}])
            source = html.split(f"<{tag}>")[1].split(f"</{tag}>")[0]
            digest = b64encode(sha256(source.encode()).digest()).decode()
            self.assertIn(f"{tag}-src 'sha256-{digest}'", policy)

    def test_rejects_active_content_or_missing_asset_instead_of_fetching(self):
        self.guide["palette"][0]["value"] = "url(https://invalid.example)"
        with self.assertRaisesRegex(ValueError, "hexadecimal"):
            render(self.guide, self.images)
        self.guide["palette"] = []
        for source in (b"<svg/>", b"data:text/html,example", "https://invalid.example", None):
            with self.subTest(source=source), self.assertRaises(ValueError):
                render(self.guide, dict(self.images, sample=source))

    def test_empty_scope_does_not_suggest_completed_checks(self):
        self.guide.update(styles=[], pages=[], inventory=[], palette=[])
        doc = Document(render(self.guide, {}))
        self.assertIn("No styles recorded.", doc.content)
        self.assertIn("No page examples available.", doc.content)
        self.assertIn(self.guide["gaps"][0], doc.content)
        self.assertFalse(doc.tags("figure"))
        self.assertFalse(doc.tags("input"))


if __name__ == "__main__":
    unittest.main()
