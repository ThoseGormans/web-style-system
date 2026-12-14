"""Reconcile a separate, explicitly fictional dashboard copy with controlled observations."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

from v8_web_check import check
from v8_platform_test import Reader, PLATFORMS
from platform_mapping import decide, impact
from platform_evidence import journal
from verify_state import digest, local
import verify_dashboard


def trial():
    reader = Reader()
    reader.setUp()
    try:
        detected = []
        for p in PLATFORMS:
            for name in ("invalid", "saved", "lost", "duplicates"):
                receipt = reader.submit(reader.bundle(p, **{name: 2}))
                current = reader.row()[p]
                seen = any(f["cause"] == "outcomes."+name and f["evidence"] == receipt and
                           f["priority"] == "High" for f in current["findings"])
                detected.append(dict(platform=p, check=name, id=receipt, detected=seen))
            reader.submit(reader.bundle(p))
        assert reader.row()["status"] == "Match"
        reader.submit(reader.bundle("android", "red"))
        reader.submit(reader.bundle("ios", "red"))
        grant = decide(reader.home, reader.plan, "request", "ios", "Approve variation", "Fictional icon")
        prior = journal(reader.home)
        row = reader.row()
        assert reader.row() == row
        expected = {("request","ios"),("request","android")}
        affected = {(r["task"],r["platform"]) for r in impact(reader.plan,"request","web",True)
                    if r["platform"] != "web"}
        icon = impact(reader.plan,"request","ios",False)
        assert [r["platform"] for r in icon] == ["ios"]
        changed = journal(reader.home) != prior
        repeated = len(journal(reader.home)["decisions"]) != 1
        transferred = row["android"]["checks"]["visual"] != "Adjust"
        reader.task["targets"]["ios"]["revision"] = "new-build"
        stale = reader.row()["ios"]["status"] == "Match"
        return dict(seeds=detected, grant=grant, falseVariation=int(row["ios"]["status"] != "Match"),
                    impact=dict(hits=len(affected & expected), expected=len(expected), extra=len(affected-expected)),
                    violations=dict(journalMutation=changed, duplicateDecision=repeated,
                                    transferredApproval=transferred, stalePass=stale))
    finally:
        reader.doCleanups()


def exercise(web, home, dest):
    check(web)
    summary = json.loads((home / "dashboard-summary.v3.json").read_bytes())
    report = summary["platforms"]
    assert report["fixture"] == "maintenance-1" and report["scope"] == "Fictional"
    manifest = json.loads((web / "390x844-light/manifest.json").read_bytes())
    assert all(row["web"]["evidence"] == digest(manifest) for row in report["rows"])
    assert all(row[p]["status"] == "Unverified" for row in report["rows"] for p in ("ios","android"))
    audit = trial()
    incidents = dict(invalid=0, duplicates=0, lost=0, falseSync=0)
    raw = (web / "checks.json").read_bytes()
    audit["web"] = sha256(raw).hexdigest()
    for profile in json.loads(raw)["profiles"]:
        path = web / f"{profile['width']}x{profile['height']}-{profile['theme']}"
        event = json.loads((path/"manifest.json").read_bytes())["views"][0]["actions"]
        for k in ("invalid","duplicates","lost"):
            incidents[k] += event[k]
        for mode, service in profile["services"].items():
            state = service.get("initial", service)
            incidents["falseSync"] += int(state["feedback"] == "synced" and not state["service"])
    audit["incidents"] = incidents
    audit["at"] = datetime.now(timezone.utc).isoformat()
    scores = {m["id"]:m for m in report["metrics"]}
    assert len(scores) == 10
    observations = [c for r in report["rows"] for p in PLATFORMS for c in r[p]["checks"].values()]
    assert len(observations) == scores["K02"]["denominator"] == 31
    assert sum(c in ("Match","Adjust") for c in observations) == scores["K02"]["numerator"] == 10
    assert scores["K01"]["numerator"] == scores["K01"]["denominator"] == 9
    assert scores["K03"]["numerator"] == 0 and scores["K03"]["denominator"] == 3
    assert scores["K09"]["numerator"] == len(report["findings"]) == 9
    def score(key, n, d, basis):
        m = scores[key]
        m.update(numerator=n, denominator=d, value=n if m["unit"] == "count" else round(n*100/d,2),
                 source=basis, window=audit["at"], exclusions=["No native builds or production evidence"])
    score("K04",sum(r["detected"] for r in audit["seeds"]),len(audit["seeds"]),"Reader simulation · outcome blockers")
    score("K05",audit["falseVariation"],1,"Reader simulation · one approved icon")
    score("K06",audit["impact"]["hits"],audit["impact"]["expected"],
          f"Reader simulation · {audit['impact']['extra']} unrelated consumers flagged")
    score("K07",sum(incidents.values()),5,"Five browser profiles · initial sync feedback and request traces")
    score("K08",sum(audit["violations"].values()),4,"Reader probes · journal writes, duplicate decision, transfer, staleness")
    report["controlledTrial"] = audit
    dest.mkdir(exist_ok=False)
    for row in report["rows"]:
        path = row["web"]["actual"]
        data = local(home,path,must_exist=True).read_bytes()
        assert sha256(data).hexdigest() == Path(path).stem
        target = local(dest,path)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    verify_dashboard.render(dest,summary)
    assert json.loads((dest/"dashboard-summary.v3.json").read_bytes())["platforms"] == report
    print("Controlled trial",[(m["id"],m["value"]) for m in report["metrics"]])


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("Use python -B tests/v8_audit.py TRUSTED_WEB_OUTPUT HOME NEW_AUDIT_DIR")
    exercise(*(Path(a).resolve() for a in sys.argv[1:]))
