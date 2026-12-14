"""Prepare isolated fictional overlays or package a fresh native UI test run. Python 3.12."""
import argparse
from datetime import datetime, timedelta
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "ios": ("ContentView.swift", "MaintenanceTests.swift"),
    "android": ("MainActivity.kt", "MaintenanceTest.kt")
}
VIEWS = {"request": "invalid", "list": "loaded", "cards": "detail"}
LABELS = {"os", "runtime", "model", "orientation", "display", "locale", "theme", "safeArea"}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path, limit=1024 * 1024):
    check(not path.is_symlink() and path.is_file() and path.stat().st_nlink == 1
          and path.resolve() == path.absolute(),
          "Only direct regular files are accepted")
    with path.open("rb") as stream:
        content = stream.read(limit + 1)
    check(0 < len(content) <= limit, "Invalid file length")
    return content


def unique(entries):
    value = dict(entries)
    check(len(value) == len(entries), "Duplicate JSON key")
    return value


def identity_for(platform, build, revision, directory):
    check(platform in SOURCES and all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", item)
                                      for item in (build, revision)), "Invalid build identity")
    hashes = [sha256(read(directory / name)).hexdigest() for name in SOURCES[platform]]
    return "|".join([platform, "maintenance-1", build, revision,
                     sha256("".join(hashes).encode()).hexdigest()])


def generated(platform, identity):
    if platform == "ios":
        return "WSSIdentity.swift", f'let wssIdentity = "{identity}"\n'.encode()
    return "WSSIdentity.kt", f'package example.maintenance\n\nconst val wssIdentity = "{identity}"\n'.encode()


def prepare(platform, build, revision, out):
    check(platform in SOURCES, "Unknown platform")
    source = ROOT / platform
    identity = identity_for(platform, build, revision, source)
    out.mkdir()
    for name in SOURCES[platform]:
        (out / name).write_bytes(read(source / name))
    name, content = generated(platform, identity)
    (out / name).write_bytes(content)
    return identity


def positive(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def package(source, raw, binary, out):
    if out.exists() or out.is_symlink():
        raise FileExistsError(out)
    context = json.loads(read(raw / "context.json"), object_pairs_hook=unique)
    trace = read(raw / "run.json")
    run = json.loads(trace, object_pairs_hook=unique)
    check(set(run) == {"identity", "captured", "views"}, "Invalid run")
    identity = run["identity"]
    platform, fixture, build, revision, source_hash = identity.split("|")
    check(identity == identity_for(platform, build, revision, source), "Wrong build or sources")
    name, content = generated(platform, identity)
    check(read(source / name) == content, "Changed build constants")
    stamp = datetime.fromisoformat(run["captured"])
    check(stamp.utcoffset() == timedelta(0) and stamp <= datetime.now(stamp.tzinfo), "Expected past UTC instant")
    executable = sha256(read(binary, 256 * 1024 * 1024)).hexdigest()
    check(context.pop("identity") == identity and context.pop("binary") == executable,
          "Binary or context changed since preflight")
    device = context.pop("device")
    check(device in ("physical", "simulator" if platform == "ios" else "emulator"), "Wrong device")
    dims = {"width", "height", "density", "fontScale"}
    check(set(context) == LABELS | dims | {"scroll", "keyboard"}, "Incomplete context")
    check(all(isinstance(context[k], str) and context[k].isprintable()
              and 0 < len(context[k].strip()) <= 256 for k in LABELS)
          and all(positive(context[k]) and context[k] <= 100000 for k in dims)
          and type(context["scroll"]) in (int, float) and 0 <= context["scroll"] <= 100000
          and context["keyboard"] is False, "Invalid context")
    rows, images = [], {}
    check([view["task"] for view in run["views"]] == list(VIEWS), "Wrong capture set")
    for view in run["views"]:
        check(set(view) == {"task", "sha256", "measurements", "accessibility", "actions"},
              "Unexpected observation")
        task = view["task"]
        filename = task + ".png"
        image = read(raw / filename, 12 * 1024 * 1024)
        check(image.startswith(b"\x89PNG\r\n\x1a\n") and sha256(image).hexdigest() == view["sha256"]
              and image not in images.values(),
              "Wrong screenshot")
        images[filename] = image
        m, a, observed = view["measurements"], view["accessibility"], view["actions"]
        check(positive(m["width"]) and positive(m["height"])
              and m["unit"] == ("pt" if platform == "ios" else "dp")
              and isinstance(a["name"], str) and a["name"].strip(), "Missing control measurement")
        if task == "request":
            check(all(type(observed[k]) is int and observed[k] >= 0
                      for k in ("invalid", "saved", "duplicates", "lost")), "Missing request trace")
        if task == "list":
            check(isinstance(observed["ids"], list)
                  and all(isinstance(i, str) and re.fullmatch("doc-[0-9]{2}", i)
                          for i in observed["ids"]), "Malformed list trace")
        if task == "cards":
            check(type(observed["cancelPreserved"]) is bool, "Missing cancellation trace")
        m.update(source=source_hash, binary=executable, trace=sha256(trace).hexdigest())
        rows.append(dict(view, file=filename, state=VIEWS[task]))
    manifest = dict(schema="platform-evidence/1", fixture=fixture, platform=platform, build=build,
                    revision=revision, device=device, captured=run["captured"], context=context, views=rows)
    data = json.dumps(manifest, indent=2, allow_nan=False)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp) / "bundle"
        stage.mkdir()
        for name, content in images.items():
            (stage / name).write_bytes(content)
        (stage / "manifest.json").write_text(data, encoding="utf-8")
        stage.rename(out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cmd = cli.add_subparsers(dest="command", required=True)
    prep = cmd.add_parser("prepare")
    prep.add_argument("platform", choices=SOURCES)
    prep.add_argument("build")
    prep.add_argument("revision")
    prep.add_argument("out", type=Path)
    export = cmd.add_parser("export")
    for arg in ("source", "raw", "binary", "out"):
        export.add_argument(arg, type=Path)
    args = cli.parse_args()
    if args.command == "prepare":
        print(prepare(args.platform, args.build, args.revision, args.out))
    else:
        package(args.source, args.raw, args.binary, args.out)
