"""Safety and boundary checks for mapped usability evidence."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/web-style-system/scripts"))
import verify_capture as vc
from usability_measure import analyze, capture, validate, mappings


PAIR = dict(first=100, second=115, gap=11, available=226, lines=2, firstText=86, secondText=97,
            paddingStart=4, paddingEnd=4, fontA=16, fontB=16, rtl=False, ordered=True, clear=True)
TRACE = dict(actions=3, required=2, protectedMask=5, completed=True, errors=0, recoveries=0)


def view(kind, metrics, **extra):
    return dict(kind=kind, component="Summary", metrics=metrics, **extra)


def preview(kind, metrics, proposed):
    return view(kind, metrics, proposalMetrics=proposed, proposed="alternative.png", proposedSha256="f"*64)


class UsabilityMeasurement(unittest.TestCase):
    def test_optional_controls_are_observed_without_a_required_marker(self):
        def fields(total, needed, marks, extras=0):
            return view("required", dict(fields=total, required=needed, marked=marks, optionalMarked=extras))
        self.assertEqual(analyze(fields(1, 0, 0)), [])
        self.assertEqual(analyze(fields(2, 1, 1)), [])
        self.assertTrue(analyze(fields(1, 0, 0, 1)))
        self.assertTrue(analyze(fields(2, 1, 0)))
        for item in [fields(0, 0, 0), fields(1, 2, 1), fields(1, 1, 1, 1)]:
            with self.assertRaises(ValueError):
                validate(item)

    def test_opt_in_only_for_mapped_noninteractive_kinds(self):
        page = dict(id="desk", rules=["area"])
        row = dict(page="desk", rule="area", id="a", kind="title")
        tasks = [row, dict(row, id="b", kind="steps"), dict(row, id="c", page="private"),
                 dict(row, id="d", rule="other"), dict(row, id="e", kind="script")]
        self.assertFalse(mappings({}, page))
        self.assertFalse(mappings(dict(usability=dict(tasks=tasks)), page))
        plan = dict(usability=dict(schema="usability-plan/1", tasks=tasks))
        self.assertEqual(mappings(plan, page), {"area": {"a": "title"}})
        tasks.append(row)
        self.assertFalse(mappings(plan, page))

    def test_unstable_or_unsafe_measurement_does_not_change_style(self):
        import base64
        from verify_capture_test import image
        png = base64.b64encode(image()).decode()
        settings = dict(origin="http://127.0.0.1:8080", driver="http://127.0.0.1:9515",
                        _usability={"area":{"a":"title"}})
        ctx = dict(page="/", engine="chrome", viewport=dict(width=390, height=844), scroll=dict(x=0,y=0),
                   scale=1, zoom=1, role="Clerk", state="Review", theme="day", fixture="x")
        rules = [dict(id="area", rule=dict(selector="main"), expected={"font-size":"16px"})]
        def request(driver, method, path, data=None):
            if path == "/session":
                return dict(sessionId="test", capabilities=dict(browserName="chrome", browserVersion="151"))
            if path.endswith("/url") and method=="GET":
                return settings["origin"]+"/"
            if path.endswith("/screenshot"):
                return png
            if path.endswith("/execute/sync"):
                if data["args"]==[390,844]:
                    return True
                self.assertIn("function usabilityMetrics", data["script"])
                self.assertEqual(data["args"][0][0]["kinds"], ["title"])
                finding=dict(visible=True, fit=True, values=rules[0]["expected"], usability=[next(samples)])
                return dict(ctx, safe=True, ready=True, findings=[finding], extent=844, nested=False,
                            width=390, height=844, x=0, y=0, dpr=1, revision="r")
        with patch.object(vc,"request",request), patch.object(vc,"chromium_binary",return_value=sys.executable):
            for final in [dict(titles=1), dict(titles=0), None, dict(titles=1, text="private")]:
                samples = iter([dict(titles=1), dict(titles=1), final])
                result = vc.capture(settings, ctx, "r", rules)
                self.assertEqual(result.get("usability"), {"a": final} if final == dict(titles=1) else None)
                self.assertEqual(result["findings"], [dict(visible=True, fit=True, values=rules[0]["expected"])])

    def test_fit_preserves_boundaries(self):
        for delta in (-1, 0, 1):
            rows = analyze(view("fit", dict(PAIR, available=PAIR["available"] + delta)))
            self.assertEqual(bool(rows), delta >= 0)
        for value in [dict(clear=False), dict(ordered=False), dict(lines=1), dict(firstText=101)]:
            self.assertFalse(analyze(view("fit", dict(PAIR, **value))))
        self.assertTrue(analyze(view("fit", dict(PAIR, rtl=True))))

    def test_do_not_credit_a_changed_layout_contract(self):
        for change in [dict(fontA=15), dict(rtl=True), dict(firstText=70), dict(gap=9),
                       dict(paddingStart=1), dict(ordered=False), dict(clear=False)]:
            with self.assertRaises(ValueError):
                validate(preview("fit", PAIR, dict(PAIR, lines=1, **change)))

    def test_unknown_missing_and_private_metrics(self):
        for item in [view("fit", {}), view("unexpected", {}), view("target", dict(width=True, height=65)),
                     view("title", dict(titles=1, text="raw")), view("title", dict(titles=1.3)),
                     view("fit", dict(PAIR, first=float("inf"))), view("fit", PAIR, proposalMetrics=PAIR)]:
            with self.assertRaises(ValueError):
                analyze(item)

    def test_same_outcome_and_protected_path_required(self):
        with self.assertRaises(ValueError):
            analyze(view("steps", TRACE))
        after = dict(TRACE, actions=2)
        self.assertTrue(analyze(preview("steps", TRACE, after)))
        for invalid in [dict(completed=False), dict(required=1), dict(protectedMask=3),
                        dict(errors=1), dict(recoveries=1)]:
            with self.assertRaises(ValueError):
                analyze(preview("steps", TRACE, dict(after, **invalid)))
        protected = dict(TRACE, required=3, protectedMask=7)
        self.assertFalse(analyze(preview("steps", protected, protected)))

    def test_reject_unmapped_input_before_contacting_driver(self):
        with tempfile.TemporaryDirectory() as out, patch("verify_capture.request") as remote:
            for item in [{"id": "../x"}, {"id": "D01", "kind": "title", "url": "file:///test"}]:
                with self.assertRaises(ValueError):
                    capture("http://127.0.0.1:1234", Path(out), [item])
            remote.assert_not_called()
            self.assertEqual(list(Path(out).iterdir()), [])
