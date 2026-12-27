"""Bind guided approvals to the actual reviewed files. Offline; no application actions."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import design_guide
import visual_standards
import phase1_review
import implementation_evidence as implementation
import object_audit
import audit_capture
import visual_audit
import object_review
from specialist_reviews import ordered_roles, review_specialists
import stage1
from verify_state import digest
from worksheet_evidence import _image_receipt, audit_capture_check
import phase1_inventory as discovery
from worksheet_io import file_hash, read_json, safe_local_path, scan_private, write_json
from worksheet_rules import _resolve


def require(ok, message):
    if not ok:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def indexed(rows, name):
    require(isinstance(rows, list), f"{name} must be a list.")
    result = {}
    for row in rows:
        require(isinstance(row, dict) and nonempty(row.get("id")) and row["id"] not in result,
                f"Missing or duplicate ID in {name}.")
        result[row["id"]] = row
    return result


def path_in(root, base, name):
    path = safe_local_path(base, name)
    require(path.is_relative_to(root), "Artifact outside the project.")
    return path


def artifact(root, path):
    return {"path": path.relative_to(root).as_posix(), "sha256": file_hash(path)}


def alias(root, folder, name):
    legacy = name.replace("AI-", "CODEX-", 1)
    names = [n for n in (name, legacy) if (folder / n).is_file()]
    require(names, f"Missing {name} or its CODEX alias.")
    paths = [path_in(root, folder, n) for n in names]
    if len(paths) == 2:
        require(file_hash(paths[0]) == file_hash(paths[1]), "AI and CODEX handoffs disagree.")
    return paths[0]


def capture_paths(root, paths, files):
    for path in paths:
        item = artifact(root, path)
        files["evidence:" + item["path"]] = item


def check_inspection(root, pdf, inspection, files, expected_count=None):
    record = read_json(inspection)
    pages = record["pages"]
    count = len(pages) if expected_count is None else expected_count
    require(type(count) is int and count > 0, "Cannot approve an empty PDF.")
    stage1.verify_pdf_pages(pdf, inspection, count)
    if "previousInspectionSha256" in record:
        capture_paths(root, [path_in(root, inspection.parent, "previous-inspection.json")], files)
    capture_paths(root, (path_in(root, inspection.parent, f"page-{i}.png") for i in range(1, count + 1)), files)
    return count


def inspect_style(root, descriptor, folder, files):
    manifest = path_in(root, root, descriptor["manifest"])
    checked_folder, build, data, stats = stage1.verify_pack(manifest, folder.parent)
    require(checked_folder == folder, "Descriptor must name the exact versioned pack.")
    files["manifest"] = artifact(root, manifest)
    files["build"] = artifact(root, path_in(root, folder, "build.json"))
    if "objectWorksheetSha256" in build:
        files["objectWorksheet"] = artifact(root, path_in(root, folder, stage1.OBJECT_WORKSHEET))
        require(files["objectWorksheet"]["sha256"] == build["objectWorksheetSha256"],
                "Phase 1 object worksheet changed.")
    logical = {"STYLE-STANDARD.pdf": "pdf", "proposed.css": "css", "AI-AUDIT-PROMPT.md": "handoff",
               "DECISION-REGISTER.json": "register"}
    for name, expected_hash in build["artifacts"].items():
        record = artifact(root, path_in(root, folder, name))
        require(record["sha256"] == expected_hash, f"Build hash mismatch for {name}.")
        files[logical.get(name, name)] = record
    require(set(logical.values()) <= files.keys(), "Rebuild the guided pack with the decision register and handoff.")
    register = read_json(path_in(root, root, files["register"]["path"]))
    worksheet = data["worksheet"]
    require(worksheet.get("reviewMode") == "guided", "Build a fresh guided worksheet covering the guided topics.")
    expected = stage1.decision_register(data, files["css"]["sha256"], files["pdf"]["sha256"])
    require(digest(register) == digest(expected),
            "Register differs from the actual rules, evidence, decisions, CSS or PDF.")
    rules = indexed(worksheet["rules"], "worksheet rules")
    specimens = []
    for sheet in data["sheets"]:
        for side in (sheet, sheet.get("reference") or {}):
            if side.get("image"):
                specimens.append(path_in(root, manifest.parent, side["image"]))
    coverage = worksheet["coverage"]
    if stats.get("inventory"):
        files["discovery"] = artifact(root, path_in(root, manifest.parent, coverage["discovery"]["path"]))
        specimens.extend(path_in(root, manifest.parent, c["image"]) for c in coverage.get("captures", []))
        ledger = read_json(root / files["discovery"]["path"])
        for entry in [*ledger["inputs"].values(), *ledger["history"]]:
            if entry.get("evidence"):
                specimens.append(path_in(root, manifest.parent, entry["evidence"]["path"]))
        specimens.extend(path_in(root, manifest.parent, item["path"]) for item in ledger["priorRules"])
    for row in worksheet["coverage"]["rows"]:
        if row.get("sourceEvidence"):
            specimens.append(path_in(root, manifest.parent, row["sourceEvidence"]["path"]))
    capture_paths(root, specimens, files)
    extra = {}
    if "designGuide" in build:
        extra["designGuide"] = design_guide.baseline(root, manifest, folder, build, files, descriptor.get("guideInspection"))
        if "guideInspection" in files:
            design_guide.check_inspection(folder, build, root / files["guideInspection"]["path"])
    return dict(**extra, version=data["version"], items=rules, owner=worksheet["owner"], tokens=worksheet["tokens"],
                coverage=stats, inventory=worksheet["coverage"]["rows"], pageCount=build["pageCount"],
                decisionHistory=register.get("decisionHistory", []))


def bind_selection(bundle, ids, scope):
    """Restrict even a fully prepared plan to the precise IDs the owner accepted."""
    require(nonempty(scope) and isinstance(ids, list) and all(nonempty(i) for i in ids)
            and len(ids) == len(set(ids)), "Approval needs scoped, distinct IDs.")
    require(set(ids) <= bundle["items"].keys(), "Approval includes an unknown ID.")
    if bundle["phase"] == 1:
        return {key: bundle["items"][key] for key in ids}
    require(bundle["phase"] == 2 and "fixes" in bundle, "Reconcile a versioned implementation plan first.")
    require(set(ids) <= bundle["fixes"].keys(), "A selected ID is outside the reconciled plan.")
    return {key: {"finding": bundle["items"][key], "fix": bundle["fixes"][key]} for key in ids}


def verify_evidence(root, bundle):
    """Check saved receipts and live source files without rendering or amending the report."""
    measured = "implementationVisual" in bundle.get("coverage",{})
    for receipt in bundle["artifacts"].values():
        if measured:
            audit_capture.evidence_path(root,receipt["path"])
        implementation.checked_file(root, receipt)
    if "sourceSha256" in bundle:
        source = read_json(safe_local_path(root, bundle["descriptor"]["sourceCheckpoint"], {".json"}))
        if measured:
            for name in source["files"]:
                audit_capture.evidence_path(root,name)
        require(source["sha256"] == bundle["sourceSha256"] and
                source == implementation.source_checkpoint(root, list(source["files"])),
                "Source checkpoint changed. Refresh affected tests and captures.")


def recover_test_counts(root, report):
    """Read a verified pre-summary report in memory, leaving its signed inputs unchanged."""
    counts = report.get("coverage", {})
    descriptor = report["descriptor"]
    if ("tests" in counts and "requiredChecks" in counts) or not report.get("sourceSha256") or not descriptor.get("testResults"):
        return
    cases = implementation.inspect_tests(root, descriptor, {"sha256": report["sourceSha256"]}, set())
    counts["tests"] = implementation.test_counts(cases)
    counts["requiredChecks"] = implementation.required_checks(cases)


def audit_binding(approval):
    """Keep the displayed choice and any narrower selection bound to the inspected files."""
    files = approval["bundle"]["artifacts"]
    return digest([visual_audit.VERSION, files["audit"], files["plan"], files["visualExamples"],
                   approval["by"], approval["at"], approval["ids"], approval["selection"],
                   approval["scope"], approval["decisionScopes"], approval["reply"], approval["messageRef"],
                   approval["reviewDigest"], approval["summarySha256"]])


def verify_frozen(root, approval):
    root = Path(root).resolve()
    require(isinstance(approval, dict), "Missing frozen approval; dependent work is blocked.")
    bundle = approval["bundle"]
    require(nonempty(approval.get("by")) and nonempty(approval.get("at")), "Missing recorded approval.")
    expected = bind_selection(bundle, approval["ids"], approval["scope"])
    require(approval.get("selection") == expected, "Frozen selection disagrees with the approved IDs or values.")
    for key, saved in bundle["artifacts"].items():
        path = path_in(root, root, saved["path"])
        require(file_hash(path) == saved["sha256"], f"Frozen {key} changed. Stop dependent work.")
    if bundle["phase"] == 1:
        files = bundle["artifacts"]
        if "discovery" in files:
            manifest = path_in(root, root, files["manifest"]["path"])
            data = read_json(manifest)
            coverage = data["worksheet"]["coverage"]
            require(coverage["rows"] == bundle["inventory"] and
                    coverage["discovery"]["sha256"] == files["discovery"]["sha256"] and
                    discovery.reconcile(data, manifest.parent, coverage) == bundle["coverage"]["inventory"],
                    "Frozen discovery, consumer inventory or approvals changed.")
        build = read_json(path_in(root, root, files["build"]["path"]))
        if "designGuide" in build or "designGuide" in bundle:
            frozen = {"css": files["css"]}
            guide = design_guide.baseline(root, root / files["manifest"]["path"],
                                          (root / files["build"]["path"]).parent, build, frozen,
                                          bundle["descriptor"].get("guideInspection"))
            require(digest(guide) == digest(bundle.get("designGuide")) and all(files.get(k) == v for k,v in frozen.items()),
                    "Frozen design guide or approved page references changed.")
            if "visualStandards" in guide:
                require(guide["inspected"] and guide["pages"] and approval.get("standardsSha256") and
                        approval["standardsSha256"] == visual_standards.binding(approval),
                        "Restore the exact scoped visual approval and evidence.")
                visual_standards.approved(approval)
            if guide["pages"]:
                plans = read_json(root / files["manifest"]["path"])["worksheet"].get("proposalReview")
                if plans:
                    expected = {k:sorted(phase1_review.applicable(plans[k])) for k in approval["ids"]}
                    require(plans == bundle.get("proposalReview") and approval.get("conditions") == expected,
                            "Approved page conditions changed. Restore the original scope.")
                if "guideDecisions" in approval:
                    require(approval["scope"] == design_guide.PACKAGE_SCOPE, "Approved design package scope changed.")
                groups = approval.get("guideDecisions") or bundle["decisionHistory"]["items"]
                design_guide.verify_scope(root, approval["guideScope"], bundle, groups)
                scopes = {m:g["scope"] for g in groups if g["choice"] in ("approved", "retained") for m in g["members"]}
                require(scopes == approval["decisionScopes"] and set(scopes) == set(approval["ids"]),
                        "Approved design decisions differ from the displayed scope.")
        require(build.get("objectWorksheetSha256") == files.get("objectWorksheet", {}).get("sha256"),
                "Frozen object worksheet differs from its Phase 1 build.")
        require(build.get("version") == bundle["version"] and build.get("manifestSha256") == files["manifest"]["sha256"],
                "The frozen version or source worksheet differs from its build record.")
        require(build["artifacts"]["proposed.css"] == files["css"]["sha256"]
                and build["artifacts"]["STYLE-STANDARD.pdf"] == files["pdf"]["sha256"],
                "Approval and build record disagree on the final PDF or stylesheet hash.")
        register = read_json(path_in(root, root, files["register"]["path"]))
        require(("standardVersion" in register) == ("visualStandards" in bundle.get("designGuide", {}))
                == ("standardsSha256" in approval), "Restore the original visual standard version.")
        if "objectWorksheet" in files:
            history = register.get("decisionHistory")
            choices = history["items"] if isinstance(history, dict) else []
            kept = [key for choice in choices if choice.get("keepCurrent") for key in choice["members"]]
            require(approval.get("keepCurrentIds", []) == kept and set(kept).isdisjoint(approval["ids"]),
                    "Keep current must match the frozen owner's decisions and cannot authorize a change.")
        require(register["owner"] == approval["by"] and register["version"] == bundle["version"]
                and register["tokens"] == bundle["tokens"] and register["coverage"]["rows"] == bundle["inventory"]
                and digest({d["id"]: d["rule"] for d in register["decisions"]}) == digest(bundle["items"]),
                "Frozen owner, version, rule values or condition inventory differs from its decision register.")
    elif bundle["phase"] == 2:
        files = bundle["artifacts"]
        plan = read_json(path_in(root, root, files["plan"]["path"]))
        audit = read_json(path_in(root, root, files["audit"]["path"]))
        if "visualAudit" in audit or "visualAudit" in bundle.get("coverage",{}):
            report = audit["visualAudit"]
            require(approval.get("auditSha256") == audit_binding(approval)
                    and approval["decisionScopes"].keys() == approval["selection"].keys()
                    and digest(report) == digest(bundle["coverage"].get("visualAudit"))
                    and not set(approval["ids"]).intersection(bundle["coverage"]["objectHolds"])
                    and all(visual_audit.eligible(report, bundle["items"][key]) for key in approval["ids"]),
                    "Restore the exact measured audit and eligible selection.")
            folder = (root / files["audit"]["path"]).parent
            require(all(file_hash(audit_capture.evidence_path(folder,p)) == sha for p,sha in report["evidence"].items()),
                    "Restore the measured audit receipts.")
        require(plan["version"] == bundle["version"] and indexed(plan["fixes"], "frozen plan") == bundle["fixes"]
                and indexed(audit["findings"], "frozen findings") == bundle["items"],
                "Frozen implementation choices differ from the selected plan or audit.")
    return bundle


def approved_style(root, approval):
    """Read the frozen rules and their evidence without authorizing or starting a phase."""
    bundle = verify_frozen(root, approval)
    require(bundle["phase"] == 1 and approval["ids"], "Verify needs a final Phase 1 approval with selected rules.")
    rules = []
    tokens = {t["name"]: t["value"] for t in bundle["tokens"]}
    for key in approval["ids"]:
        rule = bundle["items"][key]
        values = {p: _resolve(v, tokens) if rule.get("binding", "css") == "css" else v for p, v in rule["styles"].items()}
        rules.append(dict(id=key, description=rule["name"], expected=values, rule=rule,
                          scope={"individual": approval.get("decisionScopes", {}).get(key, approval["scope"]),
                                 "final": approval["scope"], "appliesWithin": "intersection"}))
    files = bundle["artifacts"]
    manifest = path_in(Path(root).resolve(), Path(root).resolve(), files["manifest"]["path"])
    references = {key: [] for key in approval["ids"]}
    worksheet_data = read_json(manifest)
    for sheet in worksheet_data["sheets"]:
        if sheet["status"] != "Proposed" or not sheet.get("reference"):
            continue
        p = sheet["provenance"]
        context = {k: p[k] for k in ("system", "page", "role", "fixture", "engine", "renderer", "theme", "scroll")}
        context.update(state=sheet["state"], viewport=sheet["viewport"])
        if worksheet_data["worksheet"].get("captureProtocol") == "measured/1":
            context.update(origin=p["origin"], coordinateUnits=sheet.get("coordinateUnits", "css-px"),
                           imageCssBounds=sheet.get("imageCssBounds", {"x": 0, "y": 0, **sheet["viewport"]}))
        img = path_in(Path(root).resolve(), manifest.parent, sheet["image"])
        for callout in sheet["callouts"]:
            if callout["ruleId"] in references:
                references[callout["ruleId"]].append(dict(sheet=sheet["id"], callout=callout["id"],
                    image=artifact(Path(root).resolve(), img), context=context))
    style = dict(version=bundle["version"], path=files["css"]["path"], status="approved", rules=rules,
                 cssSha256=files["css"]["sha256"], pdfSha256=files["pdf"]["sha256"],
                 approval={key: approval[key] for key in ("by", "at", "scope")})
    if worksheet_data["worksheet"].get("captureProtocol") == "measured/1":
        style["captureProtocol"] = "measured/1"
    return style, references


def object_sheet(root, bundle):
    record = bundle["artifacts"].get("objectWorksheet")
    require(record, "This earlier package has no object worksheet. Preserve its original approvals.")
    worksheet = read_json(safe_local_path(root, record["path"], {".json"}))
    conditions = []
    for row in bundle["inventory"]:
        context = {key:row[key] for key in (*object_review.CONTEXT,"viewId","visualContext") if key in row}
        conditions.append(dict(context, id=row["id"], pageId=row.get("pageId", "Page"),
                               disposition=row["disposition"], enumerated="objects" in row))
    return dict(worksheet, sha256=record["sha256"], conditions=conditions,
                application=bundle["coverage"].get("mode") == "application", editAuthorized=False)


def audit_seed(root, approval):
    style, references = approved_style(root, approval)
    bundle = approval["bundle"]
    info = bundle["coverage"].get("inventory")
    conditions = ("id", "system", "page", "component", "state", "role", "fixture", "viewport")
    if "standardsSha256" in approval:
        conditions += ("pageId", "viewId", "visualContext", "theme", "scroll")
    inventory = []
    for row in bundle["inventory"]:
        item = {k:row[k] for k in conditions if k in row}
        if info:
            item.update({k:row[k] for k in ("consumer", "surface", "theme", "scroll")})
            item["phase1"] = {k:row[k] for k in ("disposition", "source", "sourceEvidence", "sheet",
                              "reason", "approvalImpact", "resume", "ownerDecision", "assessment") if k in row}
        inventory.append(dict(item, disposition="not-inspected"))
    if info:
        eligible = {r["id"] for r in bundle["inventory"] if r["disposition"] == "reviewed"}
        for rule in style["rules"]:
            allowed = approval.get("conditions", {}).get(rule["id"], [])
            require(allowed and set(allowed) <= eligible, "Missing or unreviewed approved condition bindings.")
            rule["conditions"] = allowed
        for prior in info["priorRules"]:
            key = prior["id"]
            require(key not in references, "Resolve conflicting approved IDs explicitly. Preserve both versions.")
            remaining = visual_standards.remaining_conditions(prior, approval)
            if not remaining:
                continue
            style["rules"].append(dict(id=key, description=prior["decision"], expected=prior["expected"],
                conditions=remaining, scope=prior["scope"], exceptions=prior["exceptions"],
                version=prior["version"], rule={"useWhen":prior["scope"]}, priorApproval=prior))
            references[key] = []
    coverage = dict(discovery=info, status="reconciled" if info else "legacy, independent inventory unverified",
                    siteWide=bool(info and bundle["coverage"].get("siteWide")), editAuthorized=False)
    result = dict(style=style, inventory=inventory, phase1=coverage, references=references, handoff=bundle["artifacts"]["handoff"],
                instructions="Apply each rule only where its individual AND final scope both apply. Reconcile every "
                             "seed with current navigation and source. Begin every check uninspected. Respect condition IDs, "
                             "owner exclusions and exceptions. Empty applicability grants nothing. Audit only.")
    if bundle.get("designGuide", {}).get("pages"):
        result["approvedPages"] = bundle["designGuide"]["pages"]
    if "standardsSha256" in approval:
        result["visualStandards"] = visual_standards.approved(approval)
        result["visualOrigins"] = [
            dict(conditionId=r["id"],objectId=o["objectId"],componentId=o.get("componentId",r.get("componentId")),
                 sharedStyles=o.get("sharedStyles",{}))
            for r in bundle["inventory"] for o in r.get("objects",[])]
        pages = {p["id"]:p for p in result["approvedPages"]}
        for record in result["visualStandards"]["records"]:
            if record["status"] == "approved":
                page = pages[record["previewId"]]
                refs = references[record["ruleId"]]
                ref = dict(image=page["proposed"],context=page["context"])
                if ref not in refs:
                    refs.append(ref)
        result["instructions"] += (" Follow references/visual-audit.md and references/audit-discovery.md. "
                                   "Apply only approved measurements in scope. Preserve exceptions and gaps.")
    if "objectWorksheet" in bundle["artifacts"]:
        result["objectWorksheet"] = object_review.plan(object_sheet(root, bundle), approval, style)
        result["instructions"] += (" Include the complete DOM sample, current image receipt and approved images in "
                                   "each check's evidence. Run guided_packages.py reconcile before rendering. "
                                   "Keep unverified rows open. Never edit from the worksheet alone.")
    return result


def implementation_seed(root, approval):
    bundle = verify_frozen(root, approval)
    require(bundle["phase"] == 2, "Phase 3 requires the selected corrections approval.")
    plan = read_json(path_in(root, root, bundle["artifacts"]["plan"]["path"]))
    return dict(version=bundle["version"], scope=approval["scope"], fixes=approval["selection"],
                specialistSequence=plan.get("specialistSequence", []),
                decisionScopes=approval.get("decisionScopes", {}), handoff=bundle["artifacts"]["handoff"],
                plan=bundle["artifacts"]["plan"], instructions="Implement only the listed IDs, within the intersection "
                "of each plan row's scope, its individual decision scope and the final scope. The attached reports "
                "can describe a broader plan. Stop dependent work if the intersection is unclear. "
                "Follow references/phase3-summary.md. Apply approved styles locally and verify actual renders. "
                "Correct differences, rerun regression and security checks. Never commit, push, merge or deploy.")


def compare_rasters(base, reference, current, context, references, differences):
    require(reference != current, "Reference and actual must be independent capture files.")
    ref_hash, ref_size = _image_receipt(base, reference.relative_to(base).as_posix(), {})
    _, current_size = _image_receipt(base, current.relative_to(base).as_posix(), {})
    require(ref_size == current_size or nonempty(differences), "Explain differences in actual raster size.")
    require(any(r["image"]["sha256"] == ref_hash and r["context"] == context for r in references),
            "Comparison reference or capture conditions differ from the frozen approved specimen.")


def validate_audit(root, path, seed, *, with_counts=False, archived=False, historical=False):
    enhanced = "visualStandards" in seed and not historical
    if enhanced:
        path = audit_capture.evidence_path(root,path.relative_to(root).as_posix())
        original = file_hash(path)
    audit = read_json(path)
    if enhanced:
        scan_private(audit)
        hashes = audit_capture.files(path.parent,audit)
    else:
        require("visualAudit" not in audit, "Use the original package or the matching approved visual standards.")
    node = shutil.which("node")
    require(node, "Node.js is required for the existing offline page audit validator.")
    result = subprocess.run([node, str(Path(__file__).with_name("page-audit.mjs")), "summary", str(path)],
                            capture_output=True, text=True, encoding="utf-8")
    require(not result.returncode, result.stderr.strip() or "Invalid audit or missing evidence.")
    require(audit["run"]["kind"] == "audit-results", "A prepared brief cannot serve as the audit results.")
    require(digest(audit["style"]) == digest(seed["style"]), "Audit rules, values, hashes or approval scope differ from the frozen style.")
    reconcile_inventory(audit, seed["inventory"])
    if seed.get("phase1", {}).get("discovery"):
        by_id = {r["id"]:set(r["conditions"]) for r in seed["style"]["rules"]}
        linked = {}
        for entry in audit["inventoryReconciliation"]:
            for check in entry["checkIds"]:
                linked.setdefault(check, set()).add(entry["id"])
        for finding in audit["findings"]:
            require(all(linked.get(cid) and linked[cid] <= by_id[finding["ruleId"]]
                        for cid in finding["checkIds"]), "Finding outside approved condition scope.")
    expected = {rule["id"]: rule["expected"] for rule in seed["style"]["rules"]}
    for finding in audit["findings"]:
        values = finding["expected"].get("styles", {})
        require(all(expected[finding["ruleId"]].get(k) == v for k, v in values.items()),
                f"Finding {finding['id']} cites values outside its frozen rule.")
        if finding["classification"] == "confirmed":
            require(bool(values) or finding["expected"]["summary"] == next(
                r["rule"]["useWhen"] for r in seed["style"]["rules"] if r["id"] == finding["ruleId"]),
                "A confirmed finding must cite exact values or the approved semantic use.")
        pair = finding.get("comparison", {})
        require(isinstance(pair, dict), "Identify the reference/current comparison or its gap.")
        if nonempty(pair.get("gap")):
            require("reference" not in pair and "current" not in pair,
                    "Show unavailable or mismatched evidence as a gap; keep unpaired captures in finding evidence.")
            continue
        ref = safe_local_path(path.parent, pair.get("reference"), {".png", ".jpeg", ".jpg", ".webp"})
        current = safe_local_path(path.parent, pair.get("current"), {".png", ".jpeg", ".jpg", ".webp"})
        evidence = {e.get("path") for e in finding["evidence"]}
        require(pair["reference"] in evidence and pair["current"] in evidence and current != ref,
                "Link both comparison files as distinct finding evidence.")
        compare_rasters(path.parent, ref, current, pair.get("context"), seed["references"][finding["ruleId"]],
                        pair.get("differences"))
        audit_capture_check(audit, finding, pair, path.parent)
    counts = json.loads(result.stdout)
    if enhanced:
        report = visual_audit.assess(path.parent,audit,seed,hashes)
        counts.update(object_audit.inspect(path.parent, audit, seed, report))
        if "visualAudit" in audit:
            require(digest(audit["visualAudit"]) == digest(report), "Stale visual audit. Refresh the affected checks.")
            require(audit["run"]["status"] != "complete" or report["complete"],
                    "Unverified visual coverage cannot be complete.")
        counts["visualAudit"] = report
        counts["discoveryComplete"] &= report["discovery"]["known"]
        counts["objectPending"] = [f for f in counts.get("objectPending",[]) if visual_audit.eligible(report,f)]
        holds = set(counts.get("objectHolds",[]))
        holds.update(f["id"] for f in audit["findings"] if not visual_audit.eligible(report,f))
        counts["objectHolds"] = sorted(holds)
        require(original == file_hash(path) and hashes == audit_capture.files(path.parent,audit),
                "The evidence changed during inspection.")
    elif not archived:
        counts.update(object_audit.inspect(path.parent, audit, seed))
    return (audit, counts) if with_counts else audit


def audit_batch(root, state, name):
    """Save a private index of reusable evidence, never a new approval or a trusted result cache."""
    seed = audit_seed(root,state["approvals"]["1"])
    require("visualStandards" in seed, "Continue older packages using the original audit procedure.")
    path = audit_capture.evidence_path(root,name)
    require(path.suffix == ".json", "Supply a private audit draft.")
    before = file_hash(path)
    audit, counts = validate_audit(root,path,seed,with_counts=True)
    require(before == file_hash(path), "The audit draft changed during preparation.")
    report = counts["visualAudit"]
    previous = state.get("auditBatch",{}).get("checks",{})
    checks = {}
    for page in audit["pages"]:
        for check in page["checks"]:
            key = check["id"]
            view = report["checks"][key]
            files = {i["path"] for i in view.get("inputs",[])}
            files.update(e["path"] for e in check["evidence"] if "path" in e)
            receipts = {p:report["evidence"][p] for p in sorted(files)}
            checks[key] = dict(status=view["status"], receipts=receipts,
                               identity=digest([report["approvalSha256"],page["route"],check,receipts]))
    unchanged = [key for key,v in checks.items() if v["status"]=="measured" and v==previous.get(key)]
    discovery = {p:report["evidence"][p] for p in report["discovery"]["files"]}
    return dict(draft=name,sha256=before,checks=checks,unchanged=unchanged,removed=sorted(previous.keys()-checks.keys()),
                discovery=discovery,
                coverage=report["coverage"],editAuthorized=False)


def batch_status(root, batch):
    folder = (root/batch["draft"]).parent
    def fresh(name, expected):
        try:
            return file_hash(audit_capture.evidence_path(root,name)) == expected
        except (OSError,ValueError):
            return False
    pending, reusable = [], []
    for key, check in batch["checks"].items():
        valid = check["status"] == "measured" and all(
            fresh((folder/name).relative_to(root).as_posix(),sha) for name,sha in check["receipts"].items())
        (reusable if valid else pending).append(key)
    current = fresh(batch["draft"],batch["sha256"]) and all(
        fresh((folder/name).relative_to(root).as_posix(),sha) for name,sha in batch["discovery"].items())
    return dict(draft=batch["draft"], draftCurrent=current, reusableCaptures=reusable, outstanding=pending,
                previousCoverage=batch["coverage"], editAuthorized=False)


def reconcile_draft(checkpoint, draft):
    """Prepare a fresh private audit with measured differences. Do not amend submitted records."""
    from guided import active_approval, load, lock
    revision = load(checkpoint)["revision"]
    root, approval = active_approval(checkpoint, 1)
    seed = audit_seed(root, approval)
    if "visualStandards" in seed:
        require(draft.absolute() == draft.resolve(strict=True) and draft.stat().st_nlink == 1,
                "Use an unlinked private draft.")
    draft = draft.resolve(strict=True)
    require(draft.is_relative_to(root) and draft.suffix == ".json",
            "Use a private audit draft inside the review project.")
    audit, counts = validate_audit(root, draft, seed, with_counts=True)
    path = draft.with_name("page-audit.json")
    require(not path.exists(), "Use a new audit folder. Preserve the earlier report.")
    prepared = object_audit.complete(audit, counts)
    if "visualAudit" in counts:
        prepared["visualAudit"] = report = counts["visualAudit"]
        if prepared["run"]["status"] == "complete" and not report["complete"]:
            prepared["run"]["status"] = "complete-with-gaps"
        examples = visual_audit.examples(root, draft.parent, seed, report).encode("utf-8")
    # Validate generated pairs and all cross-references before publishing a new audit.
    with tempfile.NamedTemporaryFile(dir=draft.parent, suffix=".json", delete=False) as tmp:
        transient = Path(tmp.name)
    try:
        transient.write_text(json.dumps(prepared, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        _, checked = validate_audit(root, transient, seed, with_counts=True)
        require(not checked.get("objectPending"), "Reconcile every measured occurrence before review.")
        with lock(checkpoint):
            require(load(checkpoint)["revision"] == revision, "Checkpoint changed during preparation. Check stop status.")
            active_approval(checkpoint, 1)
            if "visualAudit" in checked:
                visual_audit.save_examples(draft.parent, examples)
            write_json(path, prepared)
    finally:
        transient.unlink(missing_ok=True)
    return dict(added=len(counts.get("objectPending", [])), held=len(checked.get("objectHolds", [])),
                **({"visualCoverage":report["coverage"]} if "visualAudit" in checked else {}),
                objectReview=checked.get("objectReview"), editAuthorized=False)


def reconcile_inventory(audit, inventory):
    links = indexed(audit.get("inventoryReconciliation"), "inventoryReconciliation")
    require(links.keys() == {row["id"] for row in inventory}, "Reconcile every inherited condition, including gaps.")
    checks = {c["id"]: (page, c) for page in audit["pages"] for c in page["checks"]}
    for row in inventory:
        entry = links[row["id"]]
        ids = entry.get("checkIds")
        require(isinstance(ids, list) and len(set(ids)) == len(ids) and set(ids) <= checks.keys(),
                "Inventory reconciliation requires known, distinct current check IDs.")
        if not ids:
            require(nonempty(entry.get("reason")) and audit["run"]["status"] != "complete",
                    "Unmapped conditions require a reason and remain coverage gaps.")
        for key in ids:
            page, check = checks[key]
            same = (row["page"] == page["route"] and row["state"] == check["state"] and row["role"] == check["role"]
                    and (not row.get("viewport") or row["viewport"] == check["viewport"]))
            if "consumer" in row:
                same = same and all(check.get(k) == row[k] for k in
                                    ("system", "component", "consumer", "theme", "scroll", "fixture"))
                if row["phase1"]["disposition"] == "excluded":
                    require(check["disposition"] == "excluded", "Preserve inherited owner exclusions.")
            require(same or nonempty(entry.get("reason")), "Explain the changed route or context of a mapped condition.")
            require(same or audit["run"]["status"] != "complete",
                    "A changed context cannot establish complete coverage of its inherited condition.")


def archived_audit(bundle):
    """Only checkpoints from before the shared counter have exactly these seven fields."""
    return bool(bundle and bundle.get("phase") == 2 and set(bundle.get("coverage", {})) == {
        "pages", "reviewedPages", "expectedChecks", "reviewedChecks",
        "inheritedConditions", "unmappedConditions", "discoveryComplete"})


def audit_coverage(counts, seed, audit):
    coverage = {key: counts[key] for key in ("reviewedPages", "expectedChecks", "reviewedChecks", "partialChecks",
                "blockedChecks", "uninspectedChecks", "excludedChecks", "openDecisions", "discoveryComplete")}
    coverage.update(pages=counts["discoveredPages"], inheritedConditions=len(seed["inventory"]),
                    unmappedConditions=sum(not row["checkIds"] for row in audit["inventoryReconciliation"]))
    if "objectReview" in counts:
        for key in ("objectReview", "objectResults", "objectWorksheetSha256", "objectHolds"):
            coverage[key] = counts[key]
    if "visualAudit" in counts:
        coverage["visualAudit"] = counts["visualAudit"]
        coverage["objectHolds"] = counts["objectHolds"]
    return coverage


def archived_progress(root, saved, approval):
    """Check a previously sealed audit without rerendering its PDF on every status request."""
    descriptor = saved["descriptor"]
    folder = (root / descriptor["folder"]).resolve()
    require(folder.is_relative_to(root), "Archived package outside the project.")
    return inspect_audit(root, descriptor, folder, {}, approval, saved)["coverage"]


def inspect_audit(root, descriptor, folder, files, approval, recorded=None):
    seed = audit_seed(root, approval)
    auth_files = {"pdf": "PAGE-AUDIT.pdf", "audit": "page-audit.json", "markdown": "AFFECTED-PAGES.md",
                  "html": "AFFECTED-PAGES.html"}
    for key, name in auth_files.items():
        files[key] = artifact(root, path_in(root, folder, name))
    files["handoff"] = artifact(root, alias(root, folder, "AI-HANDOFF.md"))
    previous = recorded is not None and "objectReview" not in recorded["coverage"]
    audit, counts = validate_audit(root, path_in(root, folder, "page-audit.json"), seed,
                                   with_counts=True, archived=previous,
                                   historical=recorded is not None and "visualAudit" not in recorded["coverage"])
    if "visualAudit" in counts:
        require("visualAudit" in audit, "Reconcile the measured audit before presenting it.")
        report = counts["visualAudit"]
        examples = audit_capture.evidence_path(folder,visual_audit.REPORT)
        if recorded is None:
            require(examples.read_bytes() == visual_audit.examples(root,folder,seed,report).encode("utf-8"),
                    "Restore the measured visual examples.")
        files["visualExamples"] = artifact(root,examples)
        capture_paths(root, (audit_capture.evidence_path(folder,name) for name in report["evidence"]),files)
    if recorded is None:
        require(not counts.get("objectPending"),
                "The worksheet found missing repairs. Reconcile the draft before rendering the audit.")
    findings = indexed(audit["findings"], "findings")
    pages = audit["pages"]
    checks = [check for page in pages for check in page["checks"]]
    capture_paths(root, (path_in(root, folder, evidence["path"]) for row in checks + list(findings.values())
                         for evidence in row["evidence"] if evidence.get("path")), files)
    coverage = audit_coverage(counts, seed, audit)
    result = dict(items=findings, version=descriptor["version"], decisionHistory=audit.get("decisionHistory", []),
                  coverage=coverage)
    if descriptor.get("plan"):
        path = path_in(root, root, descriptor["plan"])
        files["plan"] = artifact(root, path)
        plan = read_json(path)
        require(plan.get("version") == descriptor["version"], "Plan version mismatch.")
        ordered_roles(plan.get("specialistSequence", []))
        fixes = indexed(plan["fixes"], "implementation plan")
        for key, fix in fixes.items():
            finding = findings.get(key, {})
            require(finding.get("classification") == "confirmed" and finding.get("recommendationStatus") == "accepted",
                    f"Plan includes unaccepted or unconfirmed finding {key}.")
            require(nonempty(fix.get("scope")) and nonempty(fix.get("verification"))
                    and fix.get("correction") == finding["recommendation"], f"Plan differs from reconciled finding {key}.")
            if "checkIds" in fix:
                ids = fix["checkIds"]
                require(isinstance(ids, list) and ids and len(set(ids)) == len(ids) and set(ids) <= set(finding["checkIds"]),
                        f"Plan for {key} must identify distinct checks within the finding's observed scope.")
        if recorded is None and ("visualAudit" in counts or seed.get("phase1", {}).get("discovery") or
                                 seed.get("objectWorksheet", {}).get("application")):
            require(not set(fixes).intersection(coverage.get("objectHolds", [])),
                    "Plan includes a protected or unverified worksheet occurrence.")
        result["fixes"] = fixes
    receipt = path_in(root, folder, "audit-build.json")
    files["build"] = artifact(root, receipt)
    built = read_json(receipt)
    require(built.get("auditSha256") == files["audit"]["sha256"] and built.get("pdfSha256") == files["pdf"]["sha256"],
            "Audit PDF is stale. Rebuild and inspect the PDF from the reconciled record.")
    for name, digest in built["evidence"].items():
        require(file_hash(path_in(root, folder, name)) == digest, "Audit PDF contains stale evidence: " + name)
    if recorded is not None:
        # Older companions were reproduced and sealed when presented. A new renderer has different bytes.
        # Only the exact stored package can use those receipts. All current data and PDF checks still run.
        require((archived_audit(recorded) or recorded["coverage"] == coverage)
                and all(coverage[k] == v for k, v in recorded["coverage"].items()),
                "The archived audit counts differ from current validation. Rebuild and present a fresh package.")
        require(recorded["descriptor"] == descriptor and recorded["itemIds"] == list(findings)
                and all(recorded.get(k) == v for k, v in result.items() if k != "coverage")
                and all(recorded["artifacts"].get(k) == v for k, v in files.items()),
                "Archived audit files or decisions changed. Restore the inspected version or present a new package.")
        return result
    with tempfile.TemporaryDirectory() as tmp:
        reports = subprocess.run(["node", str(Path(__file__).with_name("page-audit.mjs")), "render",
                                  str(folder / "page-audit.json"), "--out", tmp], capture_output=True)
        require(not reports.returncode, "Could not reproduce audit companions.")
        for name, key in (("AI-HANDOFF.md", "handoff"), ("AFFECTED-PAGES.md", "markdown"), ("AFFECTED-PAGES.html", "html")):
            require(file_hash(Path(tmp) / name) == files[key]["sha256"], "Stale audit companion: " + name)
    return result


def comparison_rows(item, check_ids):
    pairs = item.get("comparisons")
    if pairs is None and len(check_ids) == 1:
        single = item.get("comparison", {})
        require(single.get("checkId", check_ids[0]) == check_ids[0], "Comparison belongs to another check.")
        pairs = [{**single, "checkId":check_ids[0]}]
    require(isinstance(pairs, list) and len(pairs) == len(check_ids)
            and {pair.get("checkId") for pair in pairs} == set(check_ids),
            "Every selected page/state check of a verified finding needs its own comparison.")
    return pairs


def implementation_inputs(root, descriptor, style_approval, approval, files, *, progress=None, archived=False,
                          observed=None, historical=False):
    """Collect the same verified inputs before report authoring and again at final inspection."""
    scan_private(descriptor)
    seed = implementation_seed(root, approval)
    style_seed = audit_seed(root, style_approval)
    observed_hash = approval["bundle"]["coverage"].get("objectWorksheetSha256")
    if observed_hash:
        require(observed_hash == style_seed.get("objectWorksheet", {}).get("sha256"),
                "The Phase 2 observations belong to a different worksheet.")
    references = style_seed["references"]
    approved_rules = {r["id"]:r for r in style_seed["style"]["rules"]}
    audit = read_json(path_in(root, root, approval["bundle"]["artifacts"]["audit"]["path"]))
    import implementation_cycle as cycle
    measured = cycle.enabled(approval) and not historical
    if measured:
        require(approval.get("advance") is True, "Restore the explicit implementation approval.")
        plan = cycle.implementation_scope.plan(audit, style_seed, approval, approval["ids"])
        for name in (descriptor["ledger"], descriptor["sourceCheckpoint"], *descriptor["visualEvidence"]):
            audit_capture.evidence_path(root, name)
    checks = {c["id"]: (p["route"], c) for p in audit["pages"] for c in p["checks"]}
    ledger = path_in(root, root, descriptor["ledger"])
    files["ledger"] = artifact(root, ledger)
    data = read_json(ledger)
    scan_private(data)
    findings = indexed(data["findings"], "implementation ledger")
    require(set(findings) == set(seed["fixes"]), "Ledger must account for exactly the authorized fixes.")
    require(all(nonempty(descriptor.get(k)) for k in ("version","environment","releaseScope")),
            "Identify the implementation version, testing environment and proposed release scope.")
    source_path = safe_local_path(root, descriptor.get("sourceCheckpoint"), {".json"})
    source = read_json(source_path)
    require(source == implementation.source_checkpoint(root, list(source["files"])),
            "Source checkpoint changed. Refresh affected tests and captures.")
    require(data.get("sourceSha256") == source["sha256"], "Ledger belongs to another source checkpoint.")
    reviewer_paths = review_specialists(root, seed["specialistSequence"], data, source["sha256"])
    inputs = {source_path, *(safe_local_path(root, p) for p in reviewer_paths)}
    if measured:
        subsets = cycle.sources(root, source, audit["visualAudit"], plan)
        cases = cycle.check_tests(root, descriptor, source)
        inputs.add(audit_capture.evidence_path(root, descriptor["testResults"]))
        for row in data.get("guideComparisons", []):
            audit_capture.evidence_path(root, row["measurement"])
            require(root/row["measurement"] not in {root/p for p in descriptor["testEvidence"]},
                    "Keep guide measurements separate from test results.")
    else:
        cases = implementation.inspect_tests(root, descriptor, source, inputs)
    owner = implementation.owner_status(data.get("ownerAcceptance"), source["sha256"])
    require(not measured or owner["status"] == "pending", "Wait for owner acceptance of the inspected result.")
    blockers = data.get("qaBlockers", [])
    require(isinstance(blockers, list) and all(nonempty(b) for b in blockers),
            "List the outstanding project QA requirements as nonempty reasons.")
    if progress is not None:
        # The ledger and tests are already hashed. Keep the existing report identity format.
        progress.update(tests=implementation.test_counts(cases), qaBlockers=blockers,
                        requiredChecks=implementation.required_checks(cases))
    captions, conditions, measurements = [], [], []
    for key in ("testEvidence", "visualEvidence"):
        require(isinstance(descriptor.get(key), list) and descriptor[key], f"Supply results or documented gaps for {key}.")
        capture_paths(root, (path_in(root, root, path) for path in descriptor[key]), files)
    for item in findings.values():
        require(item.get("status") in implementation.GAPS | {"verified", "implemented-unverified"},
                "Record a supported implementation status for every finding.")
        selected = seed["fixes"][item["id"]]
        finding = selected["finding"]
        check_ids = selected["fix"].get("checkIds", finding["checkIds"])
        require(item["status"] == "verified" or nonempty(item.get("reason")), "Explain outstanding or failed verification.")
        by_check = item.get("checks", {key: item["status"] for key in check_ids})
        require(isinstance(by_check, dict) and set(by_check) == set(check_ids)
                and all(s in implementation.GAPS | {"verified","implemented-unverified"} for s in by_check.values()),
                "Each selected consumer/state needs its own disposition.")
        verified = [key for key in check_ids if by_check[key] == "verified"]
        require((len(verified) == len(check_ids)) == (item["status"] == "verified"),
                "Only fully verified selected checks may establish a verified finding.")
        rule = style_approval["selection"][finding["ruleId"]]
        control = item.get("changedControl") is True or rule.get("interaction") in ("actionable","disabled") or any(
            t.startswith("button-") or t in ("forms","form-text","links","pagination") for t in rule["topics"])
        require(set(item.get("controlChecks", {})) <= set(check_ids), "Control matrix outside approved scope.")
        for key in check_ids:
            route, check = checks[key]
            consumer = (route, finding["selector"], finding["object"])
            conditions.append(dict(findingId=item["id"], checkId=key, page=route, consumer=consumer,
                                   condition=(consumer, key), status=by_check[key]))
            implementation.control_results(item, key, cases, control, key in verified, approved_rules)
        if verified:
            for key in ("testEvidence", "visualEvidence"):
                require(isinstance(item.get(key), list) and item[key] and set(item[key]) <= set(descriptor[key]),
                        f"Verified fixes need linked {key}.")
            for pair in comparison_rows(item, verified):
                names = (pair.get("reference"), pair.get("actual"))
                require(all(nonempty(n) and n in item["visualEvidence"] for n in names) and names[0] != names[1],
                        "A verified fix requires distinct approved reference and actual implementation captures.")
                ref, actual = (safe_local_path(root, name, {".png", ".jpg", ".jpeg", ".webp"}) for name in names)
                context = pair.get("context", {})
                route, check = checks[pair["checkId"]]
                require(context.get("page") == route and all(context.get(k) == check[k] for k in ("viewport", "role", "state")),
                        "Verified comparison belongs to a different page or check.")
                compare_rasters(root, ref, actual, context, references[selected["finding"]["ruleId"]], pair.get("differences"))
                _, size = _image_receipt(root, pair["actual"], {})
                binding = source
                if measured:
                    receipt = cycle.read(root, pair["measurement"])
                    binding = cycle.bound_source(source, subsets, pair["checkId"], receipt)
                    edit = next(e for e in plan["edits"] if e["findingId"] == item["id"])
                    row = next(r for r in audit["visualAudit"]["results"] if r["rowId"] == edit["rowId"])
                    require(file_hash(ref) == row["referenceSha256"] and receipt["binding"]["path"] == edit["path"],
                            "Use the exact approved reference and the selected implementation source.")
                # The V12 comparison below uses the rendered target, units and root size from the census.
                styles = {} if measured else finding["expected"].get("styles", {})
                caption = implementation.measure_pair(root, pair, styles, binding,
                                                      inputs, size, finding["selector"])
                if "objectWorksheet" in style_seed:
                    measurements.append(dict(checkId=pair["checkId"], selector=pair["selector"],
                                             historical=finding["selector"], measurement=pair["measurement"],
                                             capture=read_json(safe_local_path(root, pair["measurement"]))))
                if caption["changedControl"] and not control:
                    implementation.control_results(item, pair["checkId"], cases, True, True, approved_rules)
                captions.append(dict(**caption, findingId=item["id"], checkId=pair["checkId"]))
            require(nonempty(item.get("testResult")) and item.get("testStatus") == "passed"
                    and ledger.relative_to(root).as_posix() not in item["testEvidence"]
                    and set(item["visualEvidence"]).isdisjoint(item["testEvidence"]),
                    "Verified fixes require a passing test, its result and separate test evidence.")
            require(any(case["status"] == "passed" and case.get("findingId") == item["id"]
                        and case["evidence"]["path"] in item["testEvidence"] for case in cases.values()),
                    "No matching passed test from this checkpoint for the claimed fix.")
    sheet = style_seed.get("objectWorksheet")
    if "objectChecks" in data:
        require(sheet and isinstance(data["objectChecks"], list), "Supply the Phase 1 worksheet and object checks.")
        for check in data["objectChecks"]:
            require(isinstance(check, dict) and set(check) == {"checkId", "measurement"}
                    and check["checkId"] in checks, "Use an existing audit check for each additional observation.")
            measurement = safe_local_path(root, check["measurement"], {".json"})
            capture = cycle.read(root,check["measurement"]) if measured else read_json(measurement)
            scan_private(capture)
            image = capture["image"]
            require(image["path"] in descriptor["visualEvidence"], "Attach the additional object evidence.")
            _, size = _image_receipt(root, image["path"], {})
            binding = cycle.bound_source(source, subsets, check["checkId"], capture) if measured else source
            implementation.check_measurement(root, capture, binding, size)
            route, condition = checks[check["checkId"]]
            context = capture["context"]
            require(context["page"] == route and all(context[k] == condition[k] for k in ("viewport","role","state")),
                    "Additional object evidence belongs to another page or state.")
            inputs.add(measurement)
            measurements.append(dict(checkId=check["checkId"], capture=capture, measurement=check["measurement"]))
    pairs = design_guide.compare(root, style_approval["bundle"].get("designGuide", {}), data, source,
                                 descriptor["visualEvidence"], inputs)
    capture_paths(root, inputs, files)
    history = approval["bundle"].get("decisionHistory") or {}
    groups = [set(g["members"]).intersection(findings) for g in history.get("items", [])]
    groups = [g for g in groups if g] or [{f} for f in findings]
    coverage = implementation.coverage(conditions, groups, findings, cases, owner)
    if pairs:
        coverage["guideComparisons"] = pairs
    worksheet = read_json(safe_local_path(root, style_approval["bundle"]["descriptor"]["manifest"]))["worksheet"]
    coverage["evidenceMode"] = worksheet["evidenceMode"]
    context_fields = object_review.CONTEXT
    if measured:
        report = cycle.assess(root, audit, style_seed, approval, source, measurements, plan, subsets,
                              data.get("visualChanges", []), cases)
        applied = {e["findingId"] for e in report["edits"]}
        require(applied == {k for k,item in findings.items() if item["status"] in ("verified","implemented-unverified")
                            or item.get("implemented") is True}, "Trace every applied correction in the ledger.")
        verified = {k for k,item in findings.items() if item["status"] == "verified"}
        require(verified <= applied and all(c["status"] == "verified" for c in report["changes"]
                if c["findingId"] in verified), "Do not mark unresolved measurements verified.")
        aliases = {r["rowId"]:r["selector"] for r in report["results"] if r.get("selector")}
        sheet = dict(sheet,rows=[dict(r,selector=aliases.get(r["id"],r["selector"])) for r in sheet["rows"]])
        context_fields = (*context_fields,"viewId","visualContext")
        actuals = {p["id"]:p["actual"] for p in pairs}
        for row in report["results"]:
            check = report["checks"].get(row["checkId"],{})
            if check.get("image") and row.get("previewId") in actuals:
                require(actuals[row["previewId"]] == check["image"],
                        "Use the same implementation image for the guide and its measured objects.")
        coverage["implementationVisual"] = report
    results = None
    if sheet and (coverage["evidenceMode"] == "application" or any(c["enumerated"] for c in sheet["conditions"])):
        coverage["objectReview"], results = object_review.reconcile(
            sheet, audit, measurements, archived=archived, observed=observed, context_fields=context_fields)
        if measured:
            selected = {e["rowId"] for e in plan["edits"]}
            if not selected <= {r["id"] for r in results if r["status"] == "verified"}:
                report["blockers"].append("Recheck the selected worksheet objects and control geometry.")
                report["ready"] = False
    model = dict(schema="implementation-report/1", version=descriptor["version"], sourceSha256=source["sha256"],
                 environment=descriptor["environment"], releaseScope=descriptor["releaseScope"],
                 styleVersion=style_seed["style"]["version"], approvedCssSha256=style_seed["style"]["cssSha256"],
                 plan=seed["plan"], finalScope=approval["scope"], acceptedIds=approval["ids"],
                 specialistSequence=seed["specialistSequence"],
                 decisionScopes=seed["decisionScopes"], captions=captions, coverage=coverage,
                 reportSummary=implementation.report_summary(coverage),
                 checks=[{k:v for k,v in c.items() if k != "condition"} for c in conditions],
                 auditCoverage=approval["bundle"]["coverage"], artifacts={r["path"]:r["sha256"] for r in files.values()
                                                                        if r["path"] != descriptor.get("inspection")})
    if results is not None:
        model.update(objectWorksheetSha256=sheet["sha256"], objectResults=results)
    # Tuples used as count keys above serialize as lists; match the on-disk representation exactly.
    for row in model["checks"]:
        row["consumer"] = list(row["consumer"])
    return model, findings


def inspect_implementation(root, descriptor, folder, files, style_approval, approval, recorded=None, observed=None):
    progress = {}
    if recorded is not None:
        verify_evidence(root, recorded)
    historical = recorded is not None and "implementationVisual" not in recorded["coverage"]
    model, findings = implementation_inputs(root, descriptor, style_approval, approval, files, progress=progress,
        archived=historical and "openRows" not in recorded["coverage"].get("objectReview", {}),
        observed=observed, historical=historical)
    build = path_in(root, folder, "implementation-inputs.json")
    require(model == read_json(build), "Final report inputs changed; regenerate the report and inspection.")
    if "implementationVisual" in model["coverage"]:
        from implementation_cycle import examples
        files["visualExamples"] = artifact(root, examples(root, descriptor, style_approval, approval, model))
    pdf = path_in(root, folder, "IMPLEMENTATION-REVIEW.pdf")
    handoff = alias(root, folder, "AI-RELEASE-PROMPT.md")
    pdf_checks = implementation.validate_report(root, model, pdf, handoff, read_json(path_in(root, root, descriptor["inspection"])))
    for key, path in (("build", build), ("pdf", pdf), ("handoff", handoff)):
        files[key] = artifact(root, path)
    return dict(items=findings, version=descriptor["version"], decisionHistory=[], sourceSha256=model["sourceSha256"],
                coverage=dict(model["coverage"], tests=progress["tests"], requiredChecks=progress["requiredChecks"]),
                qaBlockers=progress["qaBlockers"],
                pdfComparisons=pdf_checks,
                environment=descriptor["environment"], releaseScope=descriptor["releaseScope"])


def inspect_bundle(root, phase, descriptor, style_approval=None, implementation_approval=None, recorded=None, observed=None):
    root = Path(root).resolve()
    scan_private(descriptor)
    require(phase in (1, 2, 3) and nonempty(descriptor.get("folder")), "Supply phase and package folder.")
    folder = (root / descriptor["folder"]).resolve()
    require(not Path(descriptor["folder"]).is_absolute() and ".." not in Path(descriptor["folder"]).parts
            and folder.is_relative_to(root) and folder.is_dir(), "Expected a project-relative package folder.")
    inspection = path_in(root, root, descriptor["inspection"])
    files = {"inspection": artifact(root, inspection)}
    if phase == 1:
        bundle = inspect_style(root, descriptor, folder, files)
    elif phase == 2:
        if recorded is not None:
            verify_evidence(root, recorded)
        bundle = inspect_audit(root, descriptor, folder, files, style_approval, recorded)
        if recorded is not None:
            # Preserve the original receipt. The added counters are for display only.
            bundle["coverage"] = recorded["coverage"]
    else:
        bundle = inspect_implementation(root, descriptor, folder, files, style_approval, implementation_approval,
                                        recorded, observed)
    require(nonempty(bundle["version"]), "Name the version presented to the owner.")
    pdf = path_in(root, root, files["pdf"]["path"])
    count = check_inspection(root, pdf, inspection, files, bundle.get("pageCount"))
    if "implementationVisual" in bundle.get("coverage",{}):
        for receipt in files.values():
            audit_capture.evidence_path(root, receipt["path"])
    if phase == 3:
        bundle["coverage"]["reportPdfPages"] = dict(inspected=count, total=count)
    result = dict(**{**bundle, "pageCount": count}, phase=phase, descriptor=descriptor, artifacts=files,
                  itemIds=list(bundle["items"]))
    require(recorded is None or result == recorded, "Archived package changed. Present a new version before approval.")
    return result


def render_inspection(pdf, out, previous_pdf=None, previous_inspection=None):
    """Render the final PDF and carry only identical inspected pages on request."""
    try:
        import pypdfium2 as pdfium
    except ImportError:
        require(shutil.which("pdfinfo"), "Install local PDFium/Pillow or Poppler for PDF inspection.")
        info = subprocess.run(["pdfinfo", str(pdf.resolve())], check=True, capture_output=True).stdout
        match = re.search(rb"(?m)^Pages:\s+(\d+)", info)
        require(match, "Could not determine final page count.")
        count = int(match[1])
    else:
        with pdfium.PdfDocument(pdf) as doc:
            count = len(doc)
    stage1.prepare_pdf_inspection(pdf, count, out, previous_pdf, previous_inspection)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("render-inspection")
    scan.add_argument("pdf", type=Path)
    scan.add_argument("--out", type=Path, required=True)
    scan.add_argument("--previous-pdf", type=Path)
    scan.add_argument("--previous-inspection", type=Path)
    seed = commands.add_parser("seed")
    seed.add_argument("checkpoint", type=Path)
    seed.add_argument("--phase", type=int, choices=(2, 3), required=True)
    seed.add_argument("--out", type=Path, required=True)
    reconcile = commands.add_parser("reconcile", help="Prepare page-audit.json from a private Phase 2 draft.")
    reconcile.add_argument("checkpoint", type=Path)
    reconcile.add_argument("draft", type=Path)
    verify = commands.add_parser("verify-standard", help="Read the approved style for a page check; leave phase authorization unchanged.")
    verify.add_argument("project", type=Path)
    source = verify.add_mutually_exclusive_group(required=True)
    source.add_argument("--checkpoint", type=Path)
    source.add_argument("--approval", type=Path)
    args = parser.parse_args()
    if args.command == "render-inspection":
        render_inspection(args.pdf, args.out, args.previous_pdf, args.previous_inspection)
    elif args.command == "reconcile":
        print(json.dumps(reconcile_draft(args.checkpoint, args.draft), indent=2))
    elif args.command == "verify-standard":
        root = args.project.resolve(strict=True)
        if args.checkpoint:
            from guided import load, project
            state = load(args.checkpoint)
            require(project(state, args.checkpoint) == root, "The checkpoint belongs to a different project.")
            require(not state["stopped"], "Review stopped. Wait for an explicit resume.")
            approval = state["approvals"].get("1")
        else:
            approval = read_json(args.approval)
        style, references = approved_style(root, approval)
        if args.checkpoint:
            require(load(args.checkpoint)["revision"] == state["revision"], "Checkpoint changed. Recheck before verifying.")
        print(json.dumps(dict(style=style, references=references), indent=2))
    else:
        from guided import active_approval, load, lock
        revision = load(args.checkpoint)["revision"]
        root, approval = active_approval(args.checkpoint, args.phase - 1)
        payload = audit_seed(root, approval) if args.phase == 2 else implementation_seed(root, approval)
        if args.phase == 3:
            original = load(args.checkpoint)["approvals"]["1"]
            if original["bundle"].get("designGuide", {}).get("pages"):
                payload["approvedPages"] = verify_frozen(root, original)["designGuide"]["pages"]
                payload["instructions"] += " Measure each approved full page and supply ledger.guideComparisons."
            if "objectWorksheet" in original["bundle"]["artifacts"]:
                payload["objectWorksheet"] = audit_seed(root, original)["objectWorksheet"]
                payload["instructions"] += " Check all object rows. Preserve kept styles and exceptions."
            payload["editIds"] = load(args.checkpoint).get("correctionIds", approval["ids"])
            if "visualAudit" in approval["bundle"]["coverage"]:
                from implementation_cycle import active_plan
                payload["visualScope"] = active_plan(root, load(args.checkpoint))
                edits = payload["visualScope"]["edits"]
                payload["editIds"] = sorted({e["findingId"] for e in edits}
                                            - {e["findingId"] for e in edits if not e["path"]})
            payload["instructions"] += " Only edit editIds. Recheck all selected fixes and shared consumers."
        with lock(args.checkpoint):
            require(load(args.checkpoint)["revision"] == revision, "Checkpoint changed during preparation; check stop status.")
            write_json(args.out, payload)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as error:
        raise SystemExit(f"Package verification unavailable: {error}")
