"""Owner presentation for checked, candidate-bound independent evidence."""
from hashlib import sha256
from io import BytesIO
import re

import audit_capture
import audit_examples
from design_guide import _image, _png
from phase3_review import image_link, prompt
from verify_state import require
from verify_metrics import safe
from visual_audit import APPROVED, CHECKED, progress
from visual_standards import _display, owner_measure


REPORT = "INDEPENDENT-VISUAL.html"
ADJUST = "Please review what is missing and show me any changes that need my approval."
DISPOSITION = {
    "local": "Local visual review. Release is a separate decision.",
    "simulated": "Simulated - not deployed.",
    "blocked": "Delivery was blocked.",
    "not authorized": "No delivery was authorized.",
    "verified": "The approved test destination passed the required checks.",
    "pending": "Some delivery checks are still open.",
    "alert": "An unexpected live change is under review.",
    "unverified": "Delivery could not be confirmed.",
    "prepared": "Local release preparation.",
    "authorized": "Delivery permission recorded. Delivery checks still apply.",
}


def summary(review, *, report_path=None):
    """Use verified counts and a checked local report. Keep operational evidence private."""
    action = review.get("nextAction", "start")
    message = {
        "start": "Your approved changes are ready for a separate visual check.",
        "capture": "An independent reviewer is checking the pages against your approved design.",
        "reconcile": "The fresh check is ready to compare with the earlier verification.",
        "correct": "The independent check found differences within your approved scope. I’ll repair and recheck them.",
        "hold": "Some details still need attention before release can be considered.",
        "ready": "The independent check is complete. Release requires a separate decision.",
    }.get(action, "The independent check is waiting for evidence.")
    paragraphs = ["## Phase 4 · Independent Cross-Validation", message]
    counts = (review.get("coverage") or {}).get("measurements")
    if counts is not None:
        checked, known, total = (counts[k] for k in ("checked", "known", "total"))
        require(type(checked) is int and type(known) is int and 0 <= checked <= known
                and (total is None or type(total) is int and known <= total), "Check the independent counts.")
        paragraphs.append(progress(counts, phase=4))
    if type(review.get("discrepancies")) is int and review["discrepancies"] > 0:
        count = review["discrepancies"]
        paragraphs.append(f"{count:,} finding{'s need' if count != 1 else ' needs'} review.")
    if review.get("blockers") and action != "hold":
        paragraphs.append("Some views or measurements remain open.")
    if report_path is not None:
        paragraphs.append(f"[Compare full pages and details]({image_link(report_path)})")
    body = "\n\n".join(paragraphs)
    if action == "hold" and review.get("ownerAdjustment") is True:
        body += prompt(ADJUST)
    return body


def _observed(measure):
    actual = measure.get("actual")
    if actual is None or measure.get("status") not in CHECKED:
        return "Unverified"
    return _display(actual, measure.get("unit"))


def _detail(measure, previous):
    display = owner_measure(measure)
    expected = display["proposed"]
    if display["tolerance"]:
        expected += " · " + display["tolerance"]
    status = measure["status"]
    label = {"match": "Matches", "exception": "Exception kept", "retained": "Kept",
             "difference": "Different", "excluded": "Excluded", "deferred": "Deferred"}.get(status, "Unverified")
    if status in CHECKED and previous.get("status") in CHECKED:
        if status == "difference" and previous["status"] != "difference":
            label = "Difference missed earlier"
        elif (status == "difference" or previous["status"] == "difference") and (
                previous.get("actual") != measure.get("actual") or previous["status"] != status):
            label = "Checks disagree"
    elif status == "difference":
        label = "Newly measured difference"
    return dict(label=display["name"], expected=expected, before=_observed(previous),
                actual=_observed(measure), status=label, axis=display["axis"])


def _same_context(first, second):
    return bool(first and first == second)


def identity(original, report, candidate, source_sha256, approved_scope, disposition, fictional):
    """Keep identity and delivery disposition identical across the two report formats."""
    require(isinstance(candidate, str) and re.fullmatch(r"[a-f0-9]{64}", candidate)
            and report.get("candidate") == candidate and isinstance(source_sha256, str)
            and re.fullmatch(r"[a-f0-9]{64}", source_sha256)
            and original.get("sourceSha256") == source_sha256 == report.get("sourceSha256"),
            "Use the exact candidate and source for these comparisons.")
    require(isinstance(disposition, str) and disposition in DISPOSITION and type(fictional) is bool
            and (disposition not in ("authorized", "verified") or
                 (report.get("ready") is True and not fictional)),
            "Use the checked delivery outcome.")
    require(isinstance(approved_scope, str) and approved_scope.strip() and len(approved_scope) <= 2000,
            "Use the recorded owner scope.")
    return safe(dict(candidate=candidate, source=source_sha256, approvedScope=approved_scope,
                     disposition=DISPOSITION[disposition],
                     fictional=fictional or disposition == "simulated"))


def comparisons(root, style_seed, original, report, *, folder=None):
    """Project exact matching context and checked image receipts for both owner formats."""
    folder = root if folder is None else folder
    images, groups = {}, {}
    pages = {page["id"]: page for page in style_seed.get("approvedPages", [])}
    rules = {rule["id"]: rule for rule in style_seed["style"]["rules"]}
    prior = {row["rowId"]: row for row in original.get("results", [])}

    def image(base, path, digest):
        key = (base, path, digest)
        if key not in images:
            data = audit_capture.evidence_path(base, path).read_bytes()
            require(sha256(data).hexdigest() == digest, "Restore the exact comparison image.")
            images[key] = _png(_image(BytesIO(data)))
        return key

    for row in report["results"]:
        if not row["measures"] or row["status"] == "excluded":
            continue
        rule = rules.get(row["ruleId"], {})
        group = groups.setdefault(row["ruleId"], dict(name=rule.get("description", "Recorded appearance"),
            impact=rule.get("rule", {}).get("useWhen", "Check this detail in the recorded view."), examples=[]))
        cid = row["checkId"]
        earlier = prior.get(row["rowId"], {})
        old = original.get("checks", {}).get(cid, {})
        fresh = report["checks"].get(cid, {})
        example = dict(label=row["label"], context=row["context"], before=None, reference=None, actual=None,
                       beforeBox=None, referenceBox=None, actualBox=None)
        previous = {}
        if fresh.get("status") == "measured":
            context = fresh["context"]
            example.update(actual=image(folder, fresh["image"], fresh["imageSha256"]), actualBox=row["box"])
            example["renderConditions"] = render_conditions(context)
            if (old.get("status") == "measured" and earlier.get("checkId") == cid
                    and earlier.get("selector") == row.get("selector")
                    and _same_context(context, old["context"])):
                previous = {m["id"]: m for m in earlier["measures"]}
                example.update(before=image(root, old["image"], old["imageSha256"]), beforeBox=earlier["box"])
            page = pages.get(row["previewId"])
            if page and row["decision"] in APPROVED and _same_context(page["context"], context):
                receipt = page["proposed"]
                require(row["referenceSha256"] == receipt["sha256"], "Restore the approved comparison.")
                example.update(reference=image(root, receipt["path"], receipt["sha256"]),
                               referenceBox=row["referenceBox"])
        example["details"] = [_detail(m, previous.get(m["id"], {})) for m in row["measures"]]
        group["examples"].append(example)

    for group in groups.values():
        statuses = [m["status"] for example in group["examples"] for m in example["details"]]
        group["recommendation"] = " · ".join(f"{status} ({statuses.count(status)})"
                                             for status in dict.fromkeys(statuses))
    limits = list(dict.fromkeys([*report["blockers"], *report["limits"]]))
    return dict(coverage=report["coverage"], limits=limits, groups=list(groups.values())), images


def render_conditions(context):
    """Use the renderer and frame, without outputting fixture paths or account details."""
    renderer = context.get("renderer") or context.get("engine")
    viewport, scroll = context.get("viewport", {}), context.get("scroll", {})
    if scroll and viewport and renderer:
        return (f"{renderer} · {viewport['width']} × {viewport['height']} "
                f"· Scroll ({scroll['x']}, {scroll['y']})")
    return None


def render(root, style_seed, original, report, *, folder=None, candidate=None, source_sha256=None,
           approved_scope=None, disposition="local", fictional=False):
    """Render an offline comparison. Published copies also identify the checked candidate."""
    metadata = None
    if candidate is not None or source_sha256 is not None or approved_scope is not None or fictional or disposition != "local":
        metadata = identity(original, report, candidate, source_sha256, approved_scope, disposition, fictional)
    comparison, images = comparisons(root, style_seed, original, report, folder=folder)
    return audit_examples.render(comparison, images, independent=True, metadata=metadata)
