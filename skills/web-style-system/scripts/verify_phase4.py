"""Connect release handoffs to Verify. Keep legacy filenames and projection keys stable."""
from datetime import datetime
import json
import subprocess

import owner_workflow
import phase3_review
import phase4_review
import phase4_protection
import final_results
from verify_hooks import now
from verify_metrics import safe, summarize
from verify_state import PRIVATE, digest, file_hash, load, local, lock, read_json, require, save, storage

INDEX = "phase4.json"
PUBLISHED = "phase4-published.json"
PAGE = "dashboard.html"
SUMMARY = "dashboard-summary.v3.json"
LINK = f"[Open design dashboard]({PRIVATE}/{PAGE})"
ERRORS = (OSError, ValueError, KeyError, AttributeError, TypeError, IndexError,
          ImportError, RuntimeError, subprocess.SubprocessError)
UNAVAILABLE = dict(available=False, reason="Check private dashboard storage and Verify settings. Refresh without repeating delivery.")


def identity(state):
    if owner_workflow.version(state) == owner_workflow.CURRENT:
        started = (state["tracking"].get("starts") or {}).get("1")
        if not started:
            started = next((row.get("at") for row in state["journal"] if row.get("at")),None)
        return digest([owner_workflow.CURRENT,state["root"],state["owner"],started])
    report = state["final"]
    desc = report["descriptor"]
    fields = [state["approvals"]["1"]["bundle"]["version"], report["sourceSha256"],
              desc["environment"], desc.get("reviewUrl"), desc["releaseScope"], state["approvals"]["2"]["ids"]]
    return digest(fields)


def checkpoint(state):
    # Display acknowledgements and steering notes do not change the observed result.
    fields = [phase3_review.candidate(state), state.get("releaseReport"), state.get("protection"),
              state.get(owner_workflow.grant_key(state))]
    if owner_workflow.version(state) == owner_workflow.CURRENT:
        fields.extend([state.get("crossValidation"), state.get("handoffContext"),
                       state.get("independentReview"), state.get("independentUnavailable"),
                       state.get("phase"), state.get("step"), state.get("initial"), state.get("stopped"),
                       state.get("operations"), state.get("auditReview"), state.get("decisions"),
                       state.get("discovery"), state.get("acceptedImplementation"), state.get("previousReports"),
                       state.get(owner_workflow.preparation_key(state)), state.get("instructionPreview")])
    if state.get("tracking"):
        fields.append(state["tracking"])
    return digest(fields)


def read_index(home):
    index = load(local(home, INDEX, must_exist=True))
    require(index["schema"] == "design-history/1" and index["root"] == digest(str(home.parents[2]))
            and index["active"] in index["sets"], "Review the original design history in this working copy.")
    return index


def registered(root, state):
    try:
        return read_index(local(root,PRIVATE))["active"] == identity(state)
    except ERRORS:
        return False


def refresh(path, state, root):
    """Register a set once, then rebuild with the same lock and receipts as an edit."""
    import guided
    from verify_dashboard import render
    v12 = owner_workflow.version(state) == owner_workflow.CURRENT
    if not v12:
        owner_workflow.require_release(state, root=root)
    else:
        try:
            owner_workflow.validate(state)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(owner_workflow.HOLD) from error
    require(path.absolute().is_relative_to(root) and path.resolve() == path.absolute(),
            "Keep the guided record inside the project.")
    relative = path.absolute().relative_to(root).as_posix()
    home = storage(root)
    with lock(home, wait=1):
        source = local(root, relative, must_exist=True)
        require(guided.load(source) == state and guided.project(state,source) == root
                and (v12 or not state["stopped"] and not state["operations"]
                     and state["step"] in ("deployment-question", "release-recorded") and phase3_review.accepted(state)),
                "Refresh the current review in its original project.")
        index_file = local(home, INDEX)
        if index_file.exists():
            index = read_index(home)
        else:
            require(not local(home, PUBLISHED).exists(), "Restore the original dashboard history.")
            index = dict(schema="design-history/1", root=digest(str(root)), startedAt=now(), sets={})
        key = identity(state)
        record = index["sets"].setdefault(key, dict(firstSeen=now()))
        record.update(checkpoint=relative, result=checkpoint(state))
        index["active"] = key
        save(index_file, index)
        current = delivery(root,state) if not v12 or owner_workflow.release_ready(state,root=root) else {}
        if v12:
            import owner_results
            projected, sealed = owner_results.projection(root,source,state,current)
            if sealed is not None:
                try:
                    final_results.publish_visual(home,state,projected,sealed,current)
                except final_results.ERRORS:
                    pass
        if state["step"] == "release-recorded" and (not v12 or projected["release"]["eligible"]):
            if current.get("result","unverified") != "unverified" or current.get("receiptVerified"):
                # Keep the release receipt independent of optional PDF tools and the dashboard.
                final_results.publish(home, state, record["result"], current, phase4_protection.public_status(root,state),
                                      owner_review=projected if v12 else None)
        if local(home, "config.json").exists() and (not v12 or not state["stopped"]):
            from verify import inventory
            inventory(root, home, load(local(home, "config.json")), "audit", observe=True)
        render(home, quick_scope="guided")
    return available(root, state)


def published(home, data):
    if "phase4" not in data:
        return
    page = local(home, PAGE)
    summary = local(home, SUMMARY)
    body = json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    require(json.loads(summary.read_bytes()) == json.loads(body) and
            ('id="snapshot">' + body + '</script>').encode() in page.read_bytes(),
            "Dashboard and summary disagree.")
    save(local(home, PUBLISHED), dict(index=file_hash(local(home, INDEX)), html=file_hash(page), json=file_hash(summary)))


def available(root, state):
    """Only advertise a matching, intact local pair for this exact result."""
    try:
        if owner_workflow.version(state) == owner_workflow.LEGACY:
            owner_workflow.require_release(state, root=root)
        home = local(root, PRIVATE)
        receipt = load(local(home, PUBLISHED))
        index = read_index(home)
        key = identity(state)
        if (index["active"] == key and index["sets"][key]["result"] == checkpoint(state)
                and receipt["index"] == file_hash(local(home, INDEX))
                and receipt["html"] == file_hash(local(home, PAGE))
                and receipt["json"] == file_hash(local(home, SUMMARY))):
            if owner_workflow.version(state) == owner_workflow.CURRENT:
                import guided
                import independent_cycle
                source = local(root,index["sets"][key]["checkpoint"],must_exist=True)
                require(checkpoint(guided.load(source)) == checkpoint(state),"Review changed during refresh.")
                saved = read_json(local(home,SUMMARY))
                report = saved.get("ownerReview",{})
                require(report.get("workflowVersion")==12,"Restore the local owner view.")
                if any(p.get("milestones") for p in report["milestones"]) and not state["stopped"]:
                    for approval in state["approvals"].values():
                        guided.verify_frozen(root,approval)
                    package = state.get("final") or state.get("initial")
                    if package:
                        guided.verify_evidence(root,package)
                sealed = None
                if report.get("release",{}).get("eligible"):
                    owner_workflow.require_release(state,root=root)
                    sealed = independent_cycle.verify_completed(root,state)
                    current = delivery(root,state)
                    require(current == saved["phase4"]["delivery"], "Recheck the release decision and recorded outcome.")
                elif report["independent"].get("coverage"):
                    sealed = independent_cycle.sealed_report(root,state)
                    current = {}
                if sealed:
                    expected = final_results.visual_links(home,state,report,sealed,current)
                    shown = {k:v for k,v in report["links"].items() if k in final_results.VISUALS}
                    require(shown.items() <= expected.items(),"Restore the current visual report.")
            return dict(available=True, path=PRIVATE + "/" + PAGE)
    except ERRORS:
        pass
    return UNAVAILABLE.copy()


def empty(home):
    """Start with no measurements. Never replace a broken or lost Verify setup with empty results."""
    read_index(home)
    require(not any(local(home, name).exists() for name in ("state.json", "edits", "runs", "results")),
            "Restore the original Verify configuration before rebuilding history.")
    return summarize(dict(schema="dashboard/3", updated=now(), rows=[], pages=[], gaps=[], warnings=[],
                          fictional=False, revision=None, freshness="No page measurements",
                          basis="No Verify plan. Page checks need an approved plan and current evidence."))


def delivery(root, state):
    import guided
    owner_workflow.require_release(state, root=root)
    result = dict(result="unverified", approvedChanges=len(state["approvals"]["2"]["ids"]),
                  available=None, open=None, ownerPending=None, customer="unknown")
    try:
        require(phase3_review.accepted(state), "The accepted version changed.")
        for approval in state["approvals"].values():
            guided.verify_frozen(root, approval)
        guided.verify_evidence(root, state["final"])
        if state["step"] == "deployment-question":
            grant = state.get(owner_workflow.grant_key(state))
            preparation = state.get(owner_workflow.preparation_key(state))
            if grant or preparation and owner_workflow.version(state) == owner_workflow.CURRENT:
                body, request = phase3_review.handoff(state, root=root)
                phase3_review.verify_permission(state, guided.delivery_id(state, body), request,
                                                preparation=not grant)
            if grant:
                require(phase3_review.release_allowed(state, root=root),
                        "Confirm the release scope before reporting authorization.")
                return dict(result, result="authorized")
            if owner_workflow.version(state) == owner_workflow.CURRENT and not preparation:
                return dict(result, result="waiting")
            return dict(result, result="prepared")
        receipt = state["releaseReport"]
        require(state["step"] == "release-recorded" and
                file_hash(local(root, receipt["path"], must_exist=True)) == receipt["sha256"],
                "Check the original handoff.")
        if owner_workflow.version(state) == owner_workflow.CURRENT:
            phase4_review.verify_recorded_result(root,state)
        if receipt["outcome"] in phase4_review.OTHER:
            return dict(result, result=receipt["outcome"])
        if not receipt.get("verification"):
            phase4_review.verify_recorded_permission(root,state)
            return dict(result, receiptVerified=True)
        if receipt.get("verification"):
            checks = phase4_review.observations(root, state)
            customer = checks.get("customerSite","unknown")
            visible = all(checks.get(k) == "passed" for k in phase4_review.BASE)
            outstanding = sum(v not in ("passed","unchanged") for v in checks.values())
            outcome = "alert" if customer == "changed" else "pending" if outstanding else "verified"
            return dict(result, result=outcome, available=visible, open=outstanding, customer=customer,
                        ownerPending="ownerReview" in checks and checks["ownerReview"] != "passed")
    except ERRORS:
        pass
    return result


def executive(edits, data):
    """Count only complete comparisons. A receipt alone proves delivery, not coverage."""
    def complete(row):
        review = row.get("objectReview")
        if review is not None and (review.get("scopeKnown") is not True or
                (review.get("open") and not any(c["status"] == "Adjust" for c in row["checks"]))):
            return False
        return (row.get("origin") in ("manual","Stop","watch","PostToolUse")
                and row.get("outcome") in ("Verified","Needs adjustment")
                and not row.get("scopeUnknown") and not row.get("inventoryUnknown")
                and row["checks"] and all(c.get("measured") and c.get("current") and c.get("reference")
                                          and c["status"] in ("Match","Adjust") for c in row["checks"]))
    checked = [r for r in edits if complete(r)]
    automatic = [r for r in checked if r["origin"] != "manual"]
    checks = [c for r in checked for c in r["checks"]]
    def rate(n, total):
        return round(100*n/total, 1) if total and not data["warnings"] else None
    # Compare measured end-to-end observations only. File timestamps yield estimates.
    times = sorted(r["receipt"] for r in automatic if r.get("kind") == "one page"
                   and len(r["affected"]) == 1 and not r.get("estimated")
                   and r.get("receipt") is not None and not data.get("fictional"))
    n = len(times)
    med = p95 = None
    if n and not data["warnings"]:
        med = round((times[(n-1)//2]+times[n//2])/2, 2)
        p95 = times[(95*n-1)//100]
    fixes = data.get("corrections", {})
    verified = rollbacks = restored = None
    if fixes.get("status") == "Current":
        scope = {r["id"] for r in edits}
        events = [e for e in fixes["events"] if e["edit"] in scope]
        verified = sum(bool(e.get("credited")) for e in events)
        attempts = [e for e in events if e["status"] == "rolledBack"]
        rollbacks = len(attempts)
        restored = sum(e.get("evidenceGap") is False for e in attempts)
    return dict(checked=len(checked), coverage=rate(len(checked),len(edits)),
                autoChecked=len(automatic), automaticCoverage=rate(len(automatic),len(edits)),
                compliance=rate(sum(c["status"]=="Match" for c in checks),len(checks)),
                samples=n, medianMs=med, p95Ms=p95, verifiedFixes=verified, rollbacks=rollbacks, restored=restored)


def activity(home, instructions, data):
    import verify_protection
    result = verify_protection.manual()
    if instructions.get("verifyOff"):
        return dict(result,status="Disabled",action="Project instructions turn off automatic checks.")
    if local(home, "config.json").is_file():
        try:
            import verify
            result = verify.status(home.parents[2], home, load(local(home, "config.json")))["protection"]
        except ERRORS:
            return dict(result,status="Attention required",action="Review the local adapter and its saved evidence.")
    if result["status"] != "Disabled":
        if instructions["status"] in ("changed","unknown","review"):
            return dict(result,status="Attention required",action="Review the project instructions before the next edit.")
        if data["warnings"] or data["gaps"]:
            return dict(result,status="Attention required",action="Review the missing evidence and page coverage.")
    return result


def object_status(review, stale):
    if not stale:
        return review
    return dict(total=review["total"], verified=0, open=review["total"],
                buttons=review["buttons"], buttonsVerified=0, buttonsOpen=review["buttons"],
                kept=review["kept"], exceptions=review["exceptions"], scopeKnown=False, examples=[])


def object_snapshot(review, worksheet_hash, rows, data, stale, first_seen):
    """Use the latest measurement in this set, including retries. Never reuse an earlier pass."""
    last = next((row for row in reversed(rows) if not row.get("reused")), None)
    if last and datetime.fromisoformat(last["at"]) >= datetime.fromisoformat(first_seen):
        actual = last.get("objectReview") or {}
        if (worksheet_hash and actual.get("worksheetSha256") == worksheet_hash
                and data.get("freshness") == "Current at refresh" and last.get("source")
                and last["source"] == data.get("revision")
                and not last.get("inventoryUnknown") and not last.get("scopeUnknown")):
            edit = last.get("eligible", True)
            return dict(actual, latestEdit=edit, latestRecheck=not edit, full=bool(last.get("full")),
                        observationId=last.get("id"))
        stale = True
    return object_status(review, stale or data.get("freshness") not in ("Current at refresh", "No page measurements"))


def snapshot(home, data):
    import guided
    index = read_index(home)
    entry = index["sets"][index["active"]]
    root = home.parents[2]
    current = dict(result="unverified", approvedChanges=None, available=None, open=None,
                   ownerPending=None, customer="unknown")
    protection = dict(status="unknown")
    report = None
    review = None
    worksheet_hash = None
    objects = {}
    try:
        path = local(root, entry["checkpoint"], must_exist=True)
        state = guided.load(path)
        require(guided.project(state,path) == root and identity(state) == index["active"],
                "The monitored review has changed.")
        if owner_workflow.version(state) == owner_workflow.CURRENT:
            import owner_results
            eligible = owner_workflow.release_ready(state,root=root)
            if eligible:
                current = delivery(root,state)
                protection = phase4_protection.public_status(root,state)
            owner, sealed = owner_results.projection(root,path,state,current if eligible else {})
            owner["links"] = final_results.visual_links(home,state,owner,sealed,current) if sealed else {}
            if sealed and len(owner["links"]) < len(final_results.VISUALS):
                owner["independent"]["limits"].append("An illustrated report needs a local refresh.")
            if owner["release"]["eligible"] and state["step"]=="release-recorded" and (
                    current["result"] != "unverified" or current.get("receiptVerified")):
                report = final_results.projection(home,checkpoint(state))
                if report:
                    owner["links"].update({k:report[k] for k in ("overviewPdf","detailPdf")})
            objects.update(ownerReview=owner,workflowVersion=12,releasePhase=5)
            if not owner["release"]["eligible"]:
                current = dict(result="unverified",approvedChanges=None,available=None,open=None,
                               ownerPending=None,customer="unknown")
                protection = dict(status="unknown")
        else:
            require(checkpoint(state) == entry["result"], "The monitored change set has changed.")
        owner_workflow.require_release(state, root=root)
        if "ownerReview" in objects:
            require(objects["ownerReview"]["release"]["eligible"], "Refresh the open review checks.")
        version = owner_workflow.version(state)
        if version == owner_workflow.CURRENT:
            objects.update(workflowVersion=version, releasePhase=owner_workflow.release_phase(state))
        review = state["final"]["coverage"].get("objectReview")
        if review is not None:
            original = guided.verify_frozen(root, state["approvals"]["1"])
            worksheet_hash = original["artifacts"]["objectWorksheet"]["sha256"]
        current = delivery(root, state)
        protection = phase4_protection.public_status(root, state)
        if state["step"] == "release-recorded" and (current["result"] != "unverified" or current.get("receiptVerified")):
            report = final_results.projection(home, entry["result"])
    except ERRORS:
        pass
    since = datetime.fromisoformat(index["startedAt"])
    rows = [r for r in data["rows"] if datetime.fromisoformat(r["at"]) >= since]
    edits = [r for r in rows if r.get("eligible") and not r.get("reused")]
    checks = [c for r in edits for c in r["checks"]]
    recorded = sum(bool(r.get("origin")) for r in edits)
    row_ids = {row["id"] for row in rows}
    history = [e["type"] for issue in data["issues"] for e in issue["events"]
               if e["id"] in row_ids]
    outputs = []
    if local(home, "output-reviews").exists():
        from verify_review import surface_summary
        outputs = [r for r in surface_summary(home) if r["at"] is None or datetime.fromisoformat(r["at"]) >= since]
    metrics = executive(edits, data)
    if report:
        objects["finalResults"] = report
    if review is not None:
        objects["objectReview"] = object_snapshot(review, worksheet_hash, rows, data,
                                                   current["result"] == "unverified", entry["firstSeen"])
    return safe(dict(protection=activity(home, protection, data), metrics=metrics,
                     **objects,
                     startedAt=index["startedAt"], sets=len(index["sets"]), delivery=current,
                     configured=local(home,"config.json").is_file(), instructions=protection,
                     edits=len(edits), affected=len({key for row in edits for key in row["affected"]}),
                     manual=sum(r.get("origin") == "manual" for r in edits),
                     automatic=sum(r.get("origin") in ("watch","Stop","PostToolUse") for r in edits),
                     coverage=metrics["coverage"],
                     recorded=recorded, shared=sum(len(r["affected"]) > 1 for r in edits),
                     matched=sum(c["status"] == "Match" for c in checks),
                     differences=sum(c["status"] == "Adjust" for c in checks),
                     unverified=sum(c["status"] not in ("Match","Adjust") for c in checks),
                     corrected=history.count("Fixed"), returned=history.count("Returned"), outputs=outputs))
