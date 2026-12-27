"""Private Phase 3 comparisons from checked audit, approval and working-copy evidence."""
from hashlib import sha256
from io import BytesIO

import audit_capture
import audit_examples
from design_guide import _image, _png
from verify_state import require
from visual_audit import APPROVED, CHECKED
from visual_standards import _display, owner_measure


REPORT = "IMPLEMENTATION-VISUAL.html"


def _observed(measure):
    if measure.get("status") not in CHECKED or measure.get("actual") is None:
        return "Unverified"
    return _display(measure["actual"], measure.get("unit"))


def _detail(measure, earlier, change):
    display = owner_measure(measure)
    expected = display["proposed"]
    if display["tolerance"]:
        expected += " · " + display["tolerance"]
    status = measure["status"]
    result = {"match": "Matches", "exception": "Exception kept", "retained": "Kept",
              "difference": "Different"}.get(status, "Unverified")
    result = {"verified": "Corrected", "failed": "Still different", "regression": "New difference",
              "unapproved change": "Changed outside approval", "unverified": "Unverified"}.get(change, result)
    return dict(label=display["name"], before=_observed(earlier), actual=_observed(measure),
                expected=expected, status=result, axis=display["axis"])


def render(root, audit_folder, style_seed, before, report) -> str:
    """Never substitute an earlier screenshot for an unavailable implementation."""
    images, groups = {}, {}
    pages = {page["id"]: page for page in style_seed.get("approvedPages", [])}
    rules = {rule["id"]: rule for rule in style_seed["style"]["rules"]}
    prior = {row["rowId"]: row for row in before["results"]}
    changes = {m["id"]: m["status"] for m in report["changes"]}

    def image(base, path, digest):
        key = (base, path, digest)
        if key not in images:
            data = audit_capture.evidence_path(base, path).read_bytes()
            require(sha256(data).hexdigest() == digest, "Restore the exact checked image.")
            images[key] = _png(_image(BytesIO(data)))
        return key

    for item in report["results"]:
        decision = item["decision"]
        if item["status"] == "excluded" or not item["measures"] or decision not in APPROVED | {"keep-current"}:
            continue
        rule = rules.get(item["ruleId"], {})
        group = groups.setdefault(item["ruleId"], dict(name=rule.get("description", "Retained appearance"),
            impact=rule.get("rule", {}).get("useWhen", "Keep the recorded appearance."), examples=[]))
        earlier = prior.get(item["rowId"], {})
        cid = item["checkId"]
        old = before["checks"].get(cid, {})
        new = report["checks"].get(cid, {})
        page = pages.get(item["previewId"])
        previous = {}
        example = dict(label=item["label"], context=item["context"], before=None, reference=None, actual=None,
                       beforeBox=None, referenceBox=None, actualBox=None)
        if old.get("status") == "measured" and earlier.get("checkId") == cid:
            previous = {m["id"]: m for m in earlier["measures"]}
            example.update(before=image(audit_folder, old["image"], old["imageSha256"]), beforeBox=earlier["box"])
        if new.get("status") == "measured":
            if example["before"]:
                require(audit_capture.matches(old["context"], new["context"]),
                        "Use the same view and conditions as the audit.")
            example.update(actual=image(root, new["image"], new["imageSha256"]), actualBox=item["box"])
        context = new.get("context") or old.get("context")
        if page and decision in APPROVED and context and audit_capture.matches(page["context"], context):
            receipt = page["proposed"]
            require(item["referenceSha256"] == receipt["sha256"], "Restore the approved design example.")
            example.update(reference=image(root, receipt["path"], receipt["sha256"]), referenceBox=item["referenceBox"])
        example["details"] = [_detail(m, previous.get(m["id"], {}), changes[m["id"]]) for m in item["measures"]]
        group["examples"].append(example)

    for group in groups.values():
        statuses = [d["status"] for example in group["examples"] for d in example["details"]]
        group["recommendation"] = " · ".join(f"{status} ({statuses.count(status)})" for status in dict.fromkeys(statuses))
    limits = list(dict.fromkeys([*report["blockers"], *report["limits"]]))
    data = dict(coverage=report["coverage"], limits=limits, groups=list(groups.values()))
    return audit_examples.render(data, images, implementation=True)
