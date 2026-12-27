"""Project checked Phase 1 captures into a self-contained, versioned owner guide."""
from hashlib import sha256
from io import BytesIO
import math
import re

import object_inventory
import visual_standards
from object_inventory import saved_choice
from phase1_review import applicable
from verify_state import digest as record_digest, local, require
from worksheet_evidence import CHANNELS, CONTEXT_KEYS, _image_receipt
from worksheet_io import file_hash, read_json, scan_private, write_json
from worksheet_rules import _normalized, _resolve

FILES = {"guideHtml": "VISUAL-DESIGN-GUIDE.html", "guidePdf": "VISUAL-DESIGN-GUIDE.pdf",
         "guideRegister": "DESIGN-COVERAGE.json"}
DEVICES = ("Desktop", "Tablet", "Mobile")
PACKAGE_SCOPE = "Only the pages and uses listed in the design guide and its scope record"
CHECKS = ("overflow", "wrapping", "alignment", "preservation")
VISUAL_CHECKS = (*CHECKS, "accuracy", "responsive", "pdfReadable", "html")


def _text(value):
    return isinstance(value, str) and value.strip() and all(ord(c) >= 32 for c in value)


def _input(base, record):
    path = local(base.resolve(), record["path"], must_exist=True)
    require(path.is_file() and path.stat().st_nlink == 1 and path.stat().st_size <= 32_000_000
            and file_hash(path) == record["sha256"], "Restore the original unlinked design preview evidence.")
    return path


def _image(path):
    from PIL import Image
    with Image.open(path, formats=["PNG", "JPEG", "WEBP"]) as image:
        require(image.width * image.height <= 24_000_000 and not getattr(image, "is_animated", False),
                "Use a static, smaller design capture.")
        rgba = image.convert("RGBA")
        result = Image.new("RGB", image.size, "white")
        result.paste(rgba, mask=rgba.getchannel("A"))
        return result


def _png(image):
    stream = BytesIO()
    image.save(stream, "PNG")
    return stream.getvalue()


def _crop(image, box, frame):
    require(all(type(box.get(k)) in (int, float) and math.isfinite(box[k]) for k in ("x","y","width","height"))
            and box["width"] > 0 and box["height"] > 0, "Measure a visible specimen.")
    rect = []
    for axis, dimension, pixels in (("x","width",image.width), ("y","height",image.height)):
        start = box[axis] - frame[axis]
        end = start + box[dimension]
        if start < -.01 or end > frame[dimension] + .01:
            return None
        scale = pixels / frame[dimension]
        rect.append((max(0, math.floor(start * scale) - 5), min(pixels, math.ceil(end * scale) + 5)))
    return _png(image.crop((rect[0][0], rect[1][0], rect[0][1], rect[1][1])))


def _styles(ws):
    tokens = {item["name"]: item["value"] for item in ws["tokens"]}
    history = ws.get("decisionHistory") or {}
    decisions = {key: item for item in history.get("items", []) for key in item["members"]}
    styles, pending, exceptions = {}, [], []
    for rule in ws["rules"]:
        key, name = rule["id"], rule["name"]
        decision = decisions.get(key)
        choice = saved_choice(decision) if decision else None
        if choice == "deferred":
            pending.append(f"{name} is on hold. {decision['terms']}")
        if choice == "keep-current":
            exceptions.append(f"Keep the current {name}. {decision['scope']}")
        if choice in ("rejected", "deferred", "keep-current") or rule.get("status") == "Observed":
            continue
        values = {k: _resolve(v, tokens) if rule.get("binding", "css") == "css" else v
                  for k, v in rule["styles"].items()}
        exception = rule.get("exception", {}).get("reason")
        if choice == "retained":
            exception = exception or decision["terms"]
        if exception:
            exceptions.append(f"{name} — {exception}")
        styles[key] = dict(id=key, name=name, group=rule["topics"][0].replace("-", " ").capitalize(),
                           status="Selected" if choice else rule.get("status", "Proposed"), use=rule["useWhen"],
                           values=values, example=None, pages=[], exception=exception)
    for key, plan in ws.get("proposalReview", {}).items():
        for record in plan["occurrences"].values():
            if record.get("exception"):
                exceptions.append(f"{styles[key]['name'] if key in styles else key} — {record['reason']}")
    return styles, pending, list(dict.fromkeys(exceptions))


def _palette(ws, styles):
    colors = {}
    def add(name, value):
        if isinstance(value, str) and re.fullmatch(r"#[a-fA-F0-9]{3}(?:[a-fA-F0-9]{3})?", value):
            if len(value) == 4:
                value = "#" + "".join(c * 2 for c in value[1:])
            colors.setdefault(value.upper(), name)
    for token in ws["tokens"]:
        add(token["role"], token["value"])
    for style in styles.values():
        for prop, value in style["values"].items():
            add(style["name"] + " " + prop.replace("-", " "), value)
    return [dict(name=name, value=value) for value, name in colors.items()]


def _inventory(ws):
    rows = {}
    for row in ws["coverage"]["rows"]:
        view = " · ".join(dict.fromkeys(str(row[k]) for k in ("viewId","state","role") if row.get(k)))
        key = (row["system"], row["page"], view, row.get("pageId"))
        rows.setdefault(key, set()).add(row["disposition"])
    return [dict(system=system, page=page, view=view, status=", ".join(sorted(states)),
                 **({"pageId":page_id} if page_id else {}))
            for (system, page, view, page_id), states in rows.items()]


def _example(style, image, box, frame, images, source, origins):
    crop = _crop(image, box, frame)
    if not crop:
        return False
    if style["example"] is None:
        key = style["example"] = f"specimen-{len(origins) + 1}"
        images[key] = crop
        origins[style["id"]] = dict(source=source, bounds=box, sha256=sha256(crop).hexdigest())
    return True


def _validate_page(page, ids, rows, *, standards=False):
    key, ctx = page["id"], page["context"]
    require(_text(key) and key not in ids and _text(page["title"]) and all(_text(ctx.get(k)) for k in (*CONTEXT_KEYS, "state"))
            and isinstance(page.get("notes", []), list) and isinstance(page.get("specimens"), list) and page["specimens"]
            and all(_text(n) for n in page.get("notes", [])), "Identify each unique sample, state and comparison.")
    require(any((not standards or row.get("viewId") == ctx.get("viewId")) and
                all(row.get(k, ctx[k]) == ctx[k] for k in ("system","page","state","role","fixture","theme"))
                for row in rows), "Add the sample page and state to the worksheet inventory first.")
    width, height = (ctx["viewport"][k] for k in ("width", "height"))
    require(all(type(v) is int and v > 0 for v in (width, height)) and ctx["scroll"] == {"x":0, "y":0},
            "Use complete, top-aligned pages and positive viewport sizes.")
    device = page["device"]
    browser = CHANNELS[ctx["system"]] == "browser-capture"
    expected = "Mobile" if width < 600 else "Tablet" if width < 1200 else "Desktop"
    require((browser and device == expected) or (not browser and device == "Output"),
            "Use the actual screen category or mark the sample as an output.")
    if browser or "receipt" in page:
        receipt = page["receipt"]
        require(receipt["current"] == receipt["proposed"] and re.fullmatch("[a-f0-9]{64}", receipt["current"]["fingerprint"])
                and receipt["wrapRegressions"] == 0 and receipt["proposedOverflow"] is False
                and all(0 <= g["deviation"] <= .5 for g in receipt["alignment"]),
                "Recheck the page structure, alignment and measured layout.")
    require(all(page["checks"].get(k) is True for k in CHECKS),
            "Fix wrapping, alignment, overflow and content preservation before presenting the page.")
    return dict(id=key, title=page["title"], device=device, width=width, height=height,
                state=ctx["state"], notes=page.get("notes", []), styleIds=[])


def _previews(ws, base, guide, styles, images, origins, previews):
    record = ws.get("designPreviews")
    if record is None:
        return []
    path = _input(base, record)
    preview = read_json(path)
    scan_private(preview)
    require(preview.get("schema") == "design-previews/1" and preview.get("synthetic") is True
            and preview["cssSha256"] == guide["cssSha256"] and preview["pages"],
            "Recapture the synthetic pages with this version of proposed.css.")
    rules = {r["id"]:r for r in ws["rules"]}
    refs = {}
    for page in preview["pages"]:
        entry = _validate_page(page, refs, ws["coverage"]["rows"], standards="standardVersion" in ws)
        key = entry["id"]
        previews[key] = page
        require(page["current"]["path"] != page["proposed"]["path"], "Capture the current and proposed pages independently.")
        for side in ("current", "proposed"):
            file = _input(path.parent, page[side])
            _image_receipt(path.parent, page[side]["path"], {})
            image = _image(file)
            require(image.width == entry["width"] and 16000 >= image.height >= entry["height"],
                    "Use complete, full-width page captures at 1x scale.")
            entry[side] = f"{side}-{len(refs) + 1}"
            images[entry[side]] = _png(image)
        frame = dict(x=0, y=0, width=image.width, height=image.height)
        for sample in page["specimens"]:
            rule_id = sample["ruleId"]
            require(rule_id in styles and sample.get("ruleSelector", sample["selector"]) == rules[rule_id]["selector"],
                    "Use an applicable guide rule and its exact selector.")
            style = styles[rule_id]
            for prop, value in style["values"].items():
                actual = sample["styles"].get(prop)
                # Browsers resolve relative units and grid tracks into pixels. For these
                # properties the collector reapplies the active rule to measure its value.
                computed = sample.get("expected", {}).get(prop)
                relative = re.search(r"(?:\d(?:em|rem|vw|vh|fr|%)|calc\(|minmax\(|repeat\()", value)
                require(actual is not None and (computed is None or computed == actual)
                        and (_normalized(prop, str(actual), sample) == _normalized(prop, value, sample)
                             or (relative and computed == actual)),
                        f"Sample {key} does not demonstrate {rule_id} for {prop}.")
            require(_example(style, image, sample["box"], frame, images, key, origins),
                    "Capture the whole example inside the proposed page.")
            if key not in style["pages"]:
                style["pages"].append(key)
                entry["styleIds"].append(rule_id)
        guide["pages"].append(entry)
        refs[key] = dict(id=key, title=entry["title"], device=entry["device"], context=page["context"], notes=entry["notes"],
                         styleIds=entry["styleIds"], bounds=frame,
                         **{side: dict(path=(path.parent / page[side]["path"]).relative_to(base.resolve()).as_posix(),
                                       sha256=page[side]["sha256"]) for side in ("current","proposed")})
    return list(refs.values())


def _preserved(ws, styles):
    """A keep-current decision can only illustrate measured original values."""
    history = ws.get("decisionHistory") or {}
    kept = {key for d in history.get("items", []) if d.get("keepCurrent") for key in d["members"]}
    if not kept:
        return
    for rule in ws["rules"]:
        if rule["id"] not in kept:
            continue
        styles[rule["id"]] = dict(id=rule["id"], name=rule["name"], group="Preserved styles",
            status="Keep current", use=rule["useWhen"], values={}, example=None, pages=[],
            exception="Keep the current appearance.")


def project(base, data, css_hash, objects=None):
    """Use measured objects, never render CSS declarations as if they were application evidence."""
    ws = data["worksheet"]
    styles, pending, exceptions = _styles(ws)
    guide = dict(app=data["project"]["name"], date=ws["date"], version=data["version"], cssSha256=css_hash,
                 status="Proposed", fictional=ws["evidenceMode"] == "fictional",
                 palette=_palette(ws, styles), inventory=_inventory(ws), pages=[], exceptions=exceptions,
                 decisions=pending, gaps=[])
    images, origins, previews = {}, {}, {}
    refs = _previews(ws, base, guide, styles, images, origins, previews)
    _preserved(ws, styles)
    guide["styles"] = list(styles.values())
    # Validated worksheet sheets may be cropped, zoomed or dedicated state specimens.
    # Never count a crop as a complete application page.
    for sheet in data["sheets"]:
        if sheet["status"] not in ("Proposed", "Approved"):
            continue
        for side in (sheet, sheet.get("reference")):
            if not side:
                continue
            frame = side.get("imageCssBounds", dict(x=0, y=0, **side["viewport"]))
            image = None
            for item in side["callouts"]:
                style = styles.get(item["ruleId"])
                if not style or style["example"] or (style["status"] == "Keep current") != (side is not sheet):
                    continue
                if image is None:
                    image = _image(local(base.resolve(), side["image"], must_exist=True))
                if _example(style, image, item["bounds"], frame, images, sheet["id"], origins) and side is not sheet:
                    style["values"] = item["styles"]
                    origins[style["id"]]["side"] = "current"
    missing = [s["id"] for s in styles.values() if not s["example"]]
    gaps = guide["gaps"]
    for key in missing:
        gaps.append(f"Missing example for {styles[key]['name']}.")
    required = set()
    for row in guide["inventory"]:
        if CHANNELS[row["system"]] == "browser-capture":
            required.update(DEVICES)
        else:
            required.add(row["system"])
    devices = {p["device"] if p["device"] != "Output" else p["context"]["system"] for p in refs}
    absent = sorted(required - devices)
    families = {}
    for page in refs:
        if page["device"] != "Output":
            family = tuple(page["context"][k] for k in ("system","page","role","fixture","theme","state"))
            if "standardVersion" in ws and (view := page["context"].get("viewId")):
                family = (*family[:-1], f"{view} · {family[-1]}")
            families.setdefault(family, set()).add(page["device"])
    for family, present in families.items():
        absent.extend(f"{family[1]} ({family[-1]}) on {d}" for d in DEVICES if d not in present and d in devices)
    if absent:
        gaps.append("Missing full-page examples for " + ", ".join(absent) + ".")
    incomplete = [row for row in guide["inventory"] if row["status"] != "reviewed"]
    if incomplete:
        gaps.append(f"{len(incomplete)} views have limits or unfinished checks. See the page inventory.")
    for topic, reason in sorted(ws.get("topicGaps", {}).items()):
        gaps.append(f"{topic.replace('-', ' ').capitalize()} — {reason}")
    standards = None
    if visual_standards.enabled(ws):
        objects = objects or object_inventory.build(data, root=base)
        standards = visual_standards.project(ws, objects, previews)
        guide["visualStandards"] = visual_standards.owner_groups(ws, standards, _cropper(guide["pages"], images))
        unknown = len(standards["unverifiedRows"]) + sum("gap" in r for r in standards["records"])
        partial = sum("gap" in m for r in standards["records"] for m in r["measures"])
        if unknown or partial:
            gaps.append(f"{unknown} object entries and {partial} individual details have no verified standard. "
                        "Those additional measurements stay outside this approval.")
    guide["summary"] = (f"{len(origins)} of {len(styles)} styles have visual examples. "
                        f"Compare {len(refs)} full-page previews with the current design." if refs else
                        f"{len(origins)} of {len(styles)} styles have visual examples. Full-page comparisons are still needed.")
    register = dict(schema="design-coverage/1", version=data["version"], cssSha256=css_hash,
                    **({"visualStandards": standards} if standards is not None else {}),
                    summary=guide["summary"], inventory=guide["inventory"], exceptions=exceptions,
                    decisions=pending, gaps=gaps, missingStyles=missing, missingSamples=absent,
                    pages=[dict(page, anchor=f"#page-{i}") for i, page in enumerate(refs)],
                    styles=[dict(style, anchor=f"#style-{i}", evidence=origins.get(style["id"]))
                            for i, style in enumerate(styles.values())])
    return guide, images, register


def _cropper(pages, images):
    """Use the real bounds on each side, including the reference objects."""
    from functools import lru_cache
    from PIL import Image
    keys = {page["id"]: page for page in pages}

    @lru_cache(maxsize=2)
    def pixels(key):
        return Image.open(BytesIO(images[key]))

    def crop(page, side, box):
        source = pixels(keys[page][side])
        image = _crop(source, box, dict(x=0, y=0, width=source.width, height=source.height))
        require(image, "Keep the entire object and its references inside both captures.")
        key = f"detail-{len(images)}"
        images[key] = image
        return key
    return crop


def inspect_pdf(path):
    """Render every page at reading scale. Manual comparison remains part of the review."""
    try:
        import pypdfium2 as pdfium
    except ImportError:
        import shutil
        import subprocess
        import tempfile
        from pathlib import Path
        if not (shutil.which("pdfinfo") and shutil.which("pdftoppm")):
            return None
        info = subprocess.check_output(["pdfinfo", str(path.resolve())])
        count = int(re.search(rb"(?m)^Pages:\s+(\d+)", info)[1])
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(["pdftoppm", "-png", "-r","108", str(path.resolve()), str(Path(directory)/"guide")], check=True)
            pages = list(Path(directory).glob("guide-*.png"))
            require(len(pages) == count and count > 0 and all(_image(p).convert("L").getextrema()[0] < 190 for p in pages),
                    "Inspect the missing or unreadable design guide pages.")
            return count
    with pdfium.PdfDocument(path) as doc:
        require(len(doc) > 0, "The guide PDF is empty.")
        for page in doc:
            bitmap = page.render(scale=1.5)
            try:
                require(bitmap.to_pil().convert("L").getextrema()[0] < 190, "Blank guide page.")
            finally:
                bitmap.close()
                page.close()
        return len(doc)


def build(folder, base, data, css_hash, objects=None):
    import design_html
    import design_pdf
    guide, images, register = project(base, data, css_hash, objects)
    (folder / FILES["guideHtml"]).write_bytes(design_html.render(guide, images).encode("utf-8"))
    pdf = folder / FILES["guidePdf"]
    pdf.write_bytes(design_pdf.render(guide, images))
    register["renderedPdfPages"] = inspect_pdf(pdf)
    write_json(folder / FILES["guideRegister"], register)
    return {name:file_hash(folder / name) for name in FILES.values()}


def verify(folder, base, data, css_hash, receipt, objects=None):
    hashes = receipt.get("designGuide")
    if hashes is None:
        require("standardVersion" not in data["worksheet"] and "designPreviews" not in data["worksheet"]
                and not any((folder/name).exists() for name in FILES.values()),
                "The design guide is missing from the build receipt.")
        return None  # Historical package, with no fabricated page evidence.
    require(set(hashes) == set(FILES.values()), "Incomplete design guide receipt.")
    for name, digest in hashes.items():
        path = local(folder.resolve(), name, must_exist=True)
        require(path.stat().st_nlink == 1 and file_hash(path) == digest, "Design guide changed. Rebuild a fresh version.")
    register = read_json(folder / FILES["guideRegister"])
    expected = project(base, data, css_hash, objects)[2]
    require(record_digest(register) == record_digest(dict(expected, renderedPdfPages=register["renderedPdfPages"])),
            "Style coverage differs from the captured design baseline.")
    return register


def check_inspection(folder, build, path):
    from stage1 import verify_pdf_pages
    register = read_json(folder / FILES["guideRegister"])
    receipt = read_json(path)
    verify_pdf_pages(folder / FILES["guidePdf"], path, register["renderedPdfPages"])
    require(receipt.get("guide") == build["designGuide"] and receipt.get("cssSha256") == register["cssSha256"]
            and receipt.get("pageIds") == [page["id"] for page in register["pages"]]
            and all(receipt.get(key) is True for key in VISUAL_CHECKS),
            "Inspect the exact HTML, page pairs and every PDF page before presenting the design guide.")


def baseline(root, manifest, folder, build, files, inspection=None):
    """Bind previews, inspection and exported guide to the same immutable release of the CSS."""
    hashes = build["designGuide"]
    def pin(key, path, digest):
        rel = path.relative_to(root).as_posix()
        receipt = dict(path=rel, sha256=digest)
        bound = local(root, rel, must_exist=True)
        require(bound.stat().st_nlink == 1 and file_hash(bound) == digest, "Restore the checked design files.")
        files[key] = receipt
        return rel

    for alias, name in FILES.items():
        pin(alias, folder / name, hashes[name])
    register = read_json(folder / FILES["guideRegister"])
    data = read_json(manifest)["worksheet"]
    if "designPreviews" in data:
        record = data["designPreviews"]
        pin("previewIndex", manifest.parent / record["path"], record["sha256"])
    for page in register["pages"]:
        for side in ("current", "proposed"):
            entry = page[side]
            entry["path"] = pin(f"{side}:{page['id']}", manifest.parent / entry["path"], entry["sha256"])
    require(register["cssSha256"] == files["css"]["sha256"], "Design baseline uses another stylesheet.")
    checked = False
    if inspection:
        path = local(root, inspection, must_exist=True)
        pin("guideInspection", path, file_hash(path))
        checked = True
    return dict(summary=register["summary"], pages=register["pages"], missingStyles=register["missingStyles"],
                **({"visualStandards": register["visualStandards"]} if "visualStandards" in register else {}),
                missingSamples=register["missingSamples"], exceptions=register["exceptions"],
                decisions=register["decisions"], gaps=register["gaps"], inspected=checked,
                styleIds=[s["id"] for s in register["styles"] if s["status"] != "Keep current"],
                fictional=data["evidenceMode"] == "fictional")


def require_ready(bundle):
    guide = bundle.get("designGuide")
    if guide and (guide["pages"] or not guide["fictional"] or guide.get("visualStandards")):
        require(guide["inspected"] and not guide["missingStyles"] and not guide["missingSamples"]
                and guide["pages"], "Finish the design guide, responsive samples and visual inspection first.")


def compare(root, guide, ledger, source, attached, inputs):
    """Require independent, measured full pages in addition to per-finding object checks."""
    import implementation_evidence
    from PIL import ImageChops
    refs = {p["id"]: p for p in guide.get("pages", [])}
    rows = ledger.get("guideComparisons", [])
    require(isinstance(rows, list) and len(rows) == len(refs) and {r["id"] for r in rows} == refs.keys(),
            "Compare each approved guide page once, including the screen sizes and outputs.")
    comparisons = []
    used = {local(root, r[k]["path"], must_exist=True) for r in refs.values() for k in ("current","proposed")}
    for row in rows:
        page = refs[row["id"]]
        measurement = local(root, row["measurement"], must_exist=True)
        capture = read_json(measurement)
        scan_private(capture)
        actual = capture["image"]["path"]
        ref = page["proposed"]["path"]
        require(actual in attached and local(root, actual, must_exist=True) not in used
                and capture["context"] == page["context"] and capture["rasterScale"] == 1,
                "Use a separate implementation capture under the approved guide conditions.")
        approved, implemented = _input(root, page["proposed"]), _input(root, capture["image"])
        used.add(implemented)
        _, size = _image_receipt(root, actual, {})
        _, _, frame = implementation_evidence.check_measurement(root, capture, source, size)
        require(frame == page["bounds"] and all(row.get(k) is True for k in (*CHECKS, "accuracy")),
                "Verify the same full page, alignment, wrapping and preserved behavior.")
        before, after = _image(approved), _image(implemented)
        changed = before.size != after.size or ImageChops.difference(before, after).getbbox() is not None
        if changed:
            require(row.get("reason") in ("browser-rendering", "dynamic-data") and _text(row.get("differences"))
                    and len(row["differences"]) <= 240,
                    "Correct unexpected differences or explain genuine rendering or data differences.")
        inputs.update((measurement, approved, implemented))
        comparisons.append(dict(id=page["id"], title=page["title"], device=page["device"],
                                reference=ref, actual=actual, differences=row["differences"] if changed else ""))
    return comparisons


def scope_text(bundle, decisions):
    """Show the exact decision groups and full applicability behind representative pages."""
    rows = {row["id"]: row for row in bundle["inventory"]}
    plans = bundle.get("proposalReview", {})
    lines = ["Where the styles apply", f"Design version {bundle['version']}",
             "The examples illustrate these uses. All recorded exceptions still apply."]
    details = bundle.get("designGuide", {}).get("visualStandards")
    if details:
        lines.append("Unverified measurements stay open. Only the following examples and conditions apply.")
        for item in details["records"]:
            lines.append(f"  {item['ruleId']} · {item['label']} · {item['contextLabel']}")
            if item.get("gap"):
                lines.append("    Unverified — " + item["gap"])
            if item.get("disposition"):
                lines.append("    Excluded from changes — " + item["disposition"].replace("-", " "))
            for value in item["measures"]:
                display = visual_standards.owner_measure(value)
                lines.append(f"    {display['name']} — {display['proposed']} {display['tolerance']}".rstrip())
    for item in decisions:
        if item["choice"] not in ("pending", "approved", "retained"):
            continue
        lines.extend(["", f"{item['id']}  {item['terms']}", item["scope"]])
        for key in item["members"]:
            rule = bundle["items"][key]
            lines.append(f"  {rule['name']} ({key})  {rule['useWhen']}")
            if details and (link := rule.get("amends")):
                prior = next(p for p in bundle["coverage"]["inventory"]["priorRules"] if p["id"] == link["id"])
                lines.append(f"    Earlier decision ({prior['version']}) — {prior['decision']} · {prior['scope']}")
                lines.append("    Change only the uses below — " + link["reason"])
            if key in plans:
                for cid in sorted(applicable(plans[key])):
                    row = rows[cid]
                    width = (row.get("viewport") or {}).get("width")
                    label = " · ".join(str(row[k]) for k in ("page", "viewId", "role", "state", "theme") if row.get(k))
                    size = f" · {width}px" if width else ""
                    lines.append(f"    {label}{size}  ({cid})")
    return "\n".join(lines) + "\n"


def verify_scope(root, record, bundle, decisions):
    path = local(root, record["path"], must_exist=True)
    require(path.stat().st_nlink == 1 and file_hash(path) == record["sha256"]
            and path.read_bytes() == scope_text(bundle, decisions).encode("utf-8"),
            "The displayed design scope changed. Restore the reviewed version.")


def owner_summary(root, bundle, scope, *, offer=False):
    from phase2_review import plain
    from phase3_review import image_link
    guide = bundle["designGuide"]
    def link(key):
        return image_link(root / bundle["artifacts"][key]["path"])
    html = link("guideHtml")
    lines = ["**Phase 1 · Your design guide**", guide["summary"], "Your application is unchanged.", "",
             f"[Open the guide]({html}) · [Full pages and comparisons]({html}#pages) · [Download PDF]({link('guidePdf')})",
             f"[Where the styles apply]({image_link(root / scope['path'])}) · [Review notes]({html}#review)",
             "", f"{len(guide['exceptions'])} exceptions · "
             f"{len(guide['decisions'])} deferred decisions · {len(guide['gaps'])} coverage notes."]
    if guide.get("visualStandards", {}).get("records"):
        lines.extend(["", f"[Compare individual objects and spacing]({html}#standards)",
                      "Only the shown details in their listed uses are included. Unverified details stay open."])
    for values in (guide["exceptions"], guide["decisions"], guide["gaps"]):
        if values and (note := plain(values[0], limit=160)):
            lines.append("- " + note)
    if guide["pages"]:
        page = guide["pages"][0]
        if page["notes"] and (note := plain(page["notes"][0], limit=160)):
            lines.extend(["", note])
        left, right = (link(side + ":" + page["id"]) for side in ("current","proposed"))
        lines.extend(["", "| Current | Proposed |", "| --- | --- |",
                      f"| ![Current page]({left}) | ![Proposed page]({right}) |"])
    if offer:
        lines.append("One approval covers the listed uses, including pages beyond the examples.")
    lines.extend(["", "Name a change by style or page, or approve the package.",
                  "", "**Next**", "", "> Approve the design package and start Phase 2. Keep my application unchanged."])
    return "\n".join(lines)
