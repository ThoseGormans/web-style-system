"""Reversible per-project event adapters. Installation of the skill itself never writes hooks."""
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import sys
from datetime import datetime, timezone

from verify_state import HERE, PRIVATE, VERSION, atomic, digest, file_hash, load, local, read_batch, read_json, read_plan, require, save
from verify_state import endpoint

CONFIG={"codex":".codex/hooks.json","claude":".claude/settings.local.json"}
SCRIPT=HERE/"verify.py"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def command(*args):
    words=[sys.executable,"-B",str(SCRIPT),*map(str,args)]
    require(not any("\n" in w or "\r" in w for w in words),"Unsupported path.")
    if os.name=="nt":
        require(not any(set(w)&set('"%!&|<>^$()') for w in words),"Use simple paths for Windows hooks.")
        return subprocess.list2cmdline(words)
    import shlex
    return shlex.join(words)


def pref(root,file,action="status"):
    result=subprocess.run(["node",str(HERE/"project-verify.mjs"),action,"--project",str(root),"--file",file],
                          capture_output=True,timeout=10)
    require(result.returncode==0,"Review the instruction block, file permissions and Node installation.")
    return json.loads(result.stdout)


def rows(host,cmd):
    return {key:{"hooks":[{"type":"command","command":cmd}]}
            for key in (["PostToolUse","Stop","Interrupt"] if host=="codex" else ["PostToolUse","Stop"])}


def hooks(root,host):
    path=local(root,CONFIG[host])
    require(not path.exists() or (path.is_file() and path.stat().st_nlink==1),"Unsafe hook file.")
    body=read_json(path) if path.exists() else {}
    require(isinstance(body,dict) and isinstance(body.get("hooks",{}),dict),"Review existing hooks first.")
    groups=body.get("hooks",{})
    require(all(isinstance(groups.get(event,[]),list) for event in rows(host,"")),"Invalid hook groups.")
    return path,body


def modify(root,host,old,new):
    if host=="manual":
        return
    path,body=hooks(root,host)
    previous=path.read_bytes() if path.exists() else None
    groups=body.setdefault("hooks",{})
    if old:
        for event,row in rows(host,old).items():
            if row in groups.get(event,[]):
                groups[event].remove(row)
                if not groups[event]:
                    del groups[event]
    if new:
        for event,row in rows(host,new).items():
            existing=groups.setdefault(event,[])
            require(not any("verify.py hook" in h.get("command","") for item in existing
                            for h in item.get("hooks",[])), "Review a previous Verify hook before setup.")
            existing.append(row)
    if not groups:
        del body["hooks"]
    path.parent.mkdir(exist_ok=True)
    require((path.read_bytes() if path.exists() else None)==previous,"Hooks changed. Rerun setup.")
    if not body and not new:
        path.unlink(missing_ok=True)
    else:
        written=(json.dumps(body,indent=2,ensure_ascii=False)+"\n").encode()
        if written!=previous:
            atomic(path,written)
            return path,previous,written


def rollback(change):
    if not change:
        return
    path,previous,written=change
    if (path.resolve()!=path or not path.is_file() or path.stat().st_nlink!=1
            or path.read_bytes()!=written):
        return
    if previous is None:
        path.unlink()
    else:
        atomic(path,previous)


def fingerprint():
    from fnmatch import fnmatch
    patterns=("project-protection.mjs","project-verify.mjs","collect-dom.js","styles.py","style_*.py","style_*.js","verify*","preference*","list_*.py","governance*.py","correction*.py","correct.py",
              "usability*.py","worksheet_io.py","object_*.py","local-result.py","required_*.py","platform_*.py",
              "shared_standards.py","portfolio_registry.py","portfolio_dashboard.css","results_*.py","final_results.py",
              "design_*", "design-*", "implementation_*.py", "guided*.py", "visual_*.py", "audit_*.py",
              "owner_*.py", "phase[123]_*.py", "worksheet_*.py", "project_discovery.py", "stage1*.py",
                "specialist_reviews.py","quick_design.py")
    files = [p for p in HERE.iterdir() if p.suffix in {".py", ".mjs", ".css", ".js"}
             and any(fnmatch(p.name, pattern) for pattern in patterns)]
    if os.name != "nt" or len(files) < 12:
        return digest({p.name: file_hash(p) for p in files})

    # Never reuse hashes across snapshots. Publish only after all readers join.
    try:
        pairs = read_batch(lambda p: (p.name, file_hash(p)), files, True)
        return digest(dict(pairs))
    except RuntimeError as exc:
        raise ValueError("Could not verify installed files.") from exc


def setup(root,home,args):
    host=args.host or "manual"
    previous=load(home/"config.json") if (home/"config.json").exists() else {}
    file=args.file or ("CLAUDE.md" if host=="claude" else "AGENTS.md")
    require(not previous or (previous["host"]==host and previous["file"]==file),
            "Remove this project's existing adapter before changing hosts or instruction files.")
    plan=read_plan(root,args.plan)
    if host!="manual":
        hooks(root,host)
    require(bool(args.driver)==bool(args.origin),"Provide both local driver and build origin.")
    if args.driver:
        endpoint(args.driver)
        endpoint(args.origin)
        require(args.driver!=args.origin,"Use separate driver and build ports.")
    path=local(root,file)
    was=pref(root,file)
    before=path.read_bytes() if path.exists() else None
    cmd=command("hook","--host",host,"--project",root)
    config=dict(host=host,file=file,hook=cmd,plan=args.plan,planHash=digest(plan),root=digest(str(root)),
                installation=fingerprint(),origin=args.origin,driver=args.driver,setupAt=now(),
                added=previous.get("added",False),created=previous.get("created",not path.exists()))
    # A refused registration never owns the existing hooks.
    for key in ("governance","governanceHead"):
        if key in previous:
            config[key]=previous[key]
    registration=modify(root,host,previous.get("hook"),cmd)
    instructions=None
    try:
        result=pref(root,file,"activate")
        if result["changed"]:
            text=path.read_bytes()
            instructions=path,before,text
            if not was["configured"]:
                prefix=before or b""
                require(text.startswith(prefix),"Instructions changed. Review the new block.")
                config["added"]=text[len(prefix):].decode("utf-8")
            elif config["added"]:
                owned=config["added"].encode()
                require(before.count(owned)==1,"Review changed instructions before upgrade.")
                prefix,suffix=before.split(owned)
                require(text.startswith(prefix) and text.endswith(suffix),"Review changed instructions.")
                config["added"]=text[len(prefix):len(text)-len(suffix)].decode()
        save(home/"config.json",config)
    except Exception:
        try:
            rollback(instructions)
        finally:
            rollback(registration)
        raise
    return config


def remove(root,home,config):
    target=local(root,config["file"])
    setting=pref(root,config["file"])
    if config["added"] and setting["status"]=="enabled":
        saved=target.read_bytes()
        block=config["added"].encode()
        require(saved.count(block)==1,"Review changed instructions before removal.")
        remainder=saved.replace(block,b"",1)
        if not remainder and config["created"]:
            target.unlink()
        else:
            atomic(target,remainder)
    modify(root,config["host"],config["hook"],None)
    (home/"config.json").unlink()
    return dict(removed=True,reportsPreserved=True)


def diagnostic(root,home,config):
    host=config["host"]
    status=pref(root,config["file"])
    registered=False
    blocked=False
    if host!="manual":
        _,body=hooks(root,host)
        blocked=body.get("disableAllHooks",False)
        registered=all(v in body.get("hooks",{}).get(k,[]) for k,v in rows(host,config["hook"]).items())
    recent=load(home/"event.json") if (home/"event.json").exists() else {}
    current=config["installation"]==fingerprint() and config["hook"]==command("hook","--host",host,"--project",root)
    observed=recent.get("time","")>config["setupAt"] and recent.get("host")==host
    trigger="manual"
    if registered and current and not blocked and status["status"]=="enabled":
        trigger="event observed" if observed else "configured, trust and execution unconfirmed"
    return dict(version=VERSION,installation=config["installation"],currentInstallation=current,host=host,
                preference=status["status"],instruction=config["file"],trigger=trigger,registered=registered,
                event=recent if observed else None,driverConfigured=bool(config["driver"]),
                manualCommand=command("run","--project",root,"--full"),
                nextAction="Check project trust and perform an ordinary test edit." if trigger!="event observed"
                else "Check the latest result against the current source.")


def event(root,home,config,host,payload):
    kind=payload.get("hook_event_name")
    require(host in CONFIG and config["host"]==host and kind in rows(host,""),"Unknown event or host.")
    require(isinstance(payload.get("cwd"),str) and Path(payload["cwd"]).resolve().is_relative_to(root),
            "Unexpected hook working directory.")
    status=diagnostic(root,home,config)
    if status["preference"]=="disabled":
        return "disabled"
    require(status["registered"] and status["currentInstallation"],"Missing or outdated adapter. Rerun setup.")
    require(status["trigger"]!="manual","Review disabled host settings.")
    token=digest([payload.get("session_id"),payload.get("turn_id")])
    if kind=="Stop" and status["event"] and status["event"]["kind"]=="Interrupt" and (
            status["event"].get("turn")==token):
        return "Interrupt"
    session=payload.get("session_id")
    previous=status["event"] or {}
    paired=bool(kind=="Stop" and previous.get("kind")=="PostToolUse" and previous.get("turn")==token)
    save(home/"event.json",dict(host=host,kind=kind,time=now(),turn=token,paired=paired,
                                session=digest(session) if isinstance(session,str) and session else None))
    return kind


def stop_guidance(result):
    """Give the editor a narrow evidence pointer without copying page-derived instructions."""
    if not isinstance(result, dict):
        result = {}
    run = result.get("runId")
    counts = result.get("counts")
    labels = ("Match", "Adjust", "Unverified")
    dashboard = f"Review the affected checks in {PRIVATE}/dashboard.html for details."
    if (type(run) is not str or not re.fullmatch("[0-9a-f]{32}", run)
            or not isinstance(counts, dict) or set(counts) != set(labels)
            or not all(type(n) is int and 0 <= n < 2**53 for n in counts.values())):
        return f"Check the current evidence before reporting. {dashboard}"
    summary = ", ".join(f"{label} {counts[label]}" for label in labels)
    if result.get("preferenceReview"):
        view=result["preferenceReview"]
        totals=result.get("preferenceCounts")
        if (view not in (f"runs/{run}/PREFERENCES.html",f"exports/{run}/PREFERENCES.html")
                or not isinstance(totals,dict)
                or set(totals)!={"Match","mandatory","advisory","Unverified","unknowns"}
                or not all(type(n) is int and 0 <= n < 2**53 for n in totals.values())):
            return f"Check the current preference evidence before reporting. {dashboard}"
        summary=(f"Style checks: {summary}. Preference checks: Match {totals['Match']}, "
                 f"mandatory Adjust {totals['mandatory']}, advisory Adjust {totals['advisory']}, "
                 f"Unverified {totals['Unverified']}. Unmapped scope {totals['unknowns']}. "
                 f"Preference report {PRIVATE}/{view}")
    report = result.get("comparison")
    if counts["Adjust"] and report in (f"runs/{run}/PAGE-VERIFICATION.md", f"exports/{run}/PAGE-VERIFICATION.md"):
        summary += (f". Web Style System found a design difference. Open {PRIVATE}/{report}. "
                    "Show the approved and current views side by side. Explain the affected item, visible effect and fix. "
                    "Identify any missing evidence")
    return (f"{summary}. Report this scope and any gaps. "
            f"The ledger is {PRIVATE}/runs/{run}/page-verification.json. {dashboard}")


def stop_response(event_data,outcome,reason):
    if outcome=="Verified for the recorded scope":
        return {}
    message=event_data.get("last_assistant_message") or ""
    if isinstance(message,str) and message.lstrip().lower().startswith(outcome.lower()) and not any(
            s in message.lower() for s in ("verified for the recorded scope","all verified","fully verified","all checks passed","success","complete and verified")):
        return {}
    text=outcome+". "+reason+" Start the report with this outcome. Leave all application files unchanged."
    if event_data.get("stop_hook_active"):
        return {"continue":False,"stopReason":text}
    return {"decision":"block","reason":text}


def host_status(root,config,result):
    """Check the current CLI's effective configuration, without returning unrelated hooks."""
    entries=[item for item in result["data"] if item.get("cwd")==str(root)]
    require(len(entries)==1 and not entries[0].get("errors"),"Cannot read effective project hooks.")
    path=str(local(root,CONFIG["codex"]))
    events={}
    for event in rows("codex",config["hook"]):
        expected=event[:1].lower()+event[1:]
        exact=[item for item in entries[0]["hooks"]
               if item.get("eventName")==expected and item.get("source")=="project"
               and item.get("sourcePath")==path and item.get("handlerType")=="command"
               and item.get("command")==config["hook"]]
        if len(exact)!=1:
            state="duplicate" if exact else "missing"
        elif exact[0].get("enabled") is not True:
            state="disabled"
        elif exact[0].get("async") or exact[0].get("matcher"):
            state="different settings"
        elif exact[0].get("trustStatus")!="trusted":
            state="review required"
        else:
            state="trusted"
        events[event]=state
    return {"status":"loaded" if all(v=="trusted" for v in events.values()) else "not loaded",
            "events":events}


def codex_probe(root,config,*,check_session=False):
    """Explicit local self-test only. Never start a turn, ask for login or change trust."""
    import shutil
    try:
        program=shutil.which("codex")
        require(program and not Path(program).resolve().is_relative_to(root),"Use an installed Codex CLI.")
        with subprocess.Popen([program,"app-server","--stdio"],cwd=root,stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as proc:
            deadline=threading.Timer(8,proc.kill)
            deadline.start()
            trust_warning=False

            def rpc(method,params,number=None):
                nonlocal trust_warning
                msg=dict(method=method,params=params)
                if number:
                    msg["id"]=number
                proc.stdin.write((json.dumps(msg)+"\n").encode())
                proc.stdin.flush()
                if not number:
                    return
                for _ in range(64):
                    obj=json.loads(proc.stdout.readline(2*1024*1024))
                    if obj.get("method")=="configWarning":
                        warning=obj.get("params",{}).get("summary","")
                        if str(root/".codex") in warning and "until the project is trusted" in warning:
                            trust_warning=True
                    if obj.get("id")==number:
                        if method=="thread/start":
                            # Return only a category. A host error may include private paths.
                            if "error" in obj:
                                message=str(obj["error"])
                                if "fs sandbox helper" in message or "NETLINK_ROUTE" in message:
                                    return "sandbox unavailable"
                                return "unavailable"
                            return "started" if obj.get("result",{}).get("thread",{}).get("id") else "unavailable"
                        return obj["result"]
                raise ValueError("Codex did not respond.")
            try:
                rpc("initialize",dict(clientInfo=dict(name="wss_probe",version="2"),
                                      capabilities=dict(experimentalApi=True)),1)
                rpc("initialized",{})
                listing=rpc("hooks/list",dict(cwds=[str(root)]),2)
                result=host_status(root,config,listing)
                if trust_warning:
                    result.update(status="project trust required")
                if check_session and result["status"]=="loaded":
                    # Only the disposable trial requests an empty thread. Never send a turn.
                    entries=listing["data"]
                    if len(entries)!=1 or len(entries[0]["hooks"])!=len(result["events"]):
                        result["session"]="other hooks present"
                    else:
                        try:
                            result["session"]=rpc("thread/start",dict(cwd=str(root),ephemeral=True,
                                                                       sandbox="workspace-write"),3)
                        except (OSError,ValueError,KeyError,TypeError,AttributeError):
                            result["session"]="unavailable"
                return result
            finally:
                proc.stdin.close()
                if proc.poll() is None:
                    proc.terminate()
                proc.wait()
                deadline.cancel()
    except (OSError,ValueError,KeyError,TypeError,AttributeError,subprocess.SubprocessError):
        return {"status":"unavailable"}
