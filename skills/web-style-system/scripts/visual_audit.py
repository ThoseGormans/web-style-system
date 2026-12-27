"""Read-only V12 measurements, independent of the decision to authorize a repair."""
from collections import defaultdict

import audit_capture as capture
import audit_discovery
import object_audit
import object_capture
import visual_standards as standards
from verify_state import digest, require
from worksheet_io import file_hash

VERSION = "visual-audit/1"
REPORT = "VISUAL-AUDIT.html"
CHECKED = {"match", "difference", "exception", "retained"}
APPROVED = {"approved", "approved-exception"}
AXES = ("pages", "views", "states", "objects", "relationships", "measurements")


def _value(spec, obj, ref):
    metric, target = spec["metric"], spec["expected"]
    if metric.startswith("css."):
        key = metric[4:]
        actual = obj["styles"].get(key)
        if not object_capture.safe_style(actual):
            return None, False
        # Compare the approved rendered value for a relative declaration, at its exact condition.
        expected = spec.get("proposed", target)
        if key == "font-size" and target.endswith("rem"):
            if not obj.get("rootFontSizePx"):
                return None, False
            expected = target
        return actual, standards._css_value(key, actual, obj) == standards._css_value(key, expected, obj)
    if metric.startswith("fact."):
        fact = obj["facts"].get(metric[5:])
        if not isinstance(fact,dict) or fact.get("unit") != spec["unit"]:
            return None, False
        actual = fact.get("value")
        if spec["unit"] == "text":
            return (actual, actual == target) if standards.plain(actual) else (None, False)
        if not standards.number(actual):
            return None, False
    else:
        if metric == "align-baseline" and not all(standards.number(o.get("baseline")) for o in (obj,ref)):
            return None, False
        actual, unit, _ = standards.geometry(metric, obj, ref)
        require(unit == spec["unit"], "The measured unit differs from the approved standard.")
    value, limit = standards._decimal(actual), standards._decimal(target)
    mode = spec["comparison"]
    if mode == "within":
        ok = abs(value-limit) <= standards._decimal(spec["tolerance"])
    else:
        require(mode in ("minimum","maximum"), "Unknown comparison.")
        ok = value >= limit if mode == "minimum" else value <= limit
    return float(value), ok


def _focus(objects, size):
    boxes = [o["box"] for o in objects if o and o.get("box")]
    if not boxes:
        return None
    left, top = min(b["x"] for b in boxes), min(b["y"] for b in boxes)
    right = max(b["x"]+b["width"] for b in boxes)
    bottom = max(b["y"]+b["height"] for b in boxes)
    if left < 0 or top < 0 or right > size[0] or bottom > size[1]:
        return None
    return dict(x=left,y=top,width=right-left,height=bottom-top)


def _compare(row, record, view, rows, reason):
    """One object and its reference objects must come from one measurement, in one frame."""
    obj = None
    if not reason:
        obj, reason = capture.resolve(view, row)
    if not reason and record.get("context") and not capture.matches(record["context"], view["context"]):
        reason = "context changed"
    decision = record.get("status", row["decision"])
    if decision in ("deferred","rejected","unselected"):
        reason = decision
    specs = list(record.get("measures", []))
    # A retained choice has no new proposal. Compare only its frozen baseline properties.
    if decision == "keep-current":
        specs = [dict(metric="css."+key, label=key.replace("-"," ").capitalize(), expected=v,
                      current=v, proposed=v, comparison="exact", status="keep-current", axis=None)
                 for key,v in row["target"].items()]
    details, linked = [], [obj]
    for spec in specs:
        status, actual, ref = reason, None, None
        if not status and ("gap" in spec or spec.get("status") not in APPROVED | {"keep-current"}):
            status = "unverified"
        if not status and "referenceRow" in spec:
            other = rows[spec["referenceRow"]]
            require(other["conditionId"] == row["conditionId"] and other["objectId"] == spec["to"],
                    "The relationship does not belong to this condition.")
            ref, issue = capture.resolve(view, other)
            if issue or ref["selector"] == obj["selector"]:
                status = "unverified relationship"
            else:
                linked.append(ref)
        if not status:
            actual, matched = _value(spec, obj, ref)
            if actual is None:
                status = "unverified"
            elif not matched:
                status = "difference"
            else:
                status = {"approved-exception":"exception", "keep-current":"retained"}.get(decision,"match")
        identity = digest([row["id"], spec["metric"], spec.get("to")])[:24]
        details.append(dict(spec, id="measure-"+identity, actual=actual, status=status))
    states = {m["status"] for m in details}
    status = reason or ("missing standard" if not states else "difference" if "difference" in states
                        else "unverified" if states-CHECKED else "checked")
    box = _focus(linked, view["size"]) if obj and not reason else None
    if box is None and any(m["status"] in CHECKED for m in details):
        status = "outside capture"
        for item in details:
            item.update(status=status, actual=None)
    return dict(rowId=row["id"], conditionId=row["conditionId"], objectId=row["objectId"],
                ruleId=row["styleId"], decision=decision, label=record.get("label",row["objectId"]),
                selector=obj["selector"] if obj else None, status=status, measures=details, box=box,
                referenceSha256=record.get("evidence",{}).get("proposed"),
                previewId=record.get("previewId"), referenceBox=record.get("boxes",{}).get("proposed"),
                source=row.get("source"), propertySources=row.get("propertySources",{}))


def _consumers(rows, records, origins):
    """Find potential shared impact. A common token is not proof of a common defect."""
    index = defaultdict(set)
    sources = {(r["conditionId"],r["objectId"]):r for r in origins}
    for row in rows.values():
        origin = sources.get((row["conditionId"],row["objectId"]),{})
        if origin.get("componentId"):
            index["component",origin["componentId"]].add(row["id"])
        for prop, source in (origin.get("sharedStyles") or {}).items():
            if isinstance(source,dict) and source.get("path") and source.get("selector"):
                key = digest([source["path"],source["selector"],prop])
                index["declaration",key].add(row["id"])
        if row["styleId"]:
            index["rule",row["styleId"]].add(row["id"])
        if row.get("source"):
            index["source",row["source"]].add(row["id"])
        for measure in records.get(row["id"],{}).get("measures",[]):
            token = measure.get("binding","")
            if token.startswith("var("):
                index["token",token].add(row["id"])
    return [dict(kind=kind, key=key, rows=sorted(ids)) for (kind,key),ids in sorted(index.items())]


def _findings(results, consumers):
    related = defaultdict(list)
    for i, group in enumerate(consumers):
        for row in group["rows"]:
            related[row].append(i)
    groups = {}
    for result in results:
        for measurement in result["measures"]:
            if measurement["status"] != "difference":
                continue
            metric = measurement["metric"]
            protected = result["decision"] != "approved"
            key = digest([result["ruleId"], metric, measurement.get("referenceLabel"), protected,
                          measurement["expected"], measurement.get("unit"), measurement.get("tolerance"),
                          measurement["comparison"]])[:24]
            placement = "referenceRow" in measurement
            impact = ("Spacing or alignment differs from the approved example." if placement else
                      "The measured appearance differs from the approved example.")
            if protected:
                impact = "The appearance chosen to stay unchanged has changed."
            group = groups.setdefault(key, dict(id="visual-"+key, ruleId=result["ruleId"], metric=metric,
                priority="medium", impact=impact, protected=protected, occurrences=[],
                recommendation=("Review the change against the saved exception or retained appearance." if protected
                                else "Check the shared style and local differences before proposing a correction.")))
            group["occurrences"].append(dict(id=measurement["id"], rowId=result["rowId"],
                                             checkId=result["checkId"], consumers=related[result["rowId"]]))
    return list(groups.values())


def _coverage(audit, checks, results, inventory, known, census_known):
    # Count physical objects once per view, even when several rule rows use the same instance.
    units = {axis:{} for axis in AXES}
    def count(axis, key, checked):
        units[axis][key] = units[axis].get(key, True) and checked
    for page in audit["pages"]:
        if page["disposition"] == "excluded":
            continue
        page_key = (page["route"], page.get("pageId",page["id"]))
        count("pages", page_key, page["disposition"].startswith("reviewed-"))
        for check in page["checks"]:
            if check["disposition"] == "excluded":
                continue
            cid = check["id"]
            good = checks[cid]["status"] == "measured" and not checks[cid]["gaps"]
            view = (page_key,check.get("system"),check.get("viewId"))
            count("pages",page_key,good)
            count("views",view,good)
            count("states",cid,good)
    for result in results:
        if result["status"] == "excluded":
            continue
        cid = result["checkId"] or result["conditionId"]
        obj = (cid, result["selector"] or result["objectId"])
        count("objects",obj,result["status"] in ("checked","difference")
              and all(m["status"] in CHECKED for m in result["measures"]))
        for m in result["measures"]:
            done = m["status"] in CHECKED
            count("measurements",m["id"],done)
            if "referenceRow" in m:
                count("relationships",(obj,m["to"],m["metric"]),done)
    for cid, nodes in inventory.items():
        for node in nodes:
            if node["visible"] and node["mapping"] != "mapped":
                count("objects",(cid,node["selector"]),False)
    counts = {}
    for axis, items in units.items():
        bounded = known and (axis in ("pages","views","states") or census_known)
        counts[axis] = dict(known=len(items), total=len(items) if bounded else None, checked=sum(items.values()))
    return counts


def assess(folder, audit, seed, hashes):
    """Derive the register from the frozen selection and fresh observations on every read."""
    approved = seed["visualStandards"]
    sheet = seed["objectWorksheet"]
    records = {r["rowId"]:r for r in approved["records"]}
    rows = {r["id"]:r for r in sheet["rows"]}
    links = {r["id"]:r["checkIds"] for r in audit["inventoryReconciliation"]}
    inherited = {r["id"]:r for r in seed["inventory"]}
    discovery = audit_discovery.reconcile(folder, audit, seed)
    limits = list(discovery["limits"])
    files = set(discovery["files"]) | set(hashes)
    observed, captures, checks, images = {}, set(), {}, {}
    for page in audit["pages"]:
        for check in page["checks"]:
            cid = check["id"]
            if page["disposition"] in ("excluded","blocked","not-inspected"):
                require(check["disposition"] in ("excluded",page["disposition"]),
                        "A check cannot expand the scope of an excluded or unavailable page.")
            view = capture.observe(folder, page, check, hashes)
            if view["status"] == "measured":
                require(standards.plain(view["captureId"]) and view["captureId"] not in captures,
                        "Use an independent capture for each different check.")
                captures.add(view["captureId"])
                identity = digest([page["id"],view["context"]])
                require(images.setdefault(view["imageSha256"],identity)==identity,
                        "A current image was reused for different views or conditions.")
                files.update(i["path"] for i in view["inputs"])
                if any(v["status"] not in ("complete","not-applicable") for v in check["coverage"].values()):
                    view["gaps"] = [*view["gaps"],"partial"]
            observed[cid] = view
            checks[cid] = dict({k:v for k,v in view.items() if k not in ("objects","names")},
                               gaps=view.get("gaps",[]), route=page["route"], name=page["name"],
                               pageId=check.get("pageId",page.get("pageId",page["id"])),
                               component=check.get("component"),consumer=check.get("consumer"))
    results, mapped, claims = [], defaultdict(lambda: defaultdict(set)), defaultdict(list)
    for row in rows.values():
        ids = links[row["conditionId"]]
        cid = ids[0] if len(ids)==1 else None
        view = observed.get(cid,{})
        reason = None
        if row["disposition"] == "excluded":
            reason = "excluded"
        elif not cid:
            reason = "ambiguous" if ids else "unverified"
        elif view["status"] != "measured":
            reason = view["status"]
        elif (not capture.matches(row,view["context"]) or
              any(inherited[row["conditionId"]].get(k,checks[cid][k]) != checks[cid][k]
                  for k in ("pageId","component","consumer"))):
            reason = "context changed"
        elif not row.get("enumerated"):
            reason = "unverified"
        record = records.get(row["id"],{})
        item = _compare(row, record, view, rows, reason)
        item["checkId"] = cid
        item["context"] = record.get("contextLabel",row["page"])
        results.append(item)
        if item["selector"]:
            key = item["selector"]
            mapped[cid][key].add(row["objectId"])
            for prop, value in row["target"].items():
                claims[cid,key,prop].append((item, row["decision"], value))
            for spec in item["measures"]:
                if spec["status"] in CHECKED and not spec["metric"].startswith("css."):
                    value = digest([spec.get(k) for k in ("expected","unit","comparison","tolerance")])
                    claims[cid,key,spec["metric"],spec.get("to")].append((item,item["decision"],value))
    # Do not let competing targets or two identities claim the same element.
    conflicts = set()
    for group in claims.values():
        if len({(decision,value) for _,decision,value in group}) > 1:
            conflicts.update(item["rowId"] for item,_,_ in group)
    for item in results:
        if item["selector"] and len(mapped[item["checkId"]][item["selector"]]) > 1:
            item["status"] = "ambiguous"
        elif item["rowId"] in conflicts:
            item["status"] = "conflict"
        else:
            continue
        for measure in item["measures"]:
            measure["status"] = item["status"]
    inventory = {}
    for cid, view in observed.items():
        inventory[cid] = []
        for path, obj in view.get("objects",{}).items():
            ids = mapped[cid][path]
            mapping = "ambiguous" if len(ids)>1 else "mapped" if ids else "new" if obj["visible"] else "hidden"
            node = {k:v for k,v in obj.items() if k not in ("styles","facts","rootFontSizePx","baseline")}
            inventory[cid].append(dict(node, mapping=mapping, rowObjects=sorted(ids)))
    active = [c for c in checks.values() if c["status"]!="excluded"]
    census_known = bool(active) and all(c["status"]=="measured" and not c["gaps"] for c in active)
    new = sum(n["mapping"]=="new" for nodes in inventory.values() for n in nodes)
    if new:
        limits.append(f"{new} visible objects need a link to an approved standard.")
    if not census_known:
        limits.append("Some views lack a complete current inventory.")
    if any(r["status"] not in ("checked","difference","excluded") or
           any(m["status"] not in CHECKED for m in r["measures"]) for r in results):
        limits.append("Some objects or measurements have no verified comparison.")
    if not results or not any(r["measures"] for r in results):
        limits.append("No measured object standard could be checked.")
    if conflicts:
        limits.append("Resolve conflicting standards before proposing changes.")
    bounded = census_known and not new and all(
        r["status"]=="excluded" or (r["measures"] and r["selector"]) for r in results)
    coverage = _coverage(audit,checks,results,inventory,discovery["known"],bounded)
    if any(c["total"] != c["checked"] for c in coverage.values()):
        limits.append("The full scope has not been verified.")
    origins = seed.get("visualOrigins",[])
    consumers = _consumers(rows,records,origins)
    findings = _findings(results,consumers)
    return dict(schema=VERSION, approvalSha256=approved["approvalSha256"], editAuthorized=False,
                discovery=discovery, inventory=inventory, checks=checks, results=results, consumers=consumers,
                origins=origins, findings=findings, coverage=coverage, complete=not limits, limits=limits,
                evidence={p:file_hash(capture.evidence_path(folder,p)) for p in sorted(files)})


def eligible(report, finding):
    """Only the existing CSS proposal path can propose changes. Suppress stale or mismatched evidence."""
    if len(finding["checkIds"]) != 1 or finding["recommendation"] != object_audit.RECOMMENDATION:
        return False
    for cid in finding["checkIds"]:
        check = report["checks"][cid]
        if (check["status"] != "measured" or check["gaps"] or not check["dom"]
                or finding.get("comparison",{}).get("current") != check["image"]
                or finding.get("comparison",{}).get("measurement") != check["sample"]):
            return False
        matching = [r for r in report["results"] if r["checkId"]==cid and r["ruleId"]==finding["ruleId"]
                    and r["selector"]==finding["selector"] and r["status"]=="difference" and r["decision"]=="approved"]
        if (len(matching)!=1 or matching[0]["objectId"] != finding["object"]
                or not matching[0]["referenceSha256"]
                or matching[0]["referenceSha256"] != report["evidence"].get(finding["comparison"].get("reference"))
                or any(m["status"] not in CHECKED for m in matching[0]["measures"])
                or matching[0]["conditionId"] in report["discovery"].get("missingConditions",[])):
            return False
        changed = {m["metric"][4:]:m["actual"] for m in matching[0]["measures"]
                   if m["status"]=="difference" and m["metric"].startswith("css.")}
        actual = finding["current"].get("styles",{})
        if not actual or not actual.items() <= changed.items():
            return False
    return True


def progress(count, phase=2):
    n, total = count["checked"], count["total"]
    if total is None:
        return f"Phase {phase} · {n} measurements checked · total unknown"
    if total == 0:
        return f"Phase {phase} · No measurements in scope"
    filled = n * 20 // total
    percent = min(99.9,round(n * 100 / total,1)) if n<total else 100
    return f"Phase {phase} " + "█"*filled + "░"*(20-filled) + f" {n}/{total} · {percent:.1f}%"


def save_examples(folder, data):
    """Recover an interrupted publish only when the existing bytes are identical."""
    path = folder / REPORT
    if path.exists():
        require(capture.evidence_path(folder, REPORT).read_bytes() == data,
                "Use a new folder. Preserve the earlier audit examples.")
    else:
        with path.open("xb") as stream:
            stream.write(data)


def examples(root, folder, seed, report):
    import audit_examples
    from design_guide import _image, _png
    images, groups = {}, {}
    pages = {p["id"]:p for p in seed.get("approvedPages",[])}
    rules = {r["id"]:r for r in seed["style"]["rules"]}

    def image(base, name, sha):
        if sha not in images:
            path = capture.evidence_path(base,name)
            require(file_hash(path)==sha,"Restore the exact checked image.")
            images[sha] = _png(_image(path))
        return sha

    advice = defaultdict(list)
    for finding in report["findings"]:
        advice[finding["ruleId"]].append(finding)
    for item in report["results"]:
        if not item["measures"] or item["status"]=="excluded":
            continue
        rule = rules.get(item["ruleId"],{})
        issues = advice[item["ruleId"]]
        group = groups.setdefault(item["ruleId"],dict(name=rule.get("description","Retained appearance"),
            impact=" ".join(dict.fromkeys(i["impact"] for i in issues)) or
                   rule.get("rule",{}).get("useWhen","Preserve the recorded choice."),
            recommendation=" ".join(dict.fromkeys(i["recommendation"] for i in issues)) or
                           "Keep exceptions and unchecked details unchanged.",examples=[]))
        current = reference = None
        view = report["checks"].get(item["checkId"],{})
        page = pages.get(item["previewId"])
        if (item["decision"] in APPROVED and view.get("status")=="measured" and page and item["box"] and
                capture.matches(page["context"],view["context"])):
            receipt = page["proposed"]
            reference = image(root,receipt["path"],receipt["sha256"])
            current = image(folder,view["image"],view["imageSha256"])
        details = []
        for m in item["measures"]:
            display = standards.owner_measure(m)
            actual = standards._display(m["actual"],m.get("unit")) if m["actual"] is not None else "Unknown"
            target = display["proposed"]
            if m.get("comparison")=="within" and m["tolerance"]:
                target += " ± " + standards._display(m["tolerance"],m["unit"])
            if m.get("comparison") in ("minimum","maximum"):
                target = m["comparison"].capitalize()+" "+target
            details.append(dict(label=display["name"],actual=actual,expected=target,status=m["status"].capitalize()))
        group["examples"].append(dict(label=item["label"],context=item["context"],current=current,reference=reference,
                                      currentBox=item["box"],referenceBox=item["referenceBox"],details=details))
    return audit_examples.render(dict(coverage=report["coverage"],limits=report["limits"],groups=list(groups.values())), images)
