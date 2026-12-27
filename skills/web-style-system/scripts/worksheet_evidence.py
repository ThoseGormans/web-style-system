"""Validate Stage 1 capture receipts and reconcile independently inventoried coverage rows.

These checks use local evidence only. Measurements, inventory completeness and image
origin are attestations to verify against the renderer during the human/agent review.
"""
from __future__ import annotations

from hashlib import sha256
from math import isfinite
from pathlib import Path
import re
import struct
import zlib

from phase1_inventory import reconcile
from worksheet_io import file_hash, safe_local_path, scan_private


CHANNELS = {
    "public": "browser-capture", "authentication": "browser-capture",
    "signed-in": "browser-capture", "email": "email-output",
    "print": "print-output", "generated-pdf": "generated-pdf-output",
}
SYSTEMS = tuple(CHANNELS)
CONTEXT_KEYS = ("system", "page", "engine", "renderer", "role", "fixture", "theme")
PRESERVATION_FIELDS = ("wording", "actions", "icons", "meaningfulFills", "metadata")
PDF_PAGE_KEY = b"WebStyleSystemEvidenceSource"
PDF_PAGE_TEXT = PDF_PAGE_KEY + b"\x00worksheet-pdf-inspection"
PNG_END = b"\x00\x00\x00\x00IEND\xaeB\x60\x82"


def mark_inspection_raster(path):
    """Tag a freshly generated worksheet inspection page before recording its digest."""
    chunk = b"tEXt" + PDF_PAGE_TEXT
    with Path(path).open("r+b") as stream:
        stream.seek(-len(PNG_END), 2)
        if stream.read() != PNG_END:
            raise ValueError("PDF inspection renderer did not finish a PNG page")
        stream.seek(-len(PNG_END), 2)
        stream.write(struct.pack(">I", len(PDF_PAGE_TEXT)) + chunk + struct.pack(">I", zlib.crc32(chunk)) + PNG_END)


def _png_capture_size(path):
    with path.open("rb") as stream:
        header = stream.read(24)
        if len(header) != 24 or header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR":
            raise ValueError("Invalid PNG capture header")
        size = struct.unpack(">II", header[16:])
        stream.seek(33)  # first complete IHDR and its CRC
        has_pixels = False
        while True:
            chunk = stream.read(8)
            if len(chunk) != 8:
                raise ValueError("Truncated PNG capture")
            length, kind = struct.unpack(">I4s", chunk)
            offset = stream.tell()
            if kind == b"tEXt" and length == len(PDF_PAGE_TEXT) and stream.read(length) == PDF_PAGE_TEXT:
                raise ValueError("PDF inspection pages cannot be submitted as application or fixture captures")
            if kind == b"IEND":
                if not has_pixels or length or stream.read(4) != PNG_END[-4:]:
                    raise ValueError("Invalid PNG capture ending")
                return size
            if kind == b"IDAT" and length:
                has_pixels = True
            stream.seek(offset + length + 4)


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} needs nonempty text")
    return value


def _object(value, name):
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def _array(value, name):
    if not isinstance(value, list):
        raise ValueError(f"{name} must be an array")
    return value


def _choice(value, choices, name):
    if not isinstance(value, str) or value not in choices:
        raise ValueError(f"Invalid {name}: {value!r}")
    return value


def _dimensions(value, keys, name):
    _object(value, name)
    for key in keys:
        n = value.get(key)
        if isinstance(n, bool) or not isinstance(n, (float, int)) or not isfinite(n):
            raise ValueError(f"{name}.{key} needs a finite number")
        if key in ("width", "height") and n <= 0:
            raise ValueError(f"{name}.{key} must be positive")
    return tuple(value[key] for key in keys)


def _view(capture):
    return _dimensions(capture.get("viewport"), ("width", "height"), "viewport")


def _box(capture):
    width, height = _view(capture)
    return _dimensions(capture.get("imageCssBounds", dict(x=0, y=0, width=width, height=height)),
                       ("x", "y", "width", "height"), "capture bounds")


def _image_receipt(root, value, cache):
    path = safe_local_path(root, value, {".png", ".jpeg", ".jpg", ".webp"})
    if path not in cache:
        suffix = path.suffix.lower()
        if suffix == ".png":
            size = _png_capture_size(path)
        else:
            try:
                from PIL import Image
            except ImportError as exc:
                raise ValueError("Use PNG evidence or enable Pillow to verify JPEG/WebP raster dimensions") from exc
            with Image.open(path) as image:
                if image.format != ("WEBP" if suffix == ".webp" else "JPEG"):
                    raise ValueError("Capture image format and extension differ")
                size = image.size
                image.verify()
        if min(size) < 1:
            raise ValueError("Capture raster needs positive dimensions")
        cache[path] = (file_hash(path), size)
    return cache[path]


def _receipt(capture, page, proposed, mode, root, css_hash, hashes, measured):
    receipt = _object(capture.get("provenance"), "capture provenance")
    protected = _object(receipt.get("preservation", {}), "capture preservation signatures")
    for field, digest in protected.items():
        if field not in PRESERVATION_FIELDS or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("Use named preservation fields and SHA-256 digests of the captured signatures")
    _choice(receipt.get("result"), ("accepted",), "capture result; retain rejected evidence only as a gap")
    origin = "application-render" if mode == "application" else "fictional-render"
    _choice(receipt.get("origin"), (origin,), "capture origin")
    for key in CONTEXT_KEYS:
        _text(receipt.get(key), f"provenance.{key}")
    if receipt["page"] != page:
        raise ValueError("Capture provenance page must match its consuming page")
    system = _choice(receipt["system"], CHANNELS, "presentation system")
    _choice(receipt.get("kind"), (CHANNELS[system],), "capture kind for this presentation system")
    allowed_measurements = ("computed",) if CHANNELS[system] == "browser-capture" else ("computed", "output-inspection")
    _choice(receipt.get("measurement"), allowed_measurements, "measurement; use rendered evidence")
    components = _array(receipt.get("components"), "visibly inspected components")
    if not components or any(not isinstance(c, str) or not c.strip() for c in components):
        raise ValueError("A capture must name the visibly inspected component selectors or bindings")
    state = _text(capture.get("state"), "capture.state")
    scroll = _dimensions(receipt.get("scroll"), ("x", "y"), "scroll")
    container = _text(receipt["scroll"].get("container", "viewport"), "scroll.container")
    revisions = tuple(receipt.get(key) for key in ("fixtureRevision", "rendererRevision"))
    for revision in revisions:
        if revision is not None:
            _text(revision, "capture revision")
    units = _choice(capture.get("coordinateUnits", "css-px"), ("css-px", "pdf-pt"), "coordinate units")
    context = (*[receipt[k] for k in CONTEXT_KEYS], state, _view(capture), scroll, container,
               revisions, units, _box(capture))
    image_hash, (pixel_width, pixel_height) = _image_receipt(root, capture.get("image"), hashes)
    _, _, width, height = _box(capture)
    if measured or "viewport" in receipt:
        if _view(receipt) != _view(capture):
            raise ValueError("Caption viewport differs from the measured capture viewport")
    if measured or "state" in receipt:
        if receipt.get("state") != state:
            raise ValueError("Caption state differs from the measured capture state")
    if measured or "rasterScale" in receipt:
        scale = receipt.get("rasterScale")
        if type(scale) not in (int, float) or not isfinite(scale) or scale <= 0:
            raise ValueError("Supply the measured rasterScale in pixels per capture coordinate unit")
        if abs(pixel_width - width * scale) > 1 or abs(pixel_height - height * scale) > 1:
            raise ValueError("Image pixels disagree with measured rasterScale and capture bounds")
    # Allow rounding by one raster pixel in either axis at a common device scale.
    if abs(pixel_width * height - pixel_height * width) > width + height:
        raise ValueError("Raster aspect ratio differs from declared capture bounds; record the actual crop")
    if receipt.get("imageSha256") != image_hash:
        raise ValueError("Capture image SHA-256 differs from its recorded bytes")
    if proposed and receipt.get("cssSha256") != css_hash:
        raise ValueError("Proposed capture is stale for this stylesheet SHA-256")
    return receipt, context, image_hash


def _callouts(capture, names, specimen):
    result = {}
    for item in _array(capture.get("callouts"), "capture callouts"):
        _object(item, "callout")
        key = _text(item.get("id"), "callout.id")
        selector = _text(item.get("selector"), "callout.selector")
        if key in result or selector not in names:
            raise ValueError("Callout IDs must be unique and selectors tied to visibly inspected components")
        _text(item.get("ruleId"), "callout.ruleId")
        result[key] = item
        x, y, width, height = _dimensions(item.get("bounds"), ("x", "y", "width", "height"), "callout bounds")
        left, top, cw, ch = _box(capture)
        if x + width <= left or y + height <= top or x >= left + cw or y >= top + ch:
            raise ValueError(f"Callout {key!r} is outside its source capture")
        if not _object(item.get("styles"), "measured styles"):
            raise ValueError("Each illustrated callout needs measured styles")
        if specimen:
            epsilon = 1e-7 * max(cw, ch, 1)
            if x < left - epsilon or y < top - epsilon or x + width > left + cw + epsilon or y + height > top + ch + epsilon:
                raise ValueError(f"Partial specimen crop {key!r}; capture the full object on this side")
    if not result:
        raise ValueError("Each illustrated capture needs at least one callout")
    return result


def _match_callouts(proposed, current, proposed_hash, current_hash):
    if proposed.keys() != current.keys():
        raise ValueError("Matched callouts need corresponding IDs on both captures")
    for key, obj in proposed.items():
        other = current[key]
        for field in ("selector", "ruleId", "interaction", "purpose", "disabled", "selected"):
            if obj.get(field) != other.get(field):
                raise ValueError(f"Paired callouts disagree on {field} for {key}")
        if proposed_hash == current_hash and (obj["bounds"] != other["bounds"] or obj["styles"] != other["styles"]):
            raise ValueError("Identical image bytes with different measured examples need independent capture evidence")


def audit_capture_check(audit, finding, pair, root):
    """Bind a printed comparison to the consuming check and the current screenshot's own metadata."""
    context = _object(pair.get("context"), "comparison context")
    for page in audit["pages"]:
        if page["route"] != context.get("page"):
            continue
        for check in page["checks"]:
            if (check["id"] not in finding["checkIds"] or check["disposition"] != "reviewed"
                    or any(check[key] != context.get(key) for key in ("state", "role", "viewport"))):
                continue
            for evidence in check["evidence"]:
                if evidence.get("path") != pair["current"]:
                    continue
                if "capture" in evidence or "imageCssBounds" in context:
                    capture = _object(evidence.get("capture"), "current capture measurement")
                    digest, pixels = _image_receipt(root, pair["current"], {})
                    if capture.get("context") != context or capture.get("imageSha256") != digest:
                        raise ValueError("Comparison caption or image disagrees with its current capture measurement")
                    scale = capture.get("rasterScale")
                    box = context.get("imageCssBounds", context["viewport"])
                    if (type(scale) not in (int, float) or not isfinite(scale) or scale <= 0
                            or any(abs(px - box[k] * scale) > 1 for px, k in zip(pixels, ("width", "height")))):
                        raise ValueError("Current capture scale disagrees with the comparison geometry")
                return
    raise ValueError("Comparison caption or current capture is outside the matching reviewed check (page, viewport, role or state).")


def _inspect_sheets(data, root, mode, css_hash):
    # Multiple crops and references can reuse one capture. The same capture
    # cannot acquire a different page, record, role or state by relabeling it.
    hashes, image_contexts, current_views, comparisons = {}, {}, {}, {}
    preservation_gaps = []
    capture_protocol = data["worksheet"].get("captureProtocol")
    if capture_protocol not in (None, "measured/1"):
        raise ValueError("Unknown worksheet capture protocol")
    browser, native = set(), set()
    for sheet in _array(data.get("sheets"), "sheets"):
        _object(sheet, "sheet")
        sid = _text(sheet.get("id"), "sheet.id")
        if sid in comparisons:
            raise ValueError(f"Duplicate sheet ID {sid}")
        proposed = _choice(sheet.get("status"), ("Observed", "Proposed"), "worksheet sheet status") == "Proposed"
        page = _text(sheet.get("page"), "sheet.page")
        specimen = sheet.get("presentation") == "specimens-only"
        def read(side, is_proposed):
            receipt, ctx, digest = _receipt(side, page, is_proposed, mode, root, css_hash, hashes,
                                            measured=capture_protocol == "measured/1")
            if digest in image_contexts and image_contexts[digest] != ctx:
                raise ValueError("Identical capture bytes cannot be reused as proof of a different context")
            image_contexts[digest] = ctx
            (browser if receipt["kind"] == "browser-capture" else native).add(digest)
            return receipt, ctx

        receipt, context = read(sheet, proposed)
        annotations = _callouts(sheet, receipt["components"], specimen)
        ref = sheet.get("reference")
        if ref is None:
            comparisons[sid] = _text(sheet.get("comparisonGap"), "reason for missing comparison")
            if not proposed:
                current_views[sid] = (sheet, receipt)
            continue
        if not proposed:
            raise ValueError("A worksheet pair needs a Proposed sheet and its Current reference")
        _object(ref, "current reference")
        current, base_context = read(ref, False)
        if context != base_context:
            raise ValueError("Current and Proposed captures must have matching context including viewport, state and scroll")
        base_annotations = _callouts(ref, current["components"], specimen)
        _match_callouts(annotations, base_annotations, receipt["imageSha256"], current["imageSha256"])
        current_signatures = current.get("preservation", {})
        proposed_signatures = receipt.get("preservation", {})
        missing = []
        for field in PRESERVATION_FIELDS:
            if field not in current_signatures or field not in proposed_signatures:
                missing.append(field)
            elif current_signatures[field] != proposed_signatures[field]:
                raise ValueError(f"Protected {field} signature differs on matched pair {sid}")
        if missing:
            preservation_gaps.append(f"{sid}: preservation unverified for {', '.join(missing)}")
        if sheet.get("comparisonGap"):
            raise ValueError("A matched pair cannot also carry a missing comparison")
        if not re.search(r"\bcurrent\b", _text(ref.get("label"), "reference.label"), re.I):
            raise ValueError("Label the baseline side of a worksheet pair Current")
        current_views[sid] = (ref, current)
        comparisons[sid] = None
    # Inventory-only renders are not proposals or PDF specimens.
    for capture in data["worksheet"]["coverage"].get("captures", []):
        sid = _text(capture.get("id"), "inventory capture ID")
        if sid in comparisons or sid in current_views:
            raise ValueError("Duplicate inventory capture ID")
        page = _text(capture.get("page"), "inventory capture page")
        receipt, ctx, digest = _receipt(capture, page, False, mode, root, css_hash, hashes, measured=True)
        if digest in image_contexts and image_contexts[digest] != ctx:
            raise ValueError("Identical capture bytes cannot be relabeled for another context")
        image_contexts[digest] = ctx
        (browser if receipt["kind"] == "browser-capture" else native).add(digest)
        current_views[sid] = (capture, receipt)
    return current_views, comparisons, browser, native, preservation_gaps


def _current_for_row(row, current_views):
    sid = _text(row.get("sheet"), "reviewed row's current evidence sheet")
    if sid not in current_views:
        raise ValueError("Reviewed rows require accepted Current evidence on the named sheet")
    capture, receipt = current_views[sid]
    for key in ("system", "page", "role", "fixture", "engine", "renderer", "theme", "scroll",
                "fixtureRevision", "rendererRevision"):
        if key in row and row[key] != receipt.get(key):
            raise ValueError(f"Coverage {key} differs from current capture for {row['id']}")
    if row["state"] != capture["state"] or _view(row) != _view(capture):
        raise ValueError("Coverage state or viewport differs from the actual Current capture")
    if row["component"] not in receipt["components"]:
        raise ValueError("Coverage component is absent from the current render receipt")
    return capture, receipt


def _source_receipt(root, receipt, sources):
    _object(receipt, "sourceEvidence")
    path = safe_local_path(root, receipt.get("path"))
    if path not in sources:
        payload = path.read_bytes()
        try:
            excerpt = payload.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError("Source evidence must be a sanitized UTF-8 excerpt") from exc
        if not excerpt.strip() or any(ord(c) < 32 and c not in "\t\r\n" for c in excerpt):
            raise ValueError("Source evidence needs readable, nonempty text")
        scan_private(excerpt)
        sources[path] = (sha256(payload).hexdigest(), len(excerpt.splitlines()))
    digest, count = sources[path]
    if receipt.get("sha256") != digest:
        raise ValueError("Source evidence SHA-256 differs from the local excerpt")
    start, end = receipt.get("startLine", 1), receipt.get("endLine", count)
    if type(start) is not int or type(end) is not int or not 1 <= start <= end <= count:
        raise ValueError("Source evidence line range must fall within the supplied excerpt")


def validate_evidence(data, root, css_hash):
    """Return coverage counts only after checking source links, capture integrity and pair identity."""
    if not isinstance(css_hash, str) or not re.fullmatch("[0-9a-f]{64}", css_hash):
        raise ValueError("Supply the SHA-256 of the final stylesheet bytes")
    worksheet = _object(data.get("worksheet"), "worksheet")
    mode = _choice(worksheet.get("evidenceMode"), ("application", "fictional"), "evidence mode")
    coverage = _object(worksheet.get("coverage"), "coverage")
    scope = _choice(coverage.get("scope"), ("full", "scoped"), "scope")
    source_systems = _object(coverage.get("systems"), "presentation systems")
    if set(source_systems) != set(CHANNELS):
        raise ValueError("Inventory all six presentation systems, with explicit reasons for absent or unknown systems")
    root = Path(root).resolve()
    inventory = reconcile(data, root, coverage) if "discovery" in coverage else None
    if inventory and worksheet.get("captureProtocol") != "measured/1":
        raise ValueError("Inventory reviews require measured/1 capture receipts.")
    currents, comparisons, browser, native, preservation_gaps = _inspect_sheets(data, root, mode, css_hash)
    systems, unknown, gaps = {}, [], []
    excluded_systems = False
    for key, system in source_systems.items():
        _object(system, "system")
        state = _choice(system.get("inventory"), ("enumerated", "unknown", "absent", "excluded"), "system inventory")
        basis = _text(system.get("basis"), f"inventory basis for {key}")
        systems[key] = dict(reviewed=0, total=0, excluded=0, inventory=state)
        if state == "unknown":
            unknown.append(key)
            gaps.append(f"{key}: inventory incomplete ({basis})")
        if state == "excluded":
            decision = _text(system.get("ownerDecision"), "excluded system's explicit scope decision")
            excluded_systems = True
            gaps.append(f"{key}: excluded ({basis}). Scope decision: {decision}")

    rows = _array(coverage.get("rows"), "coverage rows")
    ids, conditions, used_current_objects = set(), set(), set()
    inventory_objects = set()
    source_gaps, source_receipts = 0, 0
    sources = {}
    for row in rows:
        _object(row, "coverage row")
        key = _text(row.get("id"), "coverage row ID")
        if key in ids:
            raise ValueError(f"Duplicate coverage row ID {key}")
        ids.add(key)
        target = systems[_choice(row.get("system"), CHANNELS, "coverage system")]
        disposition = _choice(row.get("disposition"), ("reviewed", "blocked", "uninspected", "deferred", "excluded"), "disposition")
        if target["inventory"] == "absent" or (target["inventory"] == "excluded" and disposition != "excluded"):
            raise ValueError("Listed row conflicts with its presentation system inventory")
        for field in ("page", "component", "state", "role", "fixture"):
            _text(row.get(field), "coverage." + field)
        if row.get("source"):
            _text(row["source"], "source binding")
            if row.get("sourceGap"):
                raise ValueError("Select a source binding or a source gap")
            if "sourceEvidence" in row:
                _source_receipt(root, row["sourceEvidence"], sources)
                if disposition != "excluded":
                    source_receipts += 1
            elif inventory and disposition != "excluded":
                source_gaps += 1
                gaps.append(f"{key}: missing verified local source receipt.")
        else:
            if "sourceEvidence" in row:
                raise ValueError("A source gap cannot claim a verified source excerpt")
            detail = _text(row.get("sourceGap"), "reason for missing source binding")
            if disposition != "excluded":
                source_gaps += 1
                gaps.append(f"{key}: source unverified ({detail})")
        view = _view(row) if row.get("viewport") is not None else None
        if disposition != "excluded":
            inventory_objects.add((row["system"], row["page"], row["component"], row["state"],
                                   row["role"], row["fixture"], view))
        context = row
        if disposition == "reviewed":
            _, context = _current_for_row(row, currents)
            if "standardVersion" in worksheet:
                for field in ("viewId", "visualContext"):
                    if field in context and context[field] != row.get(field):
                        raise ValueError(f"Coverage {field} differs from the current capture.")
            obj = (context["imageSha256"], row["component"])
            if inventory and obj in used_current_objects:
                _text(row.get("equivalence"), "equivalence basis for shared consumer evidence")
            used_current_objects.add(obj)
            target["reviewed"] += 1
        else:
            if row.get("sheet"):
                raise ValueError("A gap cannot claim an accepted current evidence sheet")
            reason = _text(row.get("reason"), "coverage gap reason")
            impact = _text(row.get("approvalImpact"), "coverage gap approval impact")
            gaps.append(f"{key}: {disposition} ({reason}). {impact}")
        if disposition == "excluded":
            _text(row.get("ownerDecision"), "excluded row's explicit scope decision")
            target["excluded"] += 1
        else:
            target["total"] += 1
        scroll = context.get("scroll")
        condition = (row["system"], row["page"], row["component"], row["state"], row["role"],
                     row["fixture"], view, context.get("engine"), context.get("renderer"),
                     context.get("theme"), _dimensions(scroll, ("x", "y"), "scroll") if scroll is not None else None,
                     scroll.get("container", "viewport") if scroll is not None else None,
                     context.get("fixtureRevision"), context.get("rendererRevision"))
        if inventory:
            condition += (row["consumer"],)
        if "standardVersion" in worksheet:
            from visual_standards import variant
            condition += (row.get("viewId"), tuple(sorted(variant(row).items())))
        if condition in conditions:
            raise ValueError("Duplicate coverage condition; list each page/component/state and context once")
        conditions.add(condition)

    for key, target in systems.items():
        if target["inventory"] == "enumerated" and target["total"] + target["excluded"] == 0:
            raise ValueError(f"Enumerated system {key} needs coverage rows or an explicit absent/unknown basis")
    # A crop/sheet can reuse an existing capture. Each inspected object on that
    # capture still has to occur in the inventory for this particular consumer.
    for sheet in data["sheets"]:
        receipt = sheet["provenance"]
        for binding in receipt["components"]:
            obj = (receipt["system"], receipt["page"], binding, sheet["state"],
                   receipt["role"], receipt["fixture"], _view(sheet))
            if obj not in inventory_objects:
                raise ValueError(f"Unlinked illustrated object {binding} on sheet {sheet['id']}")
    for sid, (_, receipt) in currents.items():
        for binding in receipt["components"]:
            if (receipt["imageSha256"], binding) not in used_current_objects:
                raise ValueError(f"Current object {binding} on {sid} lacks a reviewed inventory row")
    total = sum(t["total"] for t in systems.values())
    reviewed = sum(t["reviewed"] for t in systems.values())
    excluded = sum(t["excluded"] for t in systems.values())
    gap_details = [f"{sid}: {reason}" for sid, reason in comparisons.items() if reason is not None]
    paired = len(comparisons) - len(gap_details)
    gaps.extend(preservation_gaps)
    complete = total > 0 and reviewed == total and not unknown and source_gaps == 0
    if inventory:
        gaps.extend(inventory["unknownTotals"])
        complete = complete and not inventory["unknownTotals"] and source_receipts == total
    elif mode == "application":
        complete = False
        gaps.append("Legacy or unbound worksheet. Independent discovery required.")
    whole = bool(inventory and complete and scope == "full" and not excluded_systems and not excluded)
    if coverage.get("claimSiteWide") and not (whole and mode == "application"):
        raise ValueError("Site-wide claim rejected. Reconcile discovery, scope, source and rendered evidence.")
    return dict(mode=mode, scope=scope, reviewed=reviewed, total=total, excluded=excluded,
                inventory=inventory, inventoryComplete=whole,
                dispositions={d:sum(r["disposition"] == d for r in rows)
                              for d in ("reviewed","blocked","uninspected","deferred","excluded")},
                unknownSystems=unknown, complete=complete,
                siteWide=whole and mode == "application",
                systems=systems, sourceGaps=source_gaps, sourceReceipts=source_receipts,
                comparisonGaps=len(gap_details),
                comparisonGapDetails=gap_details, matchedPairs=paired, preservationTotal=paired,
                preservationReviewed=paired - len(preservation_gaps),
                applicationScreenshots=len(browser) if mode == "application" else 0,
                outputCaptures=len(native) if mode == "application" else 0,
                fictionalCaptures=len(browser | native) if mode == "fictional" else 0, gaps=gaps)
