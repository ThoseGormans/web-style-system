"""Checkpoint a separate visual inspection of the accepted V12 candidate."""
from datetime import datetime
import re

import audit_capture
import implementation_cycle
import owner_workflow as workflow
from verify_state import digest, local, require
from worksheet_io import file_hash, read_json, scan_private

SCHEMA = "independent-review/1"
EVENTS = {"independent-start", "independent-batch", "independent-seal",
          "independent-complete", "independent-return", "independent-unavailable"}
COMMON = {"type", "atRevision"}


def instant(value):
    result = datetime.fromisoformat(value)
    require(result.utcoffset() is not None, "Use an observation time with its UTC offset.")
    return result


def fields(event, names):
    require(event.keys() == COMMON | set(names.split()), "Supply only the fields for this independent review step.")


def binding(root, state):
    import guided
    from guided_packages import audit_seed

    report = state["final"]
    require(not guided.audit_only(state) and report and state.get("acceptedImplementation")
            and guided.phase3.accepted(state)
            and state["crossValidation"]["candidate"] == guided.phase3.candidate(state),
            "Use the exact owner-accepted local candidate within current project limits.")
    require(not guided.review_report(state, root), "Resolve the outstanding implementation checks first.")
    original = report["coverage"].get("implementationVisual")
    require(original and original["ready"], "Use an accepted measured implementation package.")
    style, approval = (state["approvals"][key] for key in ("1", "2"))
    audit, _ = implementation_cycle.inputs(root, approval)
    seed = audit_seed(root, style)
    source = implementation_cycle.read(root, report["descriptor"]["sourceCheckpoint"])
    require(source["sha256"] == report["sourceSha256"] == original["sourceSha256"],
            "Restore the exact accepted source checkpoint.")
    return audit, seed, source, original


def scope(state, audit, seed, source):
    """Include the frozen coverage requirements without original findings, outcomes or capture references."""
    conditions = []
    for page in audit["pages"]:
        for check in page["checks"]:
            saved = audit["visualAudit"]["checks"][check["id"]]
            context = saved.get("context") or dict(
                {k:check[k] for k in audit_capture.CONTEXT if k in check},page=page["route"])
            conditions.append(dict(pageId=page["id"], checkId=check["id"], context=context,
                                   excluded=check["disposition"] == "excluded"))
    guides = [{k:v for k,v in page.items() if k in ("id", "title", "context", "proposed", "bounds", "device")}
              for page in seed["approvedPages"]]
    # Keep observed Phase 1 examples and incidental audit data out of the blind brief.
    standards = seed["visualStandards"]
    items = []
    for record in standards["records"]:
        item = {k:v for k,v in record.items() if k not in ("current", "boxes", "evidence", "measures")}
        item["measures"] = [{k:v for k,v in spec.items() if k != "current"} for spec in record["measures"]]
        items.append(item)
    return dict(candidate=state["crossValidation"]["candidate"], source=source,
                standards=dict(approvalSha256=standards["approvalSha256"],records=items,
                               version=standards.get("version"),scope=standards.get("scope")),
                worksheet=[{k:v for k,v in row.items() if k not in ("sourceEvidence", "observations")}
                           for row in seed["objectWorksheet"]["rows"]],
                approvedReferences=guides, conditions=conditions,
                localScope=state["final"]["descriptor"]["releaseScope"],
                restrictions=state.get("handoffContext",{}).get("restrictions",[]),
                editAuthorized=False, releaseAuthorized=False)


def brief(root, state):
    require(not state["stopped"] and state["step"] == workflow.CROSS_CHECK, "Resume the active independent review.")
    session = state["independentReview"]
    require(not session.get("sealed") and not session.get("unavailable") and not session.get("stale"),
            "Resume an active blind review with its assigned reviewer.")
    audit, seed, source, _ = binding(root, state)
    payload = scope(state, audit, seed, source)
    require(digest(payload) == session["scopeSha256"], "The scope changed. Start a fresh independent review.")
    scan_private(payload)
    return dict(schema=SCHEMA, session=session["session"], reviewer=session["reviewer"], started=session["started"],
                **payload, instructions="Use the authorized local app. Independently discover, render, measure and "
                "compare the whole scope. Save all observations before viewing original findings or results.")


def previous_reviews(state):
    return [r["independentReview"] for r in state.get("previousReports",[]) if "independentReview" in r] + state.get(
        "independentHistory",[])


def operator(value):
    return isinstance(value,str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]{2,119}",value)


def start(root, state, event, at):
    fields(event, "session reviewer implementer coordinator method role blind")
    require(all(operator(event[k]) for k in ("session","reviewer","implementer","coordinator","role"))
            and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{2,79}",event["session"])
            and event["reviewer"].casefold() not in {event[k].casefold() for k in ("implementer","coordinator")}
            and event["reviewer"].casefold() != state["owner"].casefold()
            and event["method"] in ("separate-agent","separate-reviewer") and event["blind"] is True,
            "Use a separate reviewer who has seen only the approved scope and candidate.")
    earlier = state.get("independentReview")
    history = previous_reviews(state)
    require(event["session"] not in {r["session"] for r in history + ([earlier] if earlier else [])},
            "Use a fresh independent review session.")
    if earlier:
        require(earlier.get("unavailable") or earlier.get("sealed") or earlier.get("stale"),
                "Resume the current independent reviewer or record why they cannot finish.")
        if earlier.get("sealed") and not earlier.get("stale"):
            require(not earlier["sealed"]["ready"], "Complete the existing verified review.")
            require(len([r for r in history if r["candidate"] == earlier["candidate"] and r.get("sealed")]) < 2,
                    "Resolve the outstanding independent findings before repeating this review.")
    audit, seed, source, _ = binding(root, state)
    payload = scope(state, audit, seed, source)
    scan_private(payload)
    if earlier:
        state.setdefault("independentHistory", []).append(earlier)
    state["independentReview"] = dict(schema=SCHEMA, candidate=payload["candidate"], scopeSha256=digest(payload),
                                     started=at, batches=[], **{k:event[k] for k in
                                     ("session","reviewer","implementer","coordinator","method","role","blind")})
    state.pop("independentUnavailable", None)
    event.update(started=at,scopeSha256=digest(payload),candidate=payload["candidate"])


def receipt(root, name):
    return {name:file_hash(audit_capture.evidence_path(root,name))}


def files_at(root, evidence):
    for path, sha in evidence.items():
        require(receipt(root,path)[path] == sha, "Independent evidence changed. Reopen the review and capture it again.")


def load_batch(root, session, name, at):
    require(name.endswith(".json"), "Use a private JSON observation package.")
    path = audit_capture.evidence_path(root, name)
    folder = path.parent
    require(folder != root, "Keep independent evidence in a private project subfolder.")
    batch = read_json(path)
    scan_private(batch)
    keys = {"candidate","session","reviewer","blind","observation"}
    require(batch.keys() == keys and all(batch[k] == session[k] for k in keys - {"observation"})
            and batch["blind"] is True and batch["observation"]["runId"] == session["session"],
            "Use a sealed observation from the assigned independent reviewer and exact candidate.")
    observation = batch["observation"]
    files = set(audit_capture.files(folder,dict(observation,findings=[])))
    measurements = {}
    discovery = observation["visualDiscovery"]
    files.update(item["path"] for item in discovery["sources"])
    files.update(item["path"] for item in discovery["inputs"].values() if item.get("status") == "checked")
    for page in observation["pages"]:
        for check in page["checks"]:
            if check.get("disposition") == "reviewed":
                capture = check["visualCapture"]
                sample = read_json(audit_capture.evidence_path(folder,capture["sample"]))
                require(instant(session["started"]) <= instant(sample["capturedAt"]) <= instant(at)
                        and sample["runId"] == session["session"],
                        "Capture the rendered evidence during this independent review.")
                files.update(item["path"] for item in capture["inputs"])
                key = check["id"]
                require(key not in measurements, "Record each independent condition once.")
                measurements[key] = digest([page["id"],capture,check["evidence"]])
    name_prefix = folder.relative_to(root).as_posix()
    sealed = {name_prefix + "/" + n: file_hash(audit_capture.evidence_path(folder,n)) for n in sorted(files)}
    sealed.update(receipt(root,name))
    return observation, folder, sealed, measurements


def checkpoint(root, state, event, at):
    fields(event, "path")
    session = state["independentReview"]
    require(not session.get("sealed") and not session.get("unavailable"),
            "Start a fresh independent review to replace sealed observations.")
    require(brief(root,state)["session"] == session["session"], "Restore the independent scope.")
    _, _, evidence, checks = load_batch(root,session,event["path"],at)
    for earlier in session["batches"]:
        files_at(root,earlier["files"])
    if session["batches"]:
        previous = session["batches"][-1]
        require(previous["checks"].items() <= checks.items(),
                "Keep earlier measured views in the accumulated independent observations.")
        if previous["files"] == evidence:
            event["observationSha256"] = previous["sha256"]
            return
    item = dict(path=event["path"],at=at,files=evidence,checks=checks)
    item["sha256"] = digest(item)
    session["batches"].append(item)
    event["observationSha256"] = item["sha256"]


def report_for(root, state):
    """Replay the sealed batch against frozen approved standards and original receipts."""
    import independent_measure
    session = state["independentReview"]
    audit, seed, source, original = binding(root,state)
    require(digest(scope(state,audit,seed,source)) == session["scopeSha256"], "Restore the accepted review scope.")
    require(session.get("batches"), "Restore the saved independent observations.")
    last = session["batches"][-1]
    for earlier in session["batches"]:
        files_at(root,earlier["files"])
    observation, folder, files, checks = load_batch(root,session,last["path"],last["at"])
    require(files == last["files"] and checks == last["checks"], "The independent observations changed after submission.")
    reserved = {root / item["path"] for package in [state["final"], *(p["bundle"] for p in state["approvals"].values())]
                for item in package["artifacts"].values()}
    audit_dir = (root / state["approvals"]["2"]["bundle"]["artifacts"]["audit"]["path"]).parent
    reserved.update(audit_dir / name for name in audit["visualAudit"]["evidence"])
    reserved.update(root / name for name in original["evidence"])
    reserved.update(root / p[side]["path"] for p in seed["approvedPages"] for side in ("current","proposed"))
    prior = [r["sealed"] for r in previous_reviews(state) if r.get("sealed")]
    report = independent_measure.assess(root, folder, observation, audit, seed, source, original,
                                        prior=prior, reserved=reserved)
    report.update(candidate=session["candidate"], session=session["session"], batchSha256=digest(files))
    # A second review cannot erase a measured discrepancy on the very same source.
    for earlier in previous_reviews(state):
        if earlier["candidate"] == session["candidate"] and earlier.get("sealed"):
            if any(d.get("kind") in ("confirmed-difference","incorrect-original-pass","conflicting-measurements",
                                     "inventory-disagreement","independent-observation")
                   and d.get("status") == "open" for d in earlier["sealed"]["discrepancies"]):
                report["blockers"].append("An earlier independent review found a material discrepancy on this candidate.")
                report["ready"] = False
                break
    files_at(root,files)
    return report


def correction_ids(state, report):
    """A discrepancy can reactivate only the original inspected property and occurrence."""
    edits = state["final"]["coverage"]["implementationVisual"]["edits"]
    allowed = set(state.get("correctionIds",state["approvals"]["2"]["ids"]))
    allowed &= set(state["approvals"]["2"]["ids"])
    rows = {(e["rowId"],e["checkId"],"css."+e["property"]):e["findingId"] for e in edits
            if e["findingId"] in allowed and e["path"]}
    findings = [d for d in report["discrepancies"] if d["status"] == "open" and
                d["kind"] in ("confirmed-difference","incorrect-original-pass")]
    return {d["id"]:rows[key] for d in findings if (key := (d["rowId"],d["checkId"],d["metric"])) in rows}


def needs_owner_decision(report):
    """Distinguish a confirmed change outside the plan from evidence the reviewer can collect."""
    for issue in report["discrepancies"]:
        if issue["status"] != "open":
            continue
        if issue["kind"] in ("confirmed-difference","incorrect-original-pass"):
            return True
        if (issue["kind"] == "missing-standard"
                and report["checks"].get(issue.get("checkId"),{}).get("status") == "measured"):
            return True
    return False


def return_for_correction(root, state, report, event):
    import guided
    import visual_records

    matches = correction_ids(state, report)
    require(matches, "Review the scope of the independent finding before requesting a correction.")
    details = implementation_cycle.read(root,event["analysis"])
    require(isinstance(details,list), "Explain the cause and regression check for each confirmed issue.")
    indexed = {d["id"]:d for d in details}
    require(len(indexed) == len(details) and indexed.keys() == matches.keys(), "Account for each confirmed correction.")
    findings = {d["id"]:d for d in report["discrepancies"] if d["id"] in matches}
    outcome = digest(sorted((d["rowId"],d["checkId"],d["metric"],digest(d["independent"])) for d in findings.values()))
    earlier = [r["returnOutcome"] for r in previous_reviews(state) if "returnOutcome" in r]
    require(len(earlier) < 2 and outcome not in earlier,
            "Resolve repeated or conflicting results before more corrections.")
    for key,d in findings.items():
        reason = indexed[key]
        require(reason.keys() == {"id","whyMissed","cause","regression","scope"}
                and all(isinstance(reason[k],str) and 0 < len(reason[k].strip()) <= 600
                        for k in ("whyMissed","cause","regression")),
                "Record what was missed, why and how to guard against it.")
        check = report["checks"][d["checkId"]]
        candidates = [(p,h) for p,h in report["evidence"].items()
                      if h == check["sha256"] and (p == check["sample"] or p.endswith("/"+check["sample"]))]
        require(len(candidates) == 1, "Restore the exact independent measurement identifying the miss.")
        name, sha = candidates[0]
        note = dict(type="missed-issue",id="miss-"+digest([report["candidate"],key])[:24],atRevision=state["revision"],
                    row=d["rowId"],cause=reason["whyMissed"] + " " + reason["cause"],scope=reason["scope"],
                    check=reason["regression"],evidence=dict(path=name,sha256=sha))
        visual_records.append(root,state,note)
        guided.record(state,note)
    state["independentReview"].update(returnOutcome=outcome, returnAnalysis=receipt(root,event["analysis"]))
    guided.reopen_report(state)
    state["correctionIds"] = sorted(set(matches.values()))
    guided.record(state,dict(type="independent-correction-scope",ids=state["correctionIds"],candidate=report["candidate"]))


def recover_review(root, state):
    """Reopen only stale independent evidence while keeping valid local acceptance."""
    session = state["independentReview"]
    try:
        audit, seed, source, _ = binding(root,state)
    except (ValueError,OSError,KeyError,TypeError,IndexError):
        return False
    try:
        if state["phase"] == 5:
            verify_completed(root,state)
        elif session.get("sealed"):
            sealed_report(root,state)
        else:
            require(digest(scope(state,audit,seed,source)) == session["scopeSha256"],
                    "The allowed scope changed. Start a fresh independent review.")
            for batch in session["batches"]:
                files_at(root,batch["files"])
    except (ValueError,OSError,KeyError,TypeError,IndexError):
        session["stale"] = True
        state.update(phase=4,step=workflow.CROSS_CHECK)
        state["crossValidation"]["status"] = "pending"
        for key in (workflow.grant_key(state),workflow.preparation_key(state),
                    "protection","protectionOffer","instructionPreview","deliveredView"):
            state.pop(key,None)
        return True
    return False


def process(root, state, event, at):
    require(workflow.version(state) == workflow.CURRENT and state["step"] == workflow.CROSS_CHECK
            and not state["operations"] and not state["stopped"], "Use the active independent review.")
    kind = event["type"]
    if kind == "independent-start":
        start(root,state,event,at)
        return
    if kind == "independent-unavailable":
        fields(event,"reason")
        reason = event["reason"]
        require(isinstance(reason,str) and 0 < len(reason.strip()) <= 400, "Explain why the independent review is unavailable.")
        session = state.get("independentReview")
        if session:
            session["unavailable"] = reason
        state["independentUnavailable"] = reason
        return
    require(state.get("independentReview"), "Assign a separate independent reviewer first.")
    session = state["independentReview"]
    if kind == "independent-batch":
        checkpoint(root,state,event,at)
        return
    if kind == "independent-seal":
        fields(event,"session")
        require(event["session"] == session["session"] and session["batches"]
                and not session.get("sealed") and not session.get("unavailable"),
                "Seal the current review's own saved observations once.")
        validate_session(state,session)
        session["sealed"] = report_for(root,state)
        event["reportSha256"] = digest(session["sealed"])
        return
    fields(event,"session sha256 analysis" if kind == "independent-return" else "session sha256")
    report = sealed_report(root,state)
    require(event["session"] == session["session"] and event["sha256"] == digest(report),
            "Use the exact sealed independent report.")
    if kind == "independent-return":
        return_for_correction(root,state,report,event)
        return
    require(kind == "independent-complete" and report["ready"],
            "Resolve all independent discrepancies and required coverage before continuing.")
    session["completion"] = dict(session=session["session"],sha256=event["sha256"])
    workflow.after_cross_validation(state)


def status(root, state):
    session = state.get("independentReview") or {}
    if not session:
        return dict(nextAction="hold" if state.get("independentUnavailable") else "start", coverage=None)
    if session.get("unavailable") or session.get("stale"):
        return dict(nextAction="hold",coverage=None,blockers=["A fresh independent review is needed."])
    if session.get("sealed"):
        report = sealed_report(root,state)
        eligible = correction_ids(state,report)
        return dict(nextAction="ready" if report["ready"] else "correct" if eligible else "hold",
                    coverage=report["coverage"],blockers=report["blockers"],
                    discrepancies=sum(d["status"] == "open" for d in report["discrepancies"]),
                    ownerAdjustment=not eligible and not report["ready"] and needs_owner_decision(report))
    for batch in session["batches"]:
        files_at(root,batch["files"])
    require(brief(root,state)["session"] == session["session"], "Restore the active independent review.")
    return dict(nextAction="reconcile" if session["batches"] else "capture", coverage=None,
                captured=len(set(session["batches"][-1]["checks"])) if session["batches"] else 0)


def export(path, examples=None):
    import guided
    import independent_review
    from guided_packages import audit_seed

    state = guided.load(path)
    root = guided.project(state,path)
    require(not state["stopped"] and state["step"] in (workflow.CROSS_CHECK,*workflow.RELEASE_STEPS),
            "Use the active measured candidate's review.")
    report = sealed_report(root,state)
    if examples:
        seed = audit_seed(root,state["approvals"]["1"])
        original = state["final"]["coverage"]["implementationVisual"]
        folder = (root / state["independentReview"]["batches"][-1]["path"]).parent
        require(examples == (folder / independent_review.REPORT).relative_to(root).as_posix(),
                "Save the examples beside the independent observations.")
        output = local(root,examples)
        html = independent_review.render(root,seed,original,report,folder=folder)
        with guided.lock(path):
            require(guided.load(path) == state, "Review changed. Recheck the independent result.")
            if output.exists():
                require(audit_capture.evidence_path(root,examples).read_bytes() == html.encode("utf-8"),
                        "Use the original independent comparison or a fresh inspection.")
            else:
                with output.open("xb") as stream:
                    stream.write(html.encode("utf-8"))
    require(guided.load(path) == state, "Review changed during independent reconciliation.")
    return dict(report=report,sha256=digest(report))


def inspected_examples(root, state, filename):
    """Link the comparison only if it is the exact reproducible output of sealed evidence."""
    import independent_review
    from guided_packages import audit_seed
    session = state.get("independentReview") or {}
    if not session.get("sealed") or session.get("stale") or session.get("unavailable"):
        return None
    folder = (root / session["batches"][-1]["path"]).parent
    path = folder / filename
    if not path.exists():
        return None
    approved = audit_seed(root,state["approvals"]["1"])
    original = state["final"]["coverage"]["implementationVisual"]
    html = independent_review.render(root,approved,original,session["sealed"],folder=folder)
    name = path.relative_to(root).as_posix()
    require(audit_capture.evidence_path(root,name).read_bytes() == html.encode("utf-8"),
            "Restore the independent visual comparison before presenting it.")
    return path


def validate_session(state, session):
    """Validate the provenance and submission order against the trusted guided journal."""
    entries = [(r["revision"],r["event"]) for r in state["journal"] if r["event"]["type"] in EVENTS]
    starts = [(n,e) for n,e in entries if e["type"] == "independent-start" and e["session"] == session["session"]]
    require(len(starts) == 1 and all(session[k] == v for k,v in starts[0][1].items() if k not in COMMON),
            "Restore the coordinator's separate reviewer assignment.")
    ordered = [e for n,e in entries if n > starts[0][0]]
    require(all(e["type"] != "independent-start" for e in ordered), "Use the current independent reviewer session.")
    seal = next((i for i,e in enumerate(ordered) if e["type"]=="independent-seal"),len(ordered))
    observed = list(dict.fromkeys((e["path"],e.get("observationSha256")) for e in ordered[:seal]
                                 if e["type"]=="independent-batch"))
    require(observed == [(b["path"],b["sha256"]) for b in session["batches"]]
            and all(digest({k:v for k,v in b.items() if k != "sha256"}) == b["sha256"] for b in session["batches"])
            and not any(e["type"]=="independent-batch" for e in ordered[seal:]),
            "Restore the saved observation checkpoints in order.")
    return ordered


def sealed_report(root, state):
    session = state["independentReview"]
    require(session.get("sealed") and not session.get("unavailable") and not session.get("stale"),
            "Seal the independent review first.")
    events = validate_session(state,session)
    require(sum(e["type"] == "independent-seal" and e["session"] == session["session"]
                and e.get("reportSha256") == digest(session["sealed"]) for e in events) == 1,
            "Restore the exact independent seal event.")
    report = report_for(root,state)
    require(digest(report) == digest(session["sealed"]), "Independent reconciliation changed. Review the new evidence.")
    return report


def verify_completed(root, state):
    """Release checks replay evidence instead of trusting a reported status."""
    session = state.get("independentReview") or {}
    require(state.get("crossValidation",{}).get("status") == "complete"
            and session.get("candidate") == state["crossValidation"]["candidate"],
            "Complete the independent visual review of this accepted candidate.")
    report = sealed_report(root,state)
    completion = dict(session=session["session"], sha256=digest(report))
    events = validate_session(state,session)
    after_seal = events[next(i for i,e in enumerate(events) if e["type"] == "independent-seal") + 1:]
    require(report["ready"] and session.get("completion") == completion
            and sum(e["type"] == "independent-complete" and e["session"] == session["session"]
                    and e["sha256"] == completion["sha256"] for e in after_seal) == 1,
            "Resolve the independent visual evidence before entering Release and Protect.")
    return report
