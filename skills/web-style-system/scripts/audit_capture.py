"""Bind an audit check to one current, private render. Never execute a snapshot."""
from collections import defaultdict

import object_capture
import visual_standards as standards
from verify_state import digest, local, require
from worksheet_evidence import CHANNELS, _image_receipt
from worksheet_io import file_hash, read_json, scan_private

CONTEXT = (*standards.CONTEXT, "viewId", "visualContext", "engine", "renderer",
           "fixtureRevision", "rendererRevision")


def evidence_path(folder, name):
    path = local(folder, name, must_exist=True)
    require(all(part.casefold() != ".git" and not part.casefold().startswith(".env")
                and not part.endswith((" ",".")) for part in name.split("/")), "Use a private audit file.")
    require(path.is_file() and path.stat().st_nlink == 1 and 0 < path.stat().st_size <= 64_000_000,
            "Use a nonempty, unlinked audit evidence file within the size limit.")
    return path


def files(folder, audit):
    paths = {e["path"] for p in audit["pages"] for c in p["checks"] for e in c["evidence"] if "path" in e}
    paths.update(e["path"] for f in audit["findings"] for e in f["evidence"] if "path" in e)
    return {name:file_hash(evidence_path(folder, name)) for name in sorted(paths)}


def _native(sample):
    """A renderer can identify its own measured objects without pretending they are DOM nodes."""
    require(sample["schemaVersion"] == "visual-output/1" and sample["truncated"] is False
            and type(sample["scanned"]) is int and sample["scanned"] == len(sample["objects"]),
            "Use a complete measured output inventory.")
    for obj in sample["objects"]:
        require(standards.plain(obj["selector"]) and type(obj["visible"]) is bool
                and isinstance(obj["styles"], dict) and all(standards.plain(k) and object_capture.safe_style(v)
                    for k,v in obj["styles"].items()),
                "Use safe measured output properties.")
        if not obj["visible"]:
            require(not obj.get("bounds") and not obj["styles"], "Do not invent measurements for hidden outputs.")
        if obj["visible"]:
            box = obj["bounds"]
            require(set(box) == {"x","y","width","height"} and all(standards.number(v) for v in box.values())
                    and min(box["width"],box["height"]) > 0, "Supply visible output bounds.")
    return sample["objects"]


def census(sample):
    visual = sample["visualCensus"]
    require(visual["schemaVersion"] == "visual-census/1" and isinstance(visual["gaps"], list)
            and all(standards.plain(g) for g in visual["gaps"]), "Record any inventory limits.")
    dom = sample["schemaVersion"] == "dom-sample-1.0"
    if dom:
        require("componentInventory" in sample, "A preview sample cannot establish the object total.")
        buttons, components = object_capture.inventory(sample)
        objects = buttons + components
    else:
        objects = _native(sample)
    by_path = {o["selector"]:o for o in objects}
    nodes = visual["nodes"]
    require(len(nodes) == len(objects) == len(by_path) and {n["selector"] for n in nodes} == by_path.keys(),
            "Map each rendered element exactly once.")
    root = visual.get("rootFontSizePx")
    require(root is None or standards.number(root) and root > 0, "Invalid root font size.")
    index, names, children, identities = {}, {}, defaultdict(list), set()
    gaps = set(visual["gaps"])
    if not nodes:
        gaps.add("empty document")
    for node in nodes:
        key, parent = node["selector"], node["parentSelector"]
        obj = by_path[key]
        require((parent is None or parent in index) and node["visible"] is obj["visible"]
                and isinstance(node["gaps"], list) and all(standards.plain(g) for g in node["gaps"]),
                "Check parent order, visibility and measurement gaps.")
        if dom:
            prefix = key.rpartition(" > ")[0]
            require(parent == (None if prefix == "html" else prefix), "The recorded parent differs from the DOM path.")
        oid = node.get("objectId", obj.get("anchor"))
        if "objectId" in node or "anchor" in obj:
            require(isinstance(oid,str) and object_capture.IDENT.fullmatch(oid) and oid.casefold() not in identities
                    and obj.get("anchor",oid) == oid, "Ambiguous object identity.")
            identities.add(oid.casefold())
            names[oid] = key
        gaps.update(node["gaps"])
        if not obj["visible"]:
            gaps.add("hidden")
        facts = node.get("facts",{})
        require(isinstance(facts,dict) and all(standards.plain(k) and isinstance(v,dict)
                and standards.plain(v.get("unit")) and (standards.number(v.get("value")) or standards.plain(v.get("value")))
                for k,v in facts.items()), "Use typed, measured facts with explicit units.")
        details = dict(selector=key, parent=parent, objectId=oid, anchor=obj.get("anchor"),
                       targetSelector=node.get("targetSelector"),
                       visible=obj["visible"], gaps=node["gaps"], box=obj.get("bounds"), styles=obj["styles"],
                       facts=facts, baseline=node.get("baseline"))
        if root is not None:
            details["rootFontSizePx"] = root
        for flag in ("overflowX","overflowY","clipped"):
            if flag in node:
                require(type(node[flag]) is bool, "Invalid visual state.")
                details[flag] = node[flag]
        index[key] = details
        children[parent].append(key)
    for siblings in children.values():
        for i, key in enumerate(siblings):
            index[key]["previousSibling"] = siblings[i-1] if i else None
            index[key]["nextSibling"] = siblings[i+1] if i+1 < len(siblings) else None
    return dict(objects=index, names=names, gaps=sorted(gaps), dom=dom)


def resolve(view, row):
    """A changed path needs an explicit unique selector binding or the recorded anchor."""
    selector, oid = row["selector"], row["objectId"]
    actual = view["names"].get(oid)
    direct = view["objects"].get(selector)
    if actual and direct and actual != selector:
        return None, "ambiguous"
    found = view["objects"].get(actual or selector)
    if not found:
        return None, "missing"
    if (found["objectId"] not in (None, oid) or row.get("anchor") and row["anchor"] != found["anchor"] or
            found["selector"] != selector and not row.get("anchor") and found["targetSelector"] != selector):
        return None, "ambiguous"
    if not found["visible"]:
        return found, "hidden"
    if found.get("clipped"):
        return found, "clipped"
    if not found.get("box") or found["gaps"]:
        return found, "unverified"
    return found, None


def matches(row, ctx):
    return all(digest(row[k]) == digest(ctx.get(k)) for k in CONTEXT if k in row) and all(
        row.get(k) == ctx.get(k) for k in ("viewId", "visualContext"))


def observe(folder, page, check, hashes):
    if check["disposition"] != "reviewed":
        return dict(status=check["disposition"])
    binding = check.get("visualCapture")
    if not binding:
        return dict(status="unverified")
    sample_name, image = binding["sample"], binding["image"]
    evidence = {e["path"]:e for e in check["evidence"] if "path" in e}
    require(sample_name in evidence and image in evidence and sample_name.endswith(".json")
            and sum(name.lower().endswith(".json") for name in evidence) == 1,
            "Attach a single measured sample and its current image to this check.")
    if binding["sha256"] != hashes[sample_name]:
        return dict(status="stale")
    sample = read_json(evidence_path(folder, sample_name))
    scan_private(sample)
    receipt = evidence[image]["capture"]
    ctx = receipt["context"]
    require(all(standards.plain(ctx.get(k)) for k in ("engine","renderer","fixture","theme"))
            and set(ctx["scroll"]) == {"x","y"} and all(standards.number(v) for v in ctx["scroll"].values()),
            "Identify the rendering context and measured scroll position.")
    require(all(k in ctx for k in (*standards.CONTEXT, "engine", "renderer"))
            and all(k in check for k in ("system","fixture","theme","scroll"))
            and matches(dict(check, page=page["route"]), ctx)
            and digest(ctx) == digest(sample["auditContext"])
            and all(digest(ctx[k]) == digest(sample[k]) for k in ("viewport","scroll"))
            and sample["checkId"] == check["id"] and sample["pageId"] == page["id"],
            "Bind the sample and current image to the same page, view, role, state and rendering conditions.")
    standards.variant(ctx)
    require(ctx["system"] in CHANNELS and (CHANNELS[ctx["system"]] == "browser-capture") ==
            (sample["schemaVersion"] == "dom-sample-1.0"), "Use the correct browser or output renderer.")
    if not hashes[image] == sample["imageSha256"] == receipt["imageSha256"]:
        return dict(status="stale")
    inputs = binding["inputs"]
    require(isinstance(inputs, list) and inputs and len({i["path"] for i in inputs}) == len(inputs),
            "Bind this render to its reviewed source or output revision receipts.")
    require(all(i["path"] not in evidence and i["sha256"] not in hashes.values() for i in inputs),
            "Use distinct source evidence for the current render.")
    if digest(inputs) != digest(sample["inputs"]) or any(
            file_hash(evidence_path(folder,i["path"])) != i["sha256"] for i in inputs):
        return dict(status="stale")
    _, size = _image_receipt(folder, image, {})
    frame = ctx.get("imageCssBounds", dict(x=0,y=0,**ctx["viewport"]))
    require(type(receipt["rasterScale"]) in (int,float) and receipt["rasterScale"] == 1 and
            (frame["x"],frame["y"]) == (0,0) and size[0] == frame["width"] and size[1] == frame["height"],
            "Use matching 1x captures in the same coordinate frame.")
    view = census(sample)
    orientation = "landscape" if ctx["viewport"]["width"] > ctx["viewport"]["height"] else "portrait"
    require(sample["visualCensus"].get("orientation", orientation) == orientation,
            "The measured orientation does not match the capture.")
    return dict(view, status="measured", context=ctx, size=list(size), image=image, sample=sample_name,
                captureId=sample["captureId"], sha256=hashes[sample_name], imageSha256=hashes[image], inputs=inputs)
