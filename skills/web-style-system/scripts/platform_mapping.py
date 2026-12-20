"""Explicit consumers, scope and approval boundaries for one product."""
from datetime import datetime, timezone

from platform_evidence import HASH, ID, PLATFORMS, binding, context, journal, label, publish, timestamp
from verify_state import digest, require


def validate(plan):
    require(isinstance(plan, dict) and plan.get("schema") == "platform-plan/1"
            and plan.get("scope") in ("Fictional", "Project") and ID.fullmatch(plan["fixture"])
            and type(plan["days"]) is int and 1 <= plan["days"] <= 3650
            and isinstance(plan["tasks"], list) and 0 < len(plan["tasks"]) <= 500, "Invalid platform plan.")
    ids = set()
    for t in plan["tasks"]:
        require(t["id"] not in ids and all(ID.fullmatch(t[k]) for k in ("id", "state", "rule")),
                "Duplicate or invalid task.")
        ids.add(t["id"])
        require(all(label(t[k]) for k in ("feature", "task", "role", "start", "intent"))
                and isinstance(t["actions"], list) and t["actions"] and isinstance(t["alternatives"], list)
                and all(label(a) for a in t["actions"] + t["alternatives"]), "Incomplete task definition.")
        require(isinstance(t["outcomes"], dict) and t["outcomes"]
                and all(ID.fullmatch(k) and v is not None for k, v in t["outcomes"].items()),
                "Define shared outcomes.")
        require(isinstance(t["targets"], dict) and set(t["targets"]) <= set(PLATFORMS), "Invalid platforms.")
        for p, target in t["targets"].items():
            require(target["availability"] in ("supported", "planned", "excluded", "missing")
                    and label(target["owner"]), "Unknown availability.")
            if target["availability"] != "supported":
                require(label(target["reason"]), "Reason required.")
                if target["availability"] == "excluded":
                    require(ID.fullmatch(target["decision"]) and timestamp(target["expiry"]), "Exclusion scope required.")
                continue
            require(all(label(target[k]) for k in ("screen", "component", "revision", "build", "implementation"))
                    and all(isinstance(target[k], dict) for k in ("accessibility", "measurements")),
                    "Incomplete platform target.")
            if target.get("sourceHash"):
                require(HASH.fullmatch(target["sourceHash"]), "Invalid source pin.")
            if "files" in target:
                names = target["files"]
                require(p == "web" and isinstance(names, list) and 0 < len(names) <= 100
                        and all(isinstance(n, str) for n in names) and len(names) == len(set(names))
                        and target.get("sourceHash"), "Invalid source files.")
            ref = target.get("reference")
            if ref is not None:
                require(HASH.fullmatch(ref["sha256"]) and ID.fullmatch(ref["version"])
                        and ID.fullmatch(ref["decision"]) and label(ref["device"]), "Invalid reference.")
                context(ref["context"])
    digest(plan)
    return plan


def impact(plan, task_id, platform, shared):
    task = next((t for t in plan["tasks"] if t["id"] == task_id), None)
    require(task and platform in task["targets"], "Unknown consumer.")
    result = []
    for t in plan["tasks"]:
        if t["rule"] != task["rule"]:
            continue
        for p in PLATFORMS:
            target = t["targets"].get(p, {})
            excluded = (target.get("availability") == "excluded"
                        and timestamp(target["expiry"]) > datetime.now(timezone.utc))
            if (shared or (p == platform and t is task)) and not excluded:
                result.append(dict(task=t["id"], platform=p, screen=target.get("screen", "Unmapped"),
                                   state=t["state"], reviewOnly=True))
    return result


def decide(home, plan, task_id, platform, choice, reason, expiry=None):
    # No outcome, speech, accessibility or behavior approvals via a visual decision.
    task = next((t for t in plan["tasks"] if t["id"] == task_id), None)
    require(task and platform in task["targets"] and label(reason), "Invalid decision.")
    history = journal(home)
    scope = binding(plan, task, platform)
    entry = next((r for r in reversed(history["imports"]) if r["manifest"]["platform"] == platform
                  and r["bindings"].get(task_id) == scope), None)
    require(entry and entry["source"] in ("Direct run", "Imported run"), "Current evidence required.")
    view = next(v for v in entry["manifest"]["views"] if v["task"] == task_id)
    now = datetime.now(timezone.utc)
    require(choice in ("Approve variation", "Revise", "Defer", "Withdraw"), "Unknown choice.")
    if expiry:
        require(timestamp(expiry) > now, "Expired decision.")
    decisions = history["decisions"]
    record = dict(scope=scope, task=task_id, platform=platform, choice=choice, reason=reason,
                  image=view["sha256"], expiry=expiry, evidence=entry["id"])
    previous = next((d for d in reversed(decisions) if d["scope"] == scope), None)
    if previous and all(previous[k] == v for k, v in record.items()):
        return previous["id"]
    require(choice != "Withdraw" or previous and previous["choice"] == "Approve variation",
            "No active approval to withdraw.")
    if choice != "Withdraw":
        from platform_compare import cell
        current = cell(home, plan, task, platform, history, now)
        require(current.get("actual") and current.get("evidence") == entry["id"], "Evidence unavailable.")
        if choice == "Approve variation":
            require(current["checks"]["visual"] == "Adjust", "No visual difference to approve.")
    record["at"] = now.isoformat()
    record["id"] = digest(record)
    decisions.append(record)
    publish(home, history)
    return record["id"]
