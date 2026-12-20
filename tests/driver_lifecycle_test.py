"""Exercise lifecycle accounting without retaining raw browser output."""
import contextlib
import io
from pathlib import Path
import runpy
import unittest


main = runpy.run_path(str(Path(__file__).resolve().parents[1] / "tools/driver_lifecycle.py"))["main"]


def event(key, message, second=1):
    if message in ("COMMAND InitSession", "RESPONSE InitSession", "COMMAND Quit"):
        message += " {"
    return f"[{second}.000][INFO]: [{key:032x}] {message}\n"


def opening(key):
    return [event(key, op) for op in ("COMMAND InitSession", "RESPONSE InitSession", "COMMAND Quit")]


class Lifecycle(unittest.TestCase):
    def check_log(self, lines, status):
        import json
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            self.assertEqual(main(lines), status)
        text = output.getvalue()
        self.assertNotIn("sensitive", text)
        self.assertNotIn(f"{1:032x}", text)
        if status != 2:
            return json.loads(text)

    def test_quit_command_does_not_release_slot(self):
        lines = [line for key in range(4) for line in opening(key)]
        lines += [event(key, "RESPONSE Quit", 2) for key in reversed(range(4))]
        self.assertEqual(self.check_log(lines, 1)["peak"], 4)
        self.assertEqual(self.check_log(lines[3:-1], 0)["closed"], 3)

    def test_late_and_missing_responses(self):
        self.assertEqual(self.check_log(opening(1), 1)["outstanding"], 1)
        self.assertEqual(self.check_log(opening(1) + [event(1, "RESPONSE Quit", 25)], 1)["slowQuit"], 1)
        slow = opening(1)
        slow[0] = event(1, "COMMAND InitSession", 0)
        slow[1:] = [event(1, op, 12) for op in ("RESPONSE InitSession", "COMMAND Quit", "RESPONSE Quit")]
        self.assertEqual(self.check_log(slow, 1)["slowInitSession"], 1)

    def test_errors_stay_unknown_and_private(self):
        for lines in (opening(1)[:1] + [event(1, "RESPONSE InitSession ERROR sensitive")],
                      opening(1) + [event(1, "RESPONSE Quit ERROR sensitive")]):
            result = self.check_log(lines, 1)
            self.assertEqual((result["outstanding"], result["errors"]), (1, 1))

    def test_invalid_input(self):
        for lines in ([], opening(1) + [event(1, "RESPONSE Quit ERR")],
                      opening(1) + [event(1, "RESPONSE Quit").rstrip()],
                      opening(1) * 2, [event(1, "RESPONSE Quit")],
                      ["[bad] COMMAND InitSession sensitive"], opening(1) + [event(1, "RESPONSE Quit", 0)]):
            self.check_log(lines, 2)
