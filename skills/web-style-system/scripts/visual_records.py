"""Private observations added to the guided journal. No inferred passes or permissions."""

import math
import re

from guided_packages import object_sheet
from implementation_evidence import checked_file, require, text
import owner_workflow as workflow
from worksheet_io import scan_private

EVENTS = {"visual-observation", "missed-issue", "regression-check", "independent-result"}


def worksheet(root, state):
    approval = state["approvals"].get("1")
    require(approval, "Use an approved worksheet before adding observations.")
    bundle = approval["bundle"]
    require("objectWorksheet" in bundle["artifacts"], "This approval has no frozen worksheet.")
    checked_file(root, bundle["artifacts"]["objectWorksheet"])
    return {r["id"]: r for r in object_sheet(root, bundle)["rows"]}


def related(rows, row, baseline):
    """Candidates only. Retain separate states, views, and occurrences of a shared style."""
    def component(item):
        instance = baseline.get("rowIds", {}).get(item["id"])
        return baseline.get("objects", {}).get(instance, {}).get("component")
    shared = component(row)
    return [key for key, other in rows.items() if key != row["id"] and (
        row.get("styleId") and row["styleId"] == other.get("styleId")
        or row["objectId"] == other["objectId"] and row["pageId"] == other["pageId"]
        or shared and component(other) == shared
        or row["selector"] == other["selector"])]


def evidence(root, receipt):
    require(isinstance(receipt, dict) and set(receipt) == {"path", "sha256"}
            and checked_file(root, receipt).stat().st_size > 0, "Attach a nonempty local evidence receipt.")


def geometry(event, rows, row):
    box = event["box"]
    require(isinstance(box, dict) and set(box) == {"x", "y", "width", "height"},
            "Give the measured box in CSS pixels.")
    measurements = list(box.values())
    relation = event.get("relation")
    if "relation" in event:
        require(isinstance(relation, dict) and set(relation) == {"to", "kind", "horizontal", "vertical", "alignment"}
                and relation["kind"] in ("parent", "sibling", "neighbor", "anchor")
                and relation["to"] in rows and rows[relation["to"]]["conditionId"] == row["conditionId"]
                and rows[relation["to"]]["objectId"] != row["objectId"]
                and text(relation["alignment"]), "Relate distinct objects in the same view and state.")
        measurements.extend([relation["horizontal"], relation["vertical"]])
    require(all(type(v) in (int, float) and abs(v) <= 1e9 and math.isfinite(v) for v in measurements)
            and box["width"] >= 0 and box["height"] >= 0, "Supply finite positions, sizes and spacing.")


def records(state):
    return {r["event"]["id"]: r for r in state["journal"] if r["event"]["type"] in EVENTS}


def append(root, state, event):
    """Validate before guided.apply commits the event, evidence and revision together."""
    require(workflow.version(state) == workflow.CURRENT and not state["stopped"] and not state["operations"],
            "Record V12 observations only between authorized operations.")
    scan_private(event)
    history = records(state)
    kind = event["type"]
    common = {"type", "id", "atRevision", "evidence"}
    require(text(event.get("id")) and re.fullmatch(r"[\w.-]{1,100}", event["id"])
            and event["id"] not in history, "Use a new, stable record ID.")
    evidence(root, event.get("evidence"))
    if kind == "independent-result":
        review = state["crossValidation"]
        require(set(event) == common | {"candidate", "reviewer", "outcome", "scope"}
                and event["candidate"] == review["candidate"] and text(event["reviewer"]) and text(event["scope"])
                and event["outcome"] in ("match", "difference", "blocked", "unverified"),
                "Name the reviewer role, observed scope and exact accepted candidate. A result cannot grant release.")
        review["results"].append(event["id"])
        return
    if kind == "regression-check":
        require(set(event) == common | {"issue", "outcome"} and event["issue"] in history
                and history[event["issue"]]["event"]["type"] == "missed-issue"
                and event["outcome"] in ("passed", "failed", "blocked"), "Link the check to a recorded miss.")
        return
    rows = worksheet(root, state)
    require(event.get("row") in rows, "Name a row from the frozen worksheet.")
    row = rows[event["row"]]
    if kind == "visual-observation":
        require(set(event) - {"relation"} == common | {"row", "box"}, "Use the observation fields only.")
        geometry(event, rows, row)
    else:
        require(set(event) == common | {"row", "cause", "scope", "check"}
                and event["scope"] in ("project", "general") and text(event["cause"]) and text(event["check"]),
                "Record the missed cause and proposed regression check separately from design decisions.")


def verify_independent(root, state):
    review = state["crossValidation"]
    history = records(state)
    for key in review["results"]:
        result = history[key]["event"]
        require(result["type"] == "independent-result" and result["candidate"] == review["candidate"],
                "Restore the independent evidence for this exact candidate.")
        evidence(root, result["evidence"])


def export(root, state):
    """Private, read-only search results and evidence freshness, separate from approval counts."""
    rows = None
    entries = []
    for item in records(state).values():
        event = item["event"]
        try:
            evidence(root, event["evidence"])
            current = True
        except (OSError, ValueError):
            current = False
        entry = dict(item, evidenceCurrent=current)
        if event["type"] == "missed-issue":
            if rows is None:
                rows = worksheet(root, state)
            entry["equivalentCandidates"] = related(rows, rows[event["row"]], state["tracking"].get("baseline", {}))
        entries.append(entry)
    return entries
