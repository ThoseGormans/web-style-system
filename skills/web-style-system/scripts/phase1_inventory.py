"""Independent source inventory for Phase 1. No crawling, application writes or credentials."""
from hashlib import sha256
from itertools import product
import json

from worksheet_io import file_hash, read_json, safe_local_path, scan_private

INPUTS = ("source", "router", "navigation", "dynamic", "nested", "dialogs", "components",
          "consumers", "history", "standards", "decisions")
TOPICS = ("typography", "hierarchy", "color-contrast", "actions-links", "forms", "icons", "spacing",
          "alignment", "cards", "tables", "pagination", "headers", "footers", "status", "responsive", "values")
AXES = ("role", "theme", "viewport", "state", "fixture", "scroll")
BINDINGS = ("system", "page", "component", "consumer")


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def named(value):
    return isinstance(value, str) and bool(value.strip())


def draft(project, version, systems, scope, limit, access):
    require(scope == "full" or named(limit), "Scoped discovery requires the explicit owner's scope.")
    return dict(schema="discovery/1", project=project, version=version, scope=scope, ownerScope=limit,
                access=access, systems=systems, sourceFiles=None, revision="", unknowns=[],
                inputs={k:dict(status="unknown", reason="", surfaces=[]) for k in INPUTS},
                history=[], surfaces=[], priorRules=[], topics={k:"" for k in TOPICS})


def receipt(root, ref):
    require(isinstance(ref, dict), "Supply a local inventory receipt.")
    path = safe_local_path(root, ref.get("path"))
    require(file_hash(path) == ref.get("sha256"), "Changed discovery or approval evidence: " + ref["path"])
    return path


def conditions(ledger):
    """Expand applicable contexts per consumer. Use separate groups for non-Cartesian variants."""
    rows, surfaces = {}, set()
    for surface in ledger["surfaces"]:
        key = surface["id"]
        require(named(key) and key not in surfaces, "Duplicate or missing discovered surface ID.")
        surfaces.add(key)
        require(all(named(surface.get(k)) for k in BINDINGS) and named(surface.get("basis")),
                "Name the route, channel, component, consumer and applicability basis.")
        require(surface["system"] in ledger["systems"], "Unknown surface channel.")
        axes = [surface[k] for k in AXES]
        require(all(isinstance(axis, list) and axis for axis in axes), "Empty discovery axis for " + key)
        for values in product(*axes):
            row = {k:surface[k] for k in BINDINGS}
            row.update(zip(AXES, values))
            for field, dims, low in (("viewport", ("width", "height"), 1), ("scroll", ("x", "y"), 0)):
                require(isinstance(row[field], dict) and all(type(row[field].get(d)) is int
                        and row[field][d] >= low for d in dims), "Invalid discovery geometry.")
            require(all(named(row[k]) for k in ("role", "theme", "state", "fixture")), "Invalid condition.")
            digest = sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
            cid = key + "-" + digest[:20]
            row.update({k:surface[k] for k in ("pageId","viewId","surfaceType","componentId","componentSource")
                        if k in surface})
            require(cid not in rows, "Duplicate discovery condition.")
            rows[cid] = dict(row, id=cid, surface=key)
    return rows, surfaces


def load_inventory(root, ref):
    path = receipt(root, ref)
    ledger = read_json(path)
    scan_private(ledger)
    require(ledger["schema"] == "discovery/1" and named(ledger["project"]) and named(ledger["version"])
            and named(ledger["revision"]), "Missing discovery identity or source revision.")
    require(ledger["scope"] in ("full", "scoped") and
            (ledger["scope"] == "full" or named(ledger.get("ownerScope"))), "Missing explicit scope.")
    require(type(ledger.get("auditOnly", False)) is bool, "Audit-only limit must be boolean.")
    require(ledger["access"] in ("repository", "url-only", "source-unavailable"), "Unknown access mode.")
    require(type(ledger["sourceFiles"]) is int and ledger["sourceFiles"] >= 0, "Record source files examined.")
    rows, surfaces = conditions(ledger)
    require(isinstance(ledger["unknowns"], list) and all(named(v) for v in ledger["unknowns"]),
            "List unknown totals and reasons.")
    unknown = list(ledger["unknowns"])
    if ledger["access"] != "repository" or not ledger["sourceFiles"]:
        unknown.append("Repository source incomplete: " + ledger["access"])
    require(set(ledger["inputs"]) == set(INPUTS), "Reconcile all discovery inputs.")
    found = set()
    for key, entry in ledger["inputs"].items():
        status = entry["status"]
        require(status in ("checked", "absent", "unknown") and named(entry["reason"]),
                "Explain discovery input " + key)
        require(isinstance(entry["surfaces"], list) and set(entry["surfaces"]) <= surfaces,
                "Missing surface or consumer from " + key)
        if status == "unknown":
            unknown.append(key + ": " + entry["reason"])
        if status == "absent":
            require(not entry["surfaces"] and key != "source", "Contradictory absent source or surfaces.")
        if status == "checked":
            receipt(root, entry.get("evidence"))
        found.update(entry["surfaces"])
    require(found == surfaces, "Reconcile each surface with independent discovery inputs.")
    require(ledger["inputs"]["consumers"]["status"] != "absent" or not surfaces,
            "List every consuming surface, including standalone pages.")
    if ledger["inputs"]["consumers"]["status"] == "checked":
        require(set(ledger["inputs"]["consumers"]["surfaces"]) == surfaces,
                "Map each discovered surface to its consumer.")
    if ledger.get("historicalCounts"):
        require(ledger["inputs"]["history"]["status"] != "absent", "Reconcile earlier inventories.")
        if not ledger["history"]:
            unknown.append("Historical counts lack item reconciliation.")
    seen = set()
    for item in ledger["history"]:
        key = item["id"]
        require(named(key) and key not in seen and named(item["reason"]), "Duplicate or unexplained historical ID.")
        seen.add(key)
        if item["status"] == "obsolete":
            receipt(root, item.get("evidence"))
        elif item["status"] == "unresolved":
            unknown.append("Unresolved history: " + key)
        else:
            require(item["status"] in ("current", "new") and item.get("surface") in surfaces,
                    "Reconcile historical and new entries against current surfaces.")
    require(set(ledger["topics"]) == set(TOPICS) and all(named(v) for v in ledger["topics"].values()),
            "Explain the evaluation or inapplicability of each design topic.")
    if ledger["priorRules"]:
        require(any(ledger["inputs"][k]["status"] == "checked" for k in ("standards","decisions")),
                "Reconcile the previous decision sources.")
    prior = []
    ids = set()
    for ref_rule in ledger["priorRules"]:
        rule = read_json(receipt(root, ref_rule))
        scan_private(rule)
        require(rule.get("status") == "approved" and rule.get("project") == ledger["project"]
                and all(named(rule.get(k)) for k in ("id", "version", "scope", "decision", "at"))
                and rule["id"] not in ids and isinstance(rule.get("expected"), dict) and rule["expected"]
                and isinstance(rule.get("exceptions"), list), "Missing or ambiguous previous approval.")
        ids.add(rule["id"])
        applies = ref_rule["conditions"]
        require(isinstance(applies, list) and applies and set(applies) <= rows.keys(),
                "Prior approval needs explicit current condition bindings.")
        prior.append(dict(rule, conditions=applies, receipt=ref_rule))
    return ledger, rows, unknown, prior


def scaffold(root, ref, existing=()):
    ledger, expected, _, _ = load_inventory(root, ref)
    old = {r["id"]:r for r in existing}
    require(len(old) == len(existing) and old.keys() <= expected.keys(),
            "Reconcile removed or changed conditions before resuming. Keep the earlier snapshot.")
    rows = []
    for key, plan in expected.items():
        if key in old:
            require(all(old[key].get(k) == v for k,v in plan.items()), "Condition changed: " + key)
            rows.append(old[key])
        else:
            rows.append(dict(plan, disposition="uninspected", sourceGap="Source binding pending",
                             reason="Awaiting inspection", approvalImpact="No evidence for this condition",
                             resume="Bind source and inspect the local fixture"))
    return dict(scope=ledger["scope"], systems=ledger["systems"], discovery=ref, rows=rows,
                auditOnly=ledger.get("auditOnly",False))


def reconcile(data, root, coverage):
    ref = coverage["discovery"]
    ledger, expected, unknown, prior = load_inventory(root, ref)
    require(ledger["project"] == data["project"]["name"] and ledger["systems"] == coverage["systems"]
            and ledger["scope"] == coverage["scope"], "Project, channel inventory or scope changed.")
    require(coverage.get("auditOnly",False) == ledger.get("auditOnly",False), "Audit limit differs from inventory.")
    rows = coverage["rows"]
    actual = {r["id"] for r in rows}
    missing = expected.keys() - actual
    require(not missing and actual == expected.keys() and len(rows) == len(expected),
            f"Discovery mismatch: {len(missing)} missing of {len(expected)} conditions. "
            f"First missing: {min(missing, default='none')}. Reconcile the worksheet against the ledger.")
    for row in rows:
        key = row["id"]
        require(all(row.get(k) == v for k,v in expected[key].items()), "Discovery context differs: " + key)
        if row["disposition"] != "reviewed":
            require(named(row.get("resume")), "Give the resumption step for " + key)
            continue
        require(isinstance(row.get("measurements"), dict) and row["measurements"] and
                all(named(k) and named(v) for k,v in row["measurements"].items()),
                "Record measured values for " + key)
        require(row.get("assessment") in ("conforms", "exception", "conflict", "gap", "proposed"),
                "Classify the observed pattern for " + key)
    return dict(discovery=ref, sourceFiles=ledger["sourceFiles"], inventoryVersion=ledger["version"],
                access=ledger["access"], unknownTotals=unknown, priorRules=prior,
                auditOnly=ledger.get("auditOnly",False), ownerScope=ledger.get("ownerScope"),
                surfaces=len(ledger["surfaces"]), topics=ledger["topics"])
