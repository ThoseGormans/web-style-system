"""Reversible per-project event adapters. Installation of the skill itself never writes hooks."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
from datetime import datetime, timezone

from verify_state import HERE, VERSION, atomic, digest, file_hash, load, local, read_json, read_plan, require, save
from verify_capture import endpoint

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
        atomic(path,(json.dumps(body,indent=2,ensure_ascii=False)+"\n").encode())


def fingerprint():
    return digest({p.name:file_hash(p) for p in sorted(HERE.glob("verify*.py"))})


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
    before=path.read_bytes() if path.exists() else b""
    cmd=command("hook","--host",host,"--project",root)
    config=dict(host=host,file=file,hook=cmd,plan=args.plan,planHash=digest(plan),root=digest(str(root)),
                installation=fingerprint(),origin=args.origin,driver=args.driver,setupAt=now(),
                added=previous.get("added",False),created=previous.get("created",not path.exists()))
    try:
        modify(root,host,previous.get("hook"),cmd)
        result=pref(root,file,"activate")
        if not was["configured"] and result["changed"]:
            text=path.read_bytes()
            require(text.startswith(before),"Instructions changed. Review the new block.")
            config["added"]=text[len(before):].decode("utf-8")
        save(home/"config.json",config)
    except Exception:
        if host!="manual" and local(root,CONFIG[host]).exists():
            modify(root,host,cmd,previous.get("hook"))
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
    if pref(root,config["file"])["status"]=="disabled":
        return "disabled"
    status=diagnostic(root,home,config)
    require(status["registered"] and status["currentInstallation"],"Missing or outdated adapter. Rerun setup.")
    require(status["trigger"]!="manual","Review disabled host settings.")
    token=digest([payload.get("session_id"),payload.get("turn_id")])
    if kind=="Stop" and status["event"] and status["event"]["kind"]=="Interrupt" and (
            status["event"].get("turn")==token):
        return "Interrupt"
    save(home/"event.json",dict(host=host,kind=kind,time=now(),turn=token))
    return kind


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

