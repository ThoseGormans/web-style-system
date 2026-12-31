"""Read-only checklist from a current guided status and its measured evidence."""

import audit_capture
import owner_workflow
from verify_quick import category, identifier, measurement, value
from verify_state import digest
from worksheet_io import file_hash, read_json


def stale(state, view):
    """Only use the status checked for this revision, including active batch receipts."""
    independent = state.get("independentReview") or {}
    batch = view.get("implementationBatch")
    return bool(state.get("stopped") or state.get("operations") or view.get("evidenceIssue")
                or view.get("revision") != state.get("revision") or view.get("phase") != state.get("phase")
                or view.get("auditBatch", {}).get("draftCurrent") is False
                or (batch is not None and not batch.get("progress"))
                or (state["phase"] >= 4 and (independent.get("unavailable") or independent.get("stale"))))


def _report(path, state, view):
    """Never substitute an earlier phase for a missing or pending measurement."""
    phase = state["phase"]
    bundle = state.get("final") or state.get("initial") or {}
    source = bundle.get("sourceSha256")
    if phase >= 4:
        # guided.status replays the sealed observations in both phases. Nothing from the
        # first pass or from unsealed observations belongs in the independent review.
        if phase == 4 and not view.get("crossValidation", {}).get("coverage"):
            return None
        report = (state.get("independentReview") or {}).get("sealed")
    elif phase == 3 and state["step"] == "implement":
        if not view.get("implementationBatch"):
            return None
        from implementation_cycle import current_attempts
        attempt = current_attempts(state)[-1]
        if digest([attempt[k] for k in ("source", "report", "cases", "receipts")]) != attempt["signature"]:
            return None
        report = attempt["report"]
        source = attempt["source"]["sha256"]
    else:
        # A draft batch index tracks reusable captures, not individual results. Compare
        # the submitted report to its checked file before using any saved measurements.
        from guided import project
        key, asset = ("visualAudit", "audit") if phase == 2 else ("implementationVisual", "build")
        report = bundle.get("coverage", {}).get(key)
        receipt = bundle.get("artifacts", {}).get(asset)
        if not report or not receipt:
            return None
        name = audit_capture.evidence_path(project(state, path), receipt["path"])
        data = read_json(name)
        submitted = data if phase == 2 else data["coverage"]
        if file_hash(name) != receipt["sha256"] or digest(submitted.get(key)) != digest(report):
            return None

    approval = state["approvals"]["1"].get("standardsSha256")
    if not report or (approval and report.get("approvalSha256") != approval):
        return None
    if phase >= 3 and (not source or source != report.get("sourceSha256")):
        return None
    return report


def _property(measure):
    return measure.get("metric", "").removeprefix("css.").removeprefix("fact.")


def _display(measure, key):
    if measure["metric"].startswith("fact.") and measure.get("unit") == "text":
        return ""
    raw = measure.get(key)
    if type(raw) in (int, float):
        return measurement(raw, measure.get("unit"))
    return value(raw)


def _difference_group(row, measure):
    """Compare the original rule and measurements across pages before redacting display values."""
    def number(key):
        raw = measure.get(key)
        return int(raw) if isinstance(raw, float) and raw.is_integer() else raw

    return digest([row.get("ruleId") or row["rowId"], row["decision"], measure["metric"],
                   measure.get("referenceLabel") or measure.get("to"), measure.get("unit"),
                   measure.get("comparison"), number("tolerance"), number("expected"), number("actual")])


def _observations(report, kinds):
    changes = {c["id"]: c["status"] for c in report.get("changes", [])}
    issues = [d for d in report.get("discrepancies", []) if d["status"] == "open"]
    disputed = {d["measureId"] for d in issues if d.get("measureId")}
    for row in report["results"]:
        if row["status"] == "excluded":
            continue
        check = report["checks"].get(row.get("checkId"), {})
        page = identifier(check.get("pageId"), "")
        component = kinds.get(row["rowId"]) or check.get("component") or row.get("label", "")
        protected = row["decision"] in ("keep-current", "approved-exception")
        measured = (check.get("status") == "measured" and row["status"] in ("checked", "difference")
                    and (protected or row["decision"] == "approved"))
        for item in row["measures"] or [{}]:
            prop = _property(item)
            result = dict(category="exceptions" if protected else category(prop, component),
                          status="Unverified", page=page, rule=identifier(prop, "Visual check"))
            width = check.get("context", {}).get("viewport", {}).get("width")
            if width:
                result["width"] = width
            change = changes.get(item.get("id"))
            if measured and item.get("actual") is not None and item.get("expected") is not None:
                if item["status"] == "difference":
                    result.update(status="Adjust", _group=_difference_group(row, item))
                    rule = identifier(row.get("ruleId"), "")
                    if rule and rule != prop and len(rule) <= 32 and len(rule) + len(result["rule"]) < 100:
                        result["rule"] = rule + " " + result["rule"]
                    expected, actual = _display(item, "expected"), _display(item, "actual")
                    if expected and actual:
                        result.update(expected=expected, actual=actual)
                elif (item["status"] in ("match", "exception", "retained") and item["id"] not in disputed
                      and change in (None, "verified", "unchanged")):
                    result["status"] = "Match"
            yield result
    for issue in issues:
        if not issue.get("measureId") and issue["kind"] != "missing-standard":
            # Never forward a reviewer's free text, selector, paths or prior conclusions.
            if issue.get("observation") == "difference":
                yield dict(category="other", status="Adjust", _group=digest([issue["kind"], issue["id"]]))
            else:
                yield dict(category="other", status="Unverified")


def build(path, state, view):
    """Project the checked revision only. Never change the checkpoint or grant approval."""
    if stale(state, view) or owner_workflow.version(state) != owner_workflow.CURRENT:
        return []
    if state["phase"] == 1:
        bundle = state.get("final") or state.get("initial") or {}
    else:
        bundle = state["approvals"]["1"]["bundle"]
    records = bundle.get("designGuide", {}).get("visualStandards", {}).get("records", [])
    if state["phase"] == 1:
        # Samples explain the proposed checklist. They do not verify the application.
        return [dict(category=category(_property(m), r["kind"]), status="Unverified")
                for r in records for m in r["measures"] or [{}]]
    report = _report(path, state, view)
    if not report:
        return []
    observations = list(_observations(report, {r["rowId"]: r["kind"] for r in records}))
    if not any(o["status"] == "Unverified" for o in observations) and (
            not report.get("complete") or report.get("blockers") and all(
                o["status"] == "Match" for o in observations)):
        observations.append(dict(category="other", status="Unverified"))
    return observations
