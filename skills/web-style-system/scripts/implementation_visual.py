"""Re-measure frozen visual audit occurrences against a local implementation. No edit authority."""
import audit_capture
import implementation_evidence as implementation
import verify_buttons
import visual_audit as audit_rules
import visual_standards as standards
from verify_state import digest, require
from worksheet_evidence import _image_receipt
from worksheet_io import file_hash, read_json, scan_private

VERSION = "implementation-visual/1"


def _selection(before, approval, scope):
    """Map each accepted CSS property to its exact, previously measured occurrence."""
    selected = {}
    for key, choice in approval["selection"].items():
        finding = choice["finding"]
        require(key == finding["id"] and audit_rules.eligible(before, finding)
                and choice["fix"].get("checkIds", finding["checkIds"]) == finding["checkIds"],
                "The selected occurrence is outside its measured audit.")
        row = next(r for r in before["results"] if r["checkId"] == finding["checkIds"][0]
                   and r["selector"] == finding["selector"] and r["ruleId"] == finding["ruleId"]
                   and r["objectId"] == finding["object"] and r["status"] == "difference")
        changes = {m["metric"][4:] for m in row["measures"]
                   if m["status"] == "difference" and m["metric"].startswith("css.")}
        props = finding["expected"]["styles"].keys()
        require(props == finding["current"]["styles"].keys() and props <= changes,
                "Use only the selected properties from the measured occurrence.")
        for prop in props:
            identity = (row["rowId"], "css." + prop)
            require(identity not in selected, "A selected correction was counted twice.")
            selected[identity] = key
    require(selected, "No approved visual correction.")
    if "edits" in scope:
        narrowed = {}
        for edit in scope["edits"]:
            identity = (edit["rowId"],"css." + edit["property"])
            require(identity in selected and selected[identity] == edit["findingId"] and identity not in narrowed,
                    "The implementation scope exceeds the approved occurrences.")
            narrowed[identity] = edit["findingId"]
        return narrowed
    return selected


def _impact(before, selected, scope):
    direct = {key for key, metric in selected}
    rows = direct | set(scope.get("consumerRows", []))
    for group in before["consumers"]:
        if direct.intersection(group["rows"]):
            rows.update(group["rows"])
    rows.difference_update(r["rowId"] for r in before["results"] if r["status"] == "excluded")
    checks = set(scope.get("impactedChecks", []))
    for row in before["results"]:
        if row["status"] != "excluded" and row["rowId"] in rows and row["checkId"]:
            checks.add(row["checkId"])
    require(checks <= before["checks"].keys() and rows <= {r["rowId"] for r in before["results"]},
            "Review the changed scope against the frozen audit.")
    checks.difference_update(k for k,c in before["checks"].items() if c["status"] == "excluded")
    return rows, checks


def _census(sample):
    view = audit_capture.census(sample)
    if view["dom"]:
        # The visual census and button inventory describe the same physical controls.
        previews = {o["selector"]:o for o in sample["components"]}
        for button in sample["buttonInventory"]["buttons"]:
            path = button["selector"]
            if not button["visible"]:
                continue
            preview = previews.get(path,{})
            facts = button.get("buttonFacts",preview.get("buttonFacts"))
            facts = verify_buttons.consistent_facts(facts,button,preview)
            if not facts:
                view["gaps"].append("button-geometry")
            view["objects"][path]["control"] = dict(role=button["role"],inputType=button["inputType"],facts=facts)
    return view


def _capture(root, record, prior, source, subset, page_id, evidence):
    cid, name, receipt = record["checkId"], record["measurement"], record["capture"]
    path = audit_capture.evidence_path(root, name)
    sha = file_hash(path)
    require(name.endswith(".json") and digest(read_json(path)) == digest(receipt),
            "Use the original implementation measurement.")
    scan_private(receipt)
    image = receipt["image"]["path"]
    audit_capture.evidence_path(root, image)
    image_sha, size = _image_receipt(root, image, {})
    if receipt["sourceSha256"] != source["sha256"]:
        require(subset and subset["files"] and subset["files"].items() <= source["files"].items()
                and subset["sha256"] == implementation.digest(subset["files"]),
                "The measurement needs a verified subset of this source checkpoint.")
        source = subset
    sample, scale, frame = implementation.check_measurement(root, receipt, source, size)
    ctx = receipt["context"]
    require(receipt.get("checkId") == cid and standards.plain(receipt.get("captureId"))
            and digest(ctx) == digest(prior["context"])
            and all(digest(ctx[k]) == digest(sample[k]) for k in ("viewport", "scroll")),
            "Use a fresh render of the exact audited view and state.")
    require(scale == 1 and digest(frame) == digest(ctx.get("imageCssBounds",dict(x=0,y=0,**ctx["viewport"])))
            and list(size) == [frame["width"],frame["height"]],
            "Use the audited image frame and scale.")
    for key, expected in (("auditContext",ctx), ("pageId",page_id), ("checkId",cid), ("captureId",receipt["captureId"]),
                          ("imageSha256",image_sha), ("sourceSha256",source["sha256"])):
        require(key not in sample or digest(sample[key]) == digest(expected),
                "The sample and its implementation receipt disagree.")
    view = _census(sample)
    orientation = "landscape" if ctx["viewport"]["width"] > ctx["viewport"]["height"] else "portrait"
    require(view["dom"] == prior["dom"] == (receipt["method"] != "native-render")
            and sample["visualCensus"].get("orientation", orientation) == orientation,
            "Use the same renderer and orientation as the audited view.")
    evidence.update({image:image_sha, name:sha})
    return dict(view, status="measured", context=ctx, size=list(size), image=image, sample=name,
                sha256=sha, imageSha256=image_sha, captureId=receipt["captureId"], sourceSha256=source["sha256"])


def _views(root, before, source, sources, measurements, selected_checks, reserved, pages):
    require(source == implementation.source_checkpoint(root, list(source["files"])),
            "Refresh the implementation source checkpoint.")
    views, fingerprints, evidence = {}, {}, {}
    images = set()
    old_images = {c.get("imageSha256") for c in before["checks"].values()}
    captures = {c.get("captureId") for c in before["checks"].values()}
    for record in measurements:
        cid = record["checkId"]
        prior = before["checks"].get(cid)
        require(prior and prior["status"] == "measured", "Use an existing, measured audit check.")
        require(record.get("selector") == record.get("historical"),
                "Measure the approved occurrence at its original selector.")
        view = _capture(root,record,prior,source,sources.get(cid),pages[cid],evidence)
        require(not any((root / path) in reserved for path in (view["image"],view["sample"])),
                "Use separate implementation evidence files.")
        # Several controls can share one screen. Their individual CSS bindings may differ.
        identity = digest({k:v for k,v in record["capture"].items() if k != "binding"})
        if cid in views:
            require(identity == fingerprints[cid], "Use one consistent render per check.")
            continue
        require(view["captureId"] not in captures and view["imageSha256"] not in images
                and (cid not in selected_checks or view["imageSha256"] not in old_images),
                "Capture each implementation check independently. Do not reuse audit evidence.")
        captures.add(view["captureId"])
        images.add(view["imageSha256"])
        views[cid], fingerprints[cid] = view, identity
    checks = {}
    for cid, prior in before["checks"].items():
        meta = {k:prior.get(k) for k in ("route","name","pageId","component","consumer")}
        status = "unverified" if prior["status"] == "measured" else prior["status"]
        view = views.get(cid, dict(status=status, gaps=[]))
        checks[cid] = dict(meta, **{k:v for k,v in view.items() if k not in ("objects","names")})
    return views, checks, evidence


def _compare(before, seed, views):
    rows = {r["id"]:r for r in seed["objectWorksheet"]["rows"]}
    records = {r["rowId"]:r for r in seed["visualStandards"]["records"]}
    results = []
    for old in before["results"]:
        rid, cid = old["rowId"], old["checkId"]
        view = views.get(cid)
        reason = None if view else "unverified"
        if old["status"] not in ("checked","difference"):
            reason = old["status"]
        current = audit_rules._compare(rows[rid], records.get(rid,{}), view, rows, reason)
        require(all(current[k] == old[k] for k in ("rowId","conditionId","objectId","ruleId","decision"))
                and [m["id"] for m in current["measures"]] == [m["id"] for m in old["measures"]],
                "A measured occurrence no longer belongs to the frozen standard.")
        if old["selector"] and current["selector"] and old["selector"] != current["selector"]:
            current["status"] = "changed occurrence"
            for item in current["measures"]:
                item.update(status=current["status"],actual=None)
        results.append(dict(current,checkId=cid,context=old["context"]))
    return results


def _changes(before, results, selected, affected, views, blockers):
    changes, failed = [], set()
    for old, current in zip(before["results"],results):
        rid, cid = old["rowId"], old["checkId"]
        if old["status"] == "excluded":
            continue
        if rid in affected and not current["measures"] and not (old["decision"] == "unmapped" and old["selector"]):
            blockers.add("An affected object has no verified standard.")
        for prior, item in zip(old["measures"],current["measures"]):
            key = selected.get((rid,item["metric"]))
            if prior["status"] not in audit_rules.CHECKED or item["status"] not in audit_rules.CHECKED:
                status = "unverified"
                if rid in affected or (cid in views and prior["status"] in audit_rules.CHECKED):
                    blockers.add("Recheck missing or incomplete measurements on affected views.")
            elif key:
                if item["status"] == "match":
                    status = "verified"
                else:
                    status = "failed"
                    failed.add(key)
                    blockers.add("An approved correction still differs from the standard.")
            elif item["actual"] != prior["actual"] or item["status"] != prior["status"]:
                status = "regression" if item["status"] == "difference" else "unapproved change"
                blockers.add("Review changes outside the selected properties, including retained choices.")
            else:
                status = "unchanged"
            changes.append(dict(id=item["id"],rowId=rid,checkId=cid,findingId=key,metric=item["metric"],
                                before=prior["actual"],expected=item.get("expected"),actual=item["actual"],
                                actualStatus=item["status"],status=status))
    return changes, sorted(failed)


def _inventory(folder, before, views, selected, blockers):
    inventory = {cid:[] for cid in before["checks"]}
    differences = []
    rows = {r["rowId"]:r for r in before["results"]}
    allowed = {}
    for rid, metric in selected:
        row = rows[rid]
        allowed.setdefault((row["checkId"],row["selector"]),set()).add(metric[4:])
    for cid, view in views.items():
        previous = {o["selector"]:o for o in before["inventory"][cid]}
        check = before["checks"][cid]
        sample_path = audit_capture.evidence_path(folder,check["sample"])
        require(file_hash(sample_path) == check["sha256"], "Restore the original audit measurement.")
        prior = _census(read_json(sample_path))["objects"]

        def flag(path, status):
            differences.append(dict(checkId=cid,selector=path,status=status))
            blockers.add("Reconcile added, missing or changed objects and overflow before accepting this view.")
        for path, obj in view["objects"].items():
            node = {k:v for k,v in obj.items() if k not in ("styles","facts","rootFontSizePx","baseline","control")}
            old = previous.pop(path,None)
            if not old:
                flag(path,"new")
            elif any(node.get(k) != old.get(k) for k in ("objectId","anchor","targetSelector","parent","visible")):
                flag(path,"changed occurrence")
            elif any(node.get(k) != old.get(k) for k in ("overflowX","overflowY","clipped")):
                flag(path,"overflow changed")
            else:
                # The selected declaration is the only authorized difference, even on mapped objects.
                props = allowed.get((cid,path),set())
                if any(prior[path][key] != obj[key] for key in ("facts","baseline")):
                    flag(path,"unselected measurement changed")
                if prior[path].get("control") != obj.get("control"):
                    flag(path,"control geometry or role changed")
                for field, exempt in (("styles",props), ("box",props & {"width","height"})):
                    a, b = prior[path][field] or {}, obj[field] or {}
                    if any(a.get(k) != b.get(k) for k in (a.keys() | b.keys()) - exempt):
                        flag(path,"unselected " + field + " changed")
            inventory[cid].append(dict(node,mapping=old["mapping"] if old else "new",
                                       rowObjects=old["rowObjects"] if old else []))
        for path in previous:
            flag(path,"missing")
    return inventory, differences


def assess(root, audit, style_seed, approval, source, measurements, *, scope=None, sources=None):
    """Derive verification from application captures. Never consume reported pass counts."""
    before = audit["visualAudit"]
    require(before["schema"] == audit_rules.VERSION
            and digest(before) == digest(approval["bundle"]["coverage"]["visualAudit"])
            and before["approvalSha256"] == style_seed["visualStandards"]["approvalSha256"],
            "Use the frozen audit and its approved standards.")
    selected = _selection(before,approval,scope or {})
    affected, checks_needed = _impact(before,selected,scope or {})
    selected_checks = {approval["selection"][key]["finding"]["checkIds"][0] for key in selected.values()}
    folder = (root / approval["bundle"]["artifacts"]["audit"]["path"]).parent
    reserved = {folder / name for name in before["evidence"]}
    reserved.update(root / name for name in source["files"])
    reserved.update(root / page[side]["path"] for page in style_seed.get("approvedPages",[])
                    for side in ("current","proposed"))
    pages = {c["id"]:p["id"] for p in audit["pages"] for c in p["checks"]}
    views, checks, evidence = _views(root,before,source,sources or {},measurements,selected_checks,reserved,pages)
    blockers = set()
    if not selected:
        blockers.add("No selected correction is available for verification.")
    if any(cid not in views or views[cid]["gaps"] for cid in checks_needed):
        blockers.add("Capture every affected view and shared consumer without gaps.")
    results = _compare(before,style_seed,views)
    changes, failed = _changes(before,results,selected,affected,views,blockers)
    inventory, differences = _inventory(folder,before,views,selected,blockers)
    limits = list(before["discovery"]["limits"])
    bounded = before["coverage"]["objects"]["total"] is not None and not differences and all(
        c["status"] == "excluded" or c["status"] == "measured" and not c["gaps"] for c in checks.values())
    coverage = audit_rules._coverage(audit,checks,results,inventory,before["discovery"]["known"],bounded)
    if not bounded or any(axis["total"] != axis["checked"] for axis in coverage.values()):
        limits.append("Some objects, views or measurements remain unverified.")
    if any(c["status"]=="unchanged" and c["actualStatus"]=="difference" for c in changes):
        limits.append("Existing differences outside the approved work remain unchanged.")
    require(all(file_hash(audit_capture.evidence_path(root,p)) == sha for p,sha in evidence.items()),
            "Implementation evidence changed during verification.")
    return dict(schema=VERSION,approvalSha256=before["approvalSha256"],sourceSha256=source["sha256"],
                editAuthorized=False,discovery=before["discovery"],inventory=inventory,checks=checks,
                results=results,consumers=before["consumers"],origins=before["origins"],coverage=coverage,
                findings=audit_rules._findings(results,before["consumers"]),evidence=evidence,limits=limits,
                complete=bounded and all(c["total"] == c["checked"] for c in coverage.values()),
                changes=changes,inventoryChanges=differences,ready=not blockers,blockers=sorted(blockers),
                failedIds=failed,affectedChecks=sorted(checks_needed),affectedRows=sorted(affected))
