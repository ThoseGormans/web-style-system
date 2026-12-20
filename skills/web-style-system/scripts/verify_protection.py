"""Local evidence of an automatic check. This module never grants project trust."""
from verify_state import digest, load, local


def watcher(home):
    try:
        return load(local(home, "watch-session.json"))["id"]
    except (OSError, ValueError, TypeError, KeyError):
        return None


def stamp(home, config, edit, trigger):
    """Bind a new measurement to the observing process or the paired host callbacks."""
    session = None
    if trigger == "watch":
        session = watcher(home)
    elif trigger == "Stop" and edit["trigger"] == "PostToolUse":
        try:
            event = load(local(home, "event.json"))
            if event.get("paired") and event["host"] == config["host"] and event["kind"] == "Stop":
                session = event["session"]
        except (OSError, ValueError, TypeError, KeyError):
            return None
    if session and edit["eligible"]:
        return digest([config["setupAt"], config["installation"], edit["id"], trigger, session])
    return None


def manual():
    return dict(status="Manual", source="Manual", observed=False, complete=False,
                action="Use a manual review until you enable automatic checks.")


def classify(home, config, info, last):
    """Use only a validated current receipt. A running process is insufficient evidence."""
    out = manual()
    def result(label, action):
        return dict(out, status=label, action=action)

    if info["preference"] == "disabled":
        return result("Disabled", "Automatic checks are off by request.")
    if info["preference"] != "enabled":
        return result("Attention required", "Review the project instruction file.")
    watching = info["watcher"] == "active"
    native = config["host"] != "manual"
    if not watching and not native:
        return out
    if not info["currentInstallation"]:
        return result("Attention required", "Refresh the adapter after the upgrade. Then check a new edit.")
    if info["issue"] or info["pending"]:
        return result("Attention required", "Check the pending edit, its approval and the saved evidence.")
    if native and (not info["registered"] or info["trigger"] == "manual" or
                   info.get("hostCheck", {}).get("status", "loaded") not in ("loaded", "not checked")):
        return result("Attention required", "Review the project hooks and host permissions.")
    if last and last["candidate"]["revision"] == info["revision"] and last["impact"]["eligible"]:
        trigger = last["trigger"]
        session = None
        if trigger == "watch" and watching:
            session = watcher(home)
        if trigger == "Stop" and native:
            session = (info.get("event") or {}).get("session")
        if session and last.get("automaticEvidence") == digest(
                [config["setupAt"], config["installation"], last["editId"], trigger, session]):
            summary = last["summary"]
            checks = last["checks"]
            measured = (bool(checks) and not summary["coverageGaps"] and
                        summary["outcome"] in ("Verified for the recorded scope", "Needs adjustment") and
                        all(c["outcome"] in ("Match", "Adjust") for c in checks) and
                        bool(last["pages"]) and all(page["images"] and page.get("engineVersion") for page in last["pages"]))
            out.update(source="Watcher" if trigger == "watch" else {"codex":"Codex", "claude":"Claude Code"}[config["host"]],
                       observed=True, complete=measured)
            if not measured:
                return result("Attention required", "An automatic check ran. Resolve the missing evidence and check again.")
            if last.get("fictional") or not config.get("driver"):
                return result("Configured", "Confirm a real edit in the approved local application.")
            action = ("Review the measured difference." if summary["outcome"] == "Needs adjustment"
                      else "The latest edit has a complete automatic check.")
            return result("Active", action)
    return result("Configured", "Check a new edit to confirm automatic protection.")
