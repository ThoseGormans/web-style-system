"""Evaluate sealed independent discovery and captures against frozen visual standards."""
from collections import defaultdict
from pathlib import Path

import audit_capture
import audit_discovery
import implementation_evidence
import implementation_visual
import project_discovery
import visual_audit
import visual_standards
from verify_state import digest, require
from worksheet_io import file_hash, read_json, scan_private

VERSION = "independent-measure/1"
OBSERVATION_FIELDS = {"runId", "pages", "inventoryReconciliation", "visualDiscovery"}


def _indexed(items, label):
    return implementation_evidence.indexed(items, label)


def _identity(page, check):
    return (page["id"], page["route"], check.get("viewId"), check.get("component"), check.get("consumer"))


def _context(page, check, before, seed):
    context = before.get("context")
    if context:
        return context
    # A previously unavailable capture can be supplied when the approved guide
    # already fixes the complete rendering frame for this exact condition.
    names = ("system", "role", "state", "theme", "fixture", "viewport", "scroll")
    if not all(name in check for name in names):
        return None
    matches = {digest(p["context"]):p["context"] for p in seed.get("approvedPages", [])
               if audit_capture.matches(dict(check, page=page["route"]), p["context"])}
    return next(iter(matches.values())) if len(matches) == 1 else None


def _coverage(coverage):
    """Independent view coverage uses the same counts as the guided audit."""
    require(isinstance(coverage,dict) and {"text","controls","scroll"} <= coverage.keys(),
            "Account for text, controls and scroll coverage.")
    for row in coverage.values():
        status, looked, found = row["status"], row["inspected"], row["discovered"]
        require(type(looked) is int and type(found) is int and 0 <= looked <= found
                and status in ("complete","partial","not-inspected","not-applicable")
                and (status != "complete" or looked == found)
                and (status != "not-inspected" or looked == 0)
                and (status == "complete" or visual_standards.plain(row.get("reason"))),
                "Record consistent coverage counts and explain gaps and exclusions.")


def _seal(folder, observation, audit, seed, source):
    check_base = audit["visualAudit"]["checks"]
    snapshot = {}
    ledger = observation["visualDiscovery"]
    require(isinstance(ledger, dict) and isinstance(ledger.get("sources"), list),
            "Supply an independent source and rendered discovery register.")
    for receipt in ledger["sources"]:
        name = receipt["path"]
        require(isinstance(name, str) and name.startswith("source/")
                and source["files"].get(name.removeprefix("source/")) == receipt["sha256"],
                "Use only snapshots of the accepted candidate source.")
        require(name not in snapshot, "Duplicate independent source snapshot.")
        snapshot[name] = receipt["sha256"]

    incoming = _indexed(observation["pages"], "independent pages")
    frozen = _indexed(audit["pages"], "frozen pages")
    require(incoming.keys() <= frozen.keys(),
            "List unexpected routes in the independent discovery receipts.")
    pages, original_checks, context_keys, frame_gaps = [], {}, {}, []
    for page_id, page in frozen.items():
        submitted = incoming.get(page_id, {})
        require(not submitted or submitted.keys() <= {"id", "checks"} or
                {k:v for k,v in submitted.items() if k != "checks"} ==
                {k:v for k,v in page.items() if k != "checks"}, "Restore the original page boundary.")
        known = _indexed(page["checks"], "frozen checks")
        received = _indexed(submitted.get("checks", []), "independent checks")
        require(received.keys() <= known.keys(),
                "List unexpected conditions in the independent discovery receipts.")
        checks = []
        for cid, check in known.items():
            excluded = page["disposition"] == "excluded" or check["disposition"] == "excluded"
            supplied = received.get(cid, {})
            status = supplied.get("disposition", "excluded" if excluded else "not-inspected")
            require(status in (("excluded",) if excluded else ("reviewed", "blocked", "not-inspected")),
                    "An independent review cannot alter approved exclusions.")
            changes = {"disposition", "evidence", "visualCapture", "coverage"}
            require(all(k in changes or check.get(k) == v for k,v in supplied.items()),
                    "Use the frozen view and condition.")
            current = {k:v for k,v in check.items() if k not in changes}
            current.update(disposition=status, evidence=[], coverage={})
            if status == "reviewed":
                require(isinstance(supplied.get("evidence"), list) and len(supplied["evidence"]) == 2
                        and isinstance(supplied.get("visualCapture"), dict) and supplied.get("coverage"),
                        "Attach a fresh measurement and image for each reviewed view.")
                _coverage(supplied["coverage"])
                binding = supplied["visualCapture"]
                require({e["path"] for e in supplied["evidence"]} == {binding["sample"], binding["image"]},
                        "Use only the independent image and its measurement for this check.")
                events = [e["capture"] for e in supplied["evidence"] if "capture" in e]
                approved_context = _context(page, check, check_base[cid], seed)
                require(len(events) == 1 and approved_context and events[0]["context"] == approved_context,
                        "Use equivalent candidate, view, state and rendering conditions.")
                prior_inputs = {i["path"].removeprefix("source/") for i in check_base[cid].get("inputs", [])}
                new_inputs = {i["path"].removeprefix("source/") for i in binding["inputs"]}
                require(prior_inputs <= new_inputs and all(snapshot.get(i["path"]) == i["sha256"]
                        for i in binding["inputs"]), "Bind every audited render input to the candidate snapshots.")
                sample = read_json(audit_capture.evidence_path(folder, binding["sample"]))
                require(sample.get("runId") == observation["runId"] and sample.get("sourceSha256") == source["sha256"],
                        "Bind the fresh measurement to the current session and accepted candidate.")
                key = digest([_identity(page, check), approved_context])
                require(key not in context_keys, "Count each rendered page and condition only once.")
                context_keys[key] = cid
                current.update({k:supplied[k] for k in ("evidence","visualCapture","coverage")})
                frame_gaps.extend((cid, node["selector"]) for node in sample["visualCensus"]["nodes"]
                                  if node.get("clipped"))
            else:
                require(not supplied.get("evidence") and not supplied.get("visualCapture"),
                        "Record inaccessible or excluded conditions without invented evidence.")
            original_checks[cid] = _identity(page, check)
            checks.append(current)
        pages.append(dict(page, checks=checks, disposition="excluded" if page["disposition"]=="excluded"
                          else "reviewed-no-change"))

    # Keep every approved condition and its known binding, even if this run missed it.
    links = _indexed(observation["inventoryReconciliation"], "independent inventory conditions")
    frozen_links = _indexed(audit["inventoryReconciliation"], "frozen inventory conditions")
    require(links.keys() <= frozen_links.keys(), "List additional conditions in the discovery receipts.")
    for key, link in links.items():
        ids = link["checkIds"]
        require(isinstance(ids,list) and len(ids) == len(set(ids)) and set(ids) <= original_checks.keys()
                and (not frozen_links[key]["checkIds"] or ids == frozen_links[key]["checkIds"]),
                "Keep the frozen approved condition and exact check binding.")
    reconciliation = [links.get(key, old) for key, old in frozen_links.items()]
    scope = dict(audit["scope"], discoveryComplete=True, discoverySources=[])
    independent = dict(audit, pages=pages, inventoryReconciliation=reconciliation, scope=scope,
                       visualDiscovery=ledger, run=dict(id=observation["runId"]), findings=[])
    return independent, original_checks, frame_gaps


def _replay(root, folder, report, audit, original, prior, identities, reserved):
    """Check capture uniqueness while allowing identical pixels of the same legitimate view."""
    historical = [audit["visualAudit"], *(p for p in [original, *prior] if p)]
    captures, hashes, samples = set(), defaultdict(set), set()
    for saved in historical:
        for cid, check in saved["checks"].items():
            if check["status"] != "measured":
                continue
            captures.add(check["captureId"])
            samples.add(check["sha256"])
            identity = identities.get(cid)
            hashes[check["imageSha256"]].add(digest([identity, check["context"]]))
    audit_paths = {root / name for name in reserved}
    audit_paths.update(root / name for saved in prior for name in saved["evidence"])
    require(not audit_paths.intersection(folder / name for name in report["evidence"]),
            "Use new files for the independent review.")
    for cid, check in report["checks"].items():
        if check["status"] != "measured":
            continue
        identity = digest([identities[cid],check["context"]])
        require(check["captureId"] not in captures and check["sha256"] not in samples,
                "Use a new capture and measurement for this review.")
        require(hashes[check["imageSha256"]] <= {identity},
                "An image cannot stand in for a different view or rendering condition.")
        hashes[check["imageSha256"]].add(identity)


def _issue(kind, *, row=None, measure=None, original=None, status="open", **fields):
    row, measure = row or {}, measure or {}
    identity = dict(kind=kind, rowId=row.get("rowId"), checkId=row.get("checkId"),
                    metric=measure.get("metric"), measureId=measure.get("id"), **fields)
    return dict(identity, id="independent-"+digest(identity)[:24], status=status,
                expected=measure.get("expected"), independent=measure.get("actual"), original=original)


def _measure_issues(report, original):
    prior = {m["id"]:(r,m) for r in (original or {}).get("results", []) for m in r["measures"]}
    issues = []
    for row in report["results"]:
        if row["status"] == "excluded":
            continue
        if not row["measures"]:
            issues.append(_issue("missing-standard", row=row))
        for measure in row["measures"]:
            previous_row, previous = prior.get(measure["id"], ({},{}))
            equal_view = (row["checkId"] == previous_row.get("checkId")
                          and row["selector"] == previous_row.get("selector"))
            actual, old = measure["status"], previous.get("status")
            if actual == "difference":
                kind = "incorrect-original-pass" if equal_view and old in ("match","exception","retained") else "confirmed-difference"
            elif actual not in visual_audit.CHECKED:
                kind = "coverage-gap"
            elif not equal_view or old not in visual_audit.CHECKED:
                kind = "newly-checked"
            elif old != actual:
                kind = "conflicting-measurements"
            elif measure["actual"] != previous.get("actual"):
                metric = measure["metric"]
                if metric.startswith("css.") and visual_standards._css_value(metric[4:],measure["actual"],{}) == (
                        visual_standards._css_value(metric[4:],previous["actual"],{})):
                    continue
                kind = ("approved-variation" if measure.get("comparison") in ("within","minimum","maximum")
                        else "conflicting-measurements")
            else:
                continue
            status = "recorded" if kind in ("newly-checked","approved-variation") else "open"
            issues.append(_issue(kind,row=row,measure=measure,original=previous.get("actual"),status=status))
    return issues


def _inventory_issues(report, original, baseline):
    issues = []
    for cid, nodes in report["inventory"].items():
        if report["checks"][cid]["status"] != "measured":
            continue
        before = (original or {}).get("inventory", {}).get(cid, [])
        if not before:
            before = baseline.get("inventory", {}).get(cid, [])
        earlier = {n["selector"]:n for n in before if n["visible"]}
        current = {n["selector"]:n for n in nodes if n["visible"]}
        identity = ("objectId","parent","targetSelector","anchor","clipped","overflowX","overflowY")
        for path in sorted(set(earlier) | set(current)):
            a, b = earlier.get(path), current.get(path)
            if not b or (a and any(a.get(k) != b.get(k) for k in identity)):
                issues.append(_issue("inventory-disagreement",row={"checkId":cid},selector=path))
            elif b["mapping"] != "mapped" or not a:
                issues.append(_issue("missing-standard" if b["mapping"] != "mapped" else "inventory-disagreement",
                                     row={"checkId":cid},selector=path))
    return issues


def _discovery_gaps(report, audit, independent, seed, source):
    discovery = report["discovery"]
    prior = audit["visualAudit"]["discovery"]
    seen = {p["route"] for p in audit["pages"]}
    missing = set(prior.get("missingRoutes",[])) - seen
    if missing:
        discovery["missingRoutes"] = sorted(set(discovery.get("missingRoutes",[])) | missing)
        discovery["limits"].append("Review route leads from the earlier discovery.")
    conditions = defaultdict(list)
    for page in independent["pages"]:
        for check in page["checks"]:
            if report["checks"][check["id"]]["status"] == "measured":
                conditions[page["route"]].append(dict(check,pageId=check.get("pageId",page.get("pageId",page["id"]))))
    unresolved = []
    for item in prior.get("unmatched",[]):
        fields = {k:v for k,v in item.items() if k in audit_discovery.CONTEXT}
        if not any(audit_discovery._same(fields,c) for c in conditions[item["route"]]):
            unresolved.append(item)
    if unresolved:
        discovery["priorUnresolvedConditions"] = unresolved
        discovery["limits"].append("Review uncovered conditions from the earlier discovery.")
    available = {digest(c["context"]) for c in report["checks"].values() if c["status"]=="measured" and not c["gaps"]}
    if any(digest(page["context"]) not in available for page in seed.get("approvedPages",[])):
        discovery["limits"].append("Independently render each applicable approved example condition.")
    files = {Path(name) for name in source["files"]}
    inspects = {name.as_posix() for name in files
               if name.suffix.lower() in project_discovery.WEB | project_discovery.OTHER
               or name.name in ("package.json","sitemap.xml")}
    if not inspects <= {p.removeprefix("source/") for p in discovery["files"] if p.startswith("source/")}:
        discovery["limits"].append("Review every candidate application source that can affect discovery.")
    if discovery["limits"]:
        discovery["known"] = report["complete"] = False
        report["limits"] = list(dict.fromkeys(report["limits"] + discovery["limits"]))
        for axis in report["coverage"].values():
            axis["total"] = None


def _notes(report, submitted):
    require(isinstance(submitted,list) and len(submitted) <= 4096, "Supply a bounded set of independent observations.")
    results = {}
    for item in submitted:
        require(isinstance(item,dict) and set(item) == {"checkId","selector","kind","summary"}
                and item["kind"] in ("difference","gap") and visual_standards.plain(item["summary"])
                and report["checks"].get(item["checkId"],{}).get("status") == "measured",
                "Bind visual observations to a newly rendered view.")
        cid, selector = item["checkId"], item["selector"]
        require(selector is None or any(n["selector"]==selector for n in report["inventory"][cid]),
                "Identify the actual observed object.")
        issue = _issue("independent-observation",row={"checkId":cid},selector=selector,
                       observation=item["kind"],summary=item["summary"])
        require(issue["id"] not in results, "Record each observation once.")
        results[issue["id"]] = issue
    return list(results.values())


def _control_issues(folder, report, seed):
    """Keep control geometry incomplete until captured, including off-screen previews."""
    baselines = {r["id"]: r.get("buttonFacts") for r in seed["objectWorksheet"]["rows"]}
    protected = defaultdict(list)
    for row in report["results"]:
        if row["decision"] in ("keep-current","approved-exception"):
            protected[row["checkId"],row["selector"]].append(baselines[row["rowId"]])
    issues = []
    for cid, check in report["checks"].items():
        if check["status"] != "measured" or not check["dom"]:
            continue
        sample = read_json(audit_capture.evidence_path(folder,check["sample"]))
        for selector, obj in implementation_visual._census(sample)["objects"].items():
            if "control" not in obj:
                continue
            facts = obj["control"]["facts"]
            if facts is None:
                status, summary = "gap", "The button has no measured geometry."
            elif any(facts[k] for k in ("clipped","overflow","avoidable")) and (
                    facts not in protected[cid,selector]):
                status, summary = "difference", "The button has clipped, overflowing or avoidably wrapped content."
            else:
                continue
            issues.append(_issue("independent-observation",row={"checkId":cid},selector=selector,
                                 observation=status,summary=summary))
    return issues


def assess(root, folder, observation, audit, seed, source, original, *, prior=(), reserved=()):
    """Only read the accepted source, sealed new captures and prior records."""
    root, folder = Path(root).resolve(strict=True), Path(folder).absolute()
    require(folder.resolve(strict=True) == folder and folder != root and folder.is_relative_to(root),
            "Use a private, unlinked review directory inside the project.")
    scan_private(observation)
    require(isinstance(observation, dict) and OBSERVATION_FIELDS <= observation.keys() <=
            OBSERVATION_FIELDS | {"observations"} and visual_standards.plain(observation["runId"])
            and observation["runId"] != audit["run"]["id"], "Use a distinct independent discovery session.")
    for name in source["files"]:
        audit_capture.evidence_path(root,name)
    require(source == implementation_evidence.source_checkpoint(root,list(source["files"])),
            "The accepted source changed before the independent review.")
    independent, identities, clipped = _seal(folder,observation,audit,seed,source)
    hashes = audit_capture.files(folder,independent)
    report = visual_audit.assess(folder,independent,seed,hashes)
    _replay(root,folder,report,audit,original,prior,identities,reserved)
    _discovery_gaps(report,audit,independent,seed,source)
    discrepancies = _measure_issues(report,original)
    discrepancies.extend(_inventory_issues(report,original,audit["visualAudit"]))
    discrepancies.extend(_control_issues(folder,report,seed))
    discrepancies.extend(_notes(report,observation.get("observations",[])))
    discrepancies.extend(_issue("independent-observation",row={"checkId":cid},selector=selector,
                                observation="gap",summary="The object is clipped.") for cid, selector in clipped)
    blockers = list(dict.fromkeys(report["limits"]))
    if original is None:
        blockers.append("Restore the original accepted verification for reconciliation.")
    if not report["complete"]:
        blockers.append("Complete the required independent discovery and measurements.")
    if any(d["status"] == "open" for d in discrepancies):
        blockers.append("Resolve independent findings and reconcile differences before release review.")
    require(source == implementation_evidence.source_checkpoint(root,list(source["files"])),
            "The accepted source changed during evaluation.")
    require(all(file_hash(audit_capture.evidence_path(folder,name)) == sha
                for name,sha in report["evidence"].items()), "Independent evidence changed during evaluation.")
    prefix = folder.relative_to(root).as_posix()
    report["evidence"] = {prefix+"/"+name:sha for name,sha in report["evidence"].items()}
    return dict(report, schema=VERSION, runId=observation["runId"], sourceSha256=source["sha256"],
                discrepancies=discrepancies, blockers=blockers, ready=not blockers)
