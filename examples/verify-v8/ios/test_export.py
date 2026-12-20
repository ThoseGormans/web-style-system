"""Local converter tests only. Synthetic observations cannot verify a native product."""
import json
import tempfile
import unittest
import sys
from hashlib import sha256
from pathlib import Path

from export import prepare, package
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE.parents[1] / "skills" / "web-style-system" / "scripts"))
from prepare import mapping
from platform_evidence import ingest, journal


class Conversion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.src = self.root / "overlay"
        self.raw = self.root / "raw"
        self.out = self.root / "out"
        self.raw.mkdir()
        self.binary = self.root / "fictional-binary"
        self.binary.write_bytes(b"unit-test")
        self.context = dict(device="simulator", runtime="Test", model="Phone",
                            os="Example", orientation="portrait", width=2, height=3,
                            density=1, fontScale=1, display="default", theme="light",
                            keyboard=False, locale="en-US", scroll=0, safeArea="0,0,0,0")

    def synthetic(self, platform="ios"):
        identity = prepare(platform, platform + "-1", "r1", self.src)
        self.context.update(identity=identity, binary=sha256(self.binary.read_bytes()).hexdigest())
        if platform == "android":
            self.context["device"] = "emulator"
        self.raw.joinpath("context.json").write_text(json.dumps(self.context))
        views = []
        for i, (task, actions) in enumerate([
            ("request", dict(invalid=0, saved=1, lost=0, duplicates=0)),
            ("list", dict(ids=["doc-%02d" % n for n in range(1, 10)])),
            ("cards", dict(cancelPreserved=True))
        ]):
            image = self.raw / (task + ".png")
            Image.new("RGB", (2, 3), (i, 50, 20)).save(image)
            views.append(dict(task=task, sha256=sha256(image.read_bytes()).hexdigest(),
                              measurements=dict(width=1, height=2, unit="pt" if platform=="ios" else "dp"),
                              accessibility=dict(name="Sample"), actions=actions))
        return dict(identity=identity, captured="2026-01-02T10:30:00Z", views=views)

    def convert(self, trace):
        self.raw.joinpath("run.json").write_text(json.dumps(trace))
        package(self.src, self.raw, self.binary, self.out)
        return json.loads((self.out / "manifest.json").read_bytes())

    def test_both_overlays(self):
        for p in ("ios", "android"):
            with self.subTest(platform=p):
                self.src = self.root / p
                self.out = self.root / ("out-" + p)
                trace = self.synthetic(p)
                result = self.convert(trace)
                self.assertEqual(result["platform"], p)
                self.assertEqual([v["actions"] for v in result["views"]],
                                 [v["actions"] for v in trace["views"]])
                home = self.root / ("synthetic-" + p)
                home.mkdir()
                ingest(home, mapping("0" * 64), self.out, origin="Simulation")
                self.assertEqual(journal(home)["imports"][0]["manifest"], result)
                with self.assertRaises(FileExistsError):
                    self.convert(trace)

    def test_mixed_binary_and_duplicate_screens(self):
        trace = self.synthetic()
        self.binary.write_bytes(b"other build")
        with self.assertRaises(ValueError):
            self.convert(trace)
        self.binary.write_bytes(b"unit-test")
        (self.raw / "cards.png").write_bytes((self.raw / "list.png").read_bytes())
        trace["views"][2]["sha256"] = trace["views"][1]["sha256"]
        with self.assertRaises(ValueError):
            self.convert(trace)

    def test_bad_capture_or_changed_source(self):
        trace = self.synthetic()
        original = self.raw / "request.png"
        content = original.read_bytes()
        original.write_bytes(content + b"mixed")
        with self.assertRaises(ValueError):
            self.convert(trace)
        original.write_bytes(content)
        (self.src / "ContentView.swift").write_text("changed")
        with self.assertRaises(ValueError):
            self.convert(trace)
        self.assertFalse(self.out.exists())

    def test_duplicate_task_and_wrong_identity(self):
        trace = self.synthetic()
        trace["identity"] += "-other"
        with self.assertRaises(ValueError):
            self.convert(trace)
        trace["identity"] = trace["identity"][:-6]
        trace["views"][-1]["task"] = "list"
        with self.assertRaises(ValueError):
            self.convert(trace)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
