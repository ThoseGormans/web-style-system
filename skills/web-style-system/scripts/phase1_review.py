"""Phase 1 only. All identifiers and measurements come from the reviewed project."""
import json
import math
import re


PURPOSES = {"primary", "secondary", "destructive", "safety", "confirmation",
            "completion", "navigation", "brand-exception", "page-exception", "non-action"}
METRICS = {"centerX", "centerY", "padding", "gap", "whitespace", "icons", "lines",
           "overflowX", "overflowY", "clipped", "pagination", "navigation",
           "captionOffset", "labelOffset", "width", "height", "contrast", "keyboardFocus"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_metrics(record):
    """Compare captured proposal values to applicable approved or proposed constraints."""
    actual, target, skips = (record[k] for k in ("actual", "target", "notApplicable"))
    require(actual.keys() == target.keys() and set(actual).isdisjoint(skips)
            and set(actual) | set(skips) == METRICS and actual
            and all(isinstance(v, str) and v.strip() for v in skips.values()),
            "Account for each visual check with measurements or an inapplicability reason.")
    require({"clipped", "overflowX", "overflowY"} <= actual.keys(), "Measure proposal fit.")
    for key, value in actual.items():
        expected = target[key]
        if key == "contrast":
            ok = all(type(n) in (int, float) and math.isfinite(n) for n in (value, expected))
            ok = ok and 21 >= value >= expected >= (3 if record.get("largeOrNonTextBasis") else 4.5)
        else:
            ok = type(value) is type(expected) and value == expected and value is not None
        if key in ("clipped", "overflowX", "overflowY"):
            ok = ok and value is False
        if key == "keyboardFocus":
            ok = ok and value is True
        require(ok, f"Correct and recapture {record['condition']}: {key}")


def validate(data):
    ws = data["worksheet"]
    rules = {r["id"]: r for r in ws["rules"] if r.get("status", "Proposed") == "Proposed"}
    rows = {r["id"]: r for r in ws["coverage"]["rows"]}
    sheets = {s["id"]: s for s in data["sheets"]}
    index = ws.get("proposalReview", {})
    require(index.keys() == rules.keys(), "Supply purpose and occurrence evidence for every proposal.")
    for key, plan in index.items():
        purpose = plan.get("purpose")
        require(purpose in PURPOSES and plan.get("family") and plan.get("basis"),
                "Classify purpose and family from behavior before styling.")
        if purpose.endswith("-exception"):
            require(plan.get("approval"), "Link the approved exception.")
        require(isinstance(plan.get("components"), list) and plan["components"], "Identify affected components.")
        actionable = rules[key].get("interaction") == "actionable"
        if actionable:
            require(purpose != "non-action", "An action requires a semantic purpose.")
        expected = {i for i, row in rows.items() if row["component"] in plan["components"]}
        linked = {s["id"] for s in sheets.values() if any(c["ruleId"] == key for c in s["callouts"])}
        require(all(i in expected for i,r in rows.items() if r.get("sheet") in linked),
                "A linked comparison is missing from the component mapping.")
        require(expected and expected == set(plan["occurrences"]), "Reconcile every responsive consumer for " + key)
        for cid, record in plan["occurrences"].items():
            row = rows[cid]
            if row.get("assessment") == "exception":
                require(record.get("exception"), "Preserve the approved exception for " + cid)
            if record.get("exception"):
                require(row.get("assessment") == "exception" and record.get("reason"),
                        "Keep only documented exceptions out of propagation.")
                continue
            if row["disposition"] != "reviewed":
                require(record.get("gap") and row.get("resume"), "Record blocked evidence separately.")
                continue
            require(not record.get("gap"), "A reviewed occurrence cannot silently drop out of scope.")
            sheet = sheets.get(record.get("sheet"))
            require(sheet and sheet.get("reference") and any(c["ruleId"] == key for c in sheet["callouts"])
                    and (row.get("sheet") == sheet["id"] or
                         (record.get("equivalence") and row["viewport"] == sheet["viewport"]
                          and row["state"] == sheet["state"])),
                    "Require a matched proposal or justified equivalent for " + cid)
            if actionable:
                require({"icons","padding","width","height","contrast","keyboardFocus"} <= record["actual"].keys(),
                        "Measure the action, icons, contrast and keyboard focus.")
            check_metrics(dict(record, condition=cid))
        require(any("actual" in v and rows[k]["disposition"] == "reviewed" and not v.get("exception")
                    for k, v in plan["occurrences"].items()), "No inspected applicable proposal for " + key)
    return index


def _terms(rule):
    """Equivalent instances may share a decision. Each keeps its own evidence."""
    cases = set()
    for case in rule.get("visualStandards", []):
        measures = [{k:v for k,v in m.items() if k != "to"} for m in case.get("measures", [])]
        cases.add(json.dumps([case["conditionId"], case["kind"], measures, case.get("gap")], sort_keys=True))
    return sorted(cases), rule.get("amends"), rule.get("media") if cases else None


def group(specs, bundle):
    """Only merge within the same declared semantic family and permission boundary."""
    plans = bundle.get("proposalReview")
    if plans is None:
        if "visualStandards" in bundle.get("designGuide", {}):
            for spec in specs:
                terms = set()
                for key in spec["members"]:
                    terms.add(json.dumps(_terms(bundle["items"][key]), sort_keys=True))
                require(len(terms) == 1, "Separate different visual standards.")
        return specs
    groups, aliases, result = {}, {}, []
    for source in specs:
        item = dict(source, members=list(source["members"]))
        ids = item["members"]
        require(ids and all(k in plans for k in ids), "Unknown proposal.")
        signatures = set()
        for key in ids:
            plan = plans[key]
            rule = bundle["items"][key]
            signatures.add(json.dumps([plan["family"], plan["purpose"], plan.get("variant"),
                                       plan.get("approval"), rule.get("styles"), rule.get("exception"), rule.get("interaction"), rule.get("binding"),
                                       plan.get("intent"), _terms(rule)], sort_keys=True))
        require(len(signatures) == 1, "Separate different purposes, responsive variants or exceptions.")
        deps = [aliases.get(d, d) for d in item.get("dependsOn", [])]
        item["dependsOn"] = list(dict.fromkeys(deps))
        identity = (signatures.pop(), item["scope"], tuple(item["dependsOn"]))
        if identity in groups:
            require(item["terms"] == groups[identity]["terms"],
                    "Resolve inconsistent terms or identify a meaningful variant.")
            groups[identity]["members"].extend(ids)
        else:
            groups[identity] = item
            result.append(item)
        aliases[item["id"]] = groups[identity]["id"]
    return result


def applicable(plan):
    return {cid for cid, rec in plan["occurrences"].items()
            if not rec.get("exception") and not rec.get("gap")}


def approved_word(reply):
    return bool(re.fullmatch(r"\s*(?:approve[d]?|aproved|appr[o]?ved|approvd|apporved|approvedd)(?: all)?[.!\s]*",
                             reply, re.I))


def check_bindings(state, bundle):
    initial = state["initial"]["proposalReview"]
    require(initial.keys() == bundle["proposalReview"].keys(), "Reconcile the changed proposal register.")
    for key, plan in bundle["proposalReview"].items():
        old = initial[key]
        require(all(plan.get(k) == old.get(k) for k in ("purpose","family","variant","approval","components")),
                "Reconcile changed applicability before final approval.")
        require(applicable(old) == applicable(plan), "Reconcile added or removed approval conditions.")
        for cid, row in plan["occurrences"].items():
            require(row.get("exception") == old["occurrences"][cid].get("exception"),
                    "Preserve explicit exception bindings.")


def final_check(state, bundle):
    check_bindings(state, bundle)
    for plan in bundle["proposalReview"].values():
        for cid, row in plan["occurrences"].items():
            require(not row.get("conflict"), "Resolve conflicting decisions for " + cid)
    require(not any(row.get("assessment") == "conflict" for row in bundle["inventory"]),
            "Reconcile remaining conflicts before completing Phase 1.")
