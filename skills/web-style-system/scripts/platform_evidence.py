"""Bounded offline evidence. Only the journal publication makes an import visible."""
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
import math
from pathlib import Path
import re
import stat

from verify_state import atomic, digest, load, local, require, save
from worksheet_io import parse_json, scan_private

PLATFORMS = ("web", "ios", "android")
DEVICES = {"web": {"browser"}, "ios": {"simulator", "physical"}, "android": {"emulator", "physical"}}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}")
HASH = re.compile("[a-f0-9]{64}")
LIMIT = 12 * 1024 * 1024
JOURNAL = "platforms/journal.json"


def timestamp(value):
    require(isinstance(value, str), "Expected timestamp.")
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(stamp.tzinfo is not None, "Timezone required.")
    return stamp.astimezone(timezone.utc)


def fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()), "Unexpected or missing fields.")


def label(value):
    return isinstance(value, str) and 0 < len(value.strip()) <= 256 and value.isprintable()


def context(data):
    strings = "os runtime model orientation display locale theme safeArea"
    fields(data, strings + " width height density fontScale keyboard scroll")
    require(all(label(data[k]) for k in strings.split()), "Missing display conditions.")
    for key in ("width", "height", "density", "fontScale", "scroll"):
        n = data[key]
        require(type(n) in (int, float) and math.isfinite(n) and 0 <= n <= 100000
                and (key == "scroll" or n > 0), "Invalid size or scale.")
    require(type(data["keyboard"]) is bool, "Missing keyboard state.")


def bounded(root, name, limit):
    path = local(root, name, must_exist=True)
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and 0 < info.st_size <= limit
            and not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            "Expected a bounded regular file.")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    require(len(data) == info.st_size, "File changed while reading.")
    return data


def artifact(checksum):
    require(isinstance(checksum, str) and HASH.fullmatch(checksum), "Invalid capture hash.")
    return "platforms/artifacts/" + checksum + ".png"


def validate_png(raw, checksum):
    from PIL import Image
    require(sha256(raw).hexdigest() == checksum and raw.endswith(bytes.fromhex("0000000049454e44ae426082")),
            "Invalid screenshot digest or trailer.")
    with Image.open(BytesIO(raw), formats=["PNG"]) as image:
        require(image.width * image.height <= 16000000 and not image.is_animated, "Unsupported screenshot.")
        image.verify()
    with Image.open(BytesIO(raw), formats=["PNG"]) as image:
        image.load()


def journal(home):
    path = local(home, JOURNAL)
    if not path.exists():
        return dict(schema="platform-history/1", imports=[], decisions=[])
    data = load(path)
    fields(data, "schema imports decisions")
    require(data["schema"] == "platform-history/1" and isinstance(data["imports"], list)
            and isinstance(data["decisions"], list), "Invalid platform history.")
    records = {}
    for record in data["imports"]:
        key = record["id"]
        require(key not in records and digest(record["manifest"]) == key, "Damaged evidence history.")
        records[key] = record
    for decision in data["decisions"]:
        record = records[decision["evidence"]]
        manifest = record["manifest"]
        require(decision["id"] == digest({k:v for k,v in decision.items() if k != "id"})
                and manifest["platform"] == decision["platform"]
                and record["bindings"][decision["task"]] == decision["scope"]
                and any(v["task"] == decision["task"] and v["sha256"] == decision["image"]
                        for v in manifest["views"]), "Invalid platform decision.")
    return data


def publish(home, data):
    path = local(home, JOURNAL)
    path.parent.mkdir(parents=True, exist_ok=True)
    save(path, data)


def binding(plan, task, platform):
    return digest([platform, plan["fixture"], plan["scope"], task["id"], task["state"], task["rule"],
                   task["intent"], task["outcomes"], task["role"], task["start"], task["actions"],
                   task["alternatives"], task["targets"][platform]])


def validate_manifest(data, plan, now):
    fields(data, "schema platform fixture build revision device captured context views")
    p = data["platform"]
    require(data["schema"] == "platform-evidence/1" and p in PLATFORMS and data["device"] in DEVICES[p]
            and data["fixture"] == plan["fixture"], "Incompatible platform, fixture or device.")
    require(timestamp(data["captured"]) <= now, "Future capture.")
    context(data["context"])
    require(isinstance(data["views"], list) and 1 <= len(data["views"]) <= 30, "Invalid view count.")
    seen, files, bindings = set(), set(), {}
    for view in data["views"]:
        fields(view, "task state file sha256 measurements accessibility actions")
        key, name = view["task"], view["file"]
        require(isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,80}\.png", name)
                and name.lower() not in files and key not in seen, "Invalid or repeated view.")
        files.add(name.lower())
        seen.add(key)
        artifact(view["sha256"])
        task = next((t for t in plan["tasks"] if t["id"] == key), None)
        require(task and task["state"] == view["state"] and p in task["targets"], "Unmapped task or state.")
        target = task["targets"][p]
        require(target["availability"] == "supported" and target["build"] == data["build"]
                and target["revision"] == data["revision"], "Wrong build or revision.")
        require(all(isinstance(view[k], dict) for k in ("measurements", "accessibility", "actions")),
                "Expected observation groups.")
        for dimension in ("width", "height"):
            if dimension in view["measurements"]:
                n = view["measurements"][dimension]
                require(type(n) in (int, float) and 0 < n <= 100000, "Invalid view dimensions.")
        if target.get("sourceHash"):
            require(view["measurements"].get("source") == target["sourceHash"], "Source mismatch.")
        bindings[key] = binding(plan, task, p)
    return bindings


def ingest(home, plan, folder, *, origin="Imported run"):
    start = datetime.now(timezone.utc)
    root = Path(folder).absolute()
    require(root.is_dir() and root.resolve(strict=True) == root and not root.is_symlink(), "Unsafe import root.")
    raw = bounded(root, "manifest.json", 1024 * 1024)
    data = parse_json(raw)
    scan_private(data)
    scopes = validate_manifest(data, plan, start)
    key = digest(data)
    history = journal(home)
    expected = {"manifest.json"} | {v["file"] for v in data["views"]}
    require({f.name for f in root.iterdir()} == expected, "Unexpected bundle contents.")
    for view in data["views"]:
        checksum = view["sha256"]
        png = bounded(root, view["file"], LIMIT)
        validate_png(png, checksum)
        path = local(home, artifact(checksum))
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            require(bounded(home, artifact(checksum), LIMIT) == png, "Stored artifact damaged.")
        else:
            atomic(path, png)
    require(raw == bounded(root, "manifest.json", 1024 * 1024), "Manifest changed during import.")
    records = history["imports"]
    if any(r["id"] == key for r in records):
        for task in scopes:
            latest = next(r for r in reversed(records) if r["manifest"]["platform"] == data["platform"]
                          and task in r["bindings"])
            require(latest["id"] == key and latest["bindings"] == scopes, "Recapture after change.")
        return key
    for prior in records:
        other = prior["manifest"]
        if other["platform"] == data["platform"] and any(
                prior["bindings"].get(k) == scope for k, scope in scopes.items()):
            require(timestamp(other["captured"]) < timestamp(data["captured"]), "Older or ambiguous capture.")
    records.append(dict(id=key, manifest=data, bindings=scopes, source=origin,
                        imported=start.isoformat(), importMs=(datetime.now(timezone.utc)-start).total_seconds()*1000))
    publish(home, history)
    return key
