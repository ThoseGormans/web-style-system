"""Per-report V8 image storage. Existing ledgers always use individual files."""
import json
import os
import re
import time
from hashlib import sha256

from verify_state import atomic, file_hash, local, require, state_bytes

FORMAT = "report-images/1"
BUNDLE = "images.bin"
LEDGER = "page-verification.json"


def report_artifacts(folder, run):
    """Only declared outputs can become evidence, regardless of directory contents."""
    names = ["PAGE-VERIFICATION.md"]
    if "preferences" in run:
        names.append("PREFERENCES.html")
    if run["summary"]["pdf"] == "generated, inspection pending":
        names.append("PAGE-VERIFICATION.pdf")
    if any(check["outcome"] == "Adjust" for check in run["checks"]):
        names.append("AI-FIX-PROMPT.md")
    result = {name: file_hash(local(folder, name, must_exist=True)) for name in names}

    def bind(item):
        name = item["path"]
        require(name.endswith(".png") and result.setdefault(name, item["sha256"]) == item["sha256"],
                "Conflicting visual artifact.")

    for check in run["checks"]:
        if check.get("highlight"):
            bind(check["highlight"])
        for index, tile in enumerate(check.get("visual", {}).get("tiles", [])):
            bind(tile["diff"])
            if index:
                bind(tile["reference"])
    return result


def members(run):
    images = {}

    def add(name, checksum):
        require(re.fullmatch(r"[\w-]+\.(?:png|jpe?g|webp)", name, re.I)
                and re.fullmatch("[a-f0-9]{64}", checksum)
                and images.setdefault(name, checksum) == checksum, "Invalid report image.")

    for name, checksum in run["artifacts"].items():
        if name.endswith(".png"):
            add(name, checksum)
        elif name=="PREFERENCES.html" and "preferences" in run:
            require(re.fullmatch("[a-f0-9]{64}",checksum),"Invalid preference artifact.")
            images[name]=checksum
        elif name in ("PAGE-VERIFICATION.md", "AI-FIX-PROMPT.md"):
            images[name] = checksum
        else:
            require(name == "PAGE-VERIFICATION.pdf", "Unexpected report file.")
    for page in run["pages"]:
        for image in page["images"]:
            add(image["path"], image["sha256"])
        if page.get("before"):
            add(page["before"]["path"], page["before"]["sha256"])
        for pair in page["comparisons"]:
            if pair.get("reference"):
                add(pair["reference"]["path"], pair["reference"]["sha256"])
    require(len({name.casefold() for name in images}) == len(images), "Ambiguous report images.")
    return sorted(images.items())


def read(folder, run, *, verify_only=False):
    """The receipt authenticates the ledger, which binds the file and each logical name."""
    meta = run["imageStore"]
    require(isinstance(meta, dict) and meta.get("schema") == FORMAT
            and set(meta) == {"schema", "sha256", "size"}
            and type(meta["size"]) is int and meta["size"] >= 0, "Unknown image storage.")
    path = local(folder, BUNDLE, must_exist=True)
    entries = members(run)
    names = {name.casefold() for name, _ in entries}
    require(names.isdisjoint(name.casefold() for name in os.listdir(folder)),
            "Loose report member shadows bundled evidence.")
    result = {}
    whole = sha256()
    with path.open("rb") as stream:
        require(os.fstat(stream.fileno()).st_size == meta["size"], "Changed bundle length.")
        for name, checksum in entries:
            header = stream.read(8)
            whole.update(header)
            size = int.from_bytes(header, "big")
            require(len(header) == 8 and 0 < size <= meta["size"] - stream.tell(), "Invalid member length.")
            member = sha256()
            keep = not verify_only and not name.endswith(".md")
            if keep:
                result[name] = bytearray()
            while size:
                chunk = stream.read(min(size, 262144))
                require(chunk, "Truncated report member.")
                size -= len(chunk)
                whole.update(chunk)
                member.update(chunk)
                if keep:
                    result[name].extend(chunk)
            require(member.hexdigest() == checksum, "Changed report member.")
        require(stream.tell() == meta["size"] and not stream.read(1)
                and whole.hexdigest() == meta["sha256"], "Changed report bundle.")
    return result


def image(folder, run, item, verified=None):
    if "imageStore" in run:
        images = read(folder, run) if verified is None else verified
        data = bytes(images[item["path"]])
    else:
        data = local(folder, item["path"], must_exist=True).read_bytes()
    require(sha256(data).hexdigest() == item["sha256"], "Changed image.")
    return data


def portable(run):
    data = {key: value for key, value in run.items() if key != "imageStore"}
    return json.dumps(data, indent=2, ensure_ascii=False).encode()


def check_export(folder, run):
    require(state_bytes(local(folder, LEDGER, must_exist=True)) == portable(run),
            "Changed export ledger.")
    entries = members(run)
    expected = {LEDGER, *run["artifacts"], *(name for name, _ in entries)}
    require({p.name for p in folder.iterdir()} == expected, "Unexpected report export contents.")
    for name, checksum in entries:
        require(file_hash(local(folder, name, must_exist=True)) == checksum, "Changed export member.")
    for name, checksum in run["artifacts"].items():
        if name == "PAGE-VERIFICATION.pdf":
            require(file_hash(local(folder, name, must_exist=True)) == checksum, "Changed export report.")


def publish(home, staged, run, start):
    """Expose a complete legacy directory before the caller commits the receipt."""
    key = run["runId"]
    folder = local(home, "runs/" + key)
    folder.mkdir(mode=0o700)
    body = bytearray()
    for name, checksum in members(run):
        data = local(staged, name, must_exist=True).read_bytes()
        require(data and sha256(data).hexdigest() == checksum, "Image changed during publication.")
        body.extend(len(data).to_bytes(8, "big"))
        body.extend(data)
    atomic(folder / BUNDLE, body)
    for name, checksum in run["artifacts"].items():
        if name == "PAGE-VERIFICATION.pdf":
            data = local(staged, name, must_exist=True).read_bytes()
            require(sha256(data).hexdigest() == checksum, "Report changed during publication.")
            atomic(local(folder, name), data)
    run["imageStore"] = dict(schema=FORMAT, size=len(body), sha256=sha256(body).hexdigest())
    read(folder, run, verify_only=True)
    run["summary"]["elapsedMs"] = round(1000 * (time.monotonic() - start), 2)
    atomic(staged / LEDGER, portable(run))
    check_export(staged, run)
    target = local(home, "exports/" + key)
    require(not target.exists(), "Existing report export.")
    staged.rename(target)
    return folder
