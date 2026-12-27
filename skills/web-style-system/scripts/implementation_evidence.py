"""Bind a Phase 3 report to measured local outputs and the exact, scoped source inputs."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys

from worksheet_io import file_hash, read_json, safe_local_path, scan_private, write_json
from worksheet_rules import _normalized


CONTROL_CHECKS = {"enabled", "unavailable", "processing", "selected", "validation-error",
                  "recovery", "repeat-activation", "focus", "keyboard"}
GAPS = {"blocked", "deferred", "excluded", "uninspected", "failed"}
METHODS = {"authorized-ui", "disposable-local-fixture", "native-render", "automated-local"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def digest(value):
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return sha256(encoded.encode("utf-8")).hexdigest()


def source_checkpoint(root, paths):
    require(paths and len(set(paths)) == len(paths), "List distinct scoped source inputs.")
    files = {name: file_hash(safe_local_path(root, name)) for name in paths}
    require(all(safe_local_path(root, n).relative_to(root).as_posix() == n for n in paths),
            "Use canonical project-relative file paths in the source checkpoint.")
    return dict(files=files, sha256=digest(files))


def checked_file(root, record):
    path = safe_local_path(root, record["path"])
    require(file_hash(path) == record["sha256"], "A captured artifact changed: " + record["path"])
    return path


def indexed(rows, label):
    require(isinstance(rows, list) and all(isinstance(r, dict) and text(r.get("id")) for r in rows),
            "Supply ID-based " + label)
    result = {r["id"]: r for r in rows}
    require(len(result) == len(rows), "Duplicate IDs in " + label)
    return result


def inspect_tests(root, descriptor, source, artifacts):
    path = safe_local_path(root, descriptor.get("testResults"), {".json"})
    artifacts.add(path)
    run = read_json(path)
    scan_private(run)
    require(run.get("sourceSha256") == source["sha256"], "Test results belong to another source checkpoint.")
    cases = indexed(run.get("cases"), "test cases")
    for case in cases.values():
        require(case.get("kind") in ("automated", "manual") and case.get("status") in GAPS | {"passed", "skipped"}
                and text(case.get("result")), "Each test or gap needs a kind, status and observed result.")
        if case["status"] in ("passed", "failed"):
            proof = checked_file(root, case["evidence"])
            require(case["evidence"]["path"] in descriptor["testEvidence"] and proof != path,
                    "Link the original test output separately from its index.")
            artifacts.add(proof)
    return cases


def required_checks(cases):
    """Use the source-bound test index and original outputs, never a summary assertion."""
    result = {}
    for purpose in ("regression", "security"):
        group = [case for case in cases.values() if case.get("purpose") == purpose]
        result[purpose] = bool(group) and all(case["status"] == "passed" for case in group)
    return result


def test_counts(cases):
    """Count manual and automated results once each. Keep explicit skips separate from other gaps."""
    return {status: sum(case["status"] == status for case in cases.values())
            for status in ("passed", "failed", "skipped", "blocked", "deferred", "excluded", "uninspected")}


def check_measurement(root, capture, source, raster_size):
    """Use the same image, source and viewport checks for every measured page."""
    require(capture.get("sourceSha256") == source["sha256"], "Measurement belongs to another source checkpoint.")
    checked_file(root, capture["image"])
    require(capture.get("method") in ("authorized-ui", "disposable-local-fixture", "native-render")
            and capture.get("stateOrigin") == "application-flow", "Use an observed application state.")
    context = capture["context"]
    observations = capture["sample"]
    viewport = context["viewport"]
    require(observations.get("viewport") == viewport and observations.get("scroll") == context["scroll"],
            "Caption viewport or scroll differs from the renderer measurements.")
    scale = capture.get("rasterScale")
    require(type(scale) in (float, int) and math.isfinite(scale) and scale > 0, "Record the actual screenshot raster scale.")
    frame = capture.get("imageBounds", dict(x=0, y=0, **viewport))
    if "imageCssBounds" in context:
        require(frame == context["imageCssBounds"], "The actual crop differs from the approved comparison area.")
    require(all(type(frame.get(k)) in (int, float) and math.isfinite(frame[k]) for k in ("x","y","width","height"))
            and frame["width"] > 0 and frame["height"] > 0
            and all(abs(raster_size[i] - frame[k] * scale) <= 1 for i, k in enumerate(("width", "height"))),
            "Image dimensions disagree with the capture's scale or bounds.")
    return observations, scale, frame


def measure_pair(root, pair, rule, source, artifacts, raster_size, historical_selector):
    """Check the report caption against the independent read-only measurement for this actual image."""
    path = safe_local_path(root, pair.get("measurement"), {".json"})
    capture = read_json(path)
    scan_private(capture)
    artifacts.add(path)
    require(capture.get("image", {}).get("path") == pair["actual"], "Measurement describes another image.")
    context = pair["context"]
    require(capture.get("context") == context, "Screenshot caption differs from the measured capture context.")
    observations, scale, frame = check_measurement(root, capture, source, raster_size)
    viewport = context["viewport"]
    binding = capture["binding"]
    require(binding.get("path") in source["files"], "Current binding is outside the scoped source checkpoint.")
    contents = safe_local_path(root, binding["path"]).read_text(encoding="utf-8-sig").splitlines()
    line = binding.get("line")
    require(type(line) is int and 0 < line <= len(contents) and text(binding.get("anchor"))
            and binding["anchor"] in contents[line - 1], "Stale source binding at the reported line.")
    selector = pair.get("selector")
    require(text(selector) and selector == binding.get("selector"), "Stale selector in the report caption.")
    objects = [o for o in observations["components"] if o["selector"] == selector]
    if not objects and "buttonInventory" in observations:
        from object_capture import buttons, inventory
        records = (inventory(observations) if "componentInventory" in observations else (buttons(observations),))
        objects = [o for group in records for o in group if o["selector"] == selector and o.get("bounds")]
    require(len(objects) == 1, "Current selector must resolve to the specific measured object.")
    obj = objects[0]
    native = capture["method"] == "native-render"
    require(native or text(obj.get("tag")), "Identify the measured element type for control-state checks.")
    control = obj.get("tag") in ("button", "input", "select", "textarea", "a", "summary") or obj.get("role") in (
        "button", "checkbox", "combobox", "menuitem", "radio", "switch", "tab", "textbox", "link", "slider")
    bounds = obj["bounds"]
    for coord, dim in (("x","width"), ("y","height")):
        require(type(bounds.get(coord)) in (int, float) and type(bounds.get(dim)) in (int,float)
                and bounds[dim] > 0 and frame[coord] <= bounds[coord]
                and bounds[coord] + bounds[dim] <= frame[coord] + frame[dim],
                "The reported object is clipped or outside its screenshot.")
    for key, expected in rule.items():
        measured = obj.get("styles", {}).get(key)
        require(text(measured) and _normalized(key, measured, obj) == _normalized(key, str(expected), obj),
                "Resolve the measured style and approved rule before verifying: " + key)
    if selector != historical_selector:
        require(pair.get("historicalSelector") == historical_selector, "Label the replaced audit selector as historical.")
    label = f"{context['page']} | {context['state']} | {context['engine']} | {viewport['width']} x {viewport['height']}"
    return dict(caption=label, selector=selector, source=f"{binding['path']}:{line}", actual=pair["actual"],
                reference=pair["reference"], historicalSelector=historical_selector if selector != historical_selector else None,
                comparisonScale=scale, changedControl=control, differences=pair.get("differences", ""))


def control_results(item, check_id, cases, expected_control, verified, approved_rules=None):
    controls = item.get("controlChecks", {})
    if check_id not in controls:
        applied = verified or item.get("status") == "implemented-unverified" or item.get("implemented") is True
        require(not expected_control or not applied, "Account for every applicable changed-control state and behavior.")
        return
    rows = controls[check_id]
    require(isinstance(rows, dict) and set(rows) == CONTROL_CHECKS, "Account for the complete control behavior matrix.")
    for criterion, row in rows.items():
        if row.get("status") == "not-applicable":
            require(text(row.get("reason")) and "caseId" not in row, "Explain why the control case does not apply.")
        elif row.get("status") in GAPS:
            require(text(row.get("reason")) and not verified, "An unavailable control check cannot count as verified.")
        else:
            case = cases.get(row.get("caseId"), {})
            require(row.get("status") == case.get("status") == "passed" and case.get("criterion") == criterion
                    and case.get("findingId") == item["id"] and case.get("checkId") == check_id
                    and case.get("method") in ("authorized-ui", "disposable-local-fixture")
                    and text(case.get("fixture")) and text(case.get("expected")),
                    "A passing control check needs an observed, scoped test of the relevant behavior.")
            if approved_rules is not None and criterion not in ("repeat-activation", "keyboard", "recovery"):
                appearance = case.get("appearance", {})
                rule = approved_rules.get(appearance.get("ruleId"))
                measured = appearance.get("styles", {})
                require(rule and text(appearance.get("selector")) and measured and
                        all(key in measured and _normalized(key, str(measured[key]), appearance) ==
                            _normalized(key, str(value), appearance) for key, value in rule["expected"].items()),
                        "The control state needs observed appearance linked to its approved rule.")
    if verified:
        require(any(r["status"] == "passed" for r in rows.values()), "A changed control needs an observed applicable state.")


def owner_status(value, candidate):
    if value is None:
        return {"status": "pending"}
    require(isinstance(value, dict) and value.get("status") in ("pending","accepted","partial","declined"), "Unknown owner acceptance.")
    if value["status"] != "pending":
        require(value.get("sourceSha256") == candidate and all(text(value.get(k)) for k in ("by","at","scope","messageRef")),
                "Owner acceptance requires the actual scoped response for this source checkpoint.")
    return value


def coverage(conditions, groups, findings, cases, owner):
    def counts(key):
        buckets = {}
        for c in conditions:
            buckets.setdefault(c[key], []).append(c["status"])
        return {"verified": sum(all(v == "verified" for v in values) for values in buckets.values()), "selected": len(buckets)}
    def applied(f):
        if f["status"] in ("verified", "implemented-unverified"):
            return True
        return f.get("implemented") is True
    implemented_counts = [sum(applied(findings[k]) for k in ids) for ids in groups]
    implemented = sum(number == len(ids) for ids, number in zip(groups, implemented_counts))
    partial = sum(0 < number < len(ids) for ids, number in zip(groups, implemented_counts))
    automated = [c for c in cases.values() if c["kind"] == "automated"]
    return dict(verified=sum(f["status"] == "verified" for f in findings.values()), total=len(findings),
                correctionGroups={"implemented": implemented, "partial": partial, "approved": len(groups)},
                pages=counts("page"), consumers=counts("consumer"), states=counts("condition"),
                automatedTests={"passed": sum(c["status"] == "passed" for c in automated), "recorded": len(automated)},
                ownerAcceptance=owner)


def report_identity(inputs):
    return "Review SHA-256 " + digest(inputs)


def report_summary(coverage):
    groups = coverage["correctionGroups"]
    lines = [f"Approved correction groups implemented: {groups['implemented']} of {groups['approved']} ({groups['partial']} partial)"]
    prefix = "Fictional fixture" if coverage["evidenceMode"] == "fictional" else "Selected application"
    for key in ("pages", "consumers", "states"):
        count = coverage[key]
        lines.append(f"{prefix} {key} verified: {count['verified']} of {count['selected']}")
    tests = coverage["automatedTests"]
    if "implementationVisual" in coverage:
        report = coverage["implementationVisual"]
        counts = report["coverage"]["measurements"]
        total = counts["total"] if counts["total"] is not None else "unknown"
        lines.append(f"Visual measurements checked: {counts['checked']} of {total}")
        lines.append("Selected visual checks: " + ("ready for review" if report["ready"] else "open"))
    if "objectReview" in coverage:
        review = coverage["objectReview"]
        lines.append(f"Buttons verified: {review['buttonsVerified']} of {review['buttons']}")
        lines.append(f"Objects verified: {review['verified']} of {review['total']} ({review['open']} open)")
        if not review["scopeKnown"]:
            lines.append("Object coverage is incomplete.")
    lines.append(f"Automated tests passed: {tests['passed']} of {tests['recorded']} recorded")
    lines.append("Owner visual acceptance: " + coverage["ownerAcceptance"]["status"])
    lines.append("PDF pages inspected: see the final inspection receipt")
    return lines


def _pixels(image):
    rgb = image.convert("RGB")
    try:
        return (rgb.size, sha256(rgb.tobytes()).digest())
    finally:
        rgb.close()


def embedded_pair(root, pdf, number, pair, inspection):
    """Match separate painted image occurrences, allowing a recorded full-raster inspection of composed pages."""
    try:
        import pypdfium2 as pdfium
        from PIL import Image
    except ImportError:
        pdfium = None
    painted = []
    if pdfium:
        with pdfium.PdfDocument(pdf) as doc:
            page = doc[number - 1]
            try:
                for image in page.get_objects(filter=[pdfium.raw.FPDF_PAGEOBJ_IMAGE]):
                    bitmap = image.get_bitmap()
                    with bitmap.to_pil() as decoded:
                        painted.append((_pixels(decoded), tuple(image.get_bounds())))
            finally:
                page.close()
        require(painted, "The caption page contains no actual screenshot images.")
        expected = []
        for key in ("reference", "actual"):
            with Image.open(safe_local_path(root, pair[key])) as img:
                expected.append(_pixels(img))
        for i, (left, a) in enumerate(painted):
            for j, (right, b) in enumerate(painted):
                if i == j or (left, right) != tuple(expected):
                    continue
                separate = a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]
                if separate and all(abs((a[k+2]-a[k]) - (b[k+2]-b[k])) <= 1 for k in (0,1)):
                    return "matched embedded pair"
        if len(painted) >= 2 and all(any(sig == target for sig, _ in painted) for target in expected):
            raise ValueError("Present the actual reference and implementation at the same scale in distinct positions.")
    # A flattened page/overlay or alternate renderer can lose the original image bytes.
    # Label this as direct reviewer inspection of the verified page raster.
    review = inspection["pages"][number-1]
    for attestation in review.get("comparisonReviews", []):
        if (attestation.get("findingId") == pair["findingId"] and attestation.get("checkId") == pair["checkId"]
                and attestation.get("imageSha256") == review["imageSha256"] and text(attestation.get("reason"))
                and all(attestation.get(k) is True for k in ("bothImagesVisible","scaleMatches","objectsComplete"))):
            return "reviewer inspected final page raster"
    raise ValueError("Could not match the image pair on its caption page. Inspect the actual final raster and record its comparison review.")


def validate_report(root, inputs, pdf, handoff, inspection):
    """Bind hand-authored or generated PDF to the same source/captions as the verified records."""
    from guided import pdf_page_text
    try:
        import pypdfium2 as pdfium
    except ImportError:
        require(shutil.which("pdfinfo"), "PDF identification needs local PDFium or Poppler.")
        info = subprocess.run(["pdfinfo", str(pdf)], check=True, capture_output=True).stdout
        count = int(re.search(rb"(?m)^Pages:\s*(\d+)", info)[1])
    else:
        with pdfium.PdfDocument(pdf) as doc:
            count = len(doc)
    pages = ["".join(pdf_page_text(pdf, page).split()) for page in range(1, count + 1)]
    stamp = report_identity(inputs)
    release_text = handoff.read_text(encoding="utf-8")
    require(any("".join(stamp.split()) in page for page in pages) and stamp in release_text,
            "Report or release handoff belongs to another source, plan, evidence or ledger.")
    if inputs["coverage"]["evidenceMode"] == "fictional":
        require(any("fictional" in page.lower() for page in pages) and "fictional" in release_text.lower(),
                "Identify fictional evidence in the PDF and release handoff.")
    for field in ("version", "environment", "releaseScope", "sourceSha256"):
        require(inputs[field] in release_text, "Release handoff lacks the candidate's " + field + ".")
    for line in inputs["reportSummary"]:
        require(any("".join(line.split()) in page for page in pages), "Missing owner-facing PDF count: " + line)
    checks = []
    for pair in inputs["captions"]:
        labels = [pair[k] for k in ("caption", "selector", "source", "findingId")]
        labels += ["Approved reference", "Actual implementation"]
        matches = [i for i,page in enumerate(pages, 1) if all("".join(label.split()) in page for label in labels)]
        require(matches,
                "Final PDF is missing a measured caption, finding ID, current selector or source reference.")
        result = None
        for number in matches:
            try:
                result = embedded_pair(root, pdf, number, pair, inspection)
            except ValueError:
                if number == matches[-1]:
                    raise
                continue
            break
        checks.append(dict(findingId=pair["findingId"],checkId=pair["checkId"],page=number,method=result))
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    snapshot = commands.add_parser("checkpoint")
    snapshot.add_argument("project", type=Path)
    snapshot.add_argument("--source", action="append", required=True)
    make = commands.add_parser("prepare")
    make.add_argument("state", type=Path)
    make.add_argument("descriptor", type=Path)
    standalone = commands.add_parser("prepare-standalone", help="Use existing exported approvals for an expressly requested Phase 3")
    verify = commands.add_parser("verify-standalone", help="Check a finished standalone Phase 3 package")
    for command in (standalone, verify):
        command.add_argument("project", type=Path)
        command.add_argument("descriptor", type=Path)
        command.add_argument("--style-approval", type=Path, required=True)
        command.add_argument("--fix-approval", type=Path, required=True)
    for command in (snapshot, make, standalone):
        command.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.action == "checkpoint":
        write_json(args.out, source_checkpoint(args.project.resolve(), args.source))
        return
    from guided_packages import implementation_inputs, inspect_bundle
    if args.action in ("prepare-standalone", "verify-standalone"):
        inputs = (args.project.resolve(), read_json(args.descriptor), read_json(args.style_approval), read_json(args.fix_approval))
        if args.action == "verify-standalone":
            root, descriptor, style, fixes = inputs
            finished = inspect_bundle(root, 3, descriptor, style, fixes)
            print(json.dumps(finished, indent=2))
        else:
            model, _ = implementation_inputs(*inputs, {})
            if "implementationVisual" in model["coverage"]:
                from implementation_cycle import examples
                examples(*inputs, model, create=True)
            write_json(args.out, model)
            print("\n".join(model["reportSummary"]))
            print(report_identity(model))
        return
    from guided import active_approval, load, lock
    state = load(args.state)
    root, approval = active_approval(args.state, 2)
    descriptor = read_json(args.descriptor)
    inputs, _ = implementation_inputs(root, descriptor, state["approvals"]["1"], approval, {})
    with lock(args.state):
        require(load(args.state)["revision"] == state["revision"], "Review changed; check stop status before continuing.")
        if "implementationVisual" in inputs["coverage"]:
            from implementation_cycle import examples
            examples(root, descriptor, state["approvals"]["1"], approval, inputs, create=True)
        write_json(args.out, inputs)
    print("\n".join(inputs["reportSummary"]))
    print(report_identity(inputs))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError) as exc:
        sys.exit("Implementation evidence: " + str(exc))
