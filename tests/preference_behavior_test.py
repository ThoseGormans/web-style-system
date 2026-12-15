"""Contract tests. Real Chromium is exercised by preference_behavior_browser.py."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills/web-style-system/scripts"))
import preference_behavior as probe


class Disclosure(unittest.TestCase):
    def test_exact_allowed_source(self):
        for key in probe.VARIANTS:
            source=probe.fixture(key)
            self.assertEqual(probe.identify(source),key)
            self.assertIsNone(probe.identify(source.replace("Order","Other")))
            self.assertIsNone(probe.identify(source+"<script>noop()</script>"))

    def test_unapproved_route(self):
        for path in ("//outside","/../orders","/orders#x","/orders?x"):
            with self.subTest(path=path):
                self.assertEqual(probe.check(None,dict(origin="http://127.0.0.1:8080",path=path,
                    fixture="inline",rule={} ))["outcome"],"Unverified")

    def test_incomplete_scope_cannot_prove_absence(self):
        rule=dict(task="secondary details",pattern="inline",decision="prohibited")
        for data in ({},dict(complete=False),dict(complete=True,rows=[])):
            self.assertEqual(probe.evaluate(rule,data)["outcome"],"Unverified")
