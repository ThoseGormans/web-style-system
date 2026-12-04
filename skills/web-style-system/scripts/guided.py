"""Durable checkpoints for an assistant-led review. Never launches an application or a release."""

import argparse
from contextlib import closing, contextmanager
from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from guided_packages import bind_selection, inspect_bundle, verify_frozen
from worksheet_io import file_hash, read_json, safe_local_path, scan_private
from worksheet_rules import VAR


QUESTIONS = {
    1: "Do you approve this version and its stated scope as the visual standard, and approve proceeding directly to Phase 2?",
    2: "Do you approve these selected fixes and proceeding directly to Phase 3 implementation?",
}
NEXT = {
    "prepare": "prepare the initial package",
    "review": "review the current decision",
    "rebuild": "rebuild and recheck the complete package",
    "final": "await the owner's final response",
    "held": "wait for explicit permission to continue",
    "audit": "consume the approved audit handoff and run Phase 2",
    "implement": "consume the approved implementation handoff and run Phase 3",
    "deployment-question": "ask about deployment to the named testing environment and stop",
    "no-fixes": "present the reconciled audit and its gaps; no corrections were selected for implementation",
    "no-rules": "present the revised standard and its gaps; no rules were selected for approval",
}


def checked(condition, message):
    if not condition:
        raise ValueError(message)


def text(value, label):
    checked(isinstance(value, str) and value.strip(), f"Supply {label}.")
    return value.strip()


def unique_ids(values, label):
    checked(isinstance(values, list) and all(isinstance(x, str) and x.strip() for x in values),
            f"{label} must contain text IDs.")
    checked(len(values) == len(set(values)), f"Duplicate {label}.")
    return values


def now():
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def lock(path):
    """The OS releases the lock on process exit. Only the short compare-and-replace is locked."""
    with path.with_name(path.name + ".lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt
            if not stream.seek(0, os.SEEK_END):
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream, fcntl.LOCK_UN)


def store(path, state):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as stream:
            json.dump(state, stream, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def load(path):
    state = read_json(path)
    checked(isinstance(state, dict) and state.get("schema") == "guided/1", "Unknown guided checkpoint.")
    return state


def init(path, root, owner, mode="guided"):
    checked(mode == "guided", "Use the existing single-phase or Verify entry point for a limited request.")
    root = Path(root).resolve(strict=True)
    checked(root.is_dir(), "The project root must be a directory.")
    owner = text(owner, "the named approver")
    scan_private(owner)
    state = dict(schema="guided/1", mode=mode, root=os.path.relpath(root, path.resolve().parent),
                 owner=owner, phase=1, step="prepare", revision=0, stopped=False, stopMessage=None,
                 decisions={}, current=None, initial=None, final=None, approvals={}, shown=None,
                 operations={}, completed=[], remaining=[], journal=[])
    path.parent.mkdir(parents=True, exist_ok=True)
    with lock(path):
        checked(not path.exists(), "A checkpoint already exists. Recover its status.")
        store(path, state)
    return state


def project(state, path):
    return (path.resolve().parent / state["root"]).resolve(strict=True)


def summary(state):
    phase = state["phase"]
    view = {k: deepcopy(state[k]) for k in ("revision", "phase", "step", "current", "stopped",
            "stopMessage", "operations", "completed", "remaining", "approvals", "shown")}
    view["nextAction"] = "wait for an explicit resume" if state["stopped"] else NEXT[state["step"]]
    if state["current"] is not None:
        view["item"] = state["decisions"][state["current"]]
    if state["step"] == "final":
        view["question"] = QUESTIONS[phase]
        view["package"] = state["final"]
    if state["step"] == "deployment-question":
        view["package"] = state["final"]
        environment = state["final"]["descriptor"]["environment"]
        view["question"] = f"Would you like to deploy the reported changes to {environment}?"
    if state["step"] in ("no-fixes", "no-rules"):
        view["package"] = state["final"]
    if state["stopped"]:
        view.pop("question", None)
        view.pop("item", None)
        view.pop("shown", None)
    return view


def record(state, event):
    state["revision"] += 1
    state["journal"].append({"revision": state["revision"], "phase": state["phase"],
                             "at": now(), "event": deepcopy(event)})


def stopped(state, message):
    state["stopped"] = True
    state["stopMessage"] = text(message, "stop instruction")
    record(state, {"type": "stop", "reply": message})


def steering(path, action, message):
    text(message, "actual steering instruction")
    if action in ("stop", "quit"):
        try:
            scan_private(message)
        except ValueError:
            message = "Stop requested (sensitive text omitted)."
    else:
        scan_private(message)
    with lock(path):
        state = load(path)
        if action in ("stop", "quit"):
            stopped(state, message)
        else:
            checked(action == "resume" and state["stopped"], "Only an explicitly stopped run can resume.")
            checked(re.match(r"^\s*(?:(?:yes|okay|ok|please|now|let.s|you (?:can|may)|I (?:want|authorize) you to)\W+)*"
                             r"(?:resume|continue|restart|carry on|go ahead|pick up)\b", message, re.I)
                    and not ambiguous(message) and not halt_requested(message),
                    "Resume needs an explicit owner instruction. A question or status request does not resume work.")
            state["stopped"] = False
            record(state, {"type": "resume", "reply": message})
        store(path, state)
    return summary(state)


def halt_requested(reply):
    return bool(re.search(r"(?:^|[,;.!—]|\b(?:and|but|then)\b)\s*(?:(?:yes|ok(?:ay)?|please|let.s|just|now)\W+)*(?:stop|quit)\b|"
                          r"\b(?:please|want (?:you )?to|need (?:you )?to) (?:stop|quit)\b", reply, re.I))


def ambiguous(reply):
    return bool("?" in reply or re.match(r"\s*(?:why|what|how|could|can you explain|do you mean|"
                                         r"hold on|wait|unsure|maybe|not yet)\b", reply, re.I))


def user_reply(state, event):
    reply = text(event.get("reply"), "the owner's actual reply")
    ref = text(event.get("messageRef"), "the conversation message reference")
    checked(not ambiguous(reply), "Questions and ambiguity keep the current decision open.")
    checked(not any(row["event"].get("messageRef") == ref for row in state["journal"]),
            "This owner message has already been used for a decision.")
    return reply


def affirmative(reply, advance=False, from_next=False):
    if re.fullmatch(r"\s*next[.!\s]*", reply, re.I):
        checked(from_next and not advance, "Next only accepts the clearly explained current individual decision.")
        return
    checked(not re.search(r"^\s*(?:no\b|decline|reject)|\b(?:do not|don't|don’t|cannot|can't) (?:approve|accept|agree)\b"
                          r"|\b(?:unapproved|not (?:approved|okay|ok|ready)|if)\b", reply, re.I),
            "The reply does not approve this decision.")
    if advance:
        checked(not re.search(r"\b(?:no(?:t)?|never|don't|don’t|hold|wait|before|skip|omit|exclude|avoid|decline|defer|without)\b"
                              r"[^.;]{0,40}\b(?:proceed|advance|start|implementation|implementing|audit|continue|phase|stage|next step)\b"
                              r"|\b(?:style|standard|package|fixes|plan) only\b|\b(?:not now|not yet|wait|hold off|"
                              r"hold on|pause|later|but first|before you|unless|not today)\b", reply, re.I),
                "The reply limits permission to advance. Record the limited approval.")
        simple = re.fullmatch(r"\s*(?:(?:I|we|it|that)\s+)?(?:yes|yep|yeah|approve[ds]?|accept(?:ed)?|"
                              r"agreed?|ok(?:ay)?|confirm(?:ed)?|go ahead|go for it|sounds good|works for me|"
                              r"looks good|do it|proceed|continue)(?:[, ]+please)?[.!\s]*", reply, re.I)
        explicit = re.search(r"\b(?:proceed|continue|advance|start|begin|go ahead|move (?:on|forward)|"
                             r"go (?:straight |directly )?to (?:phase|stage))\b", reply, re.I)
        checked(simple or explicit, "Record the package approval alone unless the owner also authorized the next phase.")
    checked(re.match(r"^\s*(?:(?:I|we|please|I explicitly|let.s|that|it)\s+)*(?:yes|yep|yeah|approve[ds]?|"
                     r"accept(?:ed)?|agreed?|okay|ok|confirm(?:ed)?|go ahead|go for it|looks good|"
                     r"proceed|continue|begin|start|do it|sounds good|works for me)\b", reply, re.I),
            "An affirmative owner response is required at this gate.")


def token_bindings(rows, tokens):
    names = {name for row in rows for value in row.get("styles", {}).values()
             for name in VAR.findall(value)}
    checked(names <= tokens.keys(), "Supply literal values for every referenced style token.")
    return {name: text(tokens[name], "exact token value") for name in sorted(names)}


def review_items(specs, bundle):
    checked(isinstance(specs, list), "Supply an ordered decision register.")
    result, assigned = {}, set()
    for spec in specs:
        key = text(spec.get("id"), "stable decision ID")
        members = unique_ids(spec.get("members"), "decision member IDs")
        checked(members and key not in result and not assigned.intersection(members), "Overlapping or empty decision group.")
        checked(set(members) <= set(bundle["itemIds"]), "Decision refers to an unknown rule or finding.")
        deps = unique_ids(spec.get("dependsOn", []), "decision dependencies")
        checked(set(deps) <= set(result), "List decision dependencies before their dependent groups.")
        result[key] = dict(id=key, members=members, name=text(spec.get("name"), "decision name"),
                           terms=text(spec.get("terms"), "concrete proposed choice"),
                           scope=text(spec.get("scope"), "decision scope"), dependsOn=deps,
                           choice="pending", expected={m: bundle["items"][m] for m in members})
        if bundle["phase"] == 1:
            values = {t["name"]: t["value"] for t in bundle["tokens"]}
            result[key]["tokens"] = token_bindings(result[key]["expected"].values(), values)
        assigned.update(members)
    checked(assigned == set(bundle["itemIds"]), "Every package rule or finding needs a decision group.")
    return result


def pick_current(state):
    state["shown"] = None
    state["current"] = next((k for k, item in state["decisions"].items()
                             if item["choice"] in ("pending", "adjust")), None)
    state["step"] = "review" if state["current"] else "rebuild"


def reopen(state, key):
    affected = {key}
    for item in state["decisions"].values():  # Register order is topological.
        if item["id"] in affected or affected.intersection(item["dependsOn"]):
            affected.add(item["id"])
            item["choice"] = "pending"
    state.update(current=key, step="review", shown=None, final=None)


def decision_export(state):
    phase = state["phase"]
    checked(phase in (1, 2), "Export decisions from the phase under review.")
    fields = ("id", "members", "choice", "scope", "terms", "dependsOn")
    history = [row for row in state["journal"] if row["phase"] == phase
               and row["event"]["type"] in ("choose", "revise", "reopen")]
    return {"phase": phase, "items": [{k: item[k] for k in fields} for item in state["decisions"].values()],
            "history": history}


def pdf_page_text(pdf, page):
    try:
        import pypdfium2 as pdfium
    except ImportError:
        reader = shutil.which("pdftotext")
        checked(reader, "Checking the visual's PDF page requires local PDFium or pdftotext.")
        output = subprocess.run([reader, "-f", str(page), "-l", str(page), "-enc", "UTF-8", str(pdf), "-"],
                                capture_output=True, check=True)
        return output.stdout.decode("utf-8")
    with pdfium.PdfDocument(pdf) as doc:
        with closing(doc[page - 1]) as pdf_page:
            with closing(pdf_page.get_textpage()) as content:
                return content.get_text_bounded()


def visual_sources(root, bundle, members):
    sources, labels = set(), set(members)
    if bundle["phase"] == 1:
        manifest = safe_local_path(root, bundle["descriptor"]["manifest"])
        for sheet in read_json(manifest)["sheets"]:
            if any(c["ruleId"] in members for c in sheet["callouts"]):
                labels.add(sheet["title"])
                for side in (sheet, sheet.get("reference") or {}):
                    if side.get("image"):
                        sources.add(safe_local_path(manifest.parent, side["image"]))
    else:
        folder = root / bundle["descriptor"]["folder"]
        for key in members:
            row = bundle["items"][key]
            evidence = [e["path"] for e in row["evidence"] if e.get("path")]
            comparison = row.get("comparison", {})
            evidence.extend(comparison[k] for k in ("reference","current") if comparison.get(k))
            sources.update(safe_local_path(folder, p) for p in evidence)
    return sources, labels


def check_visual(root, event, bundle, members):
    image = safe_local_path(root, event.get("visual"), {".png", ".jpg", ".jpeg", ".webp"})
    digest = file_hash(image)
    checked(any(row["sha256"] == digest for row in bundle["artifacts"].values()),
            "Use a decision visual sealed in the inspected package, or its rendered PDF page.")
    page = event.get("pdfPage")
    checked(type(page) is int and 1 <= page <= bundle["pageCount"], "The visual needs a real PDF page.")
    inspection = safe_local_path(root, bundle["descriptor"]["inspection"])
    matching_page = image == inspection.parent / f"page-{page}.png"
    if image.parent == inspection.parent and re.fullmatch(r"page-\d+\.png", image.name):
        checked(matching_page, "The rendered page image and PDF page number disagree.")
    sources, labels = visual_sources(root, bundle, members)
    checked(matching_page or image in sources, "The image is unrelated to this decision's evidence.")
    pdf = safe_local_path(root, bundle["artifacts"]["pdf"]["path"])
    checked(file_hash(pdf) == bundle["artifacts"]["pdf"]["sha256"], "The presented PDF changed.")
    caption = " ".join(pdf_page_text(pdf, page).split()).casefold()
    checked(any(re.search(r"(?<![\w-])" + re.escape(label.casefold()) + r"(?![\w-])", caption) for label in labels),
            "Choose a PDF page identifying this rule, its evidence sheet or the finding.")
    try:
        from PIL import Image
    except ImportError:
        checked(matching_page, "Use the verified PDF page image when Pillow is unavailable.")
    else:
        with Image.open(image) as decoded:
            decoded.load()
    return {"visual": event["visual"], "imageSha256": digest, "pdfPage": page}


def inspect(root, state, descriptor):
    approvals = state["approvals"]
    for approval in approvals.values():
        verify_frozen(root, approval)
    bundle = inspect_bundle(root, state["phase"], descriptor, approvals.get("1"), approvals.get("2"))
    if state["phase"] == 1:
        checked(bundle["owner"] == state["owner"], "Worksheet owner differs from the checkpoint owner.")
    return bundle


def rules_for_final(state, bundle):
    checked(bundle["version"] != state["initial"]["version"], "Use a fresh reconciled package version.")
    checked(bundle["descriptor"]["folder"] != state["initial"]["descriptor"]["folder"], "Preserve the initial package folder.")
    checked(set(bundle["itemIds"]) == set(state["initial"]["itemIds"]), "Reconcile added or removed decisions before presenting the final package.")
    checked(bundle.get("decisionHistory") == decision_export(state), "The revised package must include the current decision register and history.")
    checked(state["phase"] != 2 or bundle["descriptor"].get("plan"), "The reconciled audit needs its implementation plan.")
    for item in state["decisions"].values():
        if state["phase"] == 1 and item["choice"] == "approved":
            values = {t["name"]: t["value"] for t in bundle["tokens"]}
            checked(all(values.get(k) == v for k,v in item["tokens"].items()),
                    f"Revisit {item['id']}: a selected token's value changed.")
        for member, expected in item["expected"].items():
            if item["choice"] == "approved":
                actual = bundle["items"][member]
                # Phase 2's recommendation status/owner provenance can change when reconciling decisions.
                ignored = ("recommendationStatus", "recommendationDecision") if state["phase"] == 2 else ()
                checked({k:v for k,v in expected.items() if k not in ignored} ==
                        {k:v for k,v in actual.items() if k not in ignored},
                        f"Revisit {item['id']}: the revised values for {member} differ from its reviewed terms.")


def go(state):
    state.update(phase=state["phase"] + 1, decisions={}, current=None, initial=None, final=None, shown=None)
    state["step"] = "audit" if state["phase"] == 2 else "implement"


def process(state, event, root):
    action = event["type"]
    phase, step = state["phase"], state["step"]
    if state["stopped"]:
        checked(action in ("checkpoint", "operation-end"), "Workflow stopped. Only checkpoint notes, safe cleanup and explicit resume are allowed.")
    if action == "checkpoint":
        for key in ("completed", "remaining"):
            checked(isinstance(event.get(key), list) and all(isinstance(v, str) for v in event[key]), f"Supply {key} work as a list.")
            state[key] = event[key]
        return
    if action == "operation-end":
        key = text(event.get("id"), "operation ID")
        checked(key in state["operations"], "Unknown active operation.")
        text(event.get("outcome"), "observed termination or completion status")
        del state["operations"][key]
        return
    if action == "operation-start":
        checked(step in ("prepare", "audit", "rebuild", "implement") or
                (step == "review" and state["decisions"][state["current"]]["choice"] == "adjust"),
                "Work at this gate requires an owner decision.")
        key = text(event.get("id"), "owned operation ID")
        checked(key not in state["operations"], "Operation is already active.")
        if phase > 1:
            for approval in state["approvals"].values():
                verify_frozen(root, approval)
        if phase == 3:
            ids = unique_ids(event.get("ids"), "finding IDs")
            checked(ids and set(ids) <= set(state["approvals"]["2"]["ids"]), "Work must stay within selected findings.")
        state["operations"][key] = {"description": text(event.get("description"), "operation description"), "ids": event.get("ids", [])}
        return
    if action == "present":
        checked(step in ("prepare", "audit") and not state["operations"], "Initial presentation must follow completed preparation.")
        bundle = inspect(root, state, event["bundle"])
        state["decisions"] = review_items(event["items"], bundle)
        state["initial"] = bundle
        pick_current(state)
        return
    if action == "reopen":
        checked(step in ("review", "rebuild", "final"), "No active decision register.")
        key = event.get("id")
        checked(key in state["decisions"], "Unknown decision.")
        text(event.get("reason"), "reason to revisit")
        reopen(state, key)
        return
    if action in ("show", "visual-failed", "choose", "revise"):
        checked(step == "review" and event.get("id") == state["current"], "Review exactly the current decision.")
        key = state["current"]
        item = state["decisions"][key]
        if action == "visual-failed":
            text(event.get("reason"), "visual issue")
            state["shown"] = None
        elif action == "revise":
            checked(item["choice"] == "adjust", "First record the owner's requested adjustment.")
            expected = event.get("expected")
            checked(isinstance(expected, dict) and set(expected) == set(item["members"]) and
                    all(isinstance(v, dict) and v.get("id") == k for k,v in expected.items()), "Supply exact revised member records.")
            if phase == 1:
                tokens = event.get("tokens", item["tokens"])
                checked(isinstance(tokens, dict), "Revised tokens must map token names to exact values.")
                item["tokens"] = token_bindings(expected.values(), tokens)
            item.update(expected=expected, terms=text(event.get("terms"), "revised terms"), scope=text(event.get("scope"), "revised scope"), choice="pending")
            item["revised"] = True
            state["shown"] = None
        elif action == "show":
            checked(item["choice"] == "pending", "Revise the open adjustment first.")
            checked(all(state["decisions"][dep]["choice"] in ("approved","deferred") for dep in item["dependsOn"]),
                    "Resolve the prerequisite decision first.")
            specimen = inspect(root, state, event["bundle"]) if event.get("bundle") else state["initial"]
            if item.get("revised"):
                checked(specimen["version"] != state["initial"]["version"],
                        "Present the revised visual in a fresh working package.")
            checked(all(specimen["items"].get(m) == v for m, v in item["expected"].items()),
                    "The shown package must reflect this decision's exact current terms.")
            if phase == 1:
                values = {t["name"]: t["value"] for t in specimen["tokens"]}
                checked(all(values.get(k) == v for k, v in item["tokens"].items()), "The shown token values differ.")
            shown = check_visual(root, event, specimen, item["members"])
            opt_in = event.get("nextMeansApprove", False)
            checked(type(opt_in) is bool, "nextMeansApprove must be boolean.")
            prompt = "Approve this choice, adjust it, or defer it?"
            if opt_in:
                prompt += " Reply Next to approve this choice and move on."
            state["shown"] = {**shown, "id": key, "pdf": specimen["artifacts"]["pdf"],
                              "question": prompt, "nextMeansApprove": opt_in}
        else:
            reply = user_reply(state, event)
            choice = event.get("choice")
            checked(choice in ("approve", "adjust", "defer"), "Unknown individual choice.")
            checked(item["choice"] == "pending", "Revise the open adjustment before recording another choice.")
            if not state["shown"] and choice == "defer":
                text(event.get("visualGap"), "the unresolved visual gap explicitly being deferred")
                item["choice"] = "deferred"
                pick_current(state)
                return
            checked(state["shown"], "Show a working visual for the current decision first.")
            shown = state["shown"]
            checked(file_hash(safe_local_path(root, shown["visual"])) == shown["imageSha256"] and
                    file_hash(safe_local_path(root, shown["pdf"]["path"])) == shown["pdf"]["sha256"],
                    "Visual changed; present the replacement.")
            if choice == "adjust":
                text(event.get("amendment"), "requested amendment")
                reopen(state, key)
                item["choice"] = "adjust"
            else:
                if choice == "approve":
                    affirmative(reply, from_next=shown["nextMeansApprove"])
                    item["choice"] = "approved"
                else:
                    item["choice"] = "deferred"
                if "scope" in event:
                    item["scope"] = text(event["scope"], "decision scope")
                pick_current(state)
        return
    if action == "final":
        checked(step == "rebuild" and not state["operations"], "Resolve decisions and finish the revised package first.")
        bundle = inspect(root, state, event["bundle"])
        rules_for_final(state, bundle)
        state.update(final=bundle, step="final")
        if phase == 1 and not any(d["choice"] == "approved" for d in state["decisions"].values()):
            state["step"] = "no-rules"
        if phase == 2:
            selected = {m for d in state["decisions"].values() if d["choice"] == "approved" for m in d["members"]}
            checked(set(bundle["fixes"]) == selected, "Reconcile the plan to exactly the selected finding IDs.")
            if not selected:
                state["step"] = "no-fixes"
        return
    if action == "approve":
        checked(step == "final", "Individual decisions cannot authorize a phase transition.")
        reply = user_reply(state, event)
        advance = event.get("advance")
        checked(type(advance) is bool, "Record whether the owner explicitly authorized proceeding.")
        affirmative(reply, advance=advance)
        checked(inspect(root, state, state["final"]["descriptor"]) == state["final"], "Presented final package changed; rebuild and present again.")
        ids = unique_ids(event.get("ids"), "selected rule or finding IDs")
        accepted = {m: item for item in state["decisions"].values() if item["choice"] == "approved" for m in item["members"]}
        checked(ids and set(ids) <= set(accepted), "Final approval can only select individually approved members.")
        scope = text(event.get("scope"), "owner's exact approved scope")
        selection = bind_selection(state["final"], ids, scope)
        state["approvals"][str(phase)] = dict(phase=phase, by=state["owner"], at=now(), ids=ids, scope=scope,
                    decisionScopes={m:accepted[m]["scope"] for m in ids}, bundle=state["final"],
                    selection=selection, advance=advance, reply=reply, messageRef=event["messageRef"])
        if advance:
            go(state)
        else:
            state["step"] = "held"
        return
    if action == "proceed":
        checked(step == "held", "No separately approved package awaiting continuation.")
        reply = user_reply(state, event)
        affirmative(reply, advance=True)
        checked(re.search(r"\b(proceed|continue|advance|start|begin|go ahead)\b", reply, re.I),
                "Proceeding needs an explicit request to begin the next phase.")
        verify_frozen(root, state["approvals"][str(phase)])
        state["approvals"][str(phase)].update(advance=True, continuation={"reply":reply, "messageRef":event["messageRef"], "at":now()})
        go(state)
        return
    if action == "finish":
        checked(phase == 3 and step == "implement" and not state["operations"], "Finish local implementation and verification first.")
        state.update(final=inspect(root, state, event["bundle"]), step="deployment-question")
        return
    raise ValueError("Unknown guided event. Deployment is outside this workflow.")


def apply(path, event):
    checked(isinstance(event, dict), "Supply an event object.")
    command = text(event.get("type"), "event type")
    if command in ("stop", "quit") or halt_requested(str(event.get("reply", ""))):
        return steering(path, "stop", event.get("reply") or command)
    scan_private(event)
    state = load(path)
    revision = state["revision"]
    checked(type(event.get("atRevision")) is int and event["atRevision"] == revision,
            "Stale event. Read the current checkpoint before continuing.")
    phase = state["phase"]
    process(state, event, project(state,path))
    record(state, event)
    state["journal"][-1]["phase"] = phase
    with lock(path):
        checked(load(path)["revision"] == revision, "Checkpoint changed during preparation. Read status; discard stale work.")
        store(path, state)
    return summary(state)


def active_approval(path, phase):
    path = Path(path)
    state = load(path)
    checked(not state["stopped"] and phase in (1, 2) and state["phase"] == phase + 1 and
            state["step"] in (("audit",) if phase == 1 else ("implement",)),
            "This handoff is not currently authorized.")
    root = project(state, path)
    for approval in state["approvals"].values():
        verify_frozen(root, approval)
    checked(load(path)["revision"] == state["revision"], "Checkpoint changed; check stop status before continuing.")
    return root, state["approvals"][str(phase)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "event", "status", "decisions", "approval", "stop", "quit", "resume"):
        command = sub.add_parser(name)
        command.add_argument("state", type=Path)
        if name == "init":
            command.add_argument("--root", type=Path, required=True)
            command.add_argument("--owner", required=True)
            command.add_argument("--mode", default="guided")
        elif name == "event":
            command.add_argument("input", type=Path)
        elif name == "approval":
            command.add_argument("phase", type=int, choices=[1,2])
        elif name in ("stop", "quit", "resume"):
            command.add_argument("--message", required=True)
    args = parser.parse_args()
    path = args.state
    if args.command == "init":
        result = summary(init(path, args.root, args.owner, args.mode))
    elif args.command == "event":
        result = apply(path, read_json(args.input))
    elif args.command in ("stop", "quit", "resume"):
        result = steering(path, args.command, args.message)
    elif args.command == "approval":
        state = load(path)
        checked(str(args.phase) in state["approvals"], "No final scope approval is recorded.")
        result = state["approvals"][str(args.phase)]
    elif args.command == "decisions":
        result = decision_export(load(path))
    else:
        result = summary(load(path))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError, subprocess.SubprocessError) as exc:
        sys.exit(f"Guided review: {exc}")
