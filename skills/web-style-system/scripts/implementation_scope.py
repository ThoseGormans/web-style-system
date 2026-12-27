"""Read-only Phase 3 projection of a verified, measured Phase 2 approval."""
from collections import defaultdict
from hashlib import sha256

import correction_policy
import implementation_evidence as evidence
import project_discovery
import results_styles
import style_scan
import visual_audit
from verify_state import require
from worksheet_io import scan_private
from worksheet_rules import LENGTH, VAR, _normalized

VERSION = "implementation-scope/1"
FIELDS = ("findingId", "property", "from", "to", "path", "selector", "binding")


def _source(check, origin, rule, protected):
    """Map an inert snapshot to an existing maintained sheet. Never guess among imports."""
    files = {i["path"]:i["sha256"] for i in check["inputs"] if i["path"].endswith(".css")}
    if origin is None:
        name = next(iter(files)).removeprefix("source/") if len(files) == 1 else None
        selector = rule["selector"]
    elif isinstance(origin, dict):
        name, selector = origin.get("path"), origin.get("selector")
    else:
        return None
    if (not isinstance(name, str) or not name.endswith(".css") or name.casefold() == protected.casefold()
            or name.lower().endswith((".generated.css", ".test.css")) or not results_styles._allowed(name)
            or any(not part or part.endswith((" ", ".")) or results_styles._ignored(part)
                   or part.lower() in correction_policy.BLOCKED for part in name.split("/"))
            or not evidence.text(selector) or not style_scan._public(selector)
            or any(c in selector for c in "{};@\r\n")):
        return None
    matches = [p for p in files if p.removeprefix("source/") == name]
    if len(matches) == 1:
        return dict(path=name, selector=selector, snapshot=matches[0], sourceSha256Before=files[matches[0]])


def _links(report):
    """Index potential exposure separately from permission. Keep both ends of a relationship."""
    related = defaultdict(list)
    tokens = defaultdict(set)
    for group in report["consumers"]:
        for key in group["rows"]:
            related[key].append(group["rows"])
    for row in report["results"]:
        key = row["rowId"]
        for m in row["measures"]:
            if "referenceRow" in m:
                pair = (key, m["referenceRow"])
                for member in pair:
                    related[member].append(pair)
            for token in VAR.findall(m.get("binding", "")):
                tokens[token].add(key)
    for group in tokens.values():
        for member in group:
            related[member].append(group)
    return related


def plan(audit, style_seed, approval, edit_ids):
    """Call after verifying both frozen packages. Later decisions may only narrow the selected IDs."""
    report = audit["visualAudit"]
    coverage = approval["bundle"]["coverage"]
    require(report["schema"] == visual_audit.VERSION and report == coverage["visualAudit"]
            and report["approvalSha256"] == style_seed["visualStandards"]["approvalSha256"]
            and set(approval["ids"]) == approval["selection"].keys()
            and set(edit_ids) <= approval["selection"].keys() and len(edit_ids) == len(set(edit_ids))
            and not set(edit_ids).intersection(coverage["objectHolds"]),
            "Restore the measured approval and its exact permitted selection.")
    style = style_seed["style"]
    rules = evidence.indexed(style["rules"], "approved styles")
    findings = evidence.indexed(audit["findings"], "measured findings")
    origins = {(o["conditionId"], o["objectId"]):o["sharedStyles"] for o in report["origins"]}
    rows = {r["rowId"]:r for r in report["results"]}
    checks = report["checks"]
    links = _links(report)
    limits = list(report["limits"])
    sheets = {}
    for check in checks.values():
        for item in check.get("inputs", []):
            name = item["path"].removeprefix("source/")
            if name.endswith(".css") and sheets.setdefault(name,item["sha256"]) != item["sha256"]:
                sheets[name] = None
    edits = []
    for key in sorted(edit_ids):
        choice = approval["selection"][key]
        finding, fix = choice["finding"], choice["fix"]
        require(finding == findings[key] and fix["id"] == key and finding["classification"] == "confirmed"
                and fix.get("checkIds", finding["checkIds"]) == finding["checkIds"]
                and visual_audit.eligible(report, finding), "Use the eligible checks from this measured approval.")
        cid, = finding["checkIds"]
        rid = finding["ruleId"]
        check, style_rule = checks[cid], rules[rid]
        rule = style_rule["rule"]
        row, = [r for r in rows.values() if r["checkId"] == cid and r["ruleId"] == rid
                and r["selector"] == finding["selector"] and r["objectId"] == finding["object"]
                and r["decision"] == "approved" and r["status"] == "difference"]
        uid = row["rowId"]
        current, targets = finding["current"]["styles"], finding["expected"]["styles"]
        require(current.keys() == targets.keys() and not rule.get("exception")
                and rule.get("binding", "css") == "css" and not style_rule.get("priorApproval")
                and row["conditionId"] in style_rule.get("conditions", [row["conditionId"]]),
                "Respect the approved property set, conditions and exceptions.")
        shared = origins.get((row["conditionId"],row["objectId"]), {})
        for prop, target in sorted(targets.items()):
            measure, = [m for m in row["measures"] if m["metric"] == "css."+prop and m["status"] == "difference"]
            require(measure["expected"] == target == style_rule["expected"][prop]
                    and measure["binding"] == rule["styles"][prop] and measure["actual"] == current[prop],
                    "Use the original property, approved value and token binding.")
            origin = shared.get(prop) if isinstance(shared, dict) else False
            site = row["propertySources"].get(prop)
            source = _source(check, origin, rule, style["path"])
            if not source or not sheets[source["path"]] or (site or {}).get("localOverride") is True:
                limits.append(f"{key} · {prop} needs an unambiguous shared source without a local override.")
                source = dict(path=None, selector=None, snapshot=None, sourceSha256Before=None)
            affected = {cid}
            if source["path"]:
                affected.update(k for k, c in checks.items() if any(
                    i["path"] == source["snapshot"] or i["sha256"] == source["sourceSha256Before"]
                    for i in c.get("inputs", [])))
            consumers = {uid} | {member for group in links[uid] for member in group}
            consumers.update(k for k,r in rows.items() if r["checkId"] in affected)
            affected.update(rows[k]["checkId"] for k in consumers if rows[k]["checkId"] and rows[k]["status"] != "excluded")
            edits.append(dict(findingId=key, rowId=uid, ruleId=rid, checkId=cid, objectId=row["objectId"],
                              conditionId=row["conditionId"], objectSelector=row["selector"], context=check["context"],
                              property=prop, binding=measure["binding"], media=rule.get("media"),
                              sharedStyle=origin, propertySource=site, impactedChecks=sorted(affected),
                              consumerRows=sorted(consumers), scope=[style_rule["scope"], fix["scope"],
                                  approval["decisionScopes"][key], approval["scope"]],
                              **{"from":current[prop], "to":target}, **source))
    selected = defaultdict(set)
    for edit in edits:
        selected[edit["property"]].add(edit["rowId"])
    for edit in edits:
        edit["protectedRows"] = sorted(set(edit["consumerRows"]) - selected[edit["property"]])
    impacted = sorted({c for e in edits for c in e["impactedChecks"]})
    return dict(schema=VERSION, auditSha256=approval["auditSha256"], edits=edits, limits=limits,
                sheets=sheets, impactedChecks=impacted, checkContexts={c:checks[c].get("context") for c in impacted},
                consumerRows=sorted({k for e in edits for k in e["consumerRows"]}),
                instructions="Use only the selected occurrences and approved bindings. Keep token definitions, "
                             "other consumers and all exceptions unchanged. Recheck each exposed view. "
                             "Missing evidence or an unresolved source blocks the affected correction.")


def _read(root, name, expected):
    raw = project_discovery._read(root, name, set())
    require(raw and sha256(raw).hexdigest() == expected, "Restore the exact reviewed stylesheet revision.")
    return raw.decode("utf-8")


def _verify_sheet(root, audit_folder, source, name, edits):
    """Reconstruct only the authorized substitutions. Preserve imports, order and unrelated bytes."""
    originals = {(e["snapshot"], e["sourceSha256Before"]) for e in edits}
    require(len(originals) == 1, "Reconcile conflicting source revisions before changing a shared style.")
    snapshot, old_hash = originals.pop()
    before = _read(audit_folder, snapshot, old_hash)
    after = _read(root, name, source["files"][name])
    offset = int(before.startswith("\ufeff"))
    parsed = style_scan.parse_css(name, before[offset:])
    require(not parsed["gaps"] and not results_styles.GENERATED.search(before),
            "Resolve the stylesheet source and cascade before reporting a correction.")
    replacements = {}
    for edit in edits:
        context = "@media " + edit["media"] if edit["media"] else ""
        matches = [d for d in parsed["declarations"] if d["selector"] == edit["selector"]
                   and d["property"] == edit["property"] and d["context"] == context]
        require(len(matches) == 1 and not matches[0]["important"] and matches[0]["value"] != edit["binding"],
                "Identify one existing declaration to correct in the approved media condition.")
        decl = matches[0]
        # Relative and inherited declarations require rendered evidence. Compare like absolute units here.
        left, right = (LENGTH.fullmatch(v) for v in (decl["value"], edit["from"]))
        if left and right and left[2] == right[2] == "px":
            require(_normalized("font-size", decl["value"], {}) == _normalized("font-size", edit["from"], {}),
                    "The measured value and literal source disagree.")
        span = offset + decl["valueStart"], offset + decl["valueEnd"]
        require(replacements.setdefault(span, edit["binding"]) == edit["binding"],
                "Resolve competing bindings for the same declaration.")
    for (start, end), value in sorted(replacements.items(), reverse=True):
        before = before[:start] + value + before[end:]
    require(before == after, "Correct only the selected CSS values. Preserve other declarations and token definitions.")


def verify(plan, changes, source, *, root=None, audit_folder=None):
    """Verify reported changes, never infer rendered success or authorize another edit."""
    require(plan["schema"] == VERSION and isinstance(changes, list), "List the measured CSS changes.")
    if not changes:
        return []
    scan_private(changes)
    require(root and audit_folder and source["sha256"] == evidence.digest(source["files"]),
            "Identify the current source checkpoint and the frozen audit folder.")
    allowed = {(e["findingId"], e["property"]):e for e in plan["edits"]}
    seen, grouped, normalized = set(), defaultdict(list), []
    for claim in changes:
        require(isinstance(claim, dict) and claim.keys() == set(FIELDS) | {"cause", "sourceSha256"}
                and all(evidence.text(value) for value in claim.values())
                and claim["sourceSha256"] == source["sha256"] and claim["path"] in source["files"],
                "Record the exact source, cause and property values at this checkpoint.")
        key = claim["findingId"], claim["property"]
        require(key in allowed and key not in seen and all(claim[k] == allowed[key][k] for k in FIELDS),
                "Report each authorized occurrence, property and binding exactly once.")
        seen.add(key)
        edit = allowed[key]
        grouped[edit["path"]].append(edit)
        normalized.append(dict(edit, cause=claim["cause"], sourceSha256=source["sha256"],
                               sourceSha256After=source["files"][edit["path"]]))
    reported = {key for key, prop in seen}
    require(seen == {pair for pair in allowed if pair[0] in reported}, "Account for every property of each reported fix.")
    for name, original in plan["sheets"].items():
        if name not in grouped and name in source["files"]:
            require(source["files"][name] == original, "An unselected stylesheet changed since the measured audit.")
    for name, edits in grouped.items():
        _verify_sheet(root, audit_folder, source, name, edits)
    return normalized
