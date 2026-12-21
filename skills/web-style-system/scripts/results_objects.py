"""Count logical occurrences separately from observation rows, fixes and source definitions."""
from collections import defaultdict
import re

from object_inventory import _key
from verify_state import digest, require
from worksheet_rules import _normalized

OUTPUTS = {"email", "report", "pdf", "export", "print"}
VIEWS = {"dialog", "panel", "menu", "view", "drawer", "tab"}
CHECKED = {"verified", "style changed", "geometry changed"}
TAGS = {"a": "Link", "select": "Dropdown", "input": "Input", "textarea": "Input", "svg": "Icon",
        "img": "Image", "p": "Text", "nav": "Navigation", "th": "Table heading", "td": "Table cell",
        "li": "List item", "span": "Text", "ul": "List", "ol": "List"}
TYPES = set("button font heading label breadcrumb dropdown table pagination icon form image input checkbox "
            "radio text link card navigation list menu dialog panel badge tooltip alert tab other".split())


def surface(row):
    """One page can host several named subviews. A viewport, role or interaction isn't a new view."""
    system = str(row.get("system", "web")).lower()
    default = "pdf" if system == "generated-pdf" else system if system in OUTPUTS else "page"
    kind = row.get("surfaceType") or default
    require(kind in OUTPUTS | VIEWS | {"page", "screen"}, "Use a supported surfaceType.")
    page = row.get("pageId") or _key("page", system, row["page"])
    require(isinstance(page, str) and page.strip(), "Use a stable page ID.")
    view = row.get("viewId")
    require(kind not in VIEWS or isinstance(view, str) and view.strip(), "Name each distinct view once.")
    return _key("page", system, page, kind if kind in OUTPUTS else "screen"), kind, view


def category(obj):
    if obj.get("button") or obj.get("tag") == "button":
        return "Button"
    name = obj.get("objectType")
    if name:
        require(name in TYPES, "Use a supported objectType.")
        return name.title()
    tag = obj.get("tag") or re.split(r"[:.#\[]", obj["selector"].split(">")[-1].strip())[0]
    if re.fullmatch(r"h[1-6]", tag):
        return "Heading"
    return TAGS.get(tag, tag.title() if tag in TYPES else "Other")


def baseline(inventory, sheet):
    pages, views, outputs, definitions = {}, {}, {}, {}
    instances, mappings, missing = {}, {}, set()
    worksheet = defaultdict(list)
    for r in sheet.get("rows", []):
        worksheet[r["conditionId"], r["objectId"]].append(r)
    for row in inventory:
        if row.get("disposition") == "excluded":
            continue
        page, kind, view = surface(row)
        if kind in OUTPUTS:
            outputs[page] = kind
        else:
            if page not in pages or kind == "screen":
                pages[page] = "screen" if kind == "screen" else "page"
            if view:
                views[_key("view", page, view)] = kind if kind in VIEWS else "view"
        if "objects" not in row or row.get("disposition") != "reviewed":
            missing.add(row["id"])
        for obj in row.get("objects", []):
            oid = obj["objectId"]
            records = worksheet[row["id"], oid]
            if not records or oid.startswith("unmapped-"):
                # A selector fallback can move or be reused. Never count it as a durable identity.
                missing.add(row["id"])
                continue
            uid = _key("instance", page, view, oid)
            name = "Button" if records[0].get("button") else category(obj)
            cid = obj.get("componentId", row.get("componentId"))
            if cid:
                require(isinstance(cid, str) and re.fullmatch(r"[\w.-]{1,128}", cid), "Use a stable component ID.")
                source = obj.get("componentSource", row.get("componentSource"))
                if source:
                    require(isinstance(source, dict) and set(source) <= {"path","startMarker","endMarker"}
                            and isinstance(source.get("path"), str), "Check the component source.")
                    definition = dict(source, id=cid)
                    require(definitions.setdefault(cid, definition) == definition, "Conflicting component sources.")
            entry = instances.setdefault(uid, dict(page=page, view=_key("view", page, view) if view else None,
                                                  category=name, component=cid, rows=[]))
            require((entry["category"], entry["component"]) == (name, cid),
                    "Reconcile conflicting identities before grouping objects.")
            for r in records:
                entry["rows"].append(r["id"])
                mappings[r["id"]] = uid
    return dict(pages=pages, views=views, outputs=outputs, components=list(definitions.values()),
                objects=instances, rowIds=mappings, gaps=sorted(missing), worksheet=sheet.get("sha256"))


def finding_groups(base, sheet, audit):
    """Bind a finding through its specific checks and rule. A wide selector alone proves nothing."""
    by_check = defaultdict(set)
    for item in audit.get("inventoryReconciliation", []):
        for check in item["checkIds"]:
            by_check[check].add(item["id"])
    targets = defaultdict(set)
    for row in sheet.get("rows", []):
        uid = base["rowIds"].get(row["id"])
        if uid:
            targets[row["conditionId"], row["selector"], row["styleId"]].add(uid)
    findings, groups = {}, defaultdict(list)
    for f in audit["findings"]:
        if f["classification"] == "exception":
            continue
        objects = set()
        for check in f["checkIds"]:
            matches = set().union(*(targets[cid, f.get("selector"), f["ruleId"]] for cid in by_check[check]))
            if len(matches) == 1:
                objects.update(matches)
        findings[f["id"]] = dict(objects=sorted(objects), severity=f["priority"], kind=f.get("kind", "other"),
                                checks=f["checkIds"], classification=f["classification"])
        key = digest([f["ruleId"], f["classification"], f["recommendation"], f.get("expected"),
                      f.get("recommendationStatus"), f.get("recommendationDecision")])
        groups[key].append(f["id"])
    return dict(findings=findings, groups=[dict(ids=ids, objects=sorted(
        {oid for key in ids for oid in findings[key]["objects"]})) for ids in groups.values()])


def statuses(base, results):
    by_row = {r["id"]:r["status"] for r in results}
    states = {}
    for uid, obj in base["objects"].items():
        seen = {by_row.get(key) for key in obj["rows"]}
        states[uid] = ("unverified" if not seen <= CHECKED else
                       "compliant" if seen == {"verified"} else "correction")
    return states


def _difference(prop, before, after, original, current):
    left = _normalized(prop, before, original)
    right = _normalized(prop, after, current)
    if prop == "font-size" and isinstance(left, tuple) and isinstance(right, tuple) and left[1] != right[1]:
        # Only one side may know its root size. Compare like units or leave this check open.
        left, right = _normalized(prop, before, {}), _normalized(prop, after, {})
        if left[1] != right[1]:
            return None
    return left != right


def changed(base, sheet, observed, inventory, changed_css):
    """Compare like-for-like measured properties. Retain the changed rows behind each count."""
    bindings = {(row["id"], obj["objectId"]):obj for row in inventory for obj in row.get("objects", [])}
    changes, shared, measured = defaultdict(dict), set(), set()
    for r in sheet.get("rows", []):
        uid = base["rowIds"].get(r["id"])
        after = observed.get(r["id"])
        if not uid or not after or not r["baseline"]:
            continue
        obj = bindings[r["conditionId"], r["objectId"]]
        old, new = r["baseline"], after["styles"]
        comparisons = {p:_difference(p, old[p], new[p], obj, after) for p in old.keys() & new.keys()}
        if not any(value is not None for value in comparisons.values()):
            continue
        differences = sorted(p for p, different in comparisons.items() if different)
        # Compare identical, non-positional button measures, never page coordinates.
        facts = r.get("buttonFacts") or {}
        latest = after.get("buttonFacts") or {}
        for prop in ("width", "height", "gap", "padding", "clear", "iconOffset", "lines", "clipped", "overflow"):
            if prop in facts and prop in latest and facts[prop] != latest[prop] and prop not in differences:
                differences.append(prop)
        # An unchanged secondary property cannot establish that the whole row is unchanged.
        if not differences and None in comparisons.values():
            continue
        measured.add(r["id"])
        if not differences:
            continue
        changes[uid][r["id"]] = differences
        origins = obj.get("sharedStyles")
        if not isinstance(origins, dict):
            continue
        for prop in differences:
            origin = origins.get(prop)
            if (prop in r.get("target", {}) and isinstance(origin, dict)
                    and isinstance(origin.get("path"), str) and isinstance(origin.get("selector"), str)):
                source = (origin.get("path"), digest(origin["selector"].strip()), prop)
                if source in changed_css and (r.get("propertySources", {}).get(prop) or {}).get("localOverride") is not True:
                    shared.add(uid)
    return dict(changes=dict(changes), shared=sorted(shared), measured=sorted(measured))
