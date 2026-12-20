"""Independently reconcile a trusted local V8 web exercise with the source tree."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys


def check(folder):
    web = Path(__file__).resolve().parents[1] / "examples/verify-v8/web"
    files = ("index.html", "style.css", "app.js")
    identity = sha256(b"".join(sha256((web / f).read_bytes()).digest() for f in files)).hexdigest()
    report = json.loads((folder / "checks.json").read_bytes())
    assert report["source"] == identity and not report["violations"]
    assert report["collector"] == sha256((web / "collect.cjs").read_bytes()).hexdigest()
    profiles = {(320,710,1,"light"), (390,844,1,"light"), (1280,900,1,"light"),
                (844,390,1,"light"), (320,710,2,"dark")}
    for result in report["profiles"]:
        w, h, scale, theme = (result[k] for k in ("width", "height", "fontScale", "theme"))
        profiles.remove((w,h,scale,theme))
        assert "failure" not in result and result["events"] == ["request","list","cards"]
        bundle = folder / f"{w}x{h}-{theme}"
        data = json.loads((bundle / "manifest.json").read_bytes())
        context = data["context"]
        assert (context["width"],context["height"],context["fontScale"],context["theme"]) == (w,h,scale,theme)
        assert context["runtime"] == "Chromium " + report["browser"]
        assert [(v["task"],v["state"]) for v in data["views"]] == [
            ("request","invalid"), ("list","loaded"), ("cards","detail")]
        for view in data["views"]:
            assert view["measurements"]["source"] == identity and not view["measurements"]["overflow"]
            assert view["file"] == view["task"] + ".png"
            png = (bundle / view["file"]).read_bytes()
            assert sha256(png).hexdigest() == view["sha256"]
            assert struct.unpack(">II", png[16:24]) == (w,h)
            assert view["accessibility"]["speech"] == "Unverified"
        request, listing, card = (v["actions"] for v in data["views"])
        assert (request["invalid"],request["saved"],request["lost"],request["duplicates"]) == (0,1,0,0)
        assert request["firstFocus"] == "title" and request["remainingErrors"] == ["location"]
        assert listing["ids"] == [f"doc-{i:02d}" for i in range(1,10)]
        assert card["cancelPreserved"] is True
        if scale == 1:
            assert card["compact"]["rows"] == 1
            assert card["long"]["rows"] == (2 if w == 320 else 1)
        services = result["services"]
        assert services["denied"]["request"]["calls"] == 0 and services["denied"]["service"] is None
        for mode in ("offline","interrupted","rejected","uncertain"):
            before, after = (services[mode][k] for k in ("initial","final"))
            assert before["feedback"] == ("queued" if mode == "offline" else mode)
            assert after["feedback"] == "synced" and after["service"]["id"] == "request-01"
            assert after["service"]["description"] == before["request"]["draft"]["description"]
            assert after["request"]["calls"] == (1 if mode in ("offline","uncertain") else 2)
            if mode == "uncertain":
                assert before["service"] == after["service"]
            else:
                assert before["service"] is None
            if mode == "offline":
                assert before["request"]["queued"] == after["request"]["draft"]
                assert after["request"]["admissions"] == 1 and after["request"]["queued"] is None
    assert not profiles
    print("Five web profiles and fifteen web views reconciled", identity)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Use python -B tests/v8_web_check.py OUTPUT_FOLDER with assertions enabled.")
    check(Path(sys.argv[1]))
