"""Owner phases and checkpoint boundaries, independent of package and worksheet versions."""

LEGACY = 11  # All existing guided/1 reviews, including older checkpoints.
CURRENT = 12
PHASES = {
    LEGACY: ("Choose styles", "Check the application", "Make local changes", "Protect the design"),
    CURRENT: ("Define Visual Standards", "Audit Application", "Implement and Verify",
              "Independent Cross-Validation", "Release and Protect"),
}
RELEASE_STEPS = ("deployment-question", "release-recorded")
CROSS_CHECK = "cross-validation"
AFTER_APPROVAL = {1: (2, "audit"), 2: (3, "implement")}
HOLD = "Independent visual checks are still needed. Release and instruction changes are on hold."


def labels(number):
    return PHASES[number]


def version(state):
    # Standalone helpers also read old in-memory snapshots without a schema.
    if (state.get("schema", "guided/1") == "guided/1" and "workflowVersion" not in state
            and "workflowVersion" not in (state.get("tracking") or {})
            and "crossValidation" not in state and state.get("step") != CROSS_CHECK):
        return LEGACY
    if (state.get("schema") == "guided/2" and type(state.get("workflowVersion")) is int
            and state["workflowVersion"] == CURRENT):
        return CURRENT
    raise ValueError("Unknown or inconsistent owner workflow. Restore the original checkpoint.")


def release_phase(state):
    return len(labels(version(state)))


def grant_key(state):
    return f"phase{release_phase(state)}Grant"


def preparation_key(state):
    return f"phase{release_phase(state)}Preparation"


def start_event(state):
    return f"start-phase{release_phase(state)}"


def owner_phase(state, step=None):
    # The historical controller continues to inspect a Phase 3 package at the release handoff.
    return release_phase(state) if (step or state["step"]) in RELEASE_STEPS else state["phase"]


def release_ready(state):
    # Only the legacy workflow has no independent gate. Development phase 5 must supply
    # a trusted verifier before a V12 review can advance. Never trust a stored status.
    return version(state) == LEGACY


def require_release(state):
    if not release_ready(state):
        raise ValueError(HOLD)


def validate(state):
    if not isinstance(state, dict) or state.get("schema") not in ("guided/1", "guided/2"):
        raise ValueError("Unknown guided checkpoint.")
    if version(state) == LEGACY:
        if state.get("phase") not in (1, 2, 3) or (state.get("step") in RELEASE_STEPS and state["phase"] != 3):
            raise ValueError("Inconsistent historical review phase.")
        return
    phase = state["phase"]
    if (type(phase) is not int or not 1 <= phase <= release_phase(state)
            or not isinstance(state.get("tracking"), dict)
            or state.get("tracking", {}).get("workflowVersion") != CURRENT
            or (phase == 4) != (state["step"] == CROSS_CHECK)
            or (phase == 4) != ("crossValidation" in state)
            or "phase4Grant" in state or "phase4Preparation" in state):
        raise ValueError("Inconsistent V12 phase. Restore the original checkpoint.")
    if phase == 4:
        review = state["crossValidation"]
        final = state.get("final")
        if (not isinstance(review, dict) or set(review) != {"candidate", "status", "results"}
                or review["status"] != "pending" or not isinstance(review["results"], list)
                or not all(isinstance(key, str) for key in review["results"])
                or len(set(review["results"])) != len(review["results"])
                or not isinstance(review["candidate"], str) or len(review["candidate"]) != 64
                or not isinstance(final, dict) or final.get("phase") != 3
                or not isinstance(state.get("approvals"), dict)
                or not all(state["approvals"].get(key) for key in ("1", "2"))):
            raise ValueError(HOLD)
    if (phase == release_phase(state) or state["step"] in RELEASE_STEPS or
            any(key in state for key in (grant_key(state), preparation_key(state), "releaseReport",
                                         "protection", "protectionOffer", "instructionPreview"))):
        require_release(state)


def initialize(state):
    state.update(schema="guided/2", workflowVersion=CURRENT)
    state["tracking"]["workflowVersion"] = CURRENT


def advance_approved(state):
    phase = state["phase"]
    if phase not in AFTER_APPROVAL or not state["approvals"].get(str(phase), {}).get("advance"):
        raise ValueError("Only a scoped approval can advance this review.")
    state["phase"], state["step"] = AFTER_APPROVAL[phase]


def after_acceptance(state, candidate):
    if version(state) == LEGACY:
        state["step"] = "deployment-question"
        return
    state.update(phase=4, step=CROSS_CHECK,
                 crossValidation=dict(candidate=candidate, status="pending", results=[]))


def milestones(state, issue, local_accepted):
    """Two checkpoints per phase. A milestone is never a percentage of visual coverage."""
    active = owner_phase(state)
    rows = []
    for n, name in enumerate(labels(version(state)), 1):
        complete = n < active or (n <= 2 and str(n) in state["approvals"])
        prepared = n == active and (n <= 2 and bool(state["initial"] or state["final"])
                                    or n == 3 and state["step"] == "implementation-review")
        count = 2 if complete else 1 if prepared else 0
        status = "complete" if complete else "waiting"
        if n == 3 and n < active and not local_accepted:
            status, count = "evidence unavailable", 0
        elif n == active:
            if issue:
                status, count = "evidence unavailable", 0
            elif state["stopped"]:
                status = "paused"
            elif not complete:
                status = "on hold" if state["step"] == CROSS_CHECK else "in progress"
        rows.append(dict(phase=n, name=name, status=status, milestones=count,
                         bar="[" + "#" * (5 * count) + "-" * (10 - 5 * count) + "]"))
    return rows
