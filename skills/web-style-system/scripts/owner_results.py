"""Project current V12 evidence into the owner dashboard and private visual reports."""
from datetime import datetime, timezone
import re

import independent_cycle
import owner_workflow as workflow
import phase3_review
import results_tracking
from phase2_review import plain
from verify_metrics import safe
from verify_state import require

AXES = ("pages","views","states","objects","relationships","measurements")
HOLD = "Some saved evidence needs a fresh check."
OUTCOME = {
    "prepared":"Local preparation recorded.", "authorized":"Owner authorized the test destination.",
    "verified":"Required destination checks passed.", "pending":"Destination checks remain open.",
    "unverified":"Delivery could not be confirmed.", "alert":"An unexpected live-site change is on hold.",
    "simulated":"Simulated – no delivery.", "blocked":"Delivery blocked.",
    "not authorized":"Changes stayed local.",
}
FINDINGS = {
    "incorrect-original-pass":"Difference missed earlier",
    "confirmed-difference":"Confirmed difference",
    "conflicting-measurements":"Measurements disagree",
    "coverage-gap":"Coverage gap",
    "missing-standard":"Approved measurement missing",
    "newly-checked":"Newly checked",
    "approved-variation":"Approved variation",
    "inventory-disagreement":"Object inventory changed",
    "independent-observation":"Independent observation",
}
OPEN = {"verified":"Verified","unverified":"Still open","failed":"Needs another check",
        "regression":"Regression","unapproved change":"Unapproved change"}
ERRORS = (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, RuntimeError, ImportError)


def coverage(report):
    """An absent denominator stays absent, even when part of a view was inspected."""
    counts = {}
    for axis in AXES:
        raw = report.get("coverage",{}).get(axis)
        if not raw:
            continue
        checked, total = raw["checked"], raw["total"]
        require(type(checked) is int and 0 <= checked <= 2**53-1
                and (total is None or type(total) is int and checked <= total <= 2**53-1),
                "Restore the measured coverage counts.")
        counts[axis] = dict(checked=checked,total=total)
    return counts


def section(report, *, independent=False, stale=False):
    if not report:
        return dict(coverage={},findings=[],limits=[HOLD] if stale else [],
                    status="Evidence open" if stale else "Pending")
    labels = {row["rowId"]:plain(row.get("label"),"Visual object",80) for row in report.get("results",[])}
    rows = report.get("discrepancies" if independent else "changes",[])
    messages = FINDINGS if independent else OPEN
    findings = [dict(label=labels.get(row.get("rowId"),"View or visual object"),
                     note=messages.get(row.get("kind" if independent else "status"),"Still open"))
                for row in rows if independent or row.get("status") != "unchanged"]
    # The technical result retains each occurrence, including records beyond the short owner summary.
    limits = []
    if len(findings) > 12:
        limits.append(f"See the private comparison for all {len(findings)} observations.")
    if report.get("blockers"):
        limits.append("Some differences or required checks remain open.")
    if report.get("limits") or report.get("complete") is False:
        limits.append("Some coverage is incomplete.")
    return dict(coverage=coverage(report),findings=findings[:12],limits=limits,
                status="Complete" if report.get("complete") and report.get("ready") else "Open checks")


def owner_next(state, view):
    """Show the controller's current step without writing a handoff or recording a decision."""
    import owner_flow

    if view.get("evidenceIssue"):
        return dict(text="Restore the current evidence and refresh this review.",
                    prompt="Please check which review evidence needs to be restored.")
    if state["stopped"]:
        return dict(text="Review paused. Resume when you are ready.",prompt="Please resume this review.")
    try:
        hint = owner_flow.guide(state,view)
        text = view["nextAction"] if state["step"] == "release-recorded" else hint["nextAction"]
        if hint.get("action") == "owner" and hint.get("openDecisions"):
            text = "Review the request and decide when you are ready."
    except (KeyError,ValueError,TypeError):
        hint = {}
        text = "Open the current owner summary."
    card = view.get("continuation",{})
    short = card.get("shortReply")
    reply = view.get("ownerReply") or card.get("ownerReply") or ""
    if not short:
        prompts = re.findall(r"(?:^|\n)~~~\n([^\n]+)\n~~~",reply)
        short = prompts[0] if len(prompts) == 1 else None
    if not short and hint.get("openDecisions"):
        short = "Please show me the decision for my current review."
    action = dict(text=text)
    if short and isinstance(short,str) and len(short) <= 1100:
        try:
            safe(short)
        except ValueError:
            short = "Please show me the decision for my current review."
        action["prompt"] = short
    return action


def choices(style, project):
    details = {}
    for row in project.get("results",[]):
        if row.get("decision") in ("keep-current","retained","exception","approved-exception"):
            name = plain(row.get("label"),"Visual object",80)
            note = "Keep the existing appearance" if row["decision"] in ("keep-current","retained") else "Approved exception"
            details[name,note] = dict(label=name,note=note)
    return dict(retained=len(set(style.get("keepCurrentIds",[]))),
                exceptions=len(set(style.get("retainedExceptionIds",[]))),details=list(details.values())[:12])


def projection(root, path, state, delivery):
    """Use the saved guided view, then replay sealed observations before displaying credit."""
    import guided

    view = guided.status(path,navigation=True)
    require(guided.load(path) == state, "The owner review changed during refresh.")
    stale = bool(view.get("evidenceIssue")) or state["stopped"]
    final = state.get("final") or {}
    original = {} if stale else final.get("coverage",{}).get("implementationVisual") or {}
    sealed = None
    session = state.get("independentReview") or {}
    eligible = False
    if not stale and session.get("sealed") and not session.get("unavailable") and not session.get("stale"):
        try:
            if state["phase"] == 5:
                sealed = independent_cycle.verify_completed(root,state)
                eligible = not state["operations"]
            else:
                sealed = independent_cycle.sealed_report(root,state)
        except ERRORS:
            stale = True
            original = {}
    # An accepted candidate is meaningful at owner Phase 4 and later.
    candidate = None
    if not stale and state["phase"] >= 4 and final and phase3_review.accepted(state):
        candidate = phase3_review.candidate(state)
    permission = "none"
    outcome = delivery.get("result") if eligible else None
    delivery_eligible = eligible and phase3_review.release_allowed(state,root=root)
    if eligible:
        if outcome in ("authorized","verified","pending","alert") and outcome != "unverified":
            permission = "delivery"
        elif outcome == "prepared" and state.get(workflow.preparation_key(state)):
            permission = "preparation"
    style = state["approvals"].get("1",{})
    approved = state["approvals"].get("2",{})
    show_choices = bool(style and not stale)
    audit = {} if stale else approved.get("bundle",{}).get("coverage",{}).get("visualAudit",{})
    names = state.get("handoffContext",{})
    scope = (final.get("descriptor",{}).get("releaseScope") or approved.get("scope")
             or style.get("scope"))
    tracking = state.get("tracking",{})
    timing = results_tracking.elapsed(tracking,as_of=datetime.now(timezone.utc).isoformat())
    phases = workflow.milestones(state,HOLD if stale and not state["stopped"] else None,
                                 bool(candidate) and not stale)
    if stale:
        # Restore evidence before crediting historical phases as current.
        phases = [dict(p, status="Evidence open",milestones=0,bar="[----------]")
                  if p["milestones"] and not state["stopped"] else p for p in phases]
    if state["step"] == "release-recorded" and eligible and outcome in (
            "verified","simulated","blocked","not authorized"):
        phases[-1].update(status="complete" if outcome=="verified" else "outcome recorded",
                          milestones=2 if outcome=="verified" else 1)
    projected = dict(workflowVersion=12,phase=state["phase"],milestones=phases,
        app=plain(names.get("project"),"Design review"),
        candidate=candidate,source=final.get("sourceSha256") if candidate else None,
        scope=plain(scope,"Use the scope in the owner decision.",160) if not stale else None,
        timing=timing,
        implementation=section(original,stale=stale),
        independent=section(sealed,independent=True,stale=stale),
        choices=choices(style,sealed or original or audit) if show_choices else dict(retained=None,exceptions=None),
        release=dict(eligible=eligible,permission=permission,deliveryEligible=delivery_eligible,
                     outcome=OUTCOME.get(outcome,"Waiting for the owner’s release decision." if delivery_eligible else
                         "Local preparation is available." if eligible else "Review checks remain open.")),
        next=owner_next(state,view),observedAt=datetime.now(timezone.utc).isoformat(),
        fictional=any(b.get("coverage",{}).get("evidenceMode")=="fictional" for b in
                       (final,style.get("bundle",{}))) or outcome=="simulated")
    if audit:
        audited = section(audit,independent=False)
        audited["status"] = "Complete" if audit.get("complete") else "Open checks"
        projected["audit"] = audited
    return safe(projected), sealed
