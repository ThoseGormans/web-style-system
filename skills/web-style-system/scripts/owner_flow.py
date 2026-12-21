"""One next action for the assistant. This view cannot grant or consume permission."""


def guide(state, view, displayed=False, plan=None):
    step = view["step"]
    phase = 4 if step in ("deployment-question", "release-recorded") else state["phase"]

    def action(name, words, count=0, **extra):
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
        return action("implement", "Make and test only the approved local changes.")
    if step == "implementation-clarify":
        return owner(len(state["clarification"]))
    if step == "verification-needed":
        return action("recheck", "Resolve failed checks within the approved scope. Keep delivery on hold.")

    if step == "release-recorded" and not displayed:
        return owner(0)
    if plan is not None:
        count = max(1, len(plan["rules"]))
        if state.get("instructionPreview") == plan["digest"]:
            return action("wait", "Wait for the displayed instruction choices.", count)
        return action("instructions", "Show the current instruction comparison once.", count)
    if step == "deployment-question":
        if not (state.get("phase4Grant") or state.get("phase4Preparation")):
            return owner(1)
        if state.get("phase4Preparation"):
            return action("record", "Record the local preparation outcome. Keep all changes private.")
        return action("record", "Record the actual outcome once. Never repeat delivery.")
    if step == "release-recorded":
        if not view.get("ready"):
            return action("hold", "Keep the recorded result. Never repeat delivery.")
        return owner(0)
    raise ValueError("Check the saved review step.")
