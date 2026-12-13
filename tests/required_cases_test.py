"""Required-fields Chromium adapter safety and negative paths. Live cases use required_fields.py."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/web-style-system/scripts"))
import required_cases as cases
from required_fields import EVENTS


class RequiredCases(unittest.TestCase):
    def test_changed_and_external_fixtures_cannot_reach_driver(self):
        original = cases.fixture_bytes()
        with TemporaryDirectory() as folder, patch.object(cases, "request") as request:
            root = Path(folder).resolve()
            target = root / cases.FIXTURE
            target.parent.mkdir(parents=True)
            target.write_bytes(original + b"<form></form>")
            with patch.object(cases, "__file__", str(root / "scripts/required_cases.py")):
                with self.assertRaisesRegex(ValueError, "unmodified"):
                    cases.run("http://127.0.0.1:9537", root)
                with patch.object(cases, "FIXTURE", "../other.html"), self.assertRaises(ValueError):
                    cases.fixture_bytes()
            request.assert_not_called()

    def test_refuses_remote_driver_and_closes_session_on_browser_failure(self):
        driver = "http://127.0.0.1:9537"
        with patch.object(cases, "chromium_binary", return_value=str(Path(sys.executable).resolve())), \
                patch.object(cases, "request") as request:
            with self.assertRaisesRegex(ValueError, "loopback"):
                cases.run("http://other.example:9537", Path("."))
            request.assert_not_called()
            request.side_effect = [
                {"sessionId": "trial", "capabilities": {"browserName": "chrome", "browserVersion": "151.0"}},
                ValueError("Network control failed."), None]
            with self.assertRaisesRegex(ValueError, "Network control"):
                cases.run(driver, Path("."))
            request.assert_called_with(driver, "DELETE", "/session/trial")

    def test_malformed_counts_cannot_be_measured_as_zero(self):
        zero = dict.fromkeys(EVENTS, 0)
        for counts in (None, {}, {"queue": 0}, dict(zero, requests=True), dict(zero, draft=-1),
                       dict(zero, navigation="0")):
            with self.subTest(counts=counts), self.assertRaises(ValueError):
                cases.check_events(counts)

    def test_an_invalid_write_or_a_duplicate_fails_the_assertion(self):
        browser = Mock(version="151.0")
        for event in ("invalidSubmissions", "invalidQueue", "duplicates", "requests", "queue", "navigation"):
            rows = []
            counts = dict.fromkeys(EVENTS, 0)
            counts[event] = 1
            browser.observe.return_value = dict(counts=counts, links=True, invalidEvents=0, open=True)
            trial = cases.Trial(browser, None, rows, 2, "basic")
            trial.check("Blocked Save", [15], final=True)
            with self.subTest(event=event):
                self.assertEqual(rows[0]["status"], "Adjust")
                self.assertEqual(rows[0]["events"][event], 1)

    def test_focus_ring_must_remain_distinct_from_error_border(self):
        styles = {k: dict(size="36px", family="Fixture", color=c) for k, c in
                  {"label": "red", "marker": "red", "control": "black", "help": "grey", "error": "red"}.items()}
        tokens = {"error-label": "red", "error-border": "red", "error-text": "red", "focus": "blue",
                  "text": "black", "help": "grey"}
        metrics = dict(styles=styles, tokens=tokens, family="Fixture", size="36px", inFlow=True,
                       focusFits=True, border="red", outline="blue", wrapped=True, fit=True)
        self.assertTrue(all(cases.style_checks(metrics, True, True, True).values()))
        tokens["focus"] = metrics["outline"] = "red"
        styles["marker"]["size"] = "16px"
        del styles["help"]
        metrics["fit"] = False
        checks = cases.style_checks(metrics, True, True, True)
        self.assertEqual({key for key, matched in checks.items() if not matched},
                         {"flow", "colors", "type", "focus"})
