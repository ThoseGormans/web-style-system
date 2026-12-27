"""Compare the private Phase 1 inventory with fresh Phase 2 observations. Never grant an edit."""
from collections import defaultdict
from hashlib import sha256
import json
from math import isfinite

import object_review
from worksheet_evidence import _image_receipt
from worksheet_io import read_json, safe_local_path, scan_private

RECOMMENDATION = "Restore the approved shared style on this occurrence. Preserve all other decisions."

def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _observations(folder, audit, report=None):
    """Read the same check's linked samples and images. Never infer a match from coverage totals."""
    samples, images = {}, {}
    observations = {}
    for page in audit["pages"]:
        for check in page["checks"]:
            if check["disposition"] != "reviewed":
                continue
            if report:
                view = report["checks"][check["id"]]
                if view["status"] != "measured" or not view["dom"]:
                    continue
            ctx = {k:check[k] for k in object_review.CONTEXT if k in check}
            ctx["page"] = page["route"]
            paths = {e["path"]:e for e in check["evidence"] if e.get("path")}
            measurements = {}
            pictures = {}
            for name, item in paths.items():
                if name.lower().endswith(".json"):
                    if name not in samples:
                        data = read_json(safe_local_path(folder, name, {".json"}))
                        samples[name] = data if isinstance(data, dict) and data.get("schemaVersion") == "dom-sample-1.0" else None
                    sample = samples[name]
                    if sample is not None:
                        scan_private(sample)
                        measurements[name] = sample
                elif name.lower().endswith((".png",".jpeg",".jpg",".webp")):
                    digest, size = _image_receipt(folder, name, images)
                    pictures[name] = (digest, size, item.get("capture"))
            if not measurements:
                continue
            _require(len(measurements) == 1, "Use one complete DOM sample per check. Split distinct views into separate checks.")
            name, sample = next(iter(measurements.items()))
            digest = sample.get("imageSha256")
            current = None
            if digest is not None and pictures:
                matches = [key for key, (value, _, meta) in pictures.items() if value == digest and meta]
                _require(len(matches) == 1, "Bind the worksheet sample to its current image and measured context.")
                current = matches[0]
                _, size, meta = pictures[current]
                context = meta["context"]
                _require(meta.get("imageSha256") == digest and all(context.get(k) == v for k,v in ctx.items()),
                         "The worksheet image belongs to a different capture or state.")
                scale = meta.get("rasterScale")
                box = context.get("imageCssBounds", context["viewport"])
                _require(type(scale) in (float,int) and isfinite(scale) and scale > 0 and
                         all(abs(px - box[k]*scale) <= 1 for px,k in zip(size, ("width","height"))),
                         "The worksheet capture size differs from its image.")
                ctx = context
            _require(all(ctx.get(k) == sample.get(k) for k in ("viewport","scroll")),
                     "Worksheet measurement and check use different views.")
            observations[check["id"]] = dict(page=page, check=check, current=current, measurement=name,
                pictures=pictures, capture=dict(context=ctx, sample=sample), checkId=check["id"])
    return observations


def _pending(row, differences, observation, reference):
    """One precise pending finding per occurrence. Group them by style in the owner summary."""
    check, page = observation["check"], observation["page"]
    key = sha256((row["id"] + "\0" + check["id"]).encode()).hexdigest()[:24]
    comparison = dict(reference=reference, current=observation["current"], measurement=observation["measurement"],
                      context=observation["capture"]["context"])
    files = {comparison[k] for k in ("reference", "current", "measurement")}
    return dict(id="worksheet-" + key, object=row["objectId"], ruleId=row["styleId"],
                selector=row["selector"], kind="button" if row["button"] else "other",
                classification="confirmed", priority="medium", pageIds=[page["id"]], checkIds=[check["id"]],
                current=dict(summary="Measured on this view", provenance="rendered",
                             styles={k:v["actual"] for k,v in differences.items()}),
                expected=dict(summary="Approved worksheet values", styles={k:v["expected"] for k,v in differences.items()}),
                recommendation=RECOMMENDATION,
                recommendationStatus="pending", comparison=comparison,
                evidence=[e for e in check["evidence"] if e.get("path") in files])


def _candidate(row, result, observation, seed, expected_image=None):
    if (not observation or not observation["current"] or row["decision"] != "approved"
            or result["status"] != "style changed" or not row["enumerated"] or not row["baseline"]):
        return None
    check = observation["check"]
    if any(part["status"] not in ("complete", "not-applicable") for part in check["coverage"].values()):
        return None
    differences = {k:v for k,v in result["differences"].items() if k in row["target"]}
    if not differences or any(not isinstance(v["actual"], str) or not v["actual"].strip() for v in differences.values()):
        return None
    context = observation["capture"]["context"]
    hashes = {r["image"]["sha256"] for r in seed["references"].get(row["styleId"], []) if r["context"] == context}
    if expected_image:
        hashes.intersection_update([expected_image])
    reference = next((p for p,(digest,_,_) in observation["pictures"].items()
                      if digest in hashes and p != observation["current"]), None)
    if reference:
        return _pending(row, differences, observation, reference)


def _covers(finding, candidate):
    """Do not allow a wider selector, different measurement or additional property to borrow approval."""
    return bool(candidate and all(finding.get("comparison", {}).get(k) == value
                                  for k, value in candidate["comparison"].items())
                and all(finding[side].get("styles") == candidate[side]["styles"] for side in ("current", "expected")))


def _conflicts(rows, context=object_review.CONTEXT):
    """A proposed edit cannot change another decision for the same property in the same view."""
    claims = defaultdict(list)
    for row in rows:
        if row["disposition"] == "excluded":
            continue
        view = json.dumps([row.get(k) for k in context], sort_keys=True)
        for prop, value in row["target"].items():
            claims[view, row["selector"], prop].append((row["id"], row["decision"], value))
    conflicts = defaultdict(set)
    for (_, _, prop), group in claims.items():
        if len(group) > 1 and any(decision != "approved" or value != group[0][2] for _, decision, value in group):
            for key, decision, _ in group:
                if decision == "approved":
                    conflicts[key].add(prop)
    return conflicts


def inspect(folder, audit, seed, report=None):
    sheet = seed.get("objectWorksheet")
    if not sheet or not (any(c.get("enumerated") for c in sheet.get("conditions", ())) or
                         any(r.get("enumerated") for r in sheet["rows"]) or sheet.get("application")):
        return {}
    observations = _observations(folder, audit, report)
    references = {r["rowId"]:r["referenceSha256"] for r in report["results"]} if report else {}
    context = object_review.CONTEXT
    if report:
        # Use the exact current occurrence, never turn a shared selector into blanket authority.
        paths = {r["rowId"]:r["selector"] for r in report["results"] if r["selector"]}
        sheet = dict(sheet, rows=[dict(r,selector=paths.get(r["id"],r["selector"])) for r in sheet["rows"]])
        context = (*context, "viewId", "visualContext")
    summary, results = object_review.reconcile(sheet, audit, list(observations.values()), context_fields=context)
    if report and not report["complete"]:
        summary["scopeKnown"] = False
    links = {entry["id"]:entry["checkIds"] for entry in audit["inventoryReconciliation"]}
    checks = {c["id"] for p in audit["pages"] for c in p["checks"] if c["disposition"] != "excluded"}
    linked = {key for ids in links.values() for key in ids}
    if (not checks <= linked or any(not observations.get(cid, {}).get("current") for cid in checks)
            or any(part["status"] not in ("complete","not-applicable")
                   for item in observations.values() for part in item["check"]["coverage"].values())):
        summary["scopeKnown"] = False
    rows = {r["id"]:r for r in sheet["rows"]}
    conflicts = _conflicts(rows.values(),context)
    matches = defaultdict(list)
    conditions = defaultdict(set)
    for entry in audit["inventoryReconciliation"]:
        for key in entry["checkIds"]:
            conditions[key].add(entry["id"])
    allowed = {r["id"]:set(r.get("conditions", links)) for r in seed["style"]["rules"]}
    for result in results:
        row = rows.get(result["id"])
        if not row:
            continue
        # One observation can justify a proposal only for its own recorded context.
        ids = links[row["conditionId"]]
        for cid in ids:
            key = (cid, row["selector"], row["styleId"])
            candidate = None
            if conflicts.get(row["id"], set()).intersection(result["differences"]):
                summary["scopeKnown"] = False
            elif len(ids) == 1 and conditions[cid] <= allowed.get(row["styleId"], set()):
                candidate = _candidate(row, result, observations.get(cid), seed, references.get(row["id"]))
            matches[key].append(candidate)

    represented, holds = defaultdict(set), set()
    for finding in audit["findings"]:
        for cid in finding["checkIds"]:
            key = (cid, finding["selector"], finding["ruleId"])
            represented[key].add(finding["id"])
            candidates = matches.get(key, [])
            if len(candidates) != 1 or not _covers(finding, candidates[0]):
                holds.add(finding["id"])
    for ids in represented.values():
        if len(ids) > 1:
            holds.update(ids)
    pending = [items[0] for key,items in matches.items() if key not in represented and len(items) == 1 and items[0]]
    return dict(objectReview=summary, objectResults=results, objectWorksheetSha256=sheet.get("sha256"),
                objectHolds=sorted(holds), objectPending=pending)


def complete(audit, counts):
    """Prepare a new audit before rendering. Existing decisions, evidence and files remain immutable."""
    checks = {c["id"]:(p,c) for p in audit["pages"] for c in p["checks"]}
    for finding in counts.get("objectPending", []):
        page, check = checks[finding["checkIds"][0]]
        check["findingIds"].append(finding["id"])
        if page["disposition"] == "reviewed-no-change":
            page["disposition"] = "reviewed-findings"
        audit["findings"].append(finding)
    report = counts.get("objectReview")
    if report and audit["run"]["status"] == "complete":
        paired = {f["id"] for f in audit["findings"] if f["classification"] == "confirmed"
                  and f.get("comparison", {}).get("current")}
        if (not report["scopeKnown"] or counts["objectHolds"] or
                len(report.get("openRows", [])) > len(paired) or
                any(r["status"] != "style changed" for r in report.get("openRows", []))):
            audit["run"]["status"] = "complete-with-gaps"
    return audit
