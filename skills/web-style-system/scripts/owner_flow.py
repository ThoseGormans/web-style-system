"""One next action for the assistant. This view cannot grant or consume permission."""

import owner_workflow as workflow


def guide(state, view, displayed=False, plan=None):
    step = view["step"]
    phase = workflow.owner_phase(state, step)

    def action(name, words, count=0, **extra):
        if "phaseProgress" in view:
            extra.update(workflowVersion=view["workflowVersion"], phaseProgress=view["phaseProgress"])
        return dict(phase=phase, step=step, revision=state["revision"], action=name, nextAction=words,
                    openDecisions=count, **extra)

    def owner(count):
        if not displayed:
            return action("owner", "Show the current owner message once.", count)
        if count:
            return action("wait", "Wait for the answer to the displayed request.", count)
        return action("done", "No further decision is needed.")

    if state["stopped"]:
        return action("stopped", "Wait for an explicit request to resume.")
    if view.get("evidenceIssue"):
        return action("recover", "Check the saved evidence. Keep earlier decisions on hold.")
    if state["operations"]:
        return action("monitor", "Check the active work and record its actual outcome.")
    if step == "prepare":
        return action("prepare", "Check the available pages and prepare style comparisons.")
    if phase == 2 and step in ("review", "rebuild", "final") and "audit" in state["initial"]["artifacts"]:
        return action("summarize", "Combine the remaining findings into 1 review. Keep earlier choices.")
    if step == "review":
        if view.get("designOffer"):
            return owner(1)
        queue = view.get("decisionQueue") or {}
        ids = queue.get("display") or [state["current"]]
        count = view["progress"]["openDecisions"]
        if state["shown"] or state.get("batch"):
            return action("wait", "Wait for the displayed choices.", count)
        current = state["decisions"][state["current"]]
        if current["choice"] == "adjust":
            return action("revise", "Prepare the requested change before showing it again.", count, display=ids)
        return action("compare", "Show only these open choices side by side.", count, display=ids)
    if step == "rebuild":
        return action("rebuild", "Build and check the revised package.")
    if step == "final" and phase == 2:
        return action("review", "Review the saved plan within the existing limits.", 1)
    if step in ("final", "implementation-review"):
        return owner(1)
    if step == "held":
        return owner(int(view["continuation"]["mode"] == "request"))
    if step in ("no-rules", "no-fixes"):
        return owner(0)
    if step == "audit":
        return action("audit", "Check the approved styles without editing the application.")
    if step == "clarify":
        return owner(len(state["auditReview"]["questions"]))
    if step == "audit-summary":
        review = state["auditReview"]
        return owner(int(bool(review["fixes"]) and not review["auditOnly"]))
    if step == "implement":
        if view["continuation"]["mode"] == "review":
            return action("hold", "Keep this review read-only. No local edits are authorized.")
        return action("implement", "Make and test only the approved local changes.")
    if step == "implementation-clarify":
        return owner(len(state["clarification"]))
    if step == "verification-needed":
        return action("recheck", "Resolve failed checks within the approved scope. Keep delivery on hold.")
    if step == workflow.CROSS_CHECK:
        check = view.get("crossValidation", {})
        next_action = check.get("nextAction")
        tasks = {
            "start": ("independent-start", "Prepare a private brief for a separate reviewer."),
            "capture": ("independent-batch", "Resume independent discovery and capture within the saved scope."),
            "reconcile": ("independent-seal", "Freeze the independent observations before reconciliation."),
            "correct": ("independent-return", "Return confirmed, authorized differences to local correction."),
            "ready": ("independent-complete", "Record the eligible result and show the separate release decision."),
        }
        if next_action in tasks:
            return action(*tasks[next_action])
        return action("hold", workflow.HOLD) if displayed else owner(0)

    if step == "release-recorded" and not displayed:
        return owner(0)
    if plan is not None:
        count = max(1, len(plan["rules"]))
        if state.get("instructionPreview") == plan["digest"]:
            return action("wait", "Wait for the displayed instruction choices.", count)
        return action("instructions", "Show the current instruction comparison once.", count)
    if step == "deployment-question":
        if not (state.get(workflow.grant_key(state)) or state.get(workflow.preparation_key(state))):
            return owner(1)
        if state.get(workflow.preparation_key(state)):
            return action("record", "Record the local preparation outcome. Keep all changes private.")
        return action("record", "Record the actual outcome once. Never repeat delivery.")
    if step == "release-recorded":
        if phase == 5:
            if view.get("releaseNext") == "release-checks":
                return action("release-checks", view["nextAction"])
            if view.get("releaseNext") == "owner-review":
                return action("wait", view["nextAction"], 1)
            if view.get("releaseNext") == "customer-alert":
                return action("hold", view["nextAction"])
        if not view.get("ready"):
            return action("hold", "Keep the recorded result. Never repeat delivery.")
        return owner(0)
    raise ValueError("Check the saved review step.")
