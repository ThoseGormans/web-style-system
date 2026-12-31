"""The working session can resume without making the quick summary authoritative."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import guided
import quick_design as quick
import verify_dashboard as dashboard
from verify_state import HERE, PRIVATE, atomic


class QuickNotes(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.path = self.root / "review.json"
        self.home = self.root / PRIVATE

    def test_directory_example_groups_real_counts_and_missing_categories(self):
        directory = Path(__file__).resolve().parents[1] / "examples/quick-check/directory.json"
        result = quick.summarize(json.loads(directory.read_text()), "Example", "Check the tablet.")
        self.assertEqual((result["outcome"], result["pageCount"], result["groupCount"]), ("Adjust", 4, 1))
        group, = result["differences"]
        self.assertEqual(group["pages"], ["coding", "writing"])
        self.assertEqual((group["count"], group["actual"], group["expected"]), (2, "10px", "16px"))
        docs = quick.documents(result)
        self.assertIn(b"Unverified", docs[quick.NOTE])
        self.assertIn(b"16px", docs[quick.CHECK])
        self.assertEqual(quick.summarize([], "Empty", "Inspect.")["outcome"], "Unverified")
        checks = [dict(category=k, status="Match") for k in quick.LABELS if k != "other"]
        self.assertEqual(quick.summarize(checks, "Complete", "Inspect.")["outcome"], "Match")

    def test_accessibility_survives_the_limit_and_uses_only_verified_guidance(self):
        import verify_quick
        from verify_access import grade
        rows = [dict(category='type', rule=f'font{i}', status='Adjust', page=f'page{j}')
                for i in range(8) for j in range(3)]
        issue = dict(page='Checkout', rule='payment', measured=True, status='Adjust',
                     access=grade(['contrast'], {'contrast': 1.8}))
        issue['access'][0]['action'] = 'private reviewer instruction'
        rows.extend(verify_quick._measurements(issue, {}))
        with patch.object(verify_quick, 'build', return_value=rows):
            result = quick.verify_check(self.home, {'revision':'a'*64}, {})
        self.assertEqual(result['groupCount'], 9)
        self.assertEqual(result['differences'][0]['priority'], 'High')
        self.assertIn('Checkout', result['next'])
        for body in quick.documents(result).values():
            self.assertIn(b'High priority', body)
            self.assertIn(b'1.8 to 1', body)
            self.assertIn(b'4.5 to 1', body)
            self.assertNotIn(b'private reviewer instruction', body)

    def test_breadth_precedes_repeat_count_and_gaps_name_the_view(self):
        rows = [dict(category='type', rule='size', status='Adjust', page='Home')]*5
        rows.extend(dict(category='vertical', rule='gap', status='Adjust', page=p) for p in ('Home','List'))
        result = quick.summarize(rows, 'Sample', 'Inspect.')
        self.assertEqual(result['differences'][0]['rule'], 'gap')
        self.assertIn('2 views', quick._page_action(result))
        missing = [dict(category='other', status='Unverified', page='Settings', width=768)]
        self.assertIn('Settings (768px)', quick._page_action(quick.summarize(missing, 'Sample', 'Inspect.')))

    def test_change_summary_is_in_both_notes(self):
        result = quick.summarize([], 'Sample', 'Inspect.',
                                 changes=dict(nowMatch=2, new=1, still=0, same=3, unverified=1))
        for body in quick.documents(result).values():
            self.assertIn(b'Now matching 2', body)
            self.assertIn(b'New differences 1', body)
            self.assertIn(b'Not compared 1', body)
            self.assertNotIn(b'Still different 0', body)

    def test_cap_lists_without_losing_totals_or_including_private_copy(self):
        rows = [dict(category="type", rule=f"R{i}", status="Adjust", actual="[click](https://private)",
                     expected="C:/Users/private", page="<b>private</b>") for i in range(13)]
        result = quick.summarize(rows, "Test", "Inspect.")
        self.assertEqual(result["groupCount"], 13)
        self.assertEqual(len(result["differences"]), quick.LIMIT)
        self.assertNotIn("private", json.dumps(result))
        self.assertIn(b"additional groups", quick.documents(result)[quick.CHECK])

    def test_notes_count_omitted_locations_and_explain_mixed_results_once(self):
        rows = [dict(category="vertical", rule="gap", status=status, page=f"Page {i}")
                for status in ("Adjust", "Unverified") for i in range(11)]
        result = quick.summarize(rows, "Pages", "Check the gaps.")
        for body in quick.documents(result).values():
            self.assertIn(b"Pages (11)", body)
            self.assertEqual(body.count(b"(+3 more)"), 3)
        note = quick.documents(result)[quick.NOTE].decode()
        self.assertIn("Vertical spacing — 11 to adjust, 11 unverified", note)
        self.assertNotIn("Adjust — Vertical spacing", note)

    def test_check_in_empty_folder_explains_missing_scope_without_creating_files(self):
        run = subprocess.run([sys.executable, "-B", str(HERE/"verify.py"), "quick-check",
                              "--project", str(self.root)], text=True, capture_output=True)
        self.assertEqual(run.returncode, 3)
        self.assertIn("No saved page check", json.loads(run.stdout)["error"])
        self.assertEqual(list(self.root.iterdir()), [])

    def test_page_and_guided_commands_use_the_requested_scope_and_honor_pause(self):
        from verify_quick_test import VerifyQuick
        case = VerifyQuick()
        self.addCleanup(case.doCleanups)
        case.setUp()
        path = case.root / "review.json"
        guided.start(path, case.root, "Example owner")
        original = path.read_bytes()
        case.edit()
        case.measure("14px")
        page = quick.read(case.home)
        self.assertEqual(page["scope"], "Latest page check")
        self.assertEqual(page["differences"][0]["count"], 3)
        self.assertIn(b"separate", (case.home / quick.NOTE).read_bytes())
        reply = subprocess.check_output([sys.executable, "-B", str(HERE/"guided.py"), "quick-check", str(path)])
        self.assertEqual(json.loads(reply)["scope"], "Phase 1 · Guided review")
        self.assertEqual(case.call("quick-check"), page)
        self.assertEqual(path.read_bytes(), original)
        guided.steering(path, "pause", "Pause now.")
        paused = case.call("quick-check")
        self.assertTrue(paused["paused"])
        self.assertEqual(paused["differences"], [])

    def test_automatic_notes_preserve_pause_and_never_resume_by_reading(self):
        guided.start(self.path, self.root, "Example owner")
        initial = quick.read(self.home)
        self.assertEqual(initial["revision"], "0")
        guided.steering(self.path, "pause", "Pause now.")
        before = self.path.read_bytes()
        guided.start(self.path, self.root, "Example owner")
        self.assertEqual(before, self.path.read_bytes())
        paused = quick.read(self.home)
        self.assertTrue(paused["paused"])
        self.assertNotEqual(initial["checkpoint"], paused["checkpoint"])
        self.assertNotIn("Example owner", (self.home / quick.NOTE).read_text(encoding="utf8"))
        guided.steering(self.path, "resume", "Resume now.")
        self.assertFalse(quick.read(self.home)["paused"])

    def test_missing_checkpoint_replaces_both_stale_notes(self):
        guided.start(self.path, self.root, "Example owner")
        self.path.rename(self.root / "moved.json")
        dashboard.render(self.home)
        self.assertEqual(quick.read(self.home)["scope"], "Check unavailable")
        for name in (quick.CHECK, quick.NOTE):
            self.assertNotIn(b"Phase 1", (self.home / name).read_bytes())

    def test_publication_rolls_back_and_protects_unrelated_files(self):
        guided.start(self.path, self.root, "Example owner")
        summary = self.home / dashboard.SUMMARY
        original = quick.read(self.home)
        data = json.loads(summary.read_text(encoding="utf8"))
        data["quickDesign"]["next"] = "Changed."
        def interrupted(path, payload):
            if path == summary:
                raise OSError("disk full")
            atomic(path, payload)

        with patch.object(dashboard, "atomic", interrupted), self.assertRaises(ValueError):
            dashboard.publish(self.home, data, b"Different")
        self.assertEqual(quick.read(self.home), original)
        note = self.home / quick.NOTE
        note.write_bytes(b"My own notes")
        with self.assertRaises(ValueError):
            quick.read(self.home)
        with self.assertRaises(ValueError):
            dashboard.publish(self.home, data, b"Different")
        self.assertEqual(note.read_bytes(), b"My own notes")
