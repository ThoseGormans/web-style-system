"""Private phase measurements. No decisions, application edits or delivery permissions."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta

import owner_workflow
import results_objects as objects
import results_styles
from verify_state import require
from worksheet_io import read_json, safe_local_path


def _worksheet(root, state):
    from guided_packages import audit_seed
    approval = state["approvals"]["1"]
    if "objectWorksheet" in approval["bundle"]["artifacts"]:
        return audit_seed(root, approval)["objectWorksheet"]
    return {}


def _source(root, bundle, base):
    access = (bundle.get("coverage", {}).get("inventory") or {}).get("access")
    if access != "repository":
        return None
    exclude = [bundle["artifacts"]["css"]["path"]] if "css" in bundle["artifacts"] else []
    try:
        return results_styles.snapshot(root, base["components"], exclude=exclude)
    except (OSError, ValueError, UnicodeError):
        return None


def first(root, state):
    bundle = state["approvals"]["1"]["bundle"]
    sheet = _worksheet(root, state)
    base = objects.baseline(bundle.get("inventory", []), sheet)
    base["decisions"] = {r["id"]:r["decision"] for r in sheet.get("rows", [])}
    base["source"] = _source(root, bundle, base) if sheet else None
    base["components"] = [c["id"] for c in base["components"]]
    return base


def second(root, state, bundle):
    base = state["tracking"]["baseline"]
    counts = bundle.get("coverage", {})
    if "audit" not in bundle["artifacts"]:
        return {}
    audit = read_json(safe_local_path(root, bundle["artifacts"]["audit"]["path"]))
    sheet = _worksheet(root, state)
    results = counts.get("objectResults", [])
    if results:
        require(counts["objectWorksheetSha256"] == base["worksheet"], "Restore the original object baseline.")
    if "visualAudit" in counts:
        # Resolve verified current paths without changing the frozen worksheet or authorizing a repair.
        visual = {item["rowId"]:item for item in counts["visualAudit"]["results"]}
        sheet = dict(sheet, rows=[dict(r,selector=visual[r["id"]]["selector"]) for r in sheet["rows"]])
        results = [dict(r) for r in results]
        for row in results:
            item = visual.get(row["id"])
            if item and item["status"] not in ("checked","difference"):
                row["status"] = "unverified"
            elif item and item["status"] == "difference" and row["status"] == "verified":
                row["status"] = "geometry changed"
    detail = objects.finding_groups(base, sheet, audit)
    detail["bySeverity"] = dict(Counter(f["severity"] for f in detail["findings"].values()))
    detail["byType"] = dict(Counter(base["objects"][oid]["category"]
                                    for f in detail["findings"].values() for oid in f["objects"]))
    if base["source"] is not None:
        styles = results_styles.compare(base["source"], base["source"])[0]
        detail["styleIssues"] = {k:styles[k] for k in ("duplicates","conflicts")}
    blocked = {c["id"] for p in audit["pages"] for c in p["checks"] if c["disposition"] == "blocked"}
    inaccessible = {row["id"] for row in audit.get("inventoryReconciliation", []) if blocked.intersection(row["checkIds"])}
    blocked_ids = {base["rowIds"][r["id"]] for r in sheet.get("rows", []) if r["id"] in base["rowIds"]
                   and (r["disposition"] == "blocked" or r["conditionId"] in inaccessible)}
    return dict(detail, statuses=objects.statuses(base, results), inaccessible=sorted(blocked_ids),
                linked=bool(results), inventoryComplete=counts.get("objectReview", {}).get("scopeKnown", False))


def audit_counts(detail):
    values = list(detail["statuses"].values())
    return dict(inspected=len(values)-values.count("unverified"), compliant=values.count("compliant"),
                requiresCorrection=values.count("correction"), unverified=values.count("unverified"),
                inaccessible=len(detail["inaccessible"]))


def third(root, state, observed):
    track = state["tracking"]
    base, final = track["baseline"], state["final"]
    original = state["approvals"]["1"]["bundle"]
    sheet = _worksheet(root, state)
    current = None
    if base["source"] is not None:
        current = _source(root, original, objects.baseline(original["inventory"], sheet))
    delta = results_styles.unambiguous_changes(base["source"], current)
    changes = objects.changed(base, sheet, observed, original.get("inventory", []), delta)
    model = {}
    if "build" in final["artifacts"] and sheet:
        model = read_json(safe_local_path(root, final["artifacts"]["build"]["path"]))
    if model.get("objectResults"):
        require(model["objectWorksheetSha256"] == base["worksheet"], "Restore the original object evidence.")
    return dict(changes, source=current, version=final.get("sourceSha256"),
                statuses=objects.statuses(base, model.get("objectResults", [])),
                complete=final.get("coverage", {}).get("objectReview", {}).get("scopeKnown", False))


def advance(root, state, phase, previous, event, observed):
    """Called only after successful validation, before the atomic checkpoint write."""
    track = state.get("tracking")
    if not track:
        return  # A historical checkpoint has no trustworthy start or original source snapshot.
    at = state["journal"][-1]["at"]
    legacy = owner_workflow.version(state) == owner_workflow.LEGACY
    starts = track.setdefault("starts", {})
    approving = event in ("approve", "approve-guide")
    if approving and phase == 1 and "1" in state["approvals"] and "baseline" not in track:
        track["baseline"] = first(root, state)
    if approving and phase == 2 and "2" in state["approvals"] and "audit" not in track and "baseline" in track:
        track["audit"] = second(root, state, state["approvals"]["2"]["bundle"])
    if event == "finish" and "baseline" in track:
        track["implementation"] = third(root, state, observed)
    elif event in ("recheck", "correct"):
        track.pop("implementation", None)
        if legacy:
            starts.pop("4", None)
    if phase != state["phase"]:
        # Retain each visit once a correction sends the review back to implementation.
        if not legacy and state["phase"] < phase and "visits" not in track:
            track["visits"] = [[n, starts.get(str(n))] for n in range(1, phase + 1)]
        if not legacy and "visits" in track:
            track["visits"].append([state["phase"], at])
        starts[str(state["phase"])] = at
    if legacy and state["step"] == "deployment-question" and previous != state["step"]:
        starts["4"] = at
    if event in ("release-report", "release-checks"):
        track["completed"] = at


def elapsed(track, as_of=None):
    """Count elapsed time including waits. Only live V12 progress may use a partial timeline."""
    version = track.get("workflowVersion", owner_workflow.LEGACY)
    count = len(owner_workflow.labels(version))
    times = dict.fromkeys([f"phase{n+1}" for n in range(count)] + ["total", "reviewAndImplementation"])
    try:
        live = version == owner_workflow.CURRENT and as_of is not None and "completed" not in track
        reached = len(track["starts"]) if live else count
        if not 1 <= reached <= count:
            return times
        starts = [[n, track["starts"][str(n)]] for n in range(1, reached + 1)]
        visits = track.get("visits", starts) if version == owner_workflow.CURRENT else starts
        values = [datetime.fromisoformat(at) for _, at in visits]
        values.append(datetime.fromisoformat(as_of if live else track["completed"]))
        if any(not d.tzinfo for d in values) or values != sorted(values):
            return times
        durations = defaultdict(timedelta)
        for (n, _), begin, end in zip(visits, values, values[1:]):
            durations[n] += end - begin
        if list(durations) != list(range(1, reached + 1)) or dict(visits) != dict(starts):
            return times
        times.update({f"phase{n}":round(t.total_seconds(), 3) for n,t in durations.items()})
        review = sum((t for n, t in durations.items() if n <= 3), timedelta())
        times.update(reviewAndImplementation=round(review.total_seconds(), 3),
                     total=round((values[-1] - values[0]).total_seconds(), 3))
        return times
    except (KeyError, TypeError, ValueError):
        return times


def ratio(part, total):
    if not total:
        return None
    value = 100 * part / total
    rounded = round(value, 1)
    # Keep small gaps visible without rounding partial results to either endpoint.
    if 0 < part < total and rounded in (0, 100):
        return round(value, len(str(total)))
    return rounded


def summarize(state):
    """Use complete object comparisons for compliance and a separate denominator for verification."""
    track = state.get("tracking", {})
    base, audit, impl = (track.get(key, {}) for key in ("baseline", "audit", "implementation"))
    issues = []
    metrics = dict.fromkeys(("pages views discovered inspected compliant requiresCorrection unverified inaccessible "
                             "findings resolved remaining exceptions updated pagesAffected componentsUpdated "
                             "sharedStyleUpdates accessibility responsive outputsUpdated verified verifiedUpdates "
                             "sharedComponents verificationCoverage complianceBefore complianceAfter comparable").split())
    styles, definitions, gaps = results_styles.compare(base.get("source"), impl.get("source"))
    final = state["final"]
    stats = dict(metrics=metrics, styles=styles, timing=elapsed(track), categories=[], severity=[], surfaces=[],
                 tests=[dict(name=k.title(), count=v) for k,v in final["coverage"].get("tests", {}).items()],
                 limitations=issues)
    version = owner_workflow.version(state)
    if version == owner_workflow.CURRENT:
        stats.update(workflowVersion=version, phaseLabels=list(owner_workflow.labels(version)))
    original = state["approvals"]["1"]
    confirmed = state["approvals"]["2"]["bundle"]
    findings = audit.get("findings")
    if findings is None and "audit" in confirmed.get("artifacts", {}):
        findings = {k:dict(classification=f["classification"], checks=f["checkIds"], objects=[],
                           kind=f.get("kind","other"), severity=f["priority"]) for k,f in confirmed["items"].items()
                    if f["classification"] != "exception"}
    resolved = set()
    if findings is not None:
        for key, detail in findings.items():
            result = final["items"].get(key, {})
            selected = confirmed.get("fixes", {}).get(key, {}).get("checkIds", detail["checks"])
            checks = result.get("checks", {k:result.get("status") for k in selected})
            if (detail["classification"] == "confirmed" and result.get("status") == "verified"
                    and set(checks) == set(detail["checks"]) and set(checks.values()) == {"verified"}):
                resolved.add(key)
        metrics.update(findings=len(findings), resolved=len(resolved), remaining=len(findings) - len(resolved))
        for priority in ("high", "medium", "low"):
            keys = {k for k,f in findings.items() if f["severity"] == priority}
            stats["severity"].append(dict(name=priority.title(), findings=len(keys), remaining=len(keys-resolved)))
    if base.get("pages") or base.get("outputs"):
        metrics.update(pages=len(base["pages"]), views=len(base["views"]))
    if not base.get("worksheet") or not base.get("objects"):
        issues.append("This review lacks individual object records. Changes cannot be counted from approvals or pictures.")
        issues.extend(gaps)
        return stats
    if base["gaps"] or not audit.get("inventoryComplete") or not impl.get("complete"):
        issues.append("Some views or objects lacked complete evidence. Counts cover recorded objects only.")
    if not original["bundle"].get("coverage", {}).get("siteWide"):
        issues.append("The inventory did not establish coverage of the entire application.")
    issues.extend(gaps)
    instances = base["objects"]
    before = audit.get("statuses", {})
    after = impl.get("statuses", {})
    inspected = {k for k,v in before.items() if v != "unverified"}
    corrected = {k for k,v in before.items() if v == "correction"}
    verified = {k for k,v in after.items() if v == "compliant"}
    comparable = inspected & {k for k,v in after.items() if v != "unverified"}
    updated = set(impl.get("changes", {}))
    measured = set(impl.get("measured", []))
    compared = {base["rowIds"][rid] for rid in measured}
    counted = bool(measured)
    if not counted:
        issues.append("No matching before and after measurements were available to count updates.")
    elif measured != set(base["rowIds"]):
        issues.append("Update counts include only observed changes. Some original measurements could not be compared.")
    components, categories = defaultdict(set), defaultdict(set)
    for uid, item in instances.items():
        categories[item["category"]].add(uid)
        if item["component"]:
            components[item["component"]].add(item["page"])
    shared = {k for k,v in components.items() if len(v)>1}
    defined = set(base["components"])
    if shared - defined:
        issues.append("Some shared components lacked independent source records.")
    metrics.update(discovered=len(instances), sharedComponents=len(shared),
                   exceptions=len({base["rowIds"][key] for key, choice in base["decisions"].items()
                                   if choice == "exception" and key in base["rowIds"]}),
                   componentsUpdated=len(shared.intersection(definitions))
                   if definitions is not None and shared <= defined else None)
    if audit.get("linked"):
        metrics.update(audit_counts(audit))
    if after:
        metrics.update(verified=len(verified), verificationCoverage=ratio(len(verified), len(instances)),
                       comparable=len(comparable), complianceBefore=ratio(len(comparable-corrected), len(comparable)),
                       complianceAfter=ratio(len(comparable & verified), len(comparable)))
    touched = {instances[uid][k] for uid in updated for k in ("page","view")}
    sampled = {instances[uid][k] for uid in compared for k in ("page","view")}
    surfaces = defaultdict(set)
    for field in ("pages","views","outputs"):
        for key,name in base[field].items():
            surfaces[name].add(key)
    stats["surfaces"] = [dict(name=name.upper() if name=="pdf" else name.title(), discovered=len(ids),
                              updated=len(touched & ids) if sampled & ids else None)
                         for name,ids in sorted(surfaces.items())]
    if counted:
        metrics.update(updated=len(updated),
                       pagesAffected=(len(touched.intersection(base["pages"]))
                                      if not base["pages"] or sampled.intersection(base["pages"]) else None),
                       outputsUpdated=(len(touched.intersection(base["outputs"]))
                                       if not base["outputs"] or sampled.intersection(base["outputs"]) else None),
                       verifiedUpdates=len(updated & verified),
                       sharedStyleUpdates=(len(verified.intersection(impl["shared"]))
                                           if styles["modified"] is not None and (impl["shared"] or not updated)
                                           else None))
        if updated and metrics["sharedStyleUpdates"] is None:
            issues.append("No changed object could be traced to a unique shared style declaration.")
        for field, kind in (("accessibility","a11y"), ("responsive","fit")):
            ids = {uid for k in resolved if findings[k]["kind"] == kind for uid in findings[k]["objects"]}
            metrics[field] = len(ids & updated & verified) if findings is not None else None
    for name, ids in sorted(categories.items()):
        stats["categories"].append(dict(name=name, discovered=len(ids),
            inspected=len(inspected & ids) if audit.get("linked") else None,
            updated=len(updated & ids) if compared & ids else None, verified=len(verified & ids) if after else None,
            findings=sum(bool(ids.intersection(f["objects"])) for f in findings.values()) if findings is not None else None))
    if findings and any(not f["objects"] for f in findings.values()):
        issues.append("Some findings could not be linked to individual objects. Category totals exclude those links.")
    return stats
