"""Bind an owner decision to the exact project instructions shown at the handoff."""
import json
import re
import subprocess

from phase4_review import observations
import owner_workflow as workflow
from verify_state import HERE, require
from worksheet_io import read_json, safe_local_path, scan_private

ERRORS = (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError)
COUNTS = ("files", "installed", "pending", "replaced", "kept", "deferred")


def allowed(root, state):
    if not workflow.release_ready(state, root=root):
        return False
    context = state.get("handoffContext", {})
    limits = context.get("restrictions", [])
    if (context.get("auditOnly") or state.get("discovery", {}).get("auditOnly")
            or state["final"]["coverage"].get("evidenceMode") == "fictional"
            or any(re.search(r"read.only|instructions?|(?:agents|claude)\.md|audit.only|"
                             r"no (?:file |project )?(?:edits?|writes?|changes?)|"
                             r"(?:do not|don['’]t) (?:write|edit|change|modify)", item, re.I) for item in limits)):
        return False
    if state.get("releaseReport", {}).get("verification"):
        return observations(root, state).get("customerSite") != "changed"
    return True


def inspect(root, state, action="preview", **options):
    workflow.require_release(state, root=root)
    if action == "install" and workflow.version(state) == workflow.CURRENT:
        require(allowed(root, state), "Keep current instruction restrictions in force.")
    artifacts = state["approvals"]["1"]["bundle"]["artifacts"]
    request = dict(options, standard=artifacts["pdf"]["path"])
    if "css" in artifacts:
        request["stylesheet"] = artifacts["css"]["path"]
    result = subprocess.run(["node", str(HERE / "project-protection.mjs"), action, "--project", str(root)],
                            input=json.dumps(request).encode(), capture_output=True, timeout=30)
    require(result.returncode == 0, "Review project instruction paths, permissions and the current approved files.")
    return json.loads(result.stdout)


def preview(root, state):
    require(allowed(root, state), "Project restrictions or a customer alert prevent instruction changes.")
    plan = inspect(root, state)
    # Never invalidate the accepted implementation or its frozen evidence.
    source = read_json(safe_local_path(root, state["final"]["descriptor"]["sourceCheckpoint"], {".json"}))
    protected = {name.casefold() for name in source["files"]}
    for package in [state["final"], *(x["bundle"] for x in state["approvals"].values())]:
        protected.update(a["path"].casefold() for a in package["artifacts"].values())
    if workflow.version(state) == workflow.CURRENT:
        for batch in state["independentReview"].get("batches", []):
            protected.update(name.casefold() for name in batch["files"])
    require(all(f["file"].casefold() not in protected for f in plan["files"]),
            "An instruction file is part of the tested version. Review and retest it separately.")
    return plan


def compact(plan):
    return dict(status=plan["status"], digest=plan["digest"], counts=plan["counts"],
                verifyOff=sum(f["verifyOff"] for f in plan["files"]))


def offer(root, state):
    try:
        return compact(preview(root, state)) if allowed(root, state) else dict(status="restricted")
    except ERRORS:
        return dict(status="unknown")


def install_clear(root, state):
    """Only a fresh, explicit handoff with zero proposed replacements can install here."""
    if workflow.version(state) == workflow.CURRENT:
        return  # V12 has a separate instruction decision even when there are no conflicts.
    original = state.get("protectionOffer", {})
    if not state.get("plainReview") or original.get("status") != "ready" or state.get("protection") != original:
        return
    try:
        current = offer(root, state)
        if current == original:
            result = inspect(root, state, "install", reviewed=original["digest"], consent=True, decisions={})
            state["protection"] = compact(result)
        elif current["status"] in ("restricted", "unknown"):
            state["protection"] = current
        else:
            state["protection"] = dict(current, status="changed")
    except ERRORS:
        state["protection"] = dict(status="unknown")


def public_status(root, state):
    info = state.get("protection", dict(status="pending"))
    label = info.get("status")
    if label in ("installed", "review", "ready", "held"):
        try:
            live = inspect(root, state, "status")
            if live["digest"] != info["digest"]:
                return dict(status="changed")
            counts = {k:info["counts"][k] for k in COUNTS}
            require(all(type(n) is int and n >= 0 for n in counts.values()), "Invalid instruction counts.")
            return dict(status=label, counts=counts, verifyOff=sum(f["verifyOff"] for f in live["files"]))
        except ERRORS:
            return dict(status="unknown")
    return dict(status=label if label in ("pending", "restricted", "changed") else "unknown")


def owner_view(plan, *, v12=False):
    rules = plan["rules"]
    lines = ["**Web Style System · Project instructions**",
             "These instructions protect new and updated pages, reports, PDFs and emails.",
             "They require shared styles and a visual review. Approved exceptions and verification settings stay unchanged."]
    for file in plan["files"]:
        name = file["file"]
        require(re.fullmatch(r"[\w ./-]+", name), "Review this file name locally.")
        scan_private(name)
        lines.append("File `" + name + "`" + (" · automatic checks off" if file["verifyOff"] else ""))
    groups = plan["groups"]
    require(sorted(i for group in groups for i in group["numbers"]) == list(range(1, len(rules) + 1)),
            "Review each instruction exactly once.")
    for group in groups:
        lines.append(f"**{group['topic']}** — {group['reason']}")
        locations = {}
        for i in group["numbers"]:
            rule = rules[i-1]
            pair = ((rule["current"],rule["proposed"]) if rule["replaceable"] else
                    ("Check the original in this file.", "Keep unchanged."))
            locations.setdefault(pair, []).append(f"**{i}** · `{rule['file']}`, line {rule['line']}")
        table = ["| Rule and location | Current | Proposed |", "| --- | --- | --- |"]
        for (current, proposed), where in locations.items():
            if group["kind"] == "reference":
                # Preserve the complete approved template when its references change.
                lines.append("\n".join(where))
                lines.append(f"Current\n\n~~~text\n{current}\n~~~\n\nProposed\n\n~~~text\n{proposed}\n~~~")
            else:
                table.append(f"| {' · '.join(where)} | `{current}` | `{proposed}` |")
        if len(table) > 2:
            lines.append("\n".join(table))
    if rules:
        if all(r["replaceable"] for r in rules):
            question = ("Replace only the displayed rules?" if all(f["installed"] for f in plan["files"])
                        else "Replace the displayed rules and add the design instructions?")
            lines.append(question + " Reply **Yes** to approve all listed changes.")
        if len(rules) > 1:
            lines.append("For separate choices, give each number with replace, keep or defer. Use number order and commas.")
        lines.append("Keeping or deferring a rule leaves its entire instruction file and its shared source unchanged.")
    else:
        lines.append("Add the design instructions to the listed files? Reply **Yes** to approve.")
    lines.append("Reply **No** to leave all files unchanged or **Decide later** to defer. This grants no release permission.")
    if v12:
        from phase3_review import prompt
        reply = "Yes" if all(rule["replaceable"] for rule in rules) else "No"
        return "\n\n".join(lines) + prompt(reply)
    return "\n\n".join(lines)


def decide(root, state, event, reply):
    plan = preview(root, state)
    require(event["reviewed"] == state.get("instructionPreview") == plan["digest"],
            "Show the current instructions before recording this choice.")
    if workflow.version(state) == workflow.CURRENT:
        from phase3_review import phase5_completion_revision
        completion = phase5_completion_revision(state)
        journal = state["journal"]
        latest = journal[-1]
        seen = [row for row in journal[:-1] if row["phase"] == 5 and row["revision"] > completion
                and row["event"]["type"] in ("instruction-preview","protect")]
        require(latest["phase"] == 5 and latest["event"] == event and seen
                and seen[-1]["event"] == dict(type="instruction-preview",digest=plan["digest"]),
                "Use a separate owner reply for the current instruction preview.")
    choices = event["decisions"]
    rules = plan["rules"]
    require(isinstance(choices, dict) and choices.keys() == {r["id"] for r in rules},
            "Give one choice per displayed rule.")
    actions = [choices[r["id"]] for r in rules]
    require(all(v in ("keep","defer","replace") for v in actions)
            and all(r["replaceable"] or v != "replace" for r, v in zip(rules, actions)),
            "Keep mixed instructions for manual review.")
    answer = reply.strip().casefold().removesuffix(".")
    numbered = ", ".join(f"{i} {choice}" for i, choice in enumerate(actions, 1))
    require((answer == "yes" and all(a == "replace" for a in actions))
            or (answer == "no" and all(a == "keep" for a in actions))
            or (answer == "decide later" and all(a == "defer" for a in actions))
            or (len(actions) > 1 and answer == numbered), "Match the owner's actual choices to the displayed rules.")
    if answer in ("no", "decide later") or (actions and "replace" not in actions):
        info = compact(plan)
        info["status"] = "held"
        info["counts"].update(pending=0, kept=actions.count("keep"), deferred=actions.count("defer"))
    else:
        info = compact(inspect(root, state, "install", consent=True, reviewed=plan["digest"], decisions=choices))
    state["protection"] = info
    state.pop("instructionPreview")
