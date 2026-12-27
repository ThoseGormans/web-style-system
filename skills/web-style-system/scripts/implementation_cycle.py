"""Measured V12 implementation. Derive authority and replay evidence without editing the app."""
import audit_capture
import implementation_evidence as evidence
import implementation_scope
import implementation_visual
import visual_audit
import visual_records
from verify_state import digest, local, require
from worksheet_io import file_hash, read_json, scan_private


def enabled(approval):
    return "visualAudit" in approval["bundle"]["coverage"]


def inputs(root, approval):
    path = audit_capture.evidence_path(root, approval["bundle"]["artifacts"]["audit"]["path"])
    return read_json(path), path.parent


def active_plan(root, state):
    """The live checkpoint controls edits. An exported plan alone grants no permission."""
    import guided
    from guided_packages import audit_seed, verify_frozen
    style, approval = (state["approvals"][key] for key in ("1","2"))
    require(not state["stopped"] and state["phase"] == 3 and state["step"] == "implement"
            and not guided.audit_only(state) and enabled(approval) and approval.get("advance") is True,
            "No current local implementation permission.")
    verify_frozen(root, approval)
    seed = audit_seed(root, style)
    audit, _ = inputs(root, approval)
    ids = state.get("correctionIds", approval["ids"])
    corrections = [r["event"]["ids"] for r in state.get("journal",[])
                   if r["event"]["type"] in ("correct","independent-correction-scope")]
    require(not corrections or ids == corrections[-1], "Restore the owner's latest correction scope.")
    attempts = current_attempts(state)
    if attempts:
        last = attempts[-1]
        require(last["next"] != "hold", "Resolve the correction hold and remeasure before more edits.")
        action = batch_status(root,state)["next"]
        available = (last["failedIds"] if action == "correct" else
                     last["report"]["pendingIds"] if action == "continue" else [])
        ids = [key for key in ids if key in available]
    return implementation_scope.plan(audit, seed, approval, ids)


def check_edits(root, state, ids):
    plan = active_plan(root, state)
    edits = [e for e in plan["edits"] if e["findingId"] in ids]
    require(set(ids) == {e["findingId"] for e in edits} and all(e["path"] for e in edits),
            "Use only authorized corrections with a known source and affected consumers.")
    previous = current_attempts(state)
    saved = state.get("previousReports", [])
    baseline = saved[-1].get("reviewedSheets",{}) if saved else {}
    if previous:
        baseline = {e["path"]:e["sourceSha256After"] for e in previous[-1]["report"]["edits"]}
    for edit in edits:
        name = edit["path"]
        actual = file_hash(audit_capture.evidence_path(root,name))
        require(actual in (edit["sourceSha256Before"],baseline.get(name)),
                "Restore the measured stylesheet or verify the existing partial changes before editing.")


def read(root, name):
    data = read_json(audit_capture.evidence_path(root, name))
    scan_private(data)
    return data


def sources(root, source, before, scope):
    """Only independently scoped inputs can survive changes elsewhere. Include common files."""
    for name in source["files"]:
        audit_capture.evidence_path(root, name)
    require(source == evidence.source_checkpoint(root, list(source["files"])), "Refresh changed source inputs.")
    paths = {cid:{item["path"].removeprefix("source/") for item in check.get("inputs", [])}
             for cid,check in before["checks"].items() if check["status"] == "measured"}
    known = set().union(*paths.values())
    require(known <= source["files"].keys(), "Checkpoint all audited input files. Keep the original relative paths.")
    common = source["files"].keys() - known
    result = {}
    for cid, names in paths.items():
        if names:
            dependencies = {e["path"] for e in scope["edits"] if cid in e["impactedChecks"] and e["path"]}
            result[cid] = evidence.source_checkpoint(root, sorted(names | dependencies | common))
    return result


def bound_source(source, subsets, cid, capture):
    return source if capture["sourceSha256"] == source["sha256"] else subsets.get(cid, source)


def check_tests(root, descriptor, source):
    cases = read(root, descriptor["testResults"])["cases"]
    names = set(descriptor["testEvidence"])
    for name in names:
        audit_capture.evidence_path(root, name)
    outputs = {c["evidence"]["path"] for c in cases if c["status"] in ("passed","failed")}
    require(outputs <= names and not names.intersection(set(source["files"]) | set(descriptor.get("visualEvidence",[]))
            | {descriptor.get(k) for k in ("ledger","sourceCheckpoint","testResults")}),
            "Use separate test outputs for this implementation.")
    return evidence.inspect_tests(root, descriptor, source, set())


def assess(root, audit, seed, approval, source, measurements, plan, subsets, changes, cases):
    report = implementation_visual.assess(root, audit, seed, approval, source, measurements,
                                          scope=plan, sources=subsets)
    proofs = {c["evidence"]["sha256"] for c in cases.values() if c["status"] in ("passed","failed")}
    require(proofs.isdisjoint(report["evidence"].values()) and proofs.isdisjoint(source["files"].values())
            and proofs.isdisjoint(audit["visualAudit"]["evidence"].values()),
            "Separate test results from all rendered evidence and measurements.")
    folder = audit_capture.evidence_path(root,approval["bundle"]["artifacts"]["audit"]["path"]).parent
    if not changes:
        require(all(source["files"].get(path) == sha for path,sha in plan["sheets"].items()),
                "Record every changed stylesheet before resuming implementation.")
    edits = implementation_scope.verify(plan, changes, source, root=root, audit_folder=folder)
    report.update(edits=edits, auditSha256=approval["auditSha256"], tests=evidence.test_counts(cases),
                  requiredChecks=evidence.required_checks(cases))
    report["limits"] = list(dict.fromkeys(report["limits"] + plan["limits"]))
    passed = {c.get("findingId") for c in cases.values() if c["status"] == "passed"
              and c.get("purpose") in ("functional","accessibility","usability") and any(
                  c.get("checkId") == e["checkId"] and c.get("findingId") == e["findingId"] for e in edits)}
    report["pendingIds"] = sorted(set(approval["ids"]) - {e["findingId"] for e in edits})
    if report["pendingIds"]:
        report["blockers"].append("Trace every selected change to its approved source.")
    if not set(approval["ids"]) <= passed:
        report["blockers"].append("Run a functional check for each selected change.")
    report["testFailure"] = any(c["status"] == "failed" for c in cases.values())
    if any(c["status"] != "passed" for c in cases.values()) or not all(report["requiredChecks"].values()):
        report["blockers"].append("Resolve test gaps and rerun regression and security checks.")
    report["ready"] = not report["blockers"]
    return report


def examples(root, descriptor, style, approval, model, *, create=False):
    from guided_packages import audit_seed
    from implementation_examples import REPORT, render
    audit, folder = inputs(root, approval)
    html = render(root, folder, audit_seed(root, style), audit["visualAudit"],
                  model["coverage"]["implementationVisual"]).encode("utf-8")
    name = descriptor["folder"] + "/" + REPORT
    path = local(root, name)
    if create and not path.exists():
        with path.open("xb") as stream:
            stream.write(html)
    require(audit_capture.evidence_path(root, name).read_bytes() == html,
            "Restore the exact implementation examples or prepare a fresh report folder.")
    return path


def current_attempts(state):
    revision = max((r["revision"] for r in state.get("journal",[])
                    if r["event"]["type"] in ("correct","independent-correction-scope")),default=0)
    return [a for a in state.get("implementationAttempts", []) if a["revision"] >= revision]


def next_action(report, attempts, edit_ids):
    """Three distinct failed rounds maximum. Compare outcomes independently of capture IDs."""
    failed = report["failedIds"]
    signature = digest(sorted((c["id"], digest(c["actual"])) for c in report["changes"] if c["status"] == "failed"))
    if report["ready"]:
        return "prepare", signature
    if any(a.get("next") in ("hold","prepare") for a in attempts):
        return "hold", signature
    if (report.get("testFailure") or report["inventoryChanges"]
            or any(c["status"] in ("regression","unapproved change") for c in report["changes"])):
        return "hold", signature
    pending = set(report.get("pendingIds", []))
    if pending and not (set(failed) - pending):
        if not pending <= set(edit_ids) or any(not pending <= set(a["report"]["pendingIds"]) for a in attempts):
            return "hold", signature
        return "continue", signature
    if not failed:
        return "verify", signature
    previous = [a for a in attempts if a["failedIds"]]
    if (len(previous) >= 2 or any(a["outcome"] == signature for a in previous)
            or not set(failed) <= set(edit_ids) or len(report["blockers"]) > 1):
        return "hold", signature
    return "correct", signature


def check_captures(state, report):
    """Resumption can keep the same receipt, never relabel it for another view or source."""
    previous = [a["report"]["checks"] for a in state.get("implementationAttempts", [])]
    previous.extend(r["visualChecks"] for r in state.get("previousReports", []) if "visualChecks" in r)
    identities = {}
    for checks in [*previous,report["checks"]]:
        for cid, check in checks.items():
            if check["status"] == "measured":
                identity = digest([cid,check["context"],check["sourceSha256"],check["imageSha256"],check["sha256"]])
                require(identities.setdefault(check["captureId"],identity) == identity,
                        "A previous capture cannot be relabeled. Measure the changed version again.")


def batch(root, state, name):
    from guided_packages import audit_seed, verify_frozen
    approval = state["approvals"]["2"]
    verify_frozen(root, approval)
    seed = audit_seed(root, state["approvals"]["1"])
    audit, _ = inputs(root, approval)
    plan = implementation_scope.plan(audit, seed, approval, approval["ids"])
    draft = read(root, name)
    source = read(root, draft["sourceCheckpoint"])
    subsets = sources(root, source, audit["visualAudit"], plan)
    cases = check_tests(root, draft, source)
    measurements = [dict(checkId=m["checkId"], measurement=m["measurement"], capture=read(root, m["measurement"]))
                    for m in draft["measurements"]]
    report = assess(root, audit, seed, approval, source, measurements, plan, subsets, draft["visualChanges"], cases)
    check_captures(state,report)
    receipts = {n:file_hash(audit_capture.evidence_path(root,n))
                for n in (name,draft["sourceCheckpoint"],draft["testResults"],*draft["testEvidence"])}
    signature = digest([source, report, cases, receipts])
    history = current_attempts(state)
    if history and history[-1]["signature"] == signature:
        return
    action, outcome = next_action(report, history, state.get("correctionIds",approval["ids"]))
    state.setdefault("implementationAttempts", []).append(dict(
        revision=state["revision"], signature=signature,
        outcome=outcome, next=action, failedIds=report["failedIds"], source=source, report=report,
        receipts=receipts, cases=cases, dependencies={cid:s["files"] for cid,s in subsets.items()}))


def batch_status(root, state):
    attempt = current_attempts(state)[-1]
    report, source = attempt["report"], attempt["source"]

    def unchanged(files):
        try:
            return all(file_hash(audit_capture.evidence_path(root,name)) == sha for name,sha in files.items())
        except (ValueError, OSError):
            return False

    reusable = []
    for cid, check in report["checks"].items():
        if check["status"] != "measured":
            continue
        files = (source["files"] if check["sourceSha256"] == source["sha256"] else attempt["dependencies"][cid])
        if unchanged(files) and unchanged({check["sample"]:check["sha256"], check["image"]:check["imageSha256"]}):
            reusable.append(cid)
    fresh = unchanged(source["files"]) and unchanged(report["evidence"]) and unchanged(attempt["receipts"])
    return dict(reusableCaptures=reusable, next=attempt["next"] if fresh else "verify",
                attempts=len(current_attempts(state)), blockers=report["blockers"] if fresh else ["Refresh changed inputs."],
                progress=visual_audit.progress(report["coverage"]["measurements"],phase=3) if fresh else None)


def validate_misses(root, state, bundle):
    """A journal assertion cannot replace the candidate's regression output."""
    report = bundle["coverage"]["implementationVisual"]
    history = [r["event"] for r in visual_records.records(state).values()]
    checks = {r["issue"]:r for r in history if r["type"] == "regression-check"}
    issues = [r for r in history if r["type"] == "missed-issue" and r["row"] in report["affectedRows"]]
    if issues:
        cases = read(root, bundle["descriptor"]["testResults"])["cases"]
        for issue in issues:
            check = checks.get(issue["id"])
            require(check and check["outcome"] == "passed" and any(
                c.get("purpose") == "regression" and c.get("issue") == issue["id"]
                and c.get("evidence") == check["evidence"] and c["status"] == "passed" for c in cases),
                "Recheck the missed issue and its equivalents against this candidate.")
            visual_records.evidence(root, issue["evidence"])


def handoff(path):
    import guided
    state = guided.load(path)
    root = guided.project(state,path)
    require(not state["stopped"] and state["step"] == guided.workflow.CROSS_CHECK
            and guided.phase3.accepted(state) and not guided.review_report(state, root),
            "Use the accepted, unchanged implementation after owner review.")
    bundle = state["final"]
    report = bundle["coverage"].get("implementationVisual")
    require(report and report["ready"] and state["crossValidation"]["candidate"] == guided.phase3.candidate(state),
            "Restore the exact accepted measured candidate.")
    require(guided.load(path) == state, "Review changed during handoff.")
    return dict(schema="implementation-handoff/1", candidate=state["crossValidation"]["candidate"],
                acceptance=state["acceptedImplementation"], approvals=state["approvals"], implementation=bundle,
                attempts=state.get("implementationAttempts",[]), restrictions=state.get("handoffContext",{}),
                editAuthorized=False, releaseAuthorized=False)
