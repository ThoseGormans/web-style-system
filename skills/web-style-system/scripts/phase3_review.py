"""Private Phase 3 evidence, local acceptance and the separate release invitation."""

from html import escape
from pathlib import Path
import re
from urllib.parse import quote

from implementation_evidence import checked_file, require
from phase2_review import digest, plain
from worksheet_io import read_json
import owner_workflow as workflow

ACCEPT = "I approve the Phase 3 result. Explain Phase 4 and wait for my separate permission."
RECHECK = ("Resume the outstanding local checks. Correct only approved items and retest them. "
           "Preserve my previous choices. Do not commit, push, merge or deploy.")
PREPARE = ("I authorize Phase 4 preparation only. Check the approved result and explain any remaining limits. "
           "Do not commit, push, merge or deploy.")


def prompt(words):
    return "\n\n**Copy to continue**\n\n~~~\n" + words + "\n~~~"


def candidate(state):
    if workflow.version(state) == workflow.CURRENT and state["phase"] >= 3:
        # Local acceptance covers the reviewed work. Later restrictions can only tighten
        # permissions and are checked live, independently of this visual decision.
        return digest([workflow.CURRENT, state["owner"], state["approvals"], state["final"],
                       state.get("correctionIds")])
    return digest([state["owner"], state["approvals"], state["final"], state.get("correctionIds"),
                   state.get("handoffContext"), state.get("discovery", {}).get("auditOnly")])


def accepted(state):
    report = state["final"]
    saved = state.get("acceptedImplementation")
    if workflow.version(state) == workflow.CURRENT and "acceptedImplementation" in state:
        return (isinstance(saved, dict) and saved.get("candidate") == candidate(state)
                and saved.get("status") == "accepted" and saved.get("by") == state["owner"]
                and saved.get("sourceSha256") == report.get("sourceSha256")
                and saved.get("scope") == report["descriptor"]["releaseScope"]
                and saved.get("version") == report["version"]
                and all(isinstance(saved.get(k), str) and saved[k].strip() for k in ("sourceSha256", "at", "messageRef"))
                and any(r["phase"] == 3 and r["event"]["type"] == "accept"
                        and r["event"]["messageRef"] == saved["messageRef"]
                        and r["event"]["reply"].strip() == saved.get("reply") for r in state["journal"]))
    if saved:
        return saved["candidate"] == candidate(state)
    if "implementationVisual" in report.get("coverage", {}):
        # A measurement ledger cannot stand in for the owner's review of this result.
        return False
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


def image_link(path):
    url = quote(path.as_posix(), safe="/:")
    if path.is_relative_to(Path("/workspace")) or path.is_relative_to(Path("/mnt/data")):
        return "sandbox:" + url
    return url


def photo(root, report, pair, side):
    name = pair[side]
    receipt = report["artifacts"]["evidence:" + name]
    require(receipt["path"] == name and name in report["items"][pair["findingId"]]["visualEvidence"],
            "A comparison must use the verified captures for this item.")
    path = checked_file(root,receipt)
    require(path.suffix.lower() in {".png",".jpeg",".jpg",".webp"}, "Use a local capture.")
    # Chat hosts can attach these same local images without uploading the internal report.
    return image_link(path)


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


def object_summary(review):
    """Show every open worksheet row in one disclosure. Retain earlier previews."""
    keys = ("total","verified","open","kept","exceptions","buttons","buttonsVerified","buttonsOpen")
    if (not isinstance(review,dict) or any(type(review.get(k)) is not int or not 0 <= review[k] < 2**53 for k in keys)
            or any(review[k] > review["total"] for k in ("verified","open","kept","exceptions","buttons"))
            or max(review["buttonsVerified"],review["buttonsOpen"]) > review["buttons"]):
        return ["", "**Object and button counts are unverified.** Check the recorded evidence."], True

    def unit(n, label):
        return f"{n} {label}" + ("" if n == 1 else "s")

    buttons = (f"{review['buttonsVerified']} of {unit(review['buttons'],'button')} verified"
               if review["buttons"] else "No buttons recorded")
    objects = (f"{review['verified']} of {unit(review['total'],'object')} verified"
               if review["total"] else "No objects recorded")
    lines = ["", f"**{buttons}** · {unit(review['buttonsOpen'],'button')} unverified",
             "", f"{objects} · {review['open']} open",
             "", f"Kept current style · {review['kept']} · Approved exceptions · {review['exceptions']}"]
    partial = review.get("scopeKnown") is not True
    if partial:
        lines.extend(["", "**Partial coverage.** Page coverage still needs evidence."])
    samples = review.get("openRows")
    if not isinstance(samples,list):
        examples = review.get("examples")
        samples = examples[:3] if isinstance(examples,list) else []
    rows = [row for row in samples if isinstance(row,dict)]
    if rows:
        def cell(value):
            label = " ".join(value.split()) if isinstance(value,str) else ""
            return "<td>" + escape(label or "Unknown") + "</td>"

        lines.extend(["", "<details><summary>Object and style IDs</summary>",
                      "<table><thead><tr><th>Page</th><th>Object ID</th><th>Style ID</th>"
                      "<th>State</th><th>Result</th></tr></thead><tbody>"])
        for row in rows:
            cells = (cell(row.get(key)) for key in ("page","objectId","styleId","state","status"))
            lines.append("<tr>" + "".join(cells) + "</tr>")
        lines.append("</tbody></table></details>")
    return lines, bool(partial or not review["total"] or review["open"] or review["buttonsOpen"])


def implementation_progress(root, report, visual):
    """Coverage is the amount checked, including measurements that still differ."""
    from visual_audit import progress
    counts = visual["coverage"]["measurements"]
    require(type(counts["checked"]) is int and type(counts["known"]) is int and
            0 <= counts["checked"] <= counts["known"] and
            (counts["total"] is None or type(counts["total"]) is int and counts["total"] == counts["known"]),
            "Check the measured coverage before review.")
    path = checked_file(root, report["artifacts"]["visualExamples"])
    require(path.name == "IMPLEMENTATION-VISUAL.html", "Restore the implementation comparison.")
    differences = sum(m["status"] == "difference" for item in visual["results"] for m in item["measures"])
    lines = ["", progress(counts, phase=3), "",
             f'Measurements checked · {counts["checked"]} · Still different · {differences}',
             "", f"[Compare full pages and close-ups before and after the changes]({image_link(path)})"]
    if not visual["complete"] or counts["total"] is None:
        lines.extend(["", "Some views or details remain unverified. The comparison lists the limits."])
    return lines, bool(differences or not visual["complete"] or counts["total"] is None)


def summary(root, state, blockers):
    report = state["final"]
    simple = state.get("plainReview") or workflow.version(state) == workflow.CURRENT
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
    if simple:
        changed = changed.removesuffix(" locally.") + " in your private working copy." if labels else changed
        changed += " I haven’t shared these changes with customers."
    lines = [f"## {heading}", "", changed, "Your earlier decisions and exceptions still apply.", ""]
    counts = report.get("coverage", {})
    visual = counts.get("implementationVisual") if workflow.version(state) == workflow.CURRENT else None
    visual_blocked = visual is not None and not visual["ready"]
    if counts.get("evidenceMode") == "fictional":
        lines.extend(["These examples use sample data only.", ""])
    tests = counts.get("tests", {})
    checks = counts.get("requiredChecks", {})
    complete = bool(tests.get("passed")) and not any(tests.get(k) for k in ("failed","blocked","uninspected","deferred","skipped"))
    table = [("Feature tests", complete), ("Existing features", checks.get("regression")),
             ("Security checks", checks.get("security"))]
    lines.extend(["| Work | Result |","| --- | --- |"])
    for label,items in (("Corrections" if correction else "Approved changes",done),("Visual comparison",verified)):
        icon = "✓" if len(items) == len(ids) and not (label == "Visual comparison" and visual_blocked) else "○"
        result = ("Complete" if icon == "✓" else "Incomplete") if simple else f"{len(items)} of {len(ids)}"
        lines.append(f"| {label} | {icon} {result} |")
    lines.extend(f"| {label} | {'✓ Complete' if ok else '○ Incomplete'} |" for label,ok in table)
    object_gaps = False
    if "objectReview" in counts:
        detail, object_gaps = object_summary(counts["objectReview"])
        lines.extend(detail)
    visual_gaps = False
    if visual is not None:
        detail, visual_gaps = implementation_progress(root, report, visual)
        lines.extend(detail)
    visuals = comparisons(root,report,verified)
    if visuals:
        lines.extend(["","| Item | Approved | Implemented |","| --- | --- | --- |"])
        for key,ref,actual in visuals:
            label = name(state,key)
            lines.append(f"| {label} | ![Approved {label}]({ref}) | ![Implemented {label}]({actual}) |")
    pages = counts.get("guideComparisons", [])
    if pages:
        lines.extend(["", f"Checked {len(pages)} full pages against your approved guide.",
                      "", "| Sample | Approved | Implemented |", "| --- | --- | --- |"])
        for pair in pages[:2]:
            images = [checked_file(root, report["artifacts"]["evidence:" + pair[k]]) for k in ("reference", "actual")]
            ref, actual = map(image_link, images)
            label = plain(pair["title"], "Sample page") + " · " + pair["device"]
            lines.append(f"| {label} | ![Approved]({ref}) | ![Implemented]({actual}) |")
        for pair in pages:
            if pair["differences"]:
                lines.append(plain(pair["differences"], "See the report for rendering or sample data differences.", 200))
    if blockers or visual_blocked:
        gaps = []
        if visual_blocked:
            gaps.append("Some approved details differ or still need verification.")
        if object_gaps:
            gaps.append("Some page objects need a style check. Your kept styles and exceptions still apply.")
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
        if simple:
            recheck = ("Finish the remaining checks in the working copy. Correct and test only the approved changes. "
                       "Keep my choices. Do not share or publish changes.")
            detail = " ".join(gaps).replace("before release", "before I can share these changes")
            lines.extend(["", "**Some checks are incomplete.** " + detail, "",
                          "**Next** — Finish these checks before I ask you to review the changes."])
            return "\n".join(lines) + prompt(recheck), recheck
        lines.extend(["","**Concerns** — " + (" ".join(gaps) or "Some required checks are incomplete."),
                      "", "**Next** — Finish the remaining local checks. Release stays on hold."])
        return "\n".join(lines) + prompt(RECHECK), RECHECK
    audit = state["approvals"]["2"]["bundle"].get("coverage",{})
    concerns = ("I can confirm only the objects with verified evidence." if object_gaps
                else "None found in the tested changes.")
    if not correction and (audit.get("discoveryComplete") is False or any(audit.get(k)
            for k in ("blockedChecks","partialChecks","uninspectedChecks","unmappedConditions"))):
        concerns = "Some views were unavailable during the audit. This review covers only the approved changes."
    if simple:
        if visual_gaps:
            concerns = "Some differences or gaps remain. This review covers only the approved changes."
        concerns = concerns.replace("views were unavailable during the audit", "screens were unavailable in Phase 2")
        following = ("Your changes will stay private while they wait for an independent check."
                     if workflow.version(state) == workflow.CURRENT and visual else
                     "Your changes will stay private. The saved review needs current measured evidence for a separate check."
                     if workflow.version(state) == workflow.CURRENT else
                     "If you approve, I’ll explain how you can try the updates. I’ll ask before sharing them.")
        lines.extend(["", "**Concerns** — " + concerns, "",
                      "**Next** — Compare the corrections above." if correction else "**Next** — Compare the pictures above.",
                      following])
        reply = "I accept the Phase 3 result." if state.get("ownerFlow") or workflow.version(state) == workflow.CURRENT else ACCEPT
        body = "\n".join(lines) + prompt(reply)
        if visual is not None:
            body += ("\n\n**To request an adjustment instead**, replace the words in brackets."
                     "\n\n~~~\nPlease adjust [item and page] to match the approved design. Keep my other choices.\n~~~")
        return body, reply
    lines.extend(["", "**Concerns** — " + concerns,
                  "", "**Next** — Review these corrections." if correction else "**Next** — Review the local result.",
                  "After your approval, I will explain Phase 4. Your approval here keeps the changes local."])
    return "\n".join(lines) + prompt(ACCEPT), ACCEPT


def release_allowed(state, *, root=None):
    return workflow.release_ready(state, root=root) and _destination_allowed(state)


def phase5_completion_revision(state):
    """Locate the independent decision which opened this exact handoff."""
    completion = state["independentReview"]["completion"]
    require(all(isinstance(completion.get(k),str) and completion[k] for k in ("session","sha256")),
            "Restore the independent completion for this release decision.")
    journal = state["journal"]
    completed = [row["revision"] for row in journal if row["phase"] == 4
                 and row["event"]["type"] == "independent-complete"
                 and all(row["event"].get(k) == completion[k] for k in ("session","sha256"))]
    require(len(completed) == 1, "Restore the independent completion for this release decision.")
    return completed[0]


def phase5_events(state, view, kind):
    """Read decisions after the exact independent completion and displayed owner request."""
    completed = phase5_completion_revision(state)
    journal = state["journal"]
    shown = max((row["revision"] for row in journal if row["phase"] == 5 and row["revision"] > completed
                 and row["event"]["type"] == "owner-view" and row["event"].get("view") == "deployment-question"
                 and row["event"].get("digest") == view), default=None)
    return [row["event"] for row in journal if row["phase"] == 5 and shown is not None and row["revision"] > shown
            and row["event"]["type"] == kind]


def verify_permission(state, view, request, *, preparation=False, archived=False):
    """Revalidate a saved decision for the current, separately displayed handoff."""
    key = workflow.preparation_key(state) if preparation else workflow.grant_key(state)
    decision = state.get(key)
    require(isinstance(decision, dict) and decision.get("view") == view
            and (archived or view == state.get("deliveredView")),
            "Use only the authorization for this displayed result.")
    if workflow.version(state) == workflow.LEGACY:
        return
    ref = decision.get("messageRef")
    replies = [event for event in phase5_events(state,view,workflow.start_event(state))
               if event.get("messageRef") == ref and str(event.get("reply", "")).strip() == request]
    require(isinstance(ref,str) and ref.strip() and len(replies) == 1,
            "Restore the separate owner decision for this independent result.")


def _destination_allowed(state):
    """Check owner acceptance, scope and project limits after checking the workflow gate."""
    report = state["final"]
    desc = report["descriptor"]
    env = desc["environment"]
    context = state.get("handoffContext", {})
    if workflow.version(state) == workflow.CURRENT:
        # A descriptive environment label cannot name the authorized testing address.
        from phase4_review import validate_plan
        try:
            validate_plan(desc)
        except ValueError:
            return False
        if not desc.get("reviewUrl"):
            return False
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


def handoff(state, *, root=None):
    workflow.require_release(state, root=root)
    number = workflow.release_phase(state)
    report = state["final"]
    desc = report["descriptor"]
    if state.get("plainReview") or workflow.version(state) == workflow.CURRENT:
        milestone = ("Phase 4 independent checks are complete." if number == 5
                     else f"Phase {number - 1} approved.")
        intro = (f"**{milestone}** Your changes are still in the working copy.\n\n"
                 f"**Next — Phase {number}** lets you try the updates. I’ll check that the right changes appear there.")
        offer = state.get("protectionOffer", {})
        if offer:
            intro += "\n\nThe private dashboard tracks changes to pages, reports, PDFs and emails."
        if offer.get("status") == "review":
            intro += " I found existing style rules. I’ll show each proposed change before replacing any rule."
        protection = ""
        if offer.get("status") == "ready":
            protection = (" Add the shared design instructions for new and updated pages, reports, PDFs and emails."
                          " Keep existing style rules and verification settings.")
        if state.get("ownerFlow") and protection:
            intro += ("\n\nI’ll add shared design instructions for new and updated pages, reports, PDFs and emails. "
                      "Existing style rules and verification settings stay unchanged.")
            protection = " Add the listed design instructions."
        if not _destination_allowed(state):
            if state.get("ownerFlow"):
                request = f"I approve Phase {number} preparation only." + protection
                return intro + "\n\nI can only prepare this step. All changes stay private." + prompt(request), request
            request = (f"I approve Phase {number} preparation only. Check what remains and explain it to me. "
                       "Keep all changes private.") + protection
            return intro + "\n\nFor now, I can only prepare for this step." + prompt(request), request
        version = report["version"]
        which = "the version I just approved" if re.fullmatch(r"[0-9a-fA-F]{7,64}", version) else f"version {version}"
        url = desc.get("reviewUrl")
        destination = f"the test copy ({desc['environment']})" + (" at " + url if url else "")
        if state.get("ownerFlow"):
            intro += (f"\n\nI’ll show only {desc['releaseScope']} in {destination}. "
                      "Your customer website and saved project history stay unchanged.")
            request = f"I approve Phase {number} for {which} in this test copy only." + protection
            return intro + prompt(request), request
        request = (f"I approve Phase {number} for {which}. Show only these changes in {destination}. "
                   f"Approved changes — {desc['releaseScope']}. Check the result and tell me about any problems. "
                   "Keep my customer website and saved project history unchanged.") + protection
        return intro + prompt(request), request
    # Retain the exact text of a previously displayed permission request.
    intro = ("**Phase 3 approved.** Your changes are still local.\n\n"
             "**Next — Phase 4** checks the approved version, prepares delivery and verifies the result. "
             "It needs separate permission.")
    if not _destination_allowed(state):
        return intro + "\n\nOnly preparation is available under the current limits." + prompt(PREPARE), PREPARE
    request = (f"I authorize Phase 4 for version {report['version']}. "
               f"Deploy only {desc['releaseScope']} to {desc['environment']}. "
               "Verify the result and report any problems. Do not commit, push or merge. Keep production unchanged.")
    return intro + prompt(request), request
