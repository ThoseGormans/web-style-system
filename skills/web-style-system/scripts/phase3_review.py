"""Private Phase 3 evidence, a short owner review and a separate Phase 4 invitation."""

from pathlib import Path
import re
from urllib.parse import quote

from implementation_evidence import checked_file, require
from phase2_review import digest, plain
from worksheet_io import read_json

ACCEPT = "I approve the Phase 3 result. Explain Phase 4 and wait for my separate permission."
RECHECK = ("Resume the outstanding local checks. Correct only approved items and retest them. "
           "Preserve my previous choices. Do not commit, push, merge or deploy.")
PREPARE = ("I authorize Phase 4 preparation only. Check the approved result and explain any remaining limits. "
           "Do not commit, push, merge or deploy.")


def prompt(words):
    return "\n\n**Copy to continue**\n\n~~~\n" + words + "\n~~~"


def candidate(state):
    return digest([state["owner"], state["approvals"], state["final"], state.get("correctionIds"),
                   state.get("handoffContext"), state.get("discovery", {}).get("auditOnly")])


def accepted(state):
    report = state["final"]
    saved = state.get("acceptedImplementation")
    if saved:
        return saved["candidate"] == candidate(state)
    # Prior named acceptance is reusable only for its exact verified source and scope.
    receipt = report.get("coverage", {}).get("ownerAcceptance", {})
    return (receipt.get("status") == "accepted" and receipt.get("by") == state["owner"]
            and receipt.get("scope") == report["descriptor"]["releaseScope"]
            and receipt.get("sourceSha256") == report.get("sourceSha256")
            and all(receipt.get(k) for k in ("sourceSha256","at","messageRef")))


def questions(rows):
    require(isinstance(rows, list) and rows, "Group outstanding factual questions in one review.")
    seen = set()
    result = ["**One detail to check**" if len(rows) == 1 else "**Please answer these questions together**", ""]
    for i, item in enumerate(rows, 1):
        q = item.get("question")
        require(isinstance(q,str) and q.endswith("?") and plain(q[:-1],limit=125)
                and not re.search(r"\b(approv\w*|accept\w*|authoriz\w*|proceed|continue|deploy\w*|phase)\b",q,re.I)
                and set(item) <= {"question","example"} and q.casefold() not in seen,
                "Ask only distinct unresolved facts. Keep earlier approvals closed.")
        seen.add(q.casefold())
        result.append(f"{i}. {q}")
        if "example" in item:
            require(plain(item["example"],limit=90), "Use a simple example without technical references.")
            result.append("   " + item["example"])
    return "\n".join(result)


def name(state, key):
    finding = state["approvals"]["2"]["selection"][key]["finding"]
    rule = state["approvals"]["1"]["selection"].get(finding.get("ruleId"), {})
    return plain(finding.get("object")) or plain(rule.get("name"), "the approved style")


def photo(root, report, pair, side):
    name = pair[side]
    receipt = report["artifacts"]["evidence:" + name]
    require(receipt["path"] == name and name in report["items"][pair["findingId"]]["visualEvidence"],
            "A comparison must use the verified captures for this item.")
    path = checked_file(root,receipt)
    require(path.suffix.lower() in {".png",".jpeg",".jpg",".webp"}, "Use a local capture.")
    # Chat hosts can attach these same local images without uploading the internal report.
    if path.is_relative_to(Path("/workspace")) or path.is_relative_to(Path("/mnt/data")):
        return "sandbox:" + path.as_posix()
    return quote(path.as_posix(), safe="/:")


def comparisons(root, report, ids):
    """Take at most two distinct items from the already inspected, measured comparisons."""
    if not ids:
        return []
    files = report["artifacts"]
    model = read_json(checked_file(root, files["build"]))
    inspected = {(p["findingId"], p["checkId"]) for p in report["pdfComparisons"]}
    available = {}
    for pair in model["captions"]:
        key = pair["findingId"]
        if key in ids and (key,pair["checkId"]) in inspected:
            available.setdefault(key,pair)
    require(set(ids) == set(available), "Restore missing inspected visual pairs before review.")
    rows = []
    for key in ids[:2]:
        pair = available[key]
        require(pair["reference"] != pair["actual"], "Use two separate comparison images.")
        rows.append((key,photo(root,report,pair,"reference"),photo(root,report,pair,"actual")))
    return rows


def summary(root, state, blockers):
    report = state["final"]
    correction = state.get("correctionIds")
    ids = correction or state["approvals"]["2"]["ids"]
    rows = report["items"]
    done = [k for k in ids if rows[k].get("status") in ("verified","implemented-unverified") or rows[k].get("implemented")]
    paired = {p["findingId"] for p in report.get("pdfComparisons",[])}
    if not report.get("sourceSha256") or "build" not in report.get("artifacts",{}):
        paired.clear()
    verified = [k for k in ids if rows[k].get("status") == "verified" and k in paired]
    labels = list(dict.fromkeys(name(state,k) for k in done))
    heading = "Phase 3 corrections" if correction else "Phase 3 summary"
    changed = ("I updated " + ", ".join(labels[:3]) + (" and other approved items" if len(labels)>3 else "") +
               " locally." if labels else "No approved change is ready yet.")
    lines = [f"## {heading}", "", changed, "Your earlier decisions and exceptions still apply.", ""]
    counts = report.get("coverage", {})
    if counts.get("evidenceMode") == "fictional":
        lines.extend(["These examples use sample data only.", ""])
    tests = counts.get("tests", {})
    checks = counts.get("requiredChecks", {})
    complete = bool(tests.get("passed")) and not any(tests.get(k) for k in ("failed","blocked","uninspected","deferred","skipped"))
    table = [("Feature tests", complete), ("Existing features", checks.get("regression")),
             ("Security checks", checks.get("security"))]
    lines.extend(["| Work | Result |","| --- | --- |"])
    for label,items in (("Corrections" if correction else "Approved changes",done),("Visual comparison",verified)):
        icon = "✓" if len(items) == len(ids) else "○"
        lines.append(f"| {label} | {icon} {len(items)} of {len(ids)} |")
    lines.extend(f"| {label} | {'✓ Complete' if ok else '○ Incomplete'} |" for label,ok in table)
    visuals = comparisons(root,report,verified)
    if visuals:
        lines.extend(["","| Item | Approved | Implemented |","| --- | --- | --- |"])
        for key,ref,actual in visuals:
            label = name(state,key)
            lines.append(f"| {label} | ![Approved {label}]({ref}) | ![Implemented {label}]({actual}) |")
    if blockers:
        gaps = []
        if len(verified) != len(ids):
            gaps.append("I could not verify every change against its approved example.")
        if not checks.get("security"):
            gaps.append("Security checks still need confirmation.")
        if not complete or not checks.get("regression"):
            gaps.append("Some tests did not pass or could not run.")
        if report.get("qaBlockers"):
            # Summarize known problems without exposing arbitrary logs, selectors or private notes.
            reasons = " ".join(report["qaBlockers"]).lower()
            topics = [label for match,label in (
                ("keyboard","keyboard use"), ("mobile|phone","mobile screens"), ("sign.in|login","sign-in"),
                ("contrast","color contrast"), ("browser","browser coverage"), ("screen reader","screen reader access"),
                ("accessib","accessibility"), ("specialist","specialist review")) if re.search(match,reasons)]
            gaps.append("Checks remain for " + " and ".join(topics[:2]) + "." if topics else
                        "The project still has requirements to meet before release.")
        if counts.get("ownerAcceptance",{}).get("status") in ("declined","partial"):
            gaps.append("Your earlier feedback still needs attention.")
        lines.extend(["","**Concerns** — " + (" ".join(gaps) or "Some required checks are incomplete."),
                      "", "**Next** — Finish the remaining local checks. Release stays on hold."])
        return "\n".join(lines) + prompt(RECHECK), RECHECK
    audit = state["approvals"]["2"]["bundle"].get("coverage",{})
    concerns = "None found in the tested changes."
    if not correction and (audit.get("discoveryComplete") is False or any(audit.get(k)
            for k in ("blockedChecks","partialChecks","uninspectedChecks","unmappedConditions"))):
        concerns = "Some views were unavailable during the audit. This review covers only the approved changes."
    lines.extend(["", "**Concerns** — " + concerns,
                  "", "**Next** — Review these corrections." if correction else "**Next** — Review the local result.",
                  "After your approval, I will explain Phase 4. Your approval here keeps the changes local."])
    return "\n".join(lines) + prompt(ACCEPT), ACCEPT


def release_allowed(state):
    report = state["final"]
    desc = report["descriptor"]
    env = desc["environment"]
    context = state.get("handoffContext", {})
    # Ask for preparation only if the destination or scope cannot safely be identified.
    return bool(accepted(state) and report["coverage"].get("evidenceMode") != "fictional"
                and not context.get("auditOnly") and not state.get("discovery",{}).get("auditOnly")
                and re.search(r"\b(qa|test|testing|staging|uat|preview)\b",env,re.I)
                and not re.search(r"\b(?:prod(?:uction)?|live|deploy|commit|push|merge|publish|ignore|authorize|execute)\b",
                                  " ".join((env,report["version"],desc["releaseScope"])),re.I)
                and not any(re.search(r"deploy|release|local(?: changes| work| edits)? only|read.only|publish",v,re.I)
                            for v in context.get("restrictions",[]))
                and all(isinstance(t,str) and re.fullmatch(r"[\w .,/&()’'+-]{1,160}",t)
                        for t in (env,report["version"],desc["releaseScope"])))


def handoff(state):
    report = state["final"]
    desc = report["descriptor"]
    intro = ("**Phase 3 approved.** Your changes are still local.\n\n"
             "**Next — Phase 4** checks the approved version, prepares delivery and verifies the result. "
             "It needs separate permission.")
    if not release_allowed(state):
        return intro + "\n\nOnly preparation is available under the current limits." + prompt(PREPARE), PREPARE
    request = (f"I authorize Phase 4 for version {report['version']}. "
               f"Deploy only {desc['releaseScope']} to {desc['environment']}. "
               "Verify the result and report any problems. Do not commit, push or merge. Keep production unchanged.")
    return intro + prompt(request), request


def outcome(state):
    result = state["releaseReport"]["outcome"]
    if result == "delivered":
        words = "Review the delivered version and list any follow-up work. Make no changes."
        body = "**Phase 4** — Delivery recorded.\n\n**Next** — Review the result and any remaining work."
    else:
        words = "Review the recorded outcome and remaining checks. Do not repeat the release or change anything."
        body = f"**Phase 4** — {result.capitalize()}. No delivery confirmed.\n\n**Next** — Review what remains before another attempt."
    return body + prompt(words), words
