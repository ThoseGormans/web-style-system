"""Finish a guided review from its verified private records. Never performs a delivery."""
from hashlib import sha256
from io import BytesIO
import re

import results_tracking
import owner_workflow
from phase2_review import plain
from verify_metrics import safe
from verify_state import PRIVATE, atomic, digest, file_hash, load, local, read_json, require, save

INDEX = "final-results/history.json"
DELIVERY = {
    "verified":"The approved test destination passed the required checks.",
    "pending":"Some delivery checks are still open.",
    "alert":"The live site changed unexpectedly. Further changes are on hold.",
    "simulated":"Practice run only. Nothing was delivered.",
    "blocked":"Delivery was blocked.",
    "not authorized":"The changes stayed local. No delivery was authorized.",
    "unverified":"Delivery could not be confirmed.",
}
ERRORS = (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, RuntimeError, ImportError, OverflowError)


def _image(root, name, receipts):
    """Limit decoding and strip embedded metadata. Only use previously bound capture bytes."""
    from PIL import Image
    path = local(root, name, must_exist=True)
    require(path.stat().st_size <= 32_000_000 and name in receipts, "Use a reviewed image.")
    data = path.read_bytes()
    require(sha256(data).hexdigest() == receipts[name], "Restore the original image.")
    with Image.open(BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as im:
        require(im.width * im.height <= 24_000_000, "Use a smaller capture.")
        rgba = im.convert("RGBA")
        clean = Image.new("RGB", rgba.size, "white")
        clean.paste(rgba, mask=rgba.getchannel("A"))
        clean.thumbnail((1400, 1800))
        stream = BytesIO()
        clean.save(stream, "PNG")
        return stream.getvalue(), im.size


def approved_examples(root, state):
    """One verified Phase 1 vs Phase 3 comparison per format, including unchanged matches."""
    final = state["final"]
    pages = state["approvals"].get("1", {}).get("bundle", {}).get("designGuide", {}).get("pages", [])
    originals = {p["id"]: p for p in pages}
    receipts = {r["path"]:r["sha256"] for r in final["artifacts"].values()}
    shown = {}
    for pair in final.get("coverage", {}).get("guideComparisons", []):
        page = originals[pair["id"]]
        ref = page["proposed"]
        require(ref["path"] == pair["reference"] and ref["sha256"] == receipts.get(pair["reference"]),
                "Restore the approved page before publishing comparisons.")
        if page["device"] not in shown:
            title = plain(page["title"], "Application page") + " · " + page["device"]
            shown[page["device"]] = dict(title=title, approved=True,
                before=_image(root, pair["reference"], receipts)[0], after=_image(root, pair["actual"], receipts)[0],
                differences=pair["differences"])
    return list(shown.values())


def examples(root, state):
    """Use the audit's current image and the implementation's actual image."""
    audit = state["approvals"]["2"]["bundle"]
    final = state["final"]
    if "audit" not in audit["artifacts"]:
        return []
    base = local(root, audit["artifacts"]["audit"]["path"], must_exist=True).parent
    receipts = {r["path"]:r["sha256"] for bundle in (audit, final) for r in bundle["artifacts"].values()}
    pairs, seen = [], set()
    for key, fix in final["items"].items():
        if fix.get("status") != "verified":
            continue
        finding = audit["items"][key]
        before = finding.get("comparison", {})
        if not before.get("current") or not before.get("context"):
            continue
        for pair in fix.get("comparisons", [fix.get("comparison", {})]):
            if pair.get("context") != before["context"] or not pair.get("actual"):
                continue
            try:
                original = local(base, before["current"], must_exist=True).relative_to(root).as_posix()
                names = original, pair["actual"]
                if names in seen:
                    continue
                a, b = [_image(root, name, receipts) for name in names]
                if a[1] != b[1] or a[0] == b[0]:
                    continue
                title = plain(finding.get("object"), "Visual change")
                pairs.append(dict(title=title, before=a[0], after=b[0]))
                seen.add(names)
                if len(pairs) == 3:
                    return pairs
            except ERRORS:
                continue
    return pairs


def describe(root, state, delivery, protection, pairs):
    report = results_tracking.summarize(state)
    manifest = state["approvals"]["1"]["bundle"]["artifacts"].get("manifest")
    name = state.get("handoffContext", {}).get("project")
    if manifest:
        data = read_json(local(root, manifest["path"], must_exist=True))
        name = data.get("project", {}).get("name") or name
    mode = state["final"]["coverage"].get("evidenceMode")
    history = state.get("tracking", {})
    completed = history.get("completed") or next((j["at"] for j in reversed(state["journal"])
                   if j["event"]["type"] in ("release-report", "release-checks")), None)
    checks = delivery["result"]
    steps, limits = [], report["limitations"]
    if checks in ("unverified", "pending", "blocked", "alert"):
        limits.append(DELIVERY[checks])
        steps.append("Check the unexpected live change first." if checks == "alert" else
                     "Finish the outstanding checks before treating delivery as complete.")
    if report["metrics"]["remaining"]:
        steps.append("Review the remaining findings with your team.")
    if report["metrics"]["unverified"] or report["metrics"]["updated"] is None:
        steps.append("Collect missing measurements at the next review.")
    if not any(p.get("approved") for p in pairs):
        limits.append("Approved full-page comparisons were unavailable for this review.")
    if not any(not p.get("approved") for p in pairs):
        limits.append("No matched original and updated images were available for this report.")
    if not report["tests"]:
        limits.append("Individual test results were unavailable.")
    if report["timing"]["total"] is None:
        limits.append("There was no complete record of elapsed time.")
    label = protection.get("status")
    if protection.get("verifyOff"):
        protection_text = "Automatic checks were turned off by project instructions."
    elif label == "installed":
        protection_text = "Style instructions are installed. Check the dashboard for automatic checks."
    elif label in ("review", "changed"):
        protection_text = "Project instructions still need review."
        steps.append("Review the proposed protection instructions.")
    else:
        protection_text = "Ongoing protection was not confirmed."
    if not steps:
        steps.append("Try your usual tasks on a phone and a computer." if checks == "verified"
                     else "Keep this report for the next review.")
    summary = safe(dict(report, app=plain(name, "Application review"), completed=completed, visuals=len(pairs),
                     fictional=mode=="fictional" or checks=="simulated", limited=bool(limits),
                     delivery=DELIVERY[checks], protection=protection_text, nextSteps=steps,
                     dashboard="The private dashboard shows this review and later checks separately."))
    return summary, digest([name or digest(state["approvals"]["1"]), summary["fictional"]])


def _history(home):
    path = local(home, INDEX)
    records = load(path) if path.exists() else {}
    require(isinstance(records, dict) and all(isinstance(r, dict) for r in records.values()),
            "Restore the original report history.")
    return records


def _folder(key):
    require(isinstance(key, str) and re.fullmatch("[a-f0-9]{64}", key), "Invalid results reference.")
    # Keep atomic temporary filenames under Windows path limits. Retain the full digest in the index.
    return "final-results/" + key[:32] + "/"


def publish(home, state, checkpoint, delivery, protection, *, owner_review=None):
    """Write the outcome once under the dashboard lock. Do not alter any approval or earlier review."""
    root = home.parents[2]
    owner_workflow.require_release(state, root=root)
    records = _history(home)
    previous = records.get(checkpoint)
    if previous and previous["files"]:
        prior = projection(home, checkpoint)
        if prior["overviewPdf"] and prior["detailPdf"]:
            return
    pairs = examples(root, state) + approved_examples(root, state)
    report, scope = describe(root, state, delivery, protection, pairs)
    if owner_workflow.version(state) == owner_workflow.CURRENT and owner_review:
        report["ownerReview"] = owner_review
    files = {}
    try:
        import results_pdf
        summary, detail = results_pdf.render(report, pairs)
        files = {"overview.pdf":summary, "report.pdf":detail}
    except Exception:
        # PDF engines have version-specific exceptions. Keep the summary and allow an offline retry.
        report["limited"] = True
        report["limitations"].append("The PDF could not be created. Check the local PDF tools and refresh the dashboard.")
    key = digest([checkpoint, report])
    folder = _folder(key)
    local(home, folder[:-1]).mkdir(parents=True, mode=0o700, exist_ok=True)
    fingerprints = {}
    for name, data in files.items():
        fingerprints[name] = sha256(data).hexdigest()
        atomic(local(home, folder + name), data)
    # Keep the individual baseline and every grouped member private, outside the HTML and PDF.
    evidence = dict(tracking=state.get("tracking"), approvals={k:dict(ids=a["ids"], at=a.get("at"),
        retained=a.get("retainedExceptionIds", []), artifacts=a["bundle"]["artifacts"])
        for k,a in state["approvals"].items()}, implementation=state["final"]["artifacts"])
    sheet = state["approvals"]["1"]["bundle"]["artifacts"].get("objectWorksheet")
    if sheet:
        path = local(root, sheet["path"], must_exist=True)
        require(file_hash(path) == sheet["sha256"], "Restore the approved baseline.")
        evidence["worksheet"] = read_json(path)
    save(local(home, folder + "evidence.json"), evidence)
    save(local(home, folder + "summary.json"), report)
    records[checkpoint] = dict(key=key, files=fingerprints, evidence=digest(evidence),
        scope=scope,
        review=digest([state.get("tracking", {}).get("starts", {}).get("1"), state["approvals"]["1"].get("at")]),
        completed=report["completed"], **{k:report["metrics"][k] for k in ("updated","remaining","complianceAfter")})
    save(local(home, INDEX), records)


def projection(home, checkpoint):
    records = _history(home)
    record = records.get(checkpoint)
    if not record:
        return None
    folder = _folder(record["key"])
    report = load(local(home, folder + "summary.json"))
    require(digest([checkpoint, report]) == record["key"] and
            digest(load(local(home, folder + "evidence.json"))) == record["evidence"], "Results evidence changed.")
    links = {}
    for field, name in (("overviewPdf","overview.pdf"), ("detailPdf","report.pdf")):
        link = folder + name
        links[field] = link if (name in record["files"] and local(home,link).is_file()
                                and file_hash(local(home,link)) == record["files"][name]) else None
    history = {r["review"]:{k:r[k] for k in ("completed","updated","remaining","complianceAfter")}
               for r in records.values() if r["review"] != record["review"] and r["completed"]
               and r["scope"] == record["scope"]
               and record["completed"] and r["completed"] < record["completed"]}
    return safe(dict(report, history=sorted(history.values(), key=lambda r:r["completed"]), **links))


VISUALS = {"comparison":"comparison.html","visualPdf":"visual-review.pdf"}


def visual_scope(state, owner, sealed, delivery):
    """Key the private export to the reconciled report and actual outcome."""
    return dict(candidate=owner["candidate"],source=owner["source"],review=digest(sealed),
                scope=owner["scope"],fictional=owner["fictional"],
                disposition=delivery.get("result","local") if state["step"]=="release-recorded" else "local")


def visual_bytes(root, state, identity, sealed, field):
    """Reproduce an export from current sealed evidence."""
    from audit_capture import evidence_path
    from guided_packages import audit_seed
    import independent_review

    seed = audit_seed(root,state["approvals"]["1"])
    original = state["final"]["coverage"]["implementationVisual"]
    path = state["independentReview"]["batches"][-1]["path"]
    folder = evidence_path(root,path).parent
    metadata = dict(candidate=identity["candidate"],source_sha256=identity["source"],
                    approved_scope=identity["scope"],disposition=identity["disposition"],fictional=identity["fictional"])
    if field == "comparison":
        return independent_review.render(root,seed,original,sealed,folder=folder,**metadata).encode("utf-8")
    import results_pdf
    return results_pdf.render_independent(root,seed,original,sealed,folder=folder,**metadata)


def visual_links(home, state, owner, sealed, delivery):
    from audit_capture import evidence_path

    identity = visual_scope(state,owner,sealed,delivery)
    folder = _folder(digest(identity))
    links = {}
    try:
        receipt = load(evidence_path(home,folder+"visual-receipt.json"))
        require(receipt["scope"] == identity, "Restore this candidate's visual report.")
        for field, name in VISUALS.items():
            try:
                sha = receipt["files"].get(name)
                if (file_hash(evidence_path(home,folder+name)) == sha and
                        sha256(visual_bytes(home.parents[2],state,identity,sealed,field)).hexdigest() == sha):
                    links[field] = folder+name
            except ERRORS:
                continue
    except ERRORS:
        pass
    return links


def publish_visual(home, state, owner, sealed, delivery):
    """Keep complete outputs immutable and let missing optional tools recover on refresh."""
    from audit_capture import evidence_path

    root = home.parents[2]
    identity = visual_scope(state,owner,sealed,delivery)
    require(identity["candidate"] == sealed["candidate"] and identity["source"] == sealed["sourceSha256"],
            "Use the exact accepted candidate and independent evidence.")
    directory = _folder(digest(identity))
    local(home,directory[:-1]).mkdir(mode=0o700,parents=True,exist_ok=True)
    ref = local(home,directory+"visual-receipt.json")
    receipt = load(evidence_path(home,directory+"visual-receipt.json")) if ref.exists() else {
        "scope":identity,"files":{}}
    require(receipt["scope"] == identity, "Restore the original visual comparison receipt.")
    for field, name in VISUALS.items():
        path = local(home,directory+name)
        recorded = receipt["files"].get(name)
        if recorded and path.exists():
            continue
        try:
            data = visual_bytes(root,state,identity,sealed,field)
        except ERRORS:
            continue
        sha = sha256(data).hexdigest()
        require(recorded in (None,sha),"Restore the original visual report bytes.")
        if path.exists():
            require(file_hash(evidence_path(home,directory+name)) == sha,
                    "Preserve the existing visual report and restore its receipt.")
        else:
            atomic(path,data)
        receipt["files"][name] = sha
        save(ref,receipt)


def present(root, key, view):
    """Place the plain-language overview in the existing one-time owner message."""
    try:
        report = projection(local(root, PRIVATE), key)
    except ERRORS:
        report = None
    if not report:
        view["ownerReply"] += "\n\nThe final report is unavailable. I can retry the local report without repeating delivery."
        return
    m = report["metrics"]
    lines = ["**Final results**" + (" · Practice data" if report["fictional"] else "")]
    if m["discovered"] is not None:
        inspected = f' · {m["inspected"]} inspected' if m["inspected"] is not None else ""
        lines.append(f'{m["pages"]} pages and {m["views"]} views · {m["discovered"]} objects recorded{inspected}.')
    if m["updated"] is not None:
        lines.append(f'I measured changes to {m["updated"]} objects. {m["verifiedUpdates"]} of those passed verification.')
    else:
        lines.append("The available evidence cannot establish how many individual objects changed.")
    if m["findings"] is not None:
        lines.append(f'{m["resolved"]} of {m["findings"]} findings resolved. {m["remaining"]} remain.')
    if m["verificationCoverage"] is not None:
        lines.append(f'{m["verificationCoverage"]}% of recorded objects passed verification.')
    if m["complianceBefore"] is not None:
        lines.append(f'Design compliance went from {m["complianceBefore"]}% to {m["complianceAfter"]}% '
                     f'across {m["comparable"]} objects checked both times.')
    if report["limited"]:
        lines.append("See the report for limits on these results.")
    if m["remaining"] or m["unverified"] or not view.get("ready"):
        lines.append(report["nextSteps"][0])
    links = [f"[{label}]({PRIVATE}/{report[k]})" for k,label in
             (("overviewPdf","One-page overview"), ("detailPdf","Detailed report")) if report[k]]
    if len(links) < 2:
        lines.append("A PDF is unavailable. Refresh the local report without repeating delivery.")
    if view.get("dashboard",{}).get("available"):
        links.append(f'[Design dashboard]({PRIVATE}/dashboard.html)')
    else:
        lines.append("The dashboard needs a local refresh.")
    view["finalResults"] = report
    view["ownerReply"] += "\n\n" + "\n\n".join(lines + [" · ".join(links)])
