"""Verify private destination observations and describe only what the owner can see."""

import re
import owner_workflow as workflow
from audit_capture import evidence_path

from implementation_evidence import checked_file, require
from phase3_review import candidate, handoff, name, phase5_completion_revision, phase5_events, prompt, release_allowed, verify_permission
from verify_state import digest
from worksheet_io import file_hash, read_json, safe_local_path, scan_private

BASE = {"availability", "identity"}
OWNER_REVIEW_REPLY = "I tried the approved changes in the test copy. They look and work as expected."
LABEL = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
ADDRESS = re.compile(rf"https://(?:{LABEL}\.)+[A-Za-z]{{2,63}}(?:/[A-Za-z0-9._~-]*)*")
UNKNOWN = ("**I cannot confirm that your updates are available.**\n\n"
           "I need to check the application and confirm that it shows the changes you approved. "
           "You don’t need to do anything right now.")
OTHER = {
    "not authorized": ("**Your updates are on hold.**\n\n"
                       "I kept your changes in the working copy. You did not give permission to share them. "
                       "You don’t need to do anything unless you want to share them later."),
    "simulated": ("**This was a practice run.**\n\n"
                  "I walked through the steps without putting updates on your website. "
                  "Your application is unchanged."),
    "blocked": ("**I could not finish the update.**\n\n"
                "I cannot confirm that the changes are available. I need to check what stopped the update first. "
                "You don’t need to do anything right now."),
}


def validate_plan(descriptor):
    """Bind a public, owner-safe address and all required checks before acceptance."""
    if not ({"reviewUrl", "requiredReviewChecks"} & descriptor.keys()):
        return  # Earlier packages can still be reviewed and accepted.
    url = descriptor.get("reviewUrl")
    require(isinstance(url, str) and len(url) <= 1024 and ADDRESS.fullmatch(url)
            and not {".", ".."}.intersection(url.split("/")) and "//" not in url[8:],
            "Use the exact approved HTTPS address without credentials, redirects, queries or fragments.")
    ids = descriptor.get("requiredReviewChecks")
    require(isinstance(ids, list) and all(isinstance(k, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9-]{0,63}", k)
            for k in ids) and len(set(ids)) == len(ids), "List the required destination checks once.")


def verify_recorded_permission(root, state):
    """Check delivery authorization from the journal after the owner sees the result."""
    if (workflow.version(state) != workflow.CURRENT or state["step"] != "release-recorded"
            or state["releaseReport"]["outcome"] != "delivered"):
        return
    from guided import delivery_id
    receipt = state["releaseReport"]
    earlier = dict(state,step="deployment-question")
    require(release_allowed(earlier,root=root), "Recheck the authorized destination.")
    body, request = handoff(earlier,root=root)
    view = delivery_id(earlier,body)
    events = [event for event in phase5_events(state,view,"release-report")
              if event.get("path") == receipt["path"] and event.get("outcome") == "delivered"]
    require(len(events) == 1, "Restore the original authorized release record.")
    event = events[0]
    if state.get(workflow.grant_key(state)):
        verify_permission(state,view,request,archived=True)
        require(not {"reply","messageRef"}.intersection(event), "Use the original separate release decision.")
    else:
        ref = event.get("messageRef")
        require(isinstance(ref,str) and ref.strip() and str(event.get("reply","")).strip() == request,
                "Restore the owner's separate release authorization.")


def release_file(root, state, name, suffix):
    """Read only project-contained, unlinked current evidence for V12."""
    if workflow.version(state) == workflow.LEGACY:
        return safe_local_path(root,name,{suffix})
    path = evidence_path(root,name)
    require(path.suffix.lower() == suffix, "Use the original private release artifact.")
    return path


def verify_recorded_result(root, state):
    """Bind archived outcomes and destination observations to their recorded revisions."""
    if workflow.version(state) == workflow.LEGACY or state["step"] != "release-recorded":
        return
    receipt = state["releaseReport"]
    completed = phase5_completion_revision(state)
    history = [row["event"] for row in state["journal"] if row["phase"] == 5 and row["revision"] > completed
               and row["event"]["type"] in ("release-report","release-checks")]
    require(history and history[0]["type"] == "release-report"
            and all(row["type"] == "release-checks" for row in history[1:])
            and all(history[0].get(key) == receipt[key] for key in ("path","outcome")),
            "Restore the original recorded release outcome.")
    pdf = release_file(root,state,receipt["path"],".pdf")
    require(file_hash(pdf) == receipt["sha256"] == history[0].get("reportSha256",receipt["sha256"]),
            "Restore the saved release report.")
    if "verificationReceipt" in history[-1]:
        require(receipt.get("verification") == history[-1]["verificationReceipt"],
                "Restore the recorded destination observations.")
    if all("verificationReceipt" in event for event in history):
        previous = [event["verificationReceipt"] for event in history[:-1] if event["verificationReceipt"]]
        require(receipt.get("previous",[]) == previous, "Preserve the earlier destination receipts.")
    verify_recorded_permission(root,state)


def destination_file(root, state, receipt):
    if workflow.version(state) == workflow.LEGACY:
        return checked_file(root,receipt)
    path = evidence_path(root,receipt["path"])
    require(file_hash(path) == receipt["sha256"], "Use the original unlinked observation.")
    return path


def owner_review_open(checks):
    return BASE <= checks.keys() and checks.get("ownerReview") == "pending" and all(
        status in ("passed","unchanged") for key,status in checks.items() if key != "ownerReview")


def owner_review_scope(state, verification):
    receipt = state["releaseReport"]
    return digest([candidate(state),receipt["path"],receipt["sha256"],verification])


def owner_review_shown(state, scope, view, *, before=None):
    completed = phase5_completion_revision(state)
    return any(row["phase"] == 5 and row["revision"] > completed
               and (before is None or row["revision"] < before)
               and row["event"].get("type") == "owner-view"
               and row["event"].get("view") == "release-recorded"
               and row["event"].get("digest") == view
               and row["event"].get("ownerReviewScope") == scope for row in state["journal"])


def owner_review_accepted(state):
    receipt = state["releaseReport"]
    prior = receipt.get("previous",[])
    if not prior:
        return False
    scope = owner_review_scope(state,prior[-1])
    completed = phase5_completion_revision(state)
    decisions = [row for row in state["journal"] if row["phase"] == 5 and row["revision"] > completed
                 and row["event"].get("type") == "release-checks"]
    if not decisions:
        return False
    last = decisions[-1]
    event = last["event"]
    reference = event.get("messageRef")
    return (event.get("reply") == OWNER_REVIEW_REPLY and isinstance(reference,str) and bool(reference.strip())
            and event.get("verificationReceipt") == receipt.get("verification")
            and event.get("ownerReviewScope") == scope
            and sum(row["event"].get("messageRef") == reference for row in state["journal"]) == 1
            and owner_review_shown(state,scope,event.get("ownerReviewView"),before=last["revision"]))


def observations(root, state):
    verify_recorded_result(root,state)
    checks = _read_observations(root,state)
    if (workflow.version(state) == workflow.CURRENT and checks.get("ownerReview") == "passed"
            and not owner_review_accepted(state)):
        checks["ownerReview"] = "pending"
    return checks


def _read_observations(root, state):
    report = state["final"]
    desc = report["descriptor"]
    receipt = state["releaseReport"]
    validate_plan(desc)
    require(receipt["outcome"] == "delivered" and release_allowed(state, root=root) and desc.get("reviewUrl"),
            "Only check a previously authorized destination for the exact approved result.")
    record = read_json(destination_file(root,state,receipt["verification"]))
    scan_private(record)
    expected = dict(version=report["version"], sourceSha256=report["sourceSha256"],
                    environment=desc["environment"], releaseScope=desc["releaseScope"],
                    url=desc["reviewUrl"], reportSha256=receipt["sha256"])
    require(isinstance(record, dict) and set(record) == set(expected) | {"checks"}
            and all(record[k] == v for k, v in expected.items()) and isinstance(record["checks"], dict),
            "Match the approved result, scope, destination and release report.")
    if workflow.version(state) == workflow.CURRENT and "ownerReview" in record["checks"]:
        require("ownerReview" in desc["requiredReviewChecks"], "Use the owner review only when it was required.")
    results = {}
    for key, file in record["checks"].items():
        require(re.fullmatch(r"[A-Za-z][A-Za-z0-9-]{0,63}", key)
                and isinstance(file, dict) and set(file) == {"path","sha256"}, "Supply named check receipts.")
        row = read_json(destination_file(root,state,file))
        scan_private(row)
        statuses = ("unchanged","changed") if key == "customerSite" else ("passed","failed")
        require(isinstance(row, dict) and row.get("id") == key and row.get("url") == expected["url"]
                and row.get("sourceSha256") == expected["sourceSha256"]
                and row.get("status") in statuses + ("blocked","pending","skipped"),
                "Each observation must match its check, address and tested source.")
        if row["status"] in statuses:
            evidence = row.get("evidence")
            require(isinstance(evidence, dict) and set(evidence) == {"path","sha256"}
                    and destination_file(root,state,evidence).stat().st_size > 0,
                    "Attach the original output for each observed check.")
        if row["status"] == "passed" and key == "availability":
            require(row.get("observedUrl") == expected["url"], "Verify the final address after navigation.")
        if row["status"] == "passed" and key == "identity":
            require(row.get("observedSourceSha256") == expected["sourceSha256"],
                    "The observed application must match the approved source.")
        results[key] = row["status"]
    # A missing or additional unsuccessful check must not disappear from the decision.
    for key in BASE.union(desc["requiredReviewChecks"]):
        results.setdefault(key, "pending")
    return results


def attach(root, state, path):
    workflow.require_release(state, root=root)
    verify_recorded_result(root,state)
    receipt = state["releaseReport"]
    file = release_file(root,state,path,".json")
    reference = dict(path=path, sha256=file_hash(file))
    results = _read_observations(root,dict(state,releaseReport=dict(receipt,verification=reference)))
    receipt["verification"] = reference
    return results


def changes(state):
    labels = list(dict.fromkeys(name(state, key) for key in state["approvals"]["2"]["ids"]))
    if any(label == "the approved style" or re.search(
            r"\b(?:branch|commit|deploy\w*|release|merge|qa|sha256|[a-f0-9]{7,64})\b", label, re.I)
            for label in labels):
        return "Your approved design changes"
    return ", ".join(labels[:3]) + (" and the other approved items" if len(labels) > 3 else "")


def outcome(root, state, *, next_step=None):
    workflow.require_release(state, root=root)
    receipt = state["releaseReport"]
    if receipt["outcome"] in OTHER:
        verify_recorded_result(root,state)
        return False, OTHER[receipt["outcome"]]
    if not receipt.get("verification"):
        verify_recorded_result(root,state)
        return False, UNKNOWN
    results = observations(root, state)
    desc = state["final"]["descriptor"]
    destination = "preview" if re.search(r"\bpreview\b", desc["environment"], re.I) else "test copy"
    link = f"[Open your updated application]({desc['reviewUrl']})"
    visible = all(results[k] == "passed" for k in BASE)
    open_checks = {k for k, result in results.items() if result not in ("passed", "unchanged")}
    if next_step is not None:
        if results.get("customerSite") == "changed":
            next_step["action"] = "customer-alert"
        elif open_checks == {"ownerReview"} and results["ownerReview"] == "pending" and visible:
            next_step["action"] = "owner-review"
        elif open_checks:
            next_step["action"] = "release-checks"
    if results.get("customerSite") == "changed":
        return False, ("**Your live customer website changed unexpectedly.**\n\n"
                       "Please check your customer website now. I’ve put further changes on hold.")
    if not visible:
        return False, UNKNOWN
    if open_checks == {"ownerReview"} and results["ownerReview"] == "pending":
        body = (f"**Your {destination} shows the changes. I still need your review.**\n\n{link}\n\n"
                       "Please try your usual tasks and tell me if everything looks right. "
                       "If something looks wrong, send me a screenshot and describe the change you want.")
        if workflow.version(state) == workflow.CURRENT:
            body += prompt(OWNER_REVIEW_REPLY)
        return False, body
    if open_checks:
        problem = any(results[k] == "failed" for k in open_checks)
        area = "the layout on a phone" if "mobile" in open_checks else "the updated application"
        detail = ("I found a problem with " if problem else "I still need to check ") + area + "."
        return False, (f"**Your {destination} shows the updates. Some checks are unfinished.**\n\n{link}\n\n"
                       f"{detail} You don’t need to do anything right now.")
    lines = ["✅ Your updates are ready!", "",
             f"You can now review all the approved changes in your {destination}.",
             "", "**What changed** — " + changes(state),
             "", link, "", "**What to check**", "", "- Buttons and colors", "- Text size and spacing",
             "- Navigation and page controls", "- How pages look on your phone and computer",
             "", "**What’s next?**", "", "Use your application as usual. "
             "If something looks wrong, send me a screenshot and tell me what you’d like changed.",
             "", "If everything looks good, you’re done!"]
    if results.get("customerSite") == "unchanged":
        lines.extend(["", "Your live customer website has not been changed."])
    return True, "\n".join(lines)
