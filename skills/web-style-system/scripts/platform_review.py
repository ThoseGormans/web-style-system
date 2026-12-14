"""Offline cross-platform review. Does not launch tools, edit applications or change trust."""
import argparse
import json
from pathlib import Path
import sys

from platform_compare import INVALID, project
from platform_evidence import PLATFORMS, ingest
from platform_mapping import decide, impact
from verify_state import PRIVATE, digest, load, local, lock, read_plan, require
from worksheet_io import scan_private


def run(root, args):
    home = local(root, PRIVATE, must_exist=True)
    require(local(home, ".gitignore").read_text().strip() == "*", "Protect local evidence.")
    config = load(local(home, "config.json"))
    require(config["root"] == digest(str(root)), "Wrong project.")
    plan = read_plan(root, config["plan"])
    require(digest(plan) == config["planHash"] and "platforms" in plan, "Repeat setup with platform mapping.")
    mapping = plan["platforms"]
    if args.command == "guide":
        task = next(t for t in mapping["tasks"] if t["id"] == args.task)
        result = dict(task=task, consumers=impact(mapping, args.task, args.platform, args.shared))
        if "usability" in plan:
            import usability
            import verify
            _, source, model, error = verify.snapshot(root, config)
            require(not error, "Check existing approvals.")
            result["usability"] = usability.guidance(plan, source, model)
        return result
    if args.command in ("import", "decide", "refresh"):
        with lock(home):
            require(config == load(local(home, "config.json")) and plan == read_plan(root,config["plan"]),
                    "Plan changed.")
            result = {}
            if args.command == "import":
                result["receipt"] = ingest(home, mapping, args.bundle)
            if args.command == "decide":
                scan_private(args.reason)
                report = project(home, mapping)
                row = next(r for r in report["rows"] if r["id"] == args.task)
                target = row[args.platform]
                require(target.get("evidence") == args.evidence and (target["actual"] or args.choice=="Withdraw"),
                        "Stale decision.")
                if args.choice == "Approve variation":
                    require(target["checks"]["visual"] == "Adjust", "No scoped visual difference.")
                result["decision"] = decide(home, mapping, args.task, args.platform, args.choice, args.reason, args.expiry)
            import verify_dashboard
            verify_dashboard.render(home)
            return dict(result, dashboard="dashboard.html")
    report = project(home, mapping)
    if args.command == "handoff":
        return [r[args.platform]["handoff"] for r in report["rows"] if r[args.platform]["findings"]]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("review", "refresh", "import", "guide", "handoff", "decide"):
        cmd = commands.add_parser(name)
        if name == "import":
            cmd.add_argument("bundle")
        if name in ("guide", "decide", "handoff"):
            cmd.add_argument("--platform", choices=PLATFORMS, required=True)
        if name in ("guide", "decide"):
            cmd.add_argument("--task", required=True)
        if name == "guide":
            cmd.add_argument("--shared", action="store_true")
        if name == "decide":
            cmd.add_argument("--choice", choices=["Approve variation","Revise","Defer","Withdraw"], required=True)
            cmd.add_argument("--reason", required=True)
            cmd.add_argument("--evidence", required=True)
            cmd.add_argument("--expiry")
    try:
        result = run(Path.cwd().resolve(), parser.parse_args())
        print(json.dumps(result, allow_nan=False))
    except INVALID + (StopIteration, ImportError, RuntimeError):
        print("Unverified. Check setup, current scope, bundle and journal. Refresh after recovery.", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
