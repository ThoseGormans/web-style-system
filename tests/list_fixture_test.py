"""Offline gates for the fictional browser exercise. See exercise.py for rendered behavior."""
import json
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

DEMO = Path(__file__).resolve().parents[1] / "examples/verify-v6-lists/demo.py"


class ListFixture(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "training"
        self.create = [sys.executable, "-B", str(DEMO), "create", "lists", str(self.root)]
        subprocess.run(self.create, check=True)

    def test_shared_pager_scope(self):
        plan = json.loads((self.root / "plan.json").read_bytes())
        approved = json.loads((self.root / plan["standard"]["file"]).read_bytes())
        rules = {r["id"]: r for r in approved["style"]["rules"]}
        consumers = []
        for page in plan["pages"]:
            html = (self.root / page["file"]).read_text(encoding="utf-8")
            if 'href="./pager.css"' in html:
                consumers.append(page["id"])
                for name in ("Previous", "Next"):
                    self.assertIn(name, page["rules"])
                    self.assertEqual(rules[name]["expected"], {"font-size": "16px"})
                self.assertEqual(html.count('class="pager-action"'), 2)
            else:
                self.assertEqual(page["id"], "gallery")
                self.assertNotIn("pager-action", html)
            controls, = [rules[k]["rule"]["listControls"] for k in page["rules"]
                         if "listControls" in rules[k]["rule"]]
            self.assertEqual("size" in controls["controls"], page["id"] == "documents")
            self.assertEqual("sort" in controls["controls"], page["id"] != "gallery")
        self.assertEqual(set(consumers), {"orders", "documents"})

    def test_existing_destination_is_preserved(self):
        path = self.root / "site/pager.css"
        path.write_bytes(b"existing work")
        self.assertNotEqual(subprocess.run(self.create, capture_output=True).returncode, 0)
        self.assertEqual(path.read_bytes(), b"existing work")

    def test_only_the_shared_pager_fault_can_render(self):
        spec = importlib.util.spec_from_file_location("list_fixture", DEMO)
        demo = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(DEMO.parents[2] / "skills/web-style-system/scripts"))
        try:
            spec.loader.exec_module(demo)
        finally:
            sys.path.pop(0)
        path = self.root / "site/pager.css"
        original = path.read_bytes()
        path.write_bytes(original.replace(b"16px", b"14px"))
        self.assertEqual(demo.read_fixture(self.root)["site/pager.css"], path.read_bytes())
        with self.assertRaises(ValueError):
            demo.read_fixture(self.root, original=True)
        path.write_bytes(original+b"button { display: none; }")
        with self.assertRaises(ValueError):
            demo.read_fixture(self.root)
        path.write_bytes(original)
        (self.root / "site/orders.html").write_bytes(b"<h1>Changed</h1>")
        with self.assertRaises(ValueError):
            demo.read_fixture(self.root)
