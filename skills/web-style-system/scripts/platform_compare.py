"""Read-only platform comparison. Never infer behavior from imagery."""
from collections import Counter
from datetime import datetime, timezone, timedelta
from hashlib import sha256
from time import perf_counter

from platform_evidence import LIMIT, PLATFORMS, artifact, binding, bounded, journal, timestamp
from platform_mapping import validate
from verify_state import digest, local, require

UNKNOWN = "Unverified"
INVALID = (ValueError, TypeError, OSError, KeyError, IndexError, AttributeError, OverflowError, RecursionError)


def outcome(checks):
    if "Adjust" in checks:
        return "Adjust"
    if not checks or any(s != "Match" for s in checks):
        return UNKNOWN
    return "Match"


def compare(expected, actual):
    if actual is None:
        return UNKNOWN
    if isinstance(expected, dict) and set(expected) == {"min", "max"}:
        if type(actual) not in (int, float):
            return UNKNOWN
        return "Match" if expected["min"] <= actual <= expected["max"] else "Adjust"
    return "Match" if digest(expected) == digest(actual) else "Adjust"


def image(home, checksum):
    path = artifact(checksum)
    try:
        return path if sha256(bounded(home, path, LIMIT)).hexdigest() == checksum else None
    except INVALID:
        return None


def changes(samples, classify, verified, *, through):
    """Count episodes through this finding in one binding and device profile."""
    previous = None
    episodes = 0
    for entry, view in samples:
        status = classify(view)
        if status != UNKNOWN and verified(view):
            if status == "Adjust" and (previous is None or previous[0] == "Match"):
                episodes += 1
            if entry is through:
                return max(0, episodes - 1), previous
            previous = (status, entry["id"])
        elif entry is through:
            return None, None
    return None, None


def cell(home, plan, task, p, history, now):
    key = task["id"]
    target = task["targets"].get(p, {})
    available = target.get("availability", "unmapped")
    result = dict(status=UNKNOWN, owner=target.get("owner", "Unassigned"), screen=target.get("screen", "Unmapped"),
                  build=target.get("build", "Unknown"), revision=target.get("revision", "Unknown"),
                  availability=available, source="No evidence", age="Unknown", reference=None, actual=None,
                  findings=[], decisions=[], checks={}, observations={}, context={}, next="Collect current evidence",
                  outcome=UNKNOWN, speech=UNKNOWN, advice="See separate V7 review")
    checks = result["checks"]
    entries = [r for r in history["imports"] if r["manifest"]["platform"] == p and key in r["bindings"]]
    # Per cell only. A new projection must recheck every historical capture it uses.
    reviewed = {}

    def verified(sample):
        identity = sample["sha256"]
        if identity not in reviewed:
            reviewed[identity] = image(home, identity)
        return reviewed[identity]

    def issue(cause, message, priority="Medium", *, profile=None):
        token = digest([task["rule"], key, p, cause, result.get("binding")])
        if profile is not None:
            token = digest([token, profile])
        result["findings"].append(dict(id=token, task=key, platform=p, priority=priority,
            cause=cause, message=message, evidence=result.get("evidence", "Gap: " + message),
            owner=result["owner"], age=result["age"], recurrence=None))
        if cause in target.get("causes", {}):
            result["findings"][-1]["group"] = digest([task["rule"], target["causes"][cause]])

    def visual_history():
        current = checks["visual"] == "Adjust"
        if checks["visual"] == "Match":
            return
        # A newer incompatible or unusable capture cannot settle the reference profile.
        for entry, sample in reversed(visual_samples):
            if not current and entry is entries[-1]:
                continue
            if visual_status(sample) == "Match":
                if verified(sample):
                    return
                continue
            if current:
                issue("visual", "Image differs from the scoped exact reference. Inspect the affected view.")
            else:
                issue("visual", "Earlier image difference still open. Retest the reference profile. Evidence "
                      + entry["id"] + ".")
                result["status"] = "Adjust"
            count, previous = changes(visual_samples, visual_status, verified, through=entry)
            age = now - timestamp(entry["manifest"]["captured"])
            result["findings"][-1].update(evidence=entry["id"], age=f"{age.days}d", recurrence=count,
                introduced=previous[0] == "Match" if previous else None,
                prior=previous[1] if previous else None)
            return

    def finish():
        if result["reference"]:
            visual_history()
        if len(entries) > 1 and "binding" in result:
            # A newer partial view cannot clear confirmed defects in this or another profile.
            unresolved = {}
            for prior, profile, sample in historical:
                for group, observation in (("outcomes","actions"),("measurements","measurements"),
                                            ("accessibility","accessibility")):
                    for name, expected in (task if group == "outcomes" else target)[group].items():
                        test = group+"."+name
                        if name.lower() in ("speech","voiceover","talkback"):
                            continue
                        state = compare(expected, sample[observation].get(name))
                        if state == "Adjust":
                            unresolved[profile,test] = (prior, observation, name, expected)
                        elif state == "Match" and (profile,test) in unresolved and verified(sample):
                            del unresolved[profile,test]
            for (profile,test), (prior, observation, name, expected) in unresolved.items():
                if profile == current_profile and checks.get(test) in ("Match","Adjust"):
                    continue
                evidence = prior["id"]
                age = now - timestamp(prior["manifest"]["captured"])
                recurrence, _ = changes(profiles[profile], lambda v: compare(expected, v[observation].get(name)),
                                        verified, through=prior)
                shared = test.startswith("outcomes.")
                issue(test, "Earlier difference still open in " + test + ". Retest the original profile. Evidence " + evidence + ".",
                      "High" if shared else "Medium", profile=profile)
                result["findings"][-1].update(evidence=evidence, prior=evidence,
                                                age=f"{age.days}d", recurrence=recurrence)
                result["status"] = "Adjust"
                if shared:
                    result["outcome"] = "Adjust"
        if result["status"] == "Adjust":
            result["next"] = "Review observed difference"
        elif result["status"] == "Match":
            result["next"] = "View evidence"
        result["handoff"] = (f"{p} · {result['screen']} · {task['state']}. "
            + " ".join(f["message"] for f in result["findings"])
            + f" Preserve {task['intent']}. Retest {task['id']} from {task['start']} on {result['build']}. "
            + " → ".join(task["actions"]) + ". Evidence " + result.get("evidence", "missing")
            + ". Review only. No application changes authorized.")
        return result

    if available == "excluded" and timestamp(target["expiry"]) > now:
        result.update(status="Excluded", next=target["reason"], exclusion=target["decision"])
        return finish()
    for group in ("outcomes", "measurements", "accessibility"):
        for name in (task if group == "outcomes" else target).get(group, {}):
            checks[group + "." + name] = UNKNOWN
    checks["visual"] = UNKNOWN
    if available != "supported":
        result["next"] = "Review availability"
        issue(available, available + " · " + target.get("reason", "Map this consumer."))
        return finish()
    scope = result["binding"] = binding(plan, task, p)
    # Index only comparable samples for this cell. Keep import order for handoffs.
    ref = target.get("reference")
    visual_samples = []

    def comparable(capture):
        return ref and ref["device"] == capture["device"] and ref["context"] == capture["context"]

    historical = []
    profiles = {}
    current_profile = None
    for entry in entries:
        if entry["bindings"][key] != scope or entry["source"] not in ("Direct run", "Imported run"):
            continue
        capture = entry["manifest"]
        profile = digest([capture["device"], capture["context"]])
        sample = next(v for v in capture["views"] if v["task"] == key)
        profiles.setdefault(profile, []).append((entry, sample))
        if comparable(capture):
            visual_samples.append((entry, sample))
        if entry is entries[-1]:
            current_profile = profile
        else:
            historical.append((entry, profile, sample))
    decisions = [d for d in history["decisions"] if d["platform"] == p and d["task"] == key]
    result["decisions"] = decisions
    active = next((d for d in reversed(decisions) if d["scope"] == scope), None)

    def approved(sample):
        return (active and active["choice"] == "Approve variation" and active["image"] == sample["sha256"]
                and (not active["expiry"] or timestamp(active["expiry"]) > now))

    def visual_status(sample):
        return "Match" if sample["sha256"] == ref["sha256"] or approved(sample) else "Adjust"

    if ref:
        result["reference"] = image(home, ref["sha256"])
        result["referenceVersion"] = ref["version"]
    if not entries or entries[-1]["bindings"][key] != scope:
        issue("capture", "Mapping changed. Recapture." if entries else "No current capture.")
        return finish()
    record = entries[-1]
    manifest = record["manifest"]
    view = next(v for v in manifest["views"] if v["task"] == key)
    age = now - timestamp(manifest["captured"])
    result.update(source=record["source"], age=f"{age.days}d", evidence=record["id"],
                  context=manifest["context"], device=manifest["device"], captured=manifest["captured"])
    if age < timedelta() or age >= timedelta(days=plan["days"]):
        issue("age", "Capture outside the approved time window.")
        return finish()
    if target.get("files"):
        h = sha256()
        try:
            for name in target["files"]:
                data = bounded(home.parents[2], name, LIMIT)
                h.update(data if len(target["files"]) == 1 else sha256(data).digest())
            current = h.hexdigest() == target.get("sourceHash")
        except INVALID:
            current = False
        if not current:
            issue("source", "Source changed or unavailable. Rebuild and recapture.")
            return finish()
    result["actual"] = verified(view)
    if not result["actual"] or record["source"] not in ("Direct run", "Imported run"):
        issue("artifact", "Insufficient run evidence or corrupt screenshot.")
        result["actual"] = None
        return finish()
    shared = []
    for group, observation in (("outcomes", "actions"), ("measurements", "measurements"),
                               ("accessibility", "accessibility")):
        expected = (task if group == "outcomes" else target)[group]
        for name, value in expected.items():
            check = group + "." + name
            actual = view[observation].get(name)
            result["observations"][check] = dict(expected=value, actual=actual)
            status = compare(value, actual)
            if name.lower() in ("speech", "voiceover", "talkback"):
                status = UNKNOWN
            checks[check] = status
            if group == "outcomes":
                shared.append(status)
            if status != "Match":
                message = ("Missing observation for " if status == UNKNOWN else "Observed difference in ") + check
                issue(check, message, "High" if group == "outcomes" and status == "Adjust" else "Medium",
                      profile=current_profile if status == "Adjust" else None)
                if status == "Adjust":
                    count, previous = changes(profiles[current_profile], lambda v: compare(value, v[observation].get(name)), verified,
                                              through=record)
                    result["findings"][-1].update(recurrence=count,
                        introduced=previous[0] == "Match" if previous else None,
                        prior=previous[1] if previous else None)
    result["outcome"] = outcome(shared)
    if result["reference"] and comparable(manifest):
        checks["visual"] = visual_status(view)
        if approved(view):
            result["variation"] = active["id"]
    else:
        result["next"] = "Review reference and conditions"
        issue("reference", "Missing approved reference or incompatible capture conditions.")
    result["status"] = outcome(list(checks.values()))
    return finish()


def metrics(plan, rows, findings, elapsed):
    cells = [r[p] for r in rows for p in PLATFORMS if r[p]["status"] != "Excluded"]
    groups = [c["checks"] for c in cells]
    checks = Counter(s for g in groups for s in g.values())
    mapped = sum(c["availability"] == "supported" for c in cells)
    shared = [r for r in rows if any(r[p]["status"] != "Excluded" for p in PLATFORMS)]
    exclusions = [r["id"] + "/" + p for r in rows for p in PLATFORMS if r[p]["status"] == "Excluded"]
    def kpi(i, name, n=None, d=None, unit="%", source="Current scoped evidence"):
        value = round(n/d*100, 2) if d else None
        if unit == "ms":
            value = elapsed
        return dict(id=f"K{i:02}", name=name, numerator=n, denominator=d, value=value, unit=unit,
                    source=source, window=f"Current snapshot · {plan['days']} days", exclusions=exclusions)
    return [kpi(1, "Mapping coverage", mapped, len(cells)),
            kpi(2, "Evidence coverage", checks["Match"]+checks["Adjust"], sum(checks.values())),
            kpi(3, "Shared task consistency", sum(r["outcome"] == "Match" for r in shared), len(shared)),
            kpi(4, "Seed detection", source="Independent labeled trial required"),
            kpi(5, "False variation reports", unit="count", source="Independent adjudication required"),
            kpi(6, "Impact recall", source="Independent expected consumers required"),
            kpi(7, "Data integrity incidents", unit="count", source="Complete service trace required"),
            kpi(8, "Decision integrity incidents", unit="count", source="Independent write audit required"),
            kpi(9, "Traceable findings", sum(bool(f["evidence"]) for f in findings), len(findings)),
            kpi(10, "Local comparison", unit="ms", source="Local monotonic clock")]


def project(home, plan, now=None):
    started = perf_counter()
    validate(plan)
    now = now or datetime.now(timezone.utc)
    history = journal(home)
    rows, findings = [], []
    for task in plan["tasks"]:
        row = {k:task[k] for k in ("id","feature","task","state","rule")}
        for p in PLATFORMS:
            row[p] = cell(home, plan, task, p, history, now)
            findings.extend(row[p]["findings"])
        included = [row[p] for p in PLATFORMS if row[p]["status"] != "Excluded"]
        row["outcome"] = outcome([c["outcome"] for c in included])
        row["status"] = outcome([c["status"] for c in included])
        rows.append(row)
    require(history == journal(home), "Platform evidence changed. Refresh.")
    findings.sort(key=lambda f: ("High","Medium","Low").index(f["priority"]))
    ms = round(1000*(perf_counter()-started), 3)
    return dict(schema="platform-summary/1", fixture=plan["fixture"], scope=plan["scope"],
                generated=now.isoformat(), rows=rows, findings=findings, metrics=metrics(plan, rows, findings, ms),
                outcomes=dict(Counter(r["outcome"] for r in rows)), modelCalls=0,
                lastImportMs=history["imports"][-1]["importMs"] if history["imports"] else None)


def projection(home, plan):
    try:
        return project(home, plan)
    except INVALID:
        return None
