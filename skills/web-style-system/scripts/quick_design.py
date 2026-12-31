"""V12.2. Read-only projections for the owner and the next working session.

The checkpoint, approvals, source validation and verification receipts remain authoritative.
Neither the Markdown files nor dashboard output are inputs to any workflow decision.
"""
from collections import Counter, defaultdict
from datetime import datetime
import re

from verify_metrics import public_label, safe
from verify_state import digest, local, require
from verify_access import CHECKS as ACCESS_CHECKS

CHECK = "QUICK-CHECK.md"
NOTE = "SESSION-HANDOFF.md"
MARKER = b"<!-- web-style-system quick review v1 -->\n"
LABELS = dict(type="Typography", horizontal="Horizontal spacing", vertical="Vertical spacing",
              cards="Cards and alignment", buttons="Buttons and icons",
              layout="Responsive layouts", exceptions="Approved exceptions", other="Other checks")
OUTCOMES = ("Match", "Adjust", "Unverified")
LIMIT = 8
CHANGE_LABELS = (("nowMatch", "Now matching"), ("new", "New differences"),
                 ("still", "Still different"), ("same", "Still matching"),
                 ("unverified", "Not compared"))


def label(value, fallback=""):
    """Only short display data. No paths, links, markup, prompts or raw CSS expressions."""
    if isinstance(value, str) and re.fullmatch(r"#[a-fA-F0-9]{3,8}", value):
        return value
    if (isinstance(value, str) and 0 < len(value) <= 100 and public_label(value)
            and re.fullmatch(r"[\w .,%+#°=–—()-]+", value) and ".." not in value):
        return value
    return fallback


def _review_order(group):
    priority = {"High": 0, "Medium": 1}.get(group.get("priority"), 2)
    return priority, -len(group["pages"]), -group["count"]


def summarize(observations, scope, action, **details):
    """Count checks, not objects. Missing categories and unknown values never pass."""
    counters = defaultdict(Counter)
    groups = {}
    pages = set()
    gaps = set()
    for row in observations:
        key = row.get("category")
        status = row.get("status")
        if key not in LABELS:
            key, status = "other", "Unverified"
        if status not in OUTCOMES:
            status = "Unverified"
        counters[key][status] += 1
        page = label(row.get("page"))
        if page:
            pages.add(page)
        width = row.get("width")
        location = f"{page} ({width}px)" if page and type(width) is int and 0 < width <= 100000 else page
        if location and status == "Unverified":
            gaps.add(location)
        if status == "Adjust":
            rule = label(row.get("rule"), "See evidence")
            expected = label(row.get("expected"))
            actual = label(row.get("actual"))
            # Separate distinct rules even when their values cannot be shown to the owner.
            access = ACCESS_CHECKS.get(row.get("_access")) if key == "other" else None
            identity = key, rule, expected, actual, row.get("_group"), access
            group = groups.setdefault(identity, dict(label=LABELS[key], rule=rule, expected=expected,
                                                      actual=actual, count=0, pages=set()))
            if access:
                # Only instructions from the built-in checks may appear as guidance.
                group.update(label="Accessibility", priority=access[1], guidance=access[2])
            group["count"] += 1
            if location:
                group["pages"].add(location)
    categories = []
    for key, name in LABELS.items():
        counts = counters[key]
        if key == "other" and not counts:
            continue
        status = ("Adjust" if counts["Adjust"] else "Unverified"
                  if counts["Unverified"] or not counts["Match"] else "Match")
        categories.append(dict(label=name, status=status, match=counts["Match"],
                               adjust=counts["Adjust"], unverified=counts["Unverified"]))
    differences = sorted(groups.values(), key=_review_order)[:LIMIT]
    for group in differences:
        group["locationCount"] = len(group["pages"])
        group["pages"] = sorted(group["pages"])[:LIMIT]
    if "protected" in details:
        choices = sorted(set(details["protected"]) - {""})
        details.update(protected=choices[:LIMIT], protectedCount=len(choices))
    outcome = "Adjust" if groups else "Unverified" if any(
        row["status"] == "Unverified" for row in categories) else "Match"
    return safe(dict(scope=scope, outcome=outcome, categories=categories,
                     differences=differences, groupCount=len(groups), next=action,
                     pages=sorted(pages)[:LIMIT], pageCount=len(pages), gaps=sorted(gaps)[:LIMIT], gapCount=len(gaps),
                     checkFile=CHECK, handoffFile=NOTE, **details))


def guided_check(state, path, view):
    import guided_quick
    import guided

    phase = state["phase"]
    approval = state["approvals"].get("1", {})
    standard = approval.get("bundle", {})
    reference = label(standard.get("version"), "See saved approval" if standard else "Pending approval")
    stale = guided_quick.stale(state, view)
    blind = phase == 4 and not (state.get("independentReview") or {}).get("sealed")
    observations = [] if stale or blind else guided_quick.build(path, state, view)
    if state["stopped"]:
        action = "Review paused. Wait for an explicit request to resume."
    elif state["operations"]:
        action = "Check the active work and record its outcome before continuing."
    elif stale:
        action = "Check the current revision and restore or repeat the affected checks."
    else:
        # Use the controller's action, never a reply which might itself convey permission.
        action = guided.navigation_action(path, state, view)["nextAction"]
        if blind:
            action += " Keep previous findings out of the independent brief."
        if view.get("evidenceIssue"):
            observations = []
    protected = {label(k) for k in approval.get("retainedExceptionIds", []) + approval.get("keepCurrentIds", [])}
    return summarize(observations, f"Phase {phase} · Guided review", action,
                     standard=reference, revision=str(state["revision"]),
                     checkpoint=digest(state)[:16], paused=state["stopped"],
                     permission="Read-only audit" if phase < 3 or guided.audit_only(state)
                     else "Check the current saved permissions",
                     protected=protected,
                     approved=len(approval["ids"]) if approval else None,
                     exceptions=len(set(approval.get("retainedExceptionIds", []))) if approval else None)


def _page_action(result):
    """Pick one read-only first step. Guided navigation has its own authority."""
    if result["differences"]:
        first = result["differences"][0]
        locations = first["pages"]
        where = " on " + locations[0] if locations else ""
        if first.get("guidance"):
            return f"Review accessibility{where}. " + first["guidance"]
        if first["locationCount"] > 1:
            return (f"Review {first['label'].lower()} across "
                    f"{first['locationCount']} views. Check each view again after a fix.")
        return f"Review {first['label'].lower()}{where} against the approved design."
    if result["gaps"]:
        return "Recheck " + result["gaps"][0] + " to fill the missing evidence."
    if result.get("recheck"):
        return "Recheck the earlier difference on " + result["recheck"][0] + " before closing the review."
    if result["outcome"] == "Unverified":
        return "Open the checklist to see which areas still need evidence."
    return "Review the checked pages. Keep untested pages open."


def verify_check(home, data, latest):
    import verify_quick

    changes = {}
    measurements = verify_quick.build(home, data, changes=changes)
    if not any(row.get("page") for row in measurements):
        return summarize(measurements, "Latest page check", "Recheck the current page and its approved styles.")
    report = (latest.get("links") or {}).get("Report", "")
    if (not re.fullmatch(r"(?:runs|exports)/[a-f0-9]{32}/PAGE-VERIFICATION\.md", report)
            or report.split("/")[1] != latest.get("run")):
        report = ""
    result = summarize(measurements, "Latest page check", "",
                       revision=data["revision"][:16],
                       standard=label(latest.get("version"), "Check the approved standard"),
                       permission="Read-only check", evidence=report,
                       protected={label(row["rule"]) for row in measurements
                                  if row["category"] == "exceptions" and row.get("rule")})
    if changes:
        skipped = changes.pop("recheck", [])
        if skipped:
            result.update(recheck=skipped[:LIMIT], recheckCount=len(skipped))
        result["changes"] = changes
    result["next"] = _page_action(result)
    return safe(result)


def read(home):
    """Return the refreshed projection only when both private files agree."""
    from verify_dashboard import SUMMARY
    from verify_state import read_json
    check = read_json(local(home, SUMMARY, must_exist=True)).get("quickDesign")
    require(check, "Run a scoped Verify check or open an approved review first.")
    require(all(local(home, name, must_exist=True).read_bytes() == payload
                for name, payload in documents(check).items()), "Refresh the checklist and handoff together.")
    return check


def project(home, data, scope=None):
    import verify_phase4
    try:
        return _project(home, data, scope)
    except verify_phase4.ERRORS:
        return summarize([], "Check unavailable", "Refresh the original review and its evidence before continuing.")


def _project(home, data, scope):
    """Never merge observations from different reviews or scopes."""
    import verify_phase4 as design

    latest = next((row for row in reversed(data["rows"]) if not row.get("reused")), None)
    if local(home, design.INDEX).exists():
        import guided
        import owner_workflow
        index = design.read_index(home)
        entry = index["sets"][index["active"]]
        root = home.parents[2]
        path = local(root, entry["checkpoint"], must_exist=True)
        state = guided.load(path)
        require(guided.project(state, path) == root and design.identity(state) == index["active"]
                and design.checkpoint(state) == entry["result"], "Refresh the current review.")
        if owner_workflow.version(state) == owner_workflow.CURRENT:
            require(data.get("ownerReview"), "Restore the saved owner review.")
            # Explicit checks follow the requested evidence. A hold always wins.
            held = (state["stopped"] or state["operations"] or
                    (state["phase"] == 4 and not (state.get("independentReview") or {}).get("sealed")))
            later_edit = (scope is None and latest and state["step"] == "release-recorded"
                          and datetime.fromisoformat(latest["at"]) > datetime.fromisoformat(state["journal"][-1]["at"]))
            if held or (scope != "verify" and not later_edit):
                view = guided.status(path, navigation=True)
                check = guided_check(state, path, view)
            else:
                check = verify_check(home, data, latest)
                check["guidedReview"] = True
            require(guided.load(path) == state, "Refresh the current review.")
            return check
    if latest and data.get("revision"):
        return verify_check(home, data, latest)
    if latest or local(home, NOTE).exists() or local(home, CHECK).exists():
        return summarize([], "Check unavailable", "Restore the original review or run a current page check.")
    return None


def _sample(names, total):
    more = (total or 0) - len(names)
    return ", ".join(names) + (f" (+{more} more)" if more > 0 else "")


def documents(check):
    """Two short, co-located notes. Deeper evidence stays in the existing private reports."""
    title = f"{check['scope']} · {check['outcome']}"
    context = [title, "", f"- Approved style — {check.get('standard', 'Unverified')}",
               f"- Snapshot — {check.get('revision', 'Unverified')}"]
    if check.get("checkpoint"):
        context.append(f"- Review key — {check['checkpoint']}")
    if check.get("guidedReview"):
        context.append("- This page check is separate from the saved guided review.")
    if check.get("checkpoint") or check.get("guidedReview"):
        context.append("- Confirm the active checkpoint in phase4.json before continuing the guided review.")
    if check.get("pages"):
        context.append(f"- Pages ({check['pageCount']}) — " + _sample(check["pages"], check["pageCount"]))
    if check.get("gaps"):
        context.append("- Still to check — " + _sample(check["gaps"], check.get("gapCount")))
    if check.get("exceptions") is not None:
        context.append(f"- Approved items — {check['approved']}")
        context.append(f"- Approved exceptions on record — {check['exceptions']}")
    if check.get("protected"):
        context.append("- Preserve these choices — " + _sample(check["protected"], check.get("protectedCount")))
    changes = check.get("changes")
    if changes:
        parts = [f"{name} {changes[key]}" for key, name in CHANGE_LABELS if changes[key]]
        context.append("- Since the last check — " + " · ".join(parts))
        context.append("- Each rule on each page counts once. A shared issue can affect several pages.")
        if check.get("recheck"):
            context.append("- Earlier differences to recheck — " + _sample(check["recheck"], check["recheckCount"]))
    context.extend(["", "This snapshot covers recorded checks only. It cannot clear a release."])
    rows = check["categories"]
    lines = ["# Quick Design Check", "", *context, "",
             "| Area | Result | Matched | Adjust | Unverified |",
             "| --- | --- | ---: | ---: | ---: |"]
    for row in rows:
        lines.append("| {label} | {status} | {match} | {adjust} | {unverified} |".format(**row))
    lines += ["", "Counts are observations. A row with no observations stays unverified."]
    highlights = []
    if check["differences"]:
        lines.extend(["", "## Differences", ""])
        for item in check["differences"]:
            values = ""
            if item["expected"] or item["actual"]:
                values = f" · expected {item['expected'] or 'unknown'}, found {item['actual'] or 'unknown'}"
            pages = _sample(item["pages"], item.get("locationCount"))
            priority = item["priority"] + " priority · " if item.get("priority") else ""
            highlights.append(f"- {priority}{item['label']} · {item['rule']}{values} · {item['count']} "
                              + ("check" if item["count"] == 1 else "checks") + (f" · {pages}" if pages else ""))
        lines.extend(highlights)
        if check["groupCount"] > LIMIT:
            lines.append("See the full evidence for additional groups.")
    links = ["[Open the private dashboard](dashboard.html)"]
    if check.get("evidence"):
        links.append(f"[Open the verification report]({check['evidence']})")
    action = ["", "## Next step", "", check["next"], "", " · ".join(links)]
    lines.extend(action)
    note = ["# Session handoff", "", *context, ""]
    for status in OUTCOMES:
        names = [r["label"] for r in rows if r["status"] == status and not (r["adjust"] and r["unverified"])]
        if names:
            note.append(f"- {status} — " + ", ".join(names))
    for row in rows:
        if row["adjust"] and row["unverified"]:
            note.append("- {label} — {adjust} to adjust, {unverified} unverified".format(**row))
    if highlights:
        note.extend(["", "## Review first", "", *highlights[:3]])
        if check["groupCount"] > 3:
            note.append(f"Showing 3 of {check['groupCount']} groups. See the checklist and full evidence for the rest.")
    note.extend(["", "[See the full checklist](QUICK-CHECK.md)", *action, "",
                 check.get("permission", "Read-only summary") + ". This note grants no permissions.",
                 "Refresh against the current checkpoint, source and approved styles before resuming.",
                 "Keep exceptions and stops. Never repeat a delivery or share this note with the independent reviewer."])
    return {CHECK: MARKER + ("\n".join(lines) + "\n").encode(),
            NOTE: MARKER + ("\n".join(note) + "\n").encode()}
