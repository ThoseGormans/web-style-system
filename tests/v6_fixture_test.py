"""Disposable V6 fixture boundaries. Live rendering is exercised separately."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

from verify_state_test import ROOT, vs


class FictionalCases(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.target = Path(home.name).resolve() / "fictional"
        spec = importlib.util.spec_from_file_location("fictional", ROOT / "examples/verify-v6/demo.py")
        self.demo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.demo)

    def build(self, case):
        self.demo.create(self.target, case)
        plan = vs.read_plan(self.target, "plan.json")
        model = vs.standard(self.target, plan)
        self.assertEqual({}, model["references"])
        return plan, model["style"]["rules"]

    def test_opposite_card_standards_cover_two_consumers_and_four_states(self):
        for size in ("14", "16"):
            self.target = self.target.with_name("cards" + size)
            plan, rules = self.build(self.target.name)
            for state in ("existing", "saved", "pending", "synced"):
                pages = [p for p in plan["pages"] if vs.context(plan, p)["state"] == state]
                self.assertEqual(2, len({p["file"] for p in pages}))
                for page in pages:
                    fields = [r for r in rules if r["id"] in page["rules"] and
                              r["expected"].get("font-size") == size + "px"]
                    self.assertGreaterEqual(len({r["rule"]["selector"] for r in fields}), 6)

    def test_dialog_preserves_original_conditions_and_action_pair(self):
        plan, rules = self.build("dialog")
        sizes = [vs.context(plan, p)["viewport"] for p in plan["pages"]]
        self.assertEqual([(320,710),(390,844),(1280,900)], [(s["width"],s["height"]) for s in sizes])
        group = next(r for r in rules if "actionGroup" in r["rule"])
        self.assertEqual(["#cancel", "#delete"], group["rule"]["actionGroup"]["members"])
        self.assertEqual("row", group["expected"]["flex-direction"])

    def test_existing_folder_is_never_overwritten(self):
        self.target.mkdir()
        marker = self.target / "plan.json"
        marker.write_bytes(b"preserve")
        with self.assertRaises(FileExistsError):
            self.demo.create(self.target, "cards16")
        self.assertEqual(b"preserve", marker.read_bytes())

    def test_changed_fixture_cannot_become_reference_or_inject_script(self):
        self.build("cards16")
        css = self.target / "site/cards.css"
        css.write_bytes(css.read_bytes().replace(b"16px", b"14px"))
        with self.assertRaises(ValueError):
            self.demo.read_fixture(self.target, original=True)
        css.write_bytes(b"</style><script>throw 1</script>")
        with self.assertRaises(ValueError):
            self.demo.read_fixture(self.target)

    def test_approved_component_families_and_unmapped_changes(self):
        plan, rules = self.build("cards16")
        by_id = {r["id"]: r for r in rules}
        for n in range(1, 4):
            self.assertEqual({"font-family","font-size","line-height","font-weight","letter-spacing",
                              "text-align","color"}, set(by_id["Product"+str(n)]["expected"]))
        for button in ("Next","Reopen"):
            self.assertEqual("700", by_id[button]["expected"]["font-weight"])
        for page in plan["pages"]:
            self.assertEqual(set(by_id), set(page["rules"]))
        page = self.target / plan["pages"][0]["file"]
        page.write_bytes(page.read_bytes() + b"<script>throw 1</script>")
        with self.assertRaisesRegex(ValueError, "fixed training"):
            self.demo.read_fixture(self.target)

    def test_fixture_rejects_unknown_cases_and_external_css(self):
        with self.assertRaises(ValueError):
            self.demo.create(self.target, "arbitrary")
        self.assertFalse(self.target.exists())
        self.build("cards14")
        css = self.target / "site/cards.css"
        for content in (b"@import 'example.css';", b"body { background: uRl(path); }", b"x"*4096):
            css.write_bytes(content)
            with self.assertRaises(ValueError):
                self.demo.read_fixture(self.target)

    def test_repartitioned_css_cannot_supply_frozen_reference(self):
        self.build("cards16")
        labels = self.target / "site/labels.css"
        cards = self.target / "site/cards.css"
        first, rest = labels.read_bytes().split(b"\n", 1)
        cards.write_bytes(cards.read_bytes()+first+b"\n")
        labels.write_bytes(rest)
        with self.assertRaises(ValueError):
            self.demo.read_fixture(self.target, original=True)
