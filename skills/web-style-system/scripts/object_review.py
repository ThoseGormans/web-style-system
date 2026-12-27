"""Reconcile the immutable Phase 1 object rows with measurements from this build."""
from collections import defaultdict
from hashlib import sha256
import json
import re

import object_capture
import verify_buttons
from worksheet_rules import _normalized


CONTEXT = ("page", "state", "system", "role", "viewport", "theme", "fixture", "scroll")


def plan(sheet, approval, style):
    """Project the owner's choices. This view never grants permission to edit."""
    rules = {r["id"]: r for r in style["rules"] if r["id"] in approval["ids"]}
    scopes = approval.get("conditions")
    kept = set(approval.get("keepCurrentIds", []))
    retained = set(approval.get("retainedExceptionIds", []))
    rows = []
    definitions = approval.get("bundle", {}).get("items", {})
    for row in sheet["rows"]:
        key = row["styleId"]
        decision = row["decision"]
        target = {}
        if key is None:
            decision = "unmapped"
        elif key in retained or decision in ("exception", "retained"):
            decision, target = "exception", row["baseline"]
        elif key in kept or decision == "keep-current":
            decision, target = "keep-current", row["baseline"]
        elif (row["disposition"] == "reviewed" and key in rules
              and (scopes is None or row["conditionId"] in scopes.get(key, []))
              and decision not in ("rejected", "deferred")):
            decision, target = "approved", rules[key]["expected"]
        elif decision not in ("rejected", "deferred"):
            decision = "unapproved"
        if decision in ("keep-current", "exception"):
            # A button can keep its typography while adopting a different approved color.
            properties = definitions.get(key, {}).get("styles", {})
            if properties:
                target = {p:target[p] for p in properties} if properties.keys() <= target.keys() else {}
        projected = dict(row, decision=decision, target=target)
        if row.get("button") and decision == "approved":
            spec = rules[key].get("rule", definitions.get(key, {}))
            policy = verify_buttons.policy(spec, target)
            if policy != {} or verify_buttons.required(spec):
                projected["buttonPolicy"] = policy
        rows.append(projected)
    return dict(sheet, rows=rows, editAuthorized=False)


def _view(sample, archived):
    if not archived:
        buttons, components = object_capture.inventory(sample)
        # Real collector runs and bound measurements require geometry, including
        # controls beyond the generic sample. Legacy style-only evidence predates it.
        if "truncated" in sample or "componentInventory" in sample:
            for row in buttons:
                row.setdefault("buttonFacts", None)
        return ({o["selector"]:o for o in buttons}, {o["selector"]:o for o in components})
    # Only for replaying a pre-V11.4 report against its frozen evidence.
    buttons = {obj["selector"]:obj for obj in object_capture.buttons(sample)}
    components = {}
    for obj in sample["components"]:
        key = obj.get("selector")
        if not isinstance(key, str) or key in components or not isinstance(obj.get("styles"), dict):
            raise ValueError("Ambiguous component evidence.")
        components[key] = obj
        if key in buttons:
            styles = buttons[key]["styles"]
            if any(styles[k] != v for k,v in obj["styles"].items() if k in styles):
                raise ValueError("The page and control samples disagree.")
    return buttons, components


def _label(value, fallback):
    return value if isinstance(value, str) and re.fullmatch(r"[\w.-]{1,80}", value) else fallback


def _example(row, status):
    # Keep full selectors, routes, measurements and arbitrary labels in the private report.
    return dict(page=_label(row["pageId"], "Page"), objectId=_label(row["objectId"], "Control"),
                styleId=_label(row["styleId"], "Unmapped"), state=_label(row["state"], "State"), status=status)


def _geometry(row, obj, policy):
    """Grade the whole button with the approved rules for this instance."""
    if not ("buttonFacts" in obj or "buttonFacts" in row or "bounds" in obj):
        return {}  # Preserve historical CSS-only counts. New sheets flag missing scope below.
    facts = obj.get("buttonFacts")
    result = verify_buttons.grade(facts, policy)
    if result["status"] == "Unverified":
        return None
    if obj.get("bounds") and any(abs(facts[k] - obj["bounds"][k]) > verify_buttons.EPS for k in ("width", "height")):
        return None
    if result["status"] == "Match":
        return {}
    if row["decision"] in ("keep-current", "exception") and row.get("buttonFacts") == facts:
        return {}  # Exactly the retained measurement, never a waiver of new defects.
    return {"buttonGeometry":dict(expected="approved button geometry", actual=", ".join(result["problems"]))}


def _compare(row, key, views, policy, archived):
    if not views:
        return "unverified", {}
    if not row["target"]:
        return "no approved target", {}
    for buttons, components in views:
        obj = (buttons if row["button"] else components).get(key)
        if obj is None:
            return "missing", {}
        if not obj.get("visible", True):
            return "hidden", {}
        if not archived and ("anchor" in row or "anchor" in obj) and obj.get("anchor") != row["objectId"]:
            return "ambiguous", {}
        differences = {}
        for prop, expected in row["target"].items():
            value = obj["styles"].get(prop)
            if not archived and not object_capture.safe_style(value):
                return "unverified", {}
            if not isinstance(value, str) or not value.strip() or (
                    _normalized(prop, value, obj) != _normalized(prop, str(expected), obj)):
                differences[prop] = dict(expected=expected, actual=value)
        if row["button"] and not archived:
            geometry = _geometry(row, obj, policy)
            if geometry is None:
                return "unverified", differences
            if geometry and not differences:
                return "geometry changed", geometry
            differences.update(geometry)
        if differences:
            return "style changed", differences
    return "verified", {}


def _matched(condition, check_ids, evidence, cache, archived):
    """Restrict credit to matching roles, fixtures, states and dimensions."""
    views = []
    changes = defaultdict(set)
    inspected = set()
    for item in evidence:
        if item["checkId"] not in check_ids:
            continue
        capture = item["capture"]
        context, sample = capture["context"], capture["sample"]
        if (any(context.get(k) != condition[k] for k in CONTEXT if k in condition)
                or any(context.get(k) != sample.get(k) for k in ("viewport", "scroll"))):
            continue
        if item.get("historical"):
            changes[item["historical"]].add(item["selector"])
        try:
            if id(sample) not in cache:
                cache[id(sample)] = _view(sample, archived)
            views.append(cache[id(sample)])
            inspected.add(item["checkId"])
        except (ValueError, TypeError, KeyError):
            return [], {}
    if not archived and inspected != check_ids:
        return [], {}
    return views, changes


def reconcile(sheet, audit, evidence, *, archived=False, observed=None, context_fields=CONTEXT):
    """Compare each style. Count a button once per condition, only after all its styles pass."""
    checks = {row["id"]:set(row["checkIds"]) for row in audit["inventoryReconciliation"]}
    groups = defaultdict(list)
    conditions = {c["id"]:c for c in sheet.get("conditions", [])}
    for row in sheet["rows"]:
        groups[row["conditionId"]].append(row)
        conditions.setdefault(row["conditionId"], row)
    # A page may have a separate discovery condition for each component.
    # Credit must still come from that condition's checks. Count the visible view only once.
    pages = defaultdict(list)
    for cid, condition in conditions.items():
        if condition["disposition"] != "excluded":
            view_id = json.dumps({k:condition.get(k) for k in context_fields}, sort_keys=True)
            pages[view_id].append(cid)
    known = bool(pages)
    controls, examples, results, cache = {}, [], [], {}
    buttons, kept, exceptions = set(), set(), set()

    def record(view_id, row, status, differences):
        results.append(dict(id=row["id"], conditionId=row["conditionId"], objectId=row["objectId"],
                            styleId=row["styleId"], status=status, differences=differences))
        if not archived:
            results[-1]["decision"] = row.get("decision", "unmapped")
        key = view_id, row["objectId"]
        controls[key] = controls.get(key, True) and status == "verified"
        if row["button"]:
            buttons.add(key)
        if row.get("decision") == "keep-current":
            kept.add(key)
        if row.get("decision") == "exception":
            exceptions.add(key)
        if status != "verified":
            examples.append(_example(row, status))

    for view_id, ids in pages.items():
        selectors, identifiers = defaultdict(set), defaultdict(set)
        expected, seen_controls = set(), set()
        entries = []
        policies = defaultdict(dict)
        for cid in ids:
            condition = conditions[cid]
            views, changes = _matched(condition, checks.get(cid, set()), evidence, cache, archived)
            known &= (bool(views) and condition["enumerated"] and condition["disposition"] == "reviewed"
                      and all(r["baseline"] and r["styleId"] for r in groups[cid]))
            for controls_in_view, elements in views:
                seen_controls.update((key, True) for key in controls_in_view)
                if not archived:
                    seen_controls.update((key, False) for key in elements)
                    if sheet.get("baselineVersion"):
                        known &= all("buttonFacts" in button for button in controls_in_view.values())
            for row in groups[cid]:
                old = row["selector"]
                aliases = changes.get(old, {old})
                key = next(iter(aliases)) if len(aliases) == 1 else None
                selectors[key].add(row["objectId"])
                identifiers[row["objectId"]].add(key)
                entries.append((row, key, views))
                if row["button"] or not archived:
                    expected.add((key, row["button"]))
                # Several rows can define one button. Apply geometry only after
                # resolving all its approved padding, height and gap constraints.
                if not archived and "buttonPolicy" in row:
                    current, other = policies[key], row["buttonPolicy"]
                    if current is None or other is None or any(k in current and current[k]!=v for k,v in other.items()):
                        policies[key] = None
                    else:
                        current.update(other)
        for row, key, views in entries:
            if key is None or len(selectors[key]) > 1 or len(identifiers[row["objectId"]]) > 1:
                status, differences = "ambiguous", {}
            else:
                status, differences = _compare(row, key, views, policies[key], archived)
                if observed is not None and status in ("verified", "style changed", "geometry changed"):
                    # Keep the actual sample, never fill missing values with the approved target.
                    matches = [view[0 if row["button"] else 1].get(key) for view in views]
                    if matches and all(matches):
                        # A second capture may differ in unrelated properties. Keep only stable facts.
                        def common(field):
                            first = matches[0].get(field) or {}
                            return {p:v for p,v in first.items() if all(
                                (obj.get(field) or {}).get(p) == v for obj in matches[1:])}
                        sample = dict(styles=common("styles"), buttonFacts=common("buttonFacts"))
                        basis = matches[0].get("rootFontSizePx")
                        if basis is not None and all(obj.get("rootFontSizePx") == basis for obj in matches):
                            sample["rootFontSizePx"] = basis
                        observed[row["id"]] = sample
            known &= status in ("verified", "style changed", "geometry changed")
            record(view_id, row, status, differences)
        for key, button in sorted(seen_controls - expected):
            known = False
            identity = sha256((view_id + "\0" + key).encode()).hexdigest()[:16]
            record(view_id, dict(conditions[ids[0]], conditionId=ids[0], id="new-" + identity,
                                 objectId="new-" + identity, styleId=None, button=button), "new", {})
    passed = sum(controls.values())
    passed_buttons = sum(controls[k] for k in buttons)
    summary = dict(total=len(controls), verified=passed, open=len(controls)-passed,
                   kept=len(kept), exceptions=len(exceptions),
                   buttons=len(buttons), buttonsVerified=passed_buttons,
                   buttonsOpen=len(buttons)-passed_buttons, scopeKnown=known, examples=examples[:3])
    if not archived:
        summary["openRows"] = examples
    return summary, results


def inspect_edit(sheet, page, sample):
    """Check the current view without expanding a rule's correction scope."""
    ctx = page["context"]
    conditions = [c for c in sheet["conditions"] if c["disposition"] != "excluded"
                  and all(ctx.get(k) == c[k] for k in CONTEXT if k in c)]
    if not conditions:
        # A new route or role has no approved bindings. Count new objects but never inherit a match.
        conditions = [dict(ctx, id="unknown", pageId="Unmapped", disposition="uninspected", enumerated=False)]
    links = {c["id"]:dict(id=c["id"],checkIds=[page["page"]]) for c in conditions}
    scoped = dict(sheet, conditions=conditions, rows=[r for r in sheet["rows"] if r["conditionId"] in links])
    evidence = [dict(checkId=page["page"],capture=dict(context=ctx, sample=sample))] if sample else []
    summary, results = reconcile(scoped, {"inventoryReconciliation":list(links.values())}, evidence)
    page.update(objectReview=summary, objectWorksheetSha256=sheet["sha256"],
                objectResults=[r for r in results if r["status"] != "verified"])
    if not summary["scopeKnown"] or summary["open"]:
        reason = "Check the Phase 1 worksheet. Some controls or styles still need review."
        page["objectGap"] = reason
        # A sibling mismatch cannot authorize edits to the control the original selector matched.
        for check in page["checks"]:
            if check["outcome"] == "Match" and (not summary["scopeKnown"] or
                    any(row["styleId"] == check["ruleId"] for row in page["objectResults"])):
                check.update(outcome="Unverified", reason=reason)


def totals(pages):
    """Include only the views in this run. Never combine earlier edit results."""
    if not pages or any("objectReview" not in p for p in pages):
        return None
    hashes = {p["objectWorksheetSha256"] for p in pages}
    if len(hashes) != 1:
        raise ValueError("An edit used inconsistent object worksheets.")
    reviews = [p["objectReview"] for p in pages]
    keys = ("total", "verified", "open", "kept", "exceptions", "buttons", "buttonsVerified", "buttonsOpen")
    counts = {k:sum(r[k] for r in reviews) for k in keys}
    if all("openRows" in r for r in reviews):
        counts["openRows"] = [item for r in reviews for item in r["openRows"]]
    return dict(counts, scopeKnown=all(r["scopeKnown"] is True for r in reviews),
                examples=[e for r in reviews for e in r["examples"]][:3],
                worksheetSha256=hashes.pop(), latestEdit=True)
