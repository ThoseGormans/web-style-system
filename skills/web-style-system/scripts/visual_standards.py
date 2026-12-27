"""V12 object standards. Compare proposed examples only. Never grant approval or edits."""

from decimal import Decimal

from object_capture import safe_style
from object_inventory import saved_choice
from verify_state import digest, require
from phase1_review import applicable
from worksheet_rules import IDENT, LENGTH, _normalized, _resolve

VERSION = "visual-standards/1"
AXES = ("breakpoint", "orientation", "zoom", "textScale", "content", "permissions", "mode")
CONTEXT = ("system", "page", "state", "role", "fixture", "theme", "viewport", "scroll")
SIDES = ("current", "proposed")
EDGES = {
    "left": ("x", "width", 0), "right": ("x", "width", 1),
    "top": ("y", "height", 0), "bottom": ("y", "height", 1),
    "center-x": ("x", "width", .5), "center-y": ("y", "height", .5),
}
GAPS = {"right": ("left", "right"), "left": ("right", "left"),
        "below": ("top", "bottom"), "above": ("bottom", "top")}


def number(value):
    return type(value) in (int, float) and abs(value) <= 1e9


def plain(value):
    return isinstance(value, str) and 0 < len(value) <= 160 and value.strip() and value.isprintable()


def variant(row):
    require("viewId" not in row or plain(row["viewId"]), "Identify the view.")
    extra = row.get("visualContext", {})
    require(isinstance(extra, dict) and extra.keys() <= set(AXES), "Unknown visual condition.")
    for key, value in extra.items():
        if key in ("zoom", "textScale"):
            require(number(value) and value > 0, "Record zoom and text size as positive percentages.")
        else:
            require(plain(value), "Describe each visual condition.")
    if "orientation" in extra:
        view = row.get("viewport")
        require(view and extra["orientation"] == ("landscape" if view["width"] > view["height"] else "portrait"),
                "Orientation differs from the viewport.")
    return extra


def enabled(ws):
    if "standardVersion" not in ws:
        require(not any("visualStandards" in r or "amends" in r for r in ws["rules"])
                and not any("visualContext" in r for r in ws["coverage"]["rows"]),
                "Declare the visual standard version before adding object standards.")
        return False
    require(ws["standardVersion"] == VERSION and ws.get("reviewMode") == "guided",
            "Use the supported visual standard version in a guided worksheet.")
    return True


def amendments(ws, inventory):
    """Keep the prior receipt intact. A new decision can replace only a named subset."""
    prior = {p["id"]: p for p in (inventory or {}).get("priorRules", [])}
    used = set()
    for rule in ws["rules"]:
        require(rule["id"] not in prior, "Use a fresh rule ID for an explicit amendment.")
        if "amends" not in rule:
            continue
        link = rule["amends"]
        require(isinstance(link, dict) and set(link) == {"id", "version", "sha256", "conditions", "reason"}
                and plain(link["reason"]), "Identify the prior decision and reason for changing it.")
        old = prior.get(link["id"])
        ids = link["conditions"]
        require(old and old["version"] == link["version"] and old["receipt"]["sha256"] == link["sha256"]
                and isinstance(ids, list) and ids and len(set(ids)) == len(ids) and set(ids) <= set(old["conditions"]),
                "Bind the amendment to the original version, receipt and applicable conditions.")
        plan = ws.get("proposalReview", {}).get(rule["id"])
        cases = rule.get("visualStandards", [])
        require(plan and set(ids) == applicable(plan) == {r["conditionId"] for r in cases if "gap" not in r},
                "Keep an amendment confined to the reviewed replacement conditions.")
        require(not old["exceptions"] and "exception" not in rule and old["expected"].keys() <= rule["styles"].keys(),
                "Preserve every prior property and exception. Resolve ambiguous replacements separately.")
        required = {"css." + prop for prop in old["expected"]}
        for cid in ids:
            row = next(r for r in ws["coverage"]["rows"] if r["id"] == cid)
            targets = {o["objectId"] for o in row.get("objects", []) if rule["id"] in o["styleIds"]}
            complete = {c["objectId"] for c in cases if c["conditionId"] == cid and
                        required <= {m["metric"] for m in c.get("measures", []) if "gap" not in m}}
            require(targets and targets == complete, "Demonstrate every replacement property on each affected object.")
            key = (old["id"], cid)
            require(key not in used, "Conflicting amendments to the same earlier decision.")
            used.add(key)


def remaining_conditions(prior, approval):
    """Preserve earlier scope unless a complete, approved replacement names it."""
    changed = set()
    if "standardsSha256" in approval:
        for key in approval["ids"]:
            link = approval["bundle"]["items"][key].get("amends")
            if link and link["id"] == prior["id"] and key not in approval.get("retainedExceptionIds", []):
                require(set(link["conditions"]) == set(approval["conditions"][key]),
                        "Keep the exact approved replacement scope.")
                changed.update(link["conditions"])
    return [cid for cid in prior["conditions"] if cid not in changed]


def _decimal(value):
    return Decimal(str(value))


def _edge(box, name):
    key, size, factor = EDGES[name]
    return _decimal(box[key]) + _decimal(box[size]) * _decimal(factor)


def geometry(metric, sample, other):
    box = sample["box"]
    if metric in box:
        return box[metric], "px", None
    if metric == "aspect-ratio":
        return _decimal(box["width"]) / _decimal(box["height"]), "ratio", None
    require(other is not None, "Identify a reference object for this measurement.")
    ref = other["box"]
    kind, _, edge = metric.partition("-")
    if kind == "gap" and edge in GAPS:
        a, b = GAPS[edge]
        distance = _edge(box, a) - _edge(ref, b)
        return (distance if edge in ("right", "below") else -distance), "px", (
            "horizontal" if edge in ("right", "left") else "vertical")
    if kind == "inset" and edge in ("top", "right", "bottom", "left"):
        delta = _edge(box, edge) - _edge(ref, edge)
        return (delta if edge in ("left", "top") else -delta), "px", (
            "horizontal" if edge in ("right", "left") else "vertical")
    if kind == "align" and edge in EDGES:
        return _edge(box, edge) - _edge(ref, edge), "px", "alignment"
    if metric == "align-baseline":
        require(all(number(s.get("baseline")) for s in (sample, other)), "Supply measured text baselines.")
        return _decimal(sample["baseline"]) - _decimal(other["baseline"]), "px", "alignment"
    if metric in ("width-ratio", "height-ratio"):
        return _decimal(box[kind]) / _decimal(ref[kind]), "ratio", None
    raise ValueError("Unknown measurement. Use an explicit renderer fact for other properties.")


def _css_value(prop, value, sample):
    if prop == "font-size" and (length := LENGTH.fullmatch(value.strip())):
        size, unit = Decimal(length[1]), length[2]
        if unit == "rem" and "rootFontSizePx" in sample:
            basis = sample["rootFontSizePx"]
            require(number(basis) and basis > 0, "Measure the root font size.")
            return size * _decimal(basis), "px"
        return size, unit
    return _normalized(prop, value, sample)


def _measurement(spec, rule, tokens, pair, reference, specimen):
    """Compare exact declarations or explicit numeric limits. Unknown never means zero."""
    metric = spec["metric"]
    require(plain(metric) and IDENT.fullmatch(metric), "Name a supported measurement.")
    names = {"metric", "to", "referenceLabel", "label"}
    result = dict(metric=metric, label=spec.get("label", metric.replace("css.", "").replace("-", " ").capitalize()),
                  axis=None)
    require(plain(result["label"]), "Give the measurement a short label.")
    if "gap" in spec:
        require(set(spec) <= names | {"gap"} and plain(spec["gap"]), "Explain the missing measurement separately.")
        return dict(result, gap=spec["gap"])
    if metric.startswith("css."):
        key = metric[4:]
        require(set(spec) <= names and key in rule["styles"] and rule.get("binding", "css") == "css",
                "Reference the shared stylesheet property without supplying a second value.")
        original = rule["styles"][key]
        expected = _resolve(original, tokens)
        values = [pair[side]["styles"].get(key) for side in SIDES]
        require(all(safe_style(v) for v in values), "Measure both sides of the shared property.")
        sample = pair["proposed"]
        require(specimen and specimen["styles"].get(key) == values[1],
                "Show the active rule on this exact object in the proposed page.")
        resolved = _css_value(key, values[1], sample) == _css_value(key, expected, sample)
        computed = specimen.get("expected", {}).get(key)
        require(resolved or (key != "font-size" and computed == values[1]),
                "The proposed property differs from its resolved stylesheet value.")
        return dict(result, binding=original, current=values[0], proposed=values[1], expected=expected,
                    comparison="exact")
    require(set(spec) <= names | {"unit", "expected", "tolerance", "comparison"}, "Unknown measurement field.")
    target = spec["expected"]
    if metric.startswith("fact."):
        require("label" in spec and IDENT.fullmatch(metric[5:]), "Label the renderer measurement.")
        facts = [pair[side]["facts"][metric[5:]] for side in SIDES]
        require(all(isinstance(f, dict) and set(f) == {"value", "unit"} and f["unit"] == spec.get("unit")
                    for f in facts), "Supply matching units for each renderer measurement.")
        values = [f["value"] for f in facts]
        if isinstance(target, str):
            require(all(plain(v) for v in [*values, target]) and values[1] == target
                    and spec.get("unit") == "text" and not {"comparison", "tolerance"}.intersection(spec),
                    "Demonstrate the exact proposed wording or behavior in this condition.")
            return dict(result, current=values[0], proposed=values[1], comparison="exact", expected=target, unit="text")
        unit = spec["unit"]
        require(unit in ("px", "pt", "mm", "em", "rem", "%", "ratio", "count", "ms", "deg"),
                "Record a supported measurement unit.")
    else:
        values = []
        for side in SIDES:
            value, unit, result["axis"] = geometry(metric, pair[side], reference and reference[side])
            values.append(value)
    require(spec.get("unit") == unit and number(target) and all(number(v) or isinstance(v, Decimal) for v in values),
            "Use finite measurements in the correct unit.")
    actual, expected = _decimal(values[1]), _decimal(target)
    mode = spec.get("comparison", "within")
    delta = spec.get("tolerance")
    if mode == "within":
        require(number(delta) and delta >= 0, "Specify a nonnegative tolerance. Use zero for an exact match.")
        matches = abs(actual - expected) <= _decimal(delta)
    else:
        require(mode in ("minimum", "maximum") and "tolerance" not in spec,
                "Use a single explicit bound or a value with tolerance.")
        matches = actual >= expected if mode == "minimum" else actual <= expected
    require(matches, "Correct the proposed example or record a gap. The measurement misses its target.")
    values = [float(v) if isinstance(v, Decimal) else v for v in values]
    return dict(result, current=values[0], proposed=values[1], expected=target, comparison=mode, unit=unit, tolerance=delta)


def _pair(index, obj):
    pair = index.get(obj["objectId"])
    require(pair and pair["selector"] == obj["selector"], "Match the exact occurrence in both captures.")
    for side in SIDES:
        box = pair[side]["box"]
        require(set(box) == {"x", "y", "width", "height"} and all(number(v) for v in box.values())
                and box["width"] > 0 and box["height"] > 0, "Use measured, visible object bounds.")
    return pair


def _context(row, page):
    ctx = page["context"]
    require(row["disposition"] == "reviewed" and row.get("assessment") not in ("gap", "conflict", "exception")
            and all(row.get(k) is not None and row[k] == ctx[k] for k in CONTEXT)
            and row.get("viewId") == ctx.get("viewId") and variant(row) == variant(ctx)
            and all(row[k] == ctx.get(k) for k in ("engine", "renderer", "fixtureRevision", "rendererRevision") if k in row),
            "Use a reviewed preview of the same view, viewport, role, state and conditions.")
    return {k: ctx[k] for k in (*CONTEXT, "viewId", "visualContext", "engine", "renderer",
                                "fixtureRevision", "rendererRevision") if k in ctx}


def display_context(row):
    view = row.get("viewport")
    labels = [row["page"], row.get("viewId"), row["state"], row["role"], row.get("theme"), row["fixture"]]
    if view:
        labels.append(f'{view["width"]} × {view["height"]}')
    for key, value in variant(row).items():
        labels.append({"zoom": f"Zoom {value}%", "textScale": f"Text {value}%"}.get(key, value))
    return " · ".join(v for v in labels if v)


def _case(rule, case, row, obj, page, index, objects, tokens, conflicts, layout):
    """Bind both ends to enumerated objects in one measured condition."""
    specimen = next((s for s in page["specimens"] if s["ruleId"] == rule["id"] and
                     s["selector"] == obj["selector"]), None)
    occurrence = (row["id"], obj["objectId"])
    require(set(case) == {"conditionId", "objectId", "kind", "label", "previewId", "measures"}
            and isinstance(case["measures"], list) and case["measures"], "List the reviewed measurements.")
    context = _context(row, page)
    pair = _pair(index, obj)
    linked = [pair]
    results = []
    for spec in case["measures"]:
        metric = spec["metric"]
        require(layout or metric.startswith("css.") or "gap" in spec,
                "Geometry and renderer facts require explicit component-alignment scope.")
        to = spec.get("to")
        reference = None
        relative = metric.startswith(("gap-", "inset-", "align-")) or metric in ("width-ratio", "height-ratio")
        require(relative == ("to" in spec) == ("referenceLabel" in spec), "Identify both ends of each relationship.")
        if relative:
            ref = objects.get((row["id"], to))
            require(ref and ref["enumerated"] and to != obj["objectId"] and plain(spec["referenceLabel"]),
                    "Use another enumerated object in the same condition.")
            reference = _pair(index, ref)
            require(reference["selector"] != pair["selector"], "Use distinct measured elements.")
            linked.append(reference)
        identity = (*occurrence, metric, to)
        if relative and (metric.startswith("align-") or metric.startswith("gap-")):
            opposite = {"gap-right":"gap-left", "gap-left":"gap-right", "gap-above":"gap-below",
                        "gap-below":"gap-above"}.get(metric, metric)
            identity = min(identity, (row["id"], to, opposite, obj["objectId"]))
        require(identity not in conflicts, "Duplicate or conflicting standard for the same object and measurement.")
        conflicts.add(identity)
        value = _measurement(spec, rule, tokens, pair, reference, specimen)
        if "gap" not in value and obj["decision"] in ("exception", "retained"):
            require(value["current"] == value["proposed"], "Preserve the existing exception's measured appearance.")
        if reference:
            value.update(to=to, referenceLabel=spec["referenceLabel"], referenceRow=ref["id"])
        if metric.startswith("css.") and "gap" not in value:
            prop = metric[4:]
            if prop in obj["baseline"]:
                require(_css_value(prop, obj["baseline"][prop], pair["current"]) ==
                        _css_value(prop, value["current"], pair["current"]),
                        "Current style differs from the worksheet observation.")
            value["source"] = obj.get("propertySources", {}).get(prop)
        results.append(value)
    boxes = {}
    for side in SIDES:
        rects = [s[side]["box"] for s in linked]
        x, y = min(r["x"] for r in rects), min(r["y"] for r in rects)
        boxes[side] = dict(x=x, y=y, width=max(r["x"]+r["width"] for r in rects)-x,
                           height=max(r["y"]+r["height"] for r in rects)-y)
    return dict(previewId=page["id"], context=context, boxes=boxes, measures=results,
                evidence={side:page[side]["sha256"] for side in SIDES})


def project(ws, worksheet, previews):
    """One private record per occurrence and rule. Coverage omissions remain explicit."""
    rows = {r["id"]: r for r in ws["coverage"]["rows"]}
    mapped = {}
    objects = {}
    for obj in worksheet["rows"]:
        cid, oid = obj["conditionId"], obj["objectId"]
        mapped[cid, oid, obj["styleId"]] = obj
        objects.setdefault((cid, oid), obj)
    tokens = {t["name"]: t["value"] for t in ws["tokens"]}
    index = {}
    for page in previews.values():
        entries = page.get("objects", [])
        by_id = {entry["objectId"]: entry for entry in entries}
        require(len(by_id) == len(entries) == len({e["selector"] for e in entries}),
                "Identify each measured occurrence only once per preview.")
        index[page["id"]] = by_id
    history = ws.get("decisionHistory") or {}
    decisions = {key:saved_choice(d) for d in history.get("items", []) for key in d["members"]}
    records, covered, conflicts = [], set(), set()
    layout = ws.get("changeScope") == "component-alignment"
    for rule in ws["rules"]:
        key = rule["id"]
        choice = decisions.get(key)
        cases = rule.get("visualStandards", [])
        require(isinstance(cases, list), "List the applicable visual standards.")
        plan = ws.get("proposalReview", {}).get(key)
        for case in cases:
            cid, oid = case["conditionId"], case["objectId"]
            row = rows.get(cid)
            obj = mapped.get((cid, oid, key))
            require(obj and obj["enumerated"] and obj["id"] not in covered and plain(case["kind"]) and plain(case["label"]),
                    "Use one named standard per enumerated object, condition and mapped rule.")
            covered.add(obj["id"])
            entry = dict(ruleId=key, rowId=obj["id"], conditionId=cid, objectId=oid, pageId=obj["pageId"],
                         kind=case["kind"], label=case["label"], measures=[], contextLabel=display_context(row))
            occurrence = plan["occurrences"].get(cid) if plan else None
            if "gap" in case:
                require(set(case) == {"conditionId", "objectId", "kind", "label", "gap"} and plain(case["gap"]),
                        "Record a gap without claiming a measurement.")
                entry.update(gap=case["gap"])
            elif choice in ("rejected", "deferred", "keep-current"):
                entry.update(disposition=choice)
            else:
                page = previews.get(case["previewId"])
                require(page and rule.get("status", "Proposed") == "Proposed" and
                        (not plan or occurrence and not occurrence.get("exception") and not occurrence.get("gap")),
                        "Bind a proposed standard to its eligible preview. Preserve exceptions and gaps.")
                entry.update(_case(rule, case, row, obj, page, index[page["id"]], objects, tokens, conflicts, layout))
            records.append(entry)
    missing = [obj["id"] for obj in worksheet["rows"] if obj["id"] not in covered]
    return dict(schema=VERSION, version=worksheet["version"], records=records, unverifiedRows=missing)


def _display(value, unit):
    suffix = {"text": "", "ratio": "×", "count": "", None: ""}.get(unit, " " + (unit or ""))
    return str(int(value) if isinstance(value, float) and value.is_integer() else value) + suffix


def owner_measure(value):
    name = value["label"]
    if "referenceLabel" in value:
        name += " · " + value["referenceLabel"]
    if "gap" in value:
        return dict(name=name, current="Unknown", proposed="Not set", tolerance="Unverified — " + value["gap"], axis=None)
    unit = value.get("unit")
    target = _display(value["expected"], unit)
    mode = value["comparison"]
    limit = ""
    if mode == "within":
        limit = "Exact" if value["tolerance"] == 0 else "± " + _display(value["tolerance"], unit)
    elif mode in ("minimum", "maximum"):
        limit = mode.capitalize()
    if value["proposed"] != value["expected"]:
        limit += " · Example " + _display(value["proposed"], unit)
    return dict(name=name, current=_display(value["current"], unit), proposed=target,
                tolerance=limit.strip(" ·"), axis=value["axis"])


def owner_groups(ws, standards, crop):
    rules = {r["id"]:r for r in ws["rules"]}
    groups = {}
    for item in standards["records"]:
        key = item["ruleId"]
        rule = rules[key]
        group = groups.setdefault(key, dict(name=rule["name"], use=rule["useWhen"], examples=[]))
        example = dict(label=item["label"], context=item["contextLabel"], current=None, proposed=None, notes=[],
                       measures=[owner_measure(v) for v in item["measures"]])
        if "amends" in rule:
            link = rule["amends"]
            example["notes"].append(f"Requested change to {link['id']} ({link['version']}) — {link['reason']}")
        if "exception" in rule:
            example["notes"].append("Exception — " + rule["exception"]["reason"])
        if "gap" in item:
            example["notes"].append("Unverified — " + item["gap"])
        elif "disposition" in item:
            example["notes"].append({"keep-current":"Keep the current appearance.", "rejected":"Proposal declined.",
                                     "deferred":"Decision postponed."}[item["disposition"]])
        else:
            for side in SIDES:
                example[side] = crop(item["previewId"], side, item["boxes"][side])
        group["examples"].append(example)
    return list(groups.values())


def binding(approval):
    """Pin the decision boundary independently of subsequent pause and advance events."""
    files = approval["bundle"]["artifacts"]
    return digest([VERSION, approval["bundle"]["version"], approval["by"], approval["at"],
                   approval["messageRef"], approval["reply"], approval["ids"], approval["scope"],
                   approval["decisionScopes"], approval.get("conditions"), approval.get("keepCurrentIds"),
                   approval.get("retainedExceptionIds"), approval["guideScope"],
                   {k:files[k] for k in ("manifest", "objectWorksheet", "guideRegister", "guideInspection", "css")}])


def approved(approval):
    """Read only after verifying the signed package. No design choice grants an application edit."""
    bundle = approval["bundle"]
    standards = bundle["designGuide"]["visualStandards"]
    result = dict(standards, records=[], approvalSha256=approval["standardsSha256"], scope=approval["scope"],
                  editAuthorized=False)
    for entry in standards["records"]:
        key = entry["ruleId"]
        rule = bundle["items"][key]
        scope = approval["decisionScopes"].get(key)
        if "gap" in entry:
            status = "unverified"
        elif key in approval.get("keepCurrentIds", []):
            status = "keep-current"
        elif key not in approval["ids"]:
            status = entry.get("disposition", "unselected")
        else:
            require(scope and "disposition" not in entry and
                    ("conditions" not in approval or entry["conditionId"] in approval["conditions"][key]),
                    "A visual standard is outside the approved scope.")
            retained = rule.get("exception") or key in approval.get("retainedExceptionIds", [])
            if retained:
                require(all(m.get("current") == m.get("proposed") for m in entry["measures"]),
                        "A retained exception cannot approve a changed appearance.")
            status = "approved-exception" if retained else "approved"
        measures = [dict(m, status="unverified" if "gap" in m else status) for m in entry["measures"]]
        if measures and all(m["status"] == "unverified" for m in measures):
            status = "unverified"
        result["records"].append(dict(entry, status=status, scope=scope, measures=measures))
    return result
