"""Offline owner audit coverage, matched pixels and privacy boundaries."""
from base64 import b64decode, b64encode
from hashlib import sha256
from importlib.util import find_spec
from io import BytesIO
import unittest

from design_html_test import Document
from design_pdf_test import screenshot
from audit_examples import render


def report():
    coverage = {key: dict(checked=0, known=0, total=None) for key in
                ("pages", "views", "states", "objects", "relationships", "measurements")}
    coverage["measurements"] = dict(checked=29, known=30, total=30)
    return dict(coverage=coverage, groups=[], limits=["Keyboard focus remains unchecked."])


class AuditCoverage(unittest.TestCase):
    def test_unknown_zero_and_nearly_complete_are_distinct(self):
        data = report()
        data["coverage"].update(pages=dict(checked=9, known=9, total=None), states=dict(checked=0, known=0, total=0),
                                views=dict(checked=9999, known=10000, total=10000))
        doc = Document(render(data, {}))
        words = " ".join(doc.content)
        for value in ("29/30 · 96.7%", "9 of 9 known · total unknown", "None in scope", ">99.9%", data["limits"][0]):
            self.assertIn(value, words)
        bars = doc.tags("progress")
        self.assertEqual([(b["value"], b["max"]) for b in bars], [("9999", "10000"), ("29", "30")])
        self.assertTrue(all(b["aria-label"] for b in bars))
        self.assertNotIn(" · 100%", words)
        self.assertNotIn("#pages", [a["href"] for a in doc.tags("a")])
        for invalid in (-1, 31, True, "29"):
            data["coverage"]["measurements"]["checked"] = invalid
            with self.assertRaises(ValueError):
                render(data, {})

    def test_missing_reference_and_untrusted_text_cannot_create_active_content(self):
        data = report()
        hostile = '"><script>injected()</script>'
        item = dict(label=hostile, context="Focus", current="internal-key", reference=None,
                    currentBox=None, referenceBox=None, details=[dict(label="Height", actual="Unknown",
                    expected="44 px", status=hostile)])
        data["groups"].append(dict(name="Buttons", impact=hostile, recommendation=hostile, examples=[item]))
        html = render(data, {})
        doc = Document(html)
        self.assertIn("A matching pair of full pages is unavailable.", doc.content)
        self.assertEqual(" ".join(doc.content).count(hostile), 4)
        self.assertNotIn(hostile, html)
        self.assertNotIn("internal-key", html)
        self.assertFalse(doc.tags("figure"))
        self.assertEqual(doc.tags("script"), [{}])
        for tag in ("script", "style"):
            content = html.split(f"<{tag}>")[1].split(f"</{tag}>")[0]
            digest = b64encode(sha256(content.encode()).digest()).decode()
            self.assertIn(f"{tag}-src 'sha256-{digest}'", html)
        for value in ("person@example.invalid", "password=example"):
            data["limits"] = [value]
            with self.assertRaises(ValueError):
                render(data, {})


@unittest.skipUnless(find_spec("PIL"), "Optional Pillow required for direct pixel checks.")
class AuditCaptures(unittest.TestCase):
    def setUp(self):
        self.data = report()
        self.images = {"a": screenshot(160, 100, 15), "b": screenshot(160, 120, 90)}
        self.item = dict(label="Name field", context="Booking · Mobile", current="a", reference="b", details=[],
                         currentBox=dict(x=20, y=12, width=44, height=22), referenceBox=dict(x=15, y=11, width=80, height=24))
        self.data["groups"].append(dict(name="Fields", impact="Smaller labels.", recommendation="Restore the label size.",
                                        examples=[self.item]))

    def test_closeups_are_from_the_given_boxes_with_one_shared_pair_of_full_pages(self):
        from PIL import Image
        self.data["groups"][0]["examples"].append(dict(self.item, label="Outside", currentBox=None))
        doc = Document(render(self.data, self.images))
        self.assertIn("A matching close-up is unavailable. See the full pages.", doc.content)
        captures = [img for img in doc.tags("img") if "src" in img]
        self.assertEqual([img["alt"].split(" · ")[0] for img in captures], ["Current", "Approved reference"] * 2)
        for image, key, box in zip(captures, "abab", [(15, 7, 69, 39), (10, 6, 100, 40), None, None]):
            raw = b64decode(image["src"].split(",")[1])
            self.assertNotIn(b"Local image metadata", raw)
            with Image.open(BytesIO(raw)) as output, Image.open(BytesIO(self.images[key])) as original:
                expected = original.crop(box) if box else original
                self.assertEqual(output.size, expected.size)
                self.assertEqual(output.tobytes(), expected.tobytes())
        ids = [a["id"] for _, a in doc.elements if "id" in a]
        self.assertEqual(len(set(ids)), len(ids))
        self.assertTrue(all(a["href"] in {"#" + key for key in ids} for a in doc.tags("a")))

    def test_no_fabricated_or_out_of_frame_captures(self):
        self.item["referenceBox"]["x"] = 90
        doc = Document(render(self.data, self.images))
        self.assertEqual(len(doc.tags("figure")), 2)
        self.assertIn("A matching close-up is unavailable. See the full pages.", doc.content)
        for invalid in (None, b"<svg/>", "https://example.invalid/untrusted.png"):
            with self.assertRaises(ValueError):
                render(self.data, dict(self.images, a=invalid))
