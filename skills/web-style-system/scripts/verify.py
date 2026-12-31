#!/usr/bin/env python3
"""Local verification after page edits. Never performs application edits or deployment."""
from hashlib import sha256
from collections import Counter
import json
from pathlib import Path
import sys
import subprocess
import re
import time

import verify_hooks as hooks
import verify_state as state
from verify_state import atomic, digest, file_hash, load, local, require, save
from worksheet_io import parse_json

PASS="Verified for the recorded scope"
ADJUST="Needs adjustment"
GAP="Incomplete"


def __getattr__(name):
    if name == "browser":
        import verify_capture
        return verify_capture
    raise AttributeError(name)


def snapshot(root,config):
    require(config["root"]==digest(str(root)),"Working copy changed. Repeat setup here.")
    plan=state.read_plan(root,config["plan"])
    require(digest(plan)==config["planHash"],"Review the changed plan and repeat setup.")
    current=state.snapshot(root,plan)
    problem=None
    try:
        model=state.standard(root,plan)
    except Exception as exc:
        model=None
        problem=(str(exc) if type(exc) is ValueError else "Missing or stale Phase 1 approval. Restore the approved standard.")
    engine=[config.get("driver"),config.get("origin")]
    if config.get("driver") and any(state.context(plan,p)["engine"]=="chrome" for p in plan["pages"]):
        engine.append(state.chromium_binary())
        limit=state.session_limit(plan,config)
        if limit>1:
            engine.append(limit)
    current.update(standard=digest(model),version=hooks.fingerprint(),engine=digest(engine))
    if config.get("governance"):
        current["governance"]="unknown"
        if model:
            import governance_decisions
            try:
                registry=governance_decisions.read(root,state.local(root,state.PRIVATE),config,plan,model)
                current["governance"]=registry["identity"]
                model["governance"]=registry
            except (OSError,ValueError,KeyError,TypeError):
                model=None
                problem="Governance unknown. Check the project decision history and repeat verification."
    home=root/state.PRIVATE
    if any((home/name).exists() or (home/name).is_symlink()
           for name in ('preferences.v11.json','preferences.v11.bound')):
        import preference_runtime
        preference_runtime.bind(home,current)
    if 'styleAuthority' in plan:
        from style_authority import FILE
        path=state.local(home,FILE)
        current['authority']=state.file_hash(path) if path.is_file() else 'pending'
    return plan,current,model,problem


def read_state(home):
    try:
        return load(home/"state.json")
    except (OSError,ValueError):
        return {}



def _ledger(home,entry):
    key=entry["runId"]
    require(re.fullmatch("[a-f0-9]{32}",key),"Invalid run identity.")
    folder=local(home,"runs/"+key,must_exist=True)
    ledger=local(folder,"page-verification.json",must_exist=True)
    raw=ledger.read_bytes()
    require(sha256(raw).hexdigest()==entry["sha256"],"Report digest mismatch.")
    data=parse_json(raw)
    require(data["runId"]==key,"Wrong evidence run.")
    return folder,data


def _artifacts(folder,data):
    if "imageStore" in data:
        from verify_images import read
        read(folder,data,verify_only=True)
        for name,checksum in data["artifacts"].items():
            if name=="PAGE-VERIFICATION.pdf":
                require(file_hash(local(folder,name,must_exist=True))==checksum,"Report artifact changed.")
        return
    for path,sha in data["artifacts"].items():
        require(file_hash(local(folder,path,must_exist=True))==sha,"Report artifact changed.")
    for page in data["pages"]:
        for img in page["images"]+([page["before"]] if page.get("before") else [])+[p["reference"] for p in page["comparisons"] if p.get("reference")]:
            require(file_hash(local(folder,img["path"],must_exist=True))==img["sha256"],"Report image changed.")


def correction_evidence(home,run_id):
    try:
        require(re.fullmatch("[a-f0-9]{32}",run_id),"Invalid correction run.")
        entry=load(local(home,"correction-evidence/"+run_id+".json",must_exist=True))
        require(entry["runId"]==run_id,"Wrong correction ledger.")
        folder,data=_ledger(home,entry)
        _artifacts(folder,data)
        return data
    except (OSError,ValueError,KeyError,TypeError,AttributeError):
        return None


def _checked_report(home,folder,data,edit_snapshot,result_bytes):
    """Keep the validated owners bound through the final artifact read."""
    journal,edit_bytes=edit_snapshot
    require(journal==data["impact"] and journal["source"]==data["candidate"]["revision"],
            "Missing edit entry.")
    _artifacts(folder,data)
    name=data["editId"]+".json"
    require(state.state_bytes(home/"results"/name)==result_bytes
            and state.state_bytes(home/"edits"/name)==edit_bytes,
            "Receipt changed during verification.")
    return data


def history_receipt(home,edit_snapshot):
    edit_id=edit_snapshot[0]["id"]
    require(re.fullmatch("[a-f0-9]{32}",edit_id),"Invalid receipt owner.")
    entry,result_bytes=state.load_snapshot(home/"results"/(edit_id+".json"))
    folder,data=_ledger(home,entry)
    require(data["editId"]==edit_id,"Wrong receipt owner.")
    return _checked_report(home,folder,data,edit_snapshot,result_bytes)


def receipt(home,entry):
    if not entry:
        return None
    try:
        folder,data=_ledger(home,entry)
        require(re.fullmatch("[a-f0-9]{32}",data["editId"]),"Invalid receipt owner.")
        name=data["editId"]+".json"
        result,result_bytes=state.load_snapshot(home/"results"/name)
        require(result==entry,"Missing verification receipt.")
        edit_snapshot=state.load_snapshot(home/"edits"/name)
        return _checked_report(home,folder,data,edit_snapshot,result_bytes)
    except (OSError,ValueError,KeyError,TypeError):
        return None


def inventory(root,home,config,trigger,full=False,observe=False,turn=None,recovering=False):
    events=[]
    if any(home.glob("style-batch-*.journal")):
        import style_transaction
        style_transaction.require_settled(home)
    if (home/"corrections.v6.json").exists() or (home/"corrections-head.v6.json").exists():
        import correction_transaction as transaction
        events=transaction.history(home)
        require(recovering or not any(e["status"] in transaction.ACTIVE for e in events),
                "Interrupted correction. Run correct.py recover before reviewing.")
    plan,current,model,problem=snapshot(root,config)
    saved=read_state(home)
    previous=saved.get("source",current)
    require("preferenceHead" not in previous or "preferenceHead" in current,
            "Preference history disappeared. Recover the verified journal.")
    delta=state.impact(previous,current)
    if delta["invalidate"] and model and model.get("governance"):
        import shared_standards
        delta=shared_standards.narrow(previous,current,model["governance"],delta)
    last=receipt(home,saved.get("last"))
    pending=saved.get("pending")
    # A crash can leave an already verified repair awaiting publication.
    # Rejoin only the exact revision, edit and measured ledger. During rollback
    # keep the pending identity but always remeasure the restored bytes.
    if pending and events and not local(home,"results/"+pending["id"]+".json").exists():
        for event in reversed(events):
            if event["edit"]!=pending["id"] or not event["attempted"]:
                continue
            if event["status"]=="verified":
                rid=event["corrected"]
            elif event["status"]=="rolledBack" and event.get("restorationVerified") is True:
                rid=event["restored"]
            elif recovering and event["status"] in transaction.ACTIVE:
                continue
            else:
                break
            fresh=correction_evidence(home,rid)
            require(fresh and fresh["editId"]==pending["id"],"Review interrupted repair evidence.")
            if fresh["impact"]["source"]==fresh["candidate"]["revision"]==digest(current):
                pending=fresh["impact"]
                save(local(home,"edits/"+pending["id"]+".json"),pending)
                saved.update(pending=pending,source=current)
                save(home/"state.json",saved)
                if not recovering and saved.get("interrupted")!=pending["id"]:
                    record=load(local(home,"correction-evidence/"+rid+".json"))
                    require(_ledger(home,record)[1]==fresh and snapshot(root,config)[1]==current,
                            "Changed recovery evidence.")
                    save(local(home,"results/"+pending["id"]+".json"),record)
                    previous=current
                    delta=state.impact(previous,current)
            break
    if pending and local(home,"results/"+pending["id"]+".json").exists():
        # Publication can finish before the atomic state checkpoint does.
        record=load(local(home,"results/"+pending["id"]+".json"))
        completed=receipt(home,record)
        require(completed and completed["impact"]==pending,"Damaged pending receipt. Review the journal.")
        saved.update(last=record,pending=None,reviewTurns=saved.pop("pendingTurns",[]))
        if completed["summary"]["outcome"]==PASS:
            saved["lastSuccess"]=record
        save(home/"state.json",saved)
        pending=None
        last=completed
        from verify_reports import dashboard
        dashboard(home)
    prior=None
    interrupted=pending and saved.get("interrupted")==pending["id"]
    if pending and (pending["source"]!=digest(current) or interrupted and not observe):
        # A different snapshot must never replace an observed edit without a receipt.
        prior=pending
        pending=None
        if not delta["changes"] and interrupted:
            full=True
    carry=pending or (prior if turn and turn in saved.get("pendingTurns",[]) and not interrupted else None)
    if not saved or (saved.get("last") and not last):
        full=True
    if carry and current["branch"]==previous["branch"]:
        for key,paths in carry["affected"].items():
            if key in current["pages"]:
                chains=delta["affected"].setdefault(key,[])
                chains.extend(path for path in paths if path not in chains)
        if pending:
            delta["changes"]=pending["changes"]
        delta["gaps"]=sorted(set(delta["gaps"])|set(carry["gaps"]))
        delta["indexChanges"]=sorted(set(delta["indexChanges"])|set(carry["indexChanges"]))
        delta["invalidate"] |= carry["invalidate"]
    changed=bool(delta["changes"] or delta["invalidate"] or full)
    if full:
        delta["affected"]={k:delta["affected"].get(k,[]) for k in current["pages"]}
    if not changed and not pending:
        delta.update(affected={},gaps=[])
    delta["excluded"]=sorted(set(current["pages"])-set(delta["affected"]))
    if not changed and not pending and not observe and trigger=="manual" and not last:
        delta["affected"]=dict.fromkeys(current["pages"],[])
        delta["excluded"]=[]
    if (not delta["affected"] and last and trigger=="manual" and not observe
            and last["summary"]["outcome"]!=PASS):
        delta.update(affected=last["impact"]["affected"],excluded=last["impact"]["excluded"],
                     gaps=last["impact"]["gaps"])
    if not delta["affected"]:
        return plan,current,model,problem,saved,None,last
    if pending:
        edit=pending
        if full and pending.get("schema")=="edit/3":
            edit=dict(pending,**delta,expected={p["id"]:p["rules"] or [None] for p in plan["pages"]})
            save(local(home,"edits/"+edit["id"]+".json"),edit)
    else:
        # A retry after journal publication but before checkpoint publication must
        # find the original observation. A completed checkpoint changes the key.
        revision=digest(current)
        edit_id=digest([config["setupAt"],saved,revision])[:32] if saved else state.new_id()
        edit=dict(**delta,id=edit_id,source=revision,trigger=trigger,time=hooks.now(),eligible=bool(delta["changes"]))
        sequence=saved.get("sequence",0)+1
        saved["sequence"]=sequence
        renamed={old:new for old,kind in delta["changes"].items() if kind=="deleted"
                 for new,op in delta["changes"].items() if op=="added"
                 and previous["files"].get(old)==current["files"].get(new)}
        edit.update(schema="edit/3",sequence=sequence,branch=current["branch"],root=current["root"],
                    plan=current["plan"],standard=current["standard"],engine=current["engine"],
                    renamed=renamed,previous=digest(previous),original=saved.setdefault("original",digest(previous)),
                    version=model["style"]["version"] if model else None,
                    expected={p["id"]:p["rules"] or [None] for p in plan["pages"] if p["id"] in edit["affected"]})
        if not edit["eligible"] and (prior or last):
            edit["retryOf"]=prior["id"] if prior else last["editId"]
        path=local(home,"edits/"+edit_id+".json")
        if not path.exists():
            save(path,edit)
        else:
            observed=load(path)
            require(not local(home,"results/"+edit_id+".json").exists() and
                    all(observed[k]==edit[k] for k in ("id","sequence","source","previous","changes","eligible")),
                    "Conflicting journal entry. Review the saved checkpoint.")
            if full:
                edit.update(time=observed["time"],trigger=observed["trigger"])
                save(path,edit)
            else:
                edit=observed
    # Only keep hashed event identities in private state. Preserve ownership across writers.
    turns=saved.get("pendingTurns",[]) if pending else []
    if turn and turn not in turns:
        turns.append(turn)
    if trigger=="PostToolUse" and observe and turn and config.get("governance"):
        saved["correctionObservation"]=[turn,edit["id"],edit["source"]]
    saved.update(source=current,pending=edit,pendingTurns=turns)
    save(home/"state.json",saved)
    return plan,current,model,problem,saved,edit,last


def brief(data):
    summary=data["summary"]
    extra={}
    folder="exports/" if "imageStore" in data else "runs/"
    if summary["counts"].get("Adjust"):
        extra["comparison"]=folder+data["runId"]+"/PAGE-VERIFICATION.md"
    if "preferences" in data:
        view=data["preferences"]
        counts=dict(Match=0,mandatory=0,advisory=0,Unverified=0,unknowns=len(view["unknowns"]))
        for check in view["checks"]:
            label=check["outcome"]
            if label=="Adjust":
                label="advisory" if check["advisory"] else "mandatory"
            counts[label]+=1
        extra.update(preferenceReview=folder+data["runId"]+"/PREFERENCES.html",preferenceCounts=counts)
    return dict(**extra,
                outcome=summary["outcome"],nextAction=summary["nextAction"],affected=data["impact"]["affected"],
                excluded=data["impact"]["excluded"],runId=data["runId"],trigger=data["trigger"],
                observedBy=data["impact"].get("trigger",data["trigger"]),
                ledger="runs/"+data["runId"]+"/page-verification.json",counts=summary["counts"])


def source_hint(root,plan,page,check,edit):
    # A narrow diagnostic for changed literal declarations. Never use it as a measurement.
    if not check.get("expected") or not check.get("selector"):
        return
    selector=check["selector"].split(":")[0]
    if not re.fullmatch(r"[.#]?[A-Za-z][\w-]*",selector):
        return
    hints=[]
    for chain in edit["affected"][page]:
        file=chain[-1]
        path=local(root,file)
        if not file.endswith(".css") or not path.is_file():
            continue
        css=re.sub(r"/\*.*?\*/","",path.read_text(errors="replace"),flags=re.S)
        for block in re.findall(r"(?:^|})\s*"+re.escape(selector)+r"\s*\{([^{}]*)\}",css):
            for prop in check["expected"]:
                match=re.search(r"(?:^|;)\s*"+re.escape(prop)+r"\s*:\s*(\d+(?:\.\d+)?(?:px|rem|em|%))\s*(?:;|$)",block)
                if match:
                    hints.append(file+" · "+prop+" "+match[1])
    if hints:
        check["sourceHint"]="; ".join(hints)


def run(root,home,config,trigger,full=False,observe=False,turn=None,continuation=False,allow_correction=False,recovering=False):
    start=time.monotonic()
    observed=None
    if config.get("governance") and trigger=="Stop" and turn and not continuation:
        observed=read_state(home).get("correctionObservation")
    plan,current,model,problem,saved,edit,last=inventory(root,home,config,trigger,full,observe,turn,recovering)
    if observe:
        return {"pending":bool(edit)}
    if not edit:
        if last:
            result=dict(brief(last),reused=True,freshChecks=0,reusedChecks=len(last["checks"]))
            if trigger=="manual":
                repeat=dict(runId=last["runId"],time=hooks.now(),checks=result["reusedChecks"],
                            elapsedMs=round(1000*(time.monotonic()-start),2))
                save(home/"repeat.json",repeat)
                local(home,"repeats").mkdir(mode=0o700,exist_ok=True)
                key=state.new_id()
                save(local(home,"repeats/"+key+".json"),dict(repeat,schema="repeat/3"))
                from verify_reports import dashboard
                dashboard(home,attempt="repeat-"+digest(key))
            owners=saved.get("reviewTurns",[])
            if trigger=="Stop" and turn and not continuation and turn!=saved.get("turn") and turn not in owners:
                # A watcher can finish first. Only unowned observations can be claimed by another turn.
                if owners or last["trigger"]!="watch" or saved.get("notified")==last["runId"]:
                    return {}
                saved.update(turn=turn,notified=last["runId"])
                save(home/"state.json",saved)
            return result
        return dict(outcome=GAP,nextAction="No edit or current verification. Run a full review.",affected={})
    correction=False
    owned=observed==[turn,edit["id"],edit["source"]]
    if (owned or allow_correction) and config.get("governance") and edit.get("eligible"):
        import correction_policy as policy
        try:
            correction=policy.current(root,home)["mode"] in ("automatic","preview")
        except (ValueError,KeyError,TypeError,OSError):
            # Invalid permissions cannot authorize writes or suppress ordinary verification.
            correction=False
    data,record=measure(root,home,config,trigger,full,start,plan,current,model,problem,edit,last,
                        correction or recovering)
    first_pass=data["summary"]["outcome"]==PASS
    corrections=[]
    if correction:
        from correction_engine import process
        data,record,current=process(root,home,config,plan,current,model,data,record,start,corrections)
        edit=data["impact"]
        require(snapshot(root,config)[1]==current,"Source changed during correction. Review the pending edit.")
        if saved["pending"]!=edit:
            save(local(home,"edits/"+edit["id"]+".json"),edit)
            saved.update(pending=edit,source=current)
            save(home/"state.json",saved)
    run_id=record["runId"]
    outcome=data["summary"]["outcome"]
    revision=data["candidate"]["revision"]
    save(local(home,"results/"+edit["id"]+".json"),record)
    owners=saved.pop("pendingTurns",[])
    saved.pop("correctionObservation",None)
    if not owners and last and last["candidate"]["revision"]==revision:
        owners=saved.get("reviewTurns",[])
    saved.update(last=record,pending=None,source=current,turn=turn,reviewTurns=owners)
    if outcome==PASS:
        saved["lastSuccess"]=record
    save(home/"state.json",saved)
    if plan.get("usability"):
        try:
            import usability
            usability.automatic(home,plan,current,data,first_pass)
        except Exception:
            # The optional projection fails closed by run ID. Preserve the primary receipt.
            pass
    from verify_reports import dashboard
    dashboard(home,attempt=edit["id"])
    result=brief(data)
    if corrections:
        result["correctionSummary"]=corrections
    return result


def measure(root,home,config,trigger,full,start,plan,current,model,problem,edit,last,correction=False):
    """Write immutable evidence only. The caller publishes one final receipt."""
    run_id=state.new_id()
    packed=bool(plan.get("platforms"))
    if packed:
        local(home,"exports").mkdir(mode=0o700,exist_ok=True)
    folder=local(home,("exports/.pending-" if packed else "runs/")+run_id)
    folder.mkdir(mode=0o700)
    pages=[]
    sources={}
    stamp=hooks.now()
    revision=digest(current)
    affected=[p for p in plan["pages"] if p["id"] in edit["affected"]]
    registry=(model or {}).get("governance")
    settings=dict(config,correction=True) if correction else config
    if 'preferences' in current:
        import preference_runtime
        settings=dict(settings,_preferences=preference_runtime.inputs(root,plan,current,home))
    import verify_lists
    files = {p["id"]: p["file"] for p in affected}
    previous_images=None
    import verify_capture as browser
    health=None
    health_gaps=[]
    if 'styleAuthority' in plan:
        import style_authority
        try:
            health,settings=style_authority.hook_scan(root,home,plan,current,model,settings,edit['affected'])
        except (ValueError,KeyError,OSError,TypeError,AttributeError,RecursionError):
            health_gaps.append('Style inventory unavailable. Review the authority and rescan.')
    for row in browser.inspect_pages(root,folder,plan,affected,model,revision,settings):
        key=row["page"]
        verify_lists.inventory(root, files[key], row)
        row["beforeReason"]="No matching capture of the immediately preceding source."
        if (last and last["candidate"]["revision"]==edit.get("previous")
                and edit["previous"]!=revision and not edit["invalidate"]):
            before=next((p for p in last["pages"] if p["page"]==key and p["context"]==row["context"]
                           and p["images"] and p.get("engineVersion")==row.get("engineVersion",p.get("engineVersion"))),None)
            if before:
                import verify_images
                prior=local(home,"runs/"+last["runId"],must_exist=True)
                if "imageStore" in last and previous_images is None:
                    previous_images=verify_images.read(prior,last)
                raw=verify_images.image(prior,last,before["images"][0],previous_images)
                path=folder/(row.get("artifactStem",key)+"-before.png")
                atomic(path,raw)
                row.update(before=dict(path=path.name,sha256=file_hash(path),revision=before["revision"]),beforeReason=None)
        for check in row["checks"]:
            if registry:
                from verify_governance import bind
                if correction and check.get("declarations"):
                    sources[check["id"]]=check["declarations"]
                bind(root,current,registry,key,check)
            source_hint(root,plan,key,check,edit)
            check.update(context=row["context"],evidence=row["images"],approval="applicable" if check["expected"] else "unresolved")
        for pair in row["comparisons"]:
            item=next(c for c in row["checks"] if c["id"]==pair["check"])
            pair.update(context=row["context"],outcome=item["outcome"],differences=item.get("differences",[]),
                        before=row.get("before"),beforeReason=row["beforeReason"])
        pages.append(row)
    checks=[c for p in pages for c in p["checks"]]
    pairs=[pair for p in pages for pair in p["comparisons"]]
    if health is not None:
        try:
            require(snapshot(root,config)[1]==current,'Source changed during style inspection.')
            health_gaps.extend(style_authority.finish(home,health,pages,settings['_cascade'],edit))
        except (ValueError,KeyError,IndexError,OSError,TypeError,AttributeError):
            health_gaps.append('Style Health evidence unavailable. Review the capture.')
    gaps=list(edit["gaps"])+health_gaps
    gaps.extend(p["page"]+" · "+p["objectGap"] for p in pages if "objectGap" in p)
    gaps.extend(verify_lists.gaps(pages, model["style"] if model else None, capture=True))
    if problem:
        gaps.insert(0,problem)
    if any(not pair["reference"] for pair in pairs):
        gaps.append("Supply the missing approved comparison.")
    if current.get("differentIndex"):
        gaps.append("Git index and working copy differ. Review the exact staged candidate separately.")
    if current["branch"]=="unknown":
        gaps.append("Confirm the working branch.")
    if snapshot(root,config)[1]!=current:
        raise ValueError("The source changed during capture. Retry this edit.")
    counts=Counter(c["outcome"] for c in checks)
    if counts["Adjust"]:
        outcome=ADJUST
        action="Review the reported differences. Request separate permission for corrections."
    elif gaps or not checks or counts["Unverified"]:
        outcome=GAP
        action=problem or next((c["reason"] for c in checks if c["outcome"]=="Unverified"),
                               "Resolve source and comparison gaps, then rerun.")
    else:
        outcome=PASS
        action="Review the evidence. Owner acceptance remains separate."
    status=dict(outcome=outcome,nextAction=action,coverageGaps=gaps,ownerAcceptance="pending",
                counts={k:counts[k] for k in ("Match","Adjust","Unverified")},
                fitConcerns=[s for p in pages for s in p["concerns"]],accessibility="manual review pending",
                tests=None,pdf="pending",inspectedPdfPages=0,tokenUsage=None,cost=None)
    data=dict(kind="page-verification",schemaVersion=state.VERSION,mode="verify",runId=run_id,trigger=trigger,
              editId=edit["id"],time=stamp,fictional=plan.get("fictional",False),full=full,
              candidate=dict(revision=revision,branch=current["branch"],captureTime=stamp,
                             hashes=current["files"],indexChanges=edit["indexChanges"]),
              standard=model["style"] if model else None,scope=[p["context"] for p in pages],
              pages=pages,checks=checks,comparison=pairs,impact=edit,summary=status,fixes=[])
    if trigger in ("Stop","watch"):
        from verify_protection import stamp
        marker=stamp(home,config,edit,trigger)
        if marker:
            data["automaticEvidence"]=marker
    # The independent edit entry survives a failure anywhere in rendering or delivery.
    from verify_reports import reports
    if registry:
        from verify_governance import receipt_summary
        data["governance"]=receipt_summary(data,registry)
        if counts["Adjust"] and data["governance"]["actions"]:
            status["nextAction"]=data["governance"]["actions"][0]
    if correction:
        data["correctionSources"]=sources
    if '_preferences' in settings:
        preference_runtime.attach(data,settings['_preferences'],plan)
        from preference_view import render_result
        atomic(folder/'PREFERENCES.html',render_result(data['preferences']).encode())
    reports(folder,data)
    if packed:
        import verify_images
        data["artifacts"]=verify_images.report_artifacts(folder,data)
    else:
        data["artifacts"]={p.name:file_hash(p) for p in folder.iterdir()
                           if p.name=="PREFERENCES.html" or p.suffix in {".md",".pdf"} or (('-v4-' in p.name or '-v5-' in p.name) and p.suffix=='.png')}
    if snapshot(root,config)[1]!=current:
        raise ValueError("Source changed while writing the report. Rerun before reporting success.")
    status["elapsedMs"]=round(1000*(time.monotonic()-start),2)
    if packed:
        folder=verify_images.publish(home,folder,data,start)
        require(snapshot(root,config)[1]==current,"Source changed during publication.")
    ledger=folder/"page-verification.json"
    atomic(ledger,json.dumps(data,indent=2,ensure_ascii=False).encode())
    record=dict(runId=run_id,sha256=file_hash(ledger))
    if correction:
        local(home,"correction-evidence").mkdir(mode=0o700,exist_ok=True)
        save(local(home,"correction-evidence/"+run_id+".json"),record)
    return data,record


def status(root,home,config):
    info=hooks.diagnostic(root,home,config)
    try:
        with state.lock(home,"watch.lock"):
            info["watcher"]="inactive"
    except ValueError as exc:
        if "writer" not in str(exc):
            raise
        info["watcher"]="active"
    saved=read_state(home)
    _,current,model,problem=snapshot(root,config)
    last=receipt(home,saved.get("last"))
    changed=saved.get("source")!=current
    info.update(pending=bool(changed or saved.get("pending") or (saved.get("last") and not last)),
                revision=digest(current),approval=model["style"]["version"] if model else None,
                issue=problem,lastResult=brief(last) if last else None,lastSuccess=saved.get("lastSuccess"))
    completion=saved.get("completion",{})
    info["completionObserved"]=bool(last and not info["pending"] and completion.get("runId")==last["runId"]
                                   and completion.get("installation")==config["setupAt"])
    if info["preference"]!="enabled":
        info["nextAction"]="Verify is off or unset. Run a manual review only when requested."
    elif info["pending"]:
        info["nextAction"]="Source or evidence changed. Recheck before reporting success."
    import verify_protection
    info["protection"]=verify_protection.classify(home,config,info,last)
    return info


def perform(root,home,args,payload):
    cmd=args.action
    if cmd == "quick-check":
        from verify_dashboard import render
        import quick_design
        render(home, quick_scope="verify")
        return quick_design.read(home)
    if cmd=="setup":
        config=hooks.setup(root,home,args)
        for folder in ("edits","runs","results"):
            local(home,folder).mkdir(mode=0o700,exist_ok=True)
        _,current,_,_=snapshot(root,config)
        if not read_state(home):
            save(home/"state.json",dict(source=current))
        return status(root,home,config)
    if cmd == "dashboard" and local(home,"phase4.json").exists() and not local(home,"config.json").exists():
        from verify_reports import dashboard
        return dashboard(home)
    if cmd in ("doctor","self-test") and not (home/"config.json").is_file():
        pref=hooks.pref(root,args.file or "AGENTS.md")
        import verify_protection
        protection=verify_protection.manual()
        if pref["configured"] and pref["status"]=="disabled":
            protection.update(status="Disabled",action="Automatic checks are off by request.")
        return dict(trigger="manual",preference=pref["status"],configured=pref["configured"],protection=protection,
                    manualCommand=hooks.command("run","--project",root,"--full"),
                    nextAction="Review your project plan and run setup. No V2 adapter installed.")
    config=load(local(home,"config.json"))
    require(config["root"]==digest(str(root)),"Unexpected working copy.")
    if cmd=="remove":
        return hooks.remove(root,home,config)
    if cmd in ("doctor","self-test"):
        info=status(root,home,config)
        if cmd=="self-test":
            info["adapter"]="ready" if info["trigger"]!="manual" else "manual"
            info["adapterScope"]="configuration only"
            info["hostCheck"]={"status":"not checked"}
            info["liveEnforcement"]="unverified"
            if args.probe_codex:
                require(config["host"]=="codex","Select a Codex project for this check.")
                info["hostCheck"]=hooks.codex_probe(root,config)
                if info["hostCheck"]["status"]!="loaded":
                    info.update(adapter="manual",trigger="manual")
                    if info["preference"]=="enabled":
                        info["protection"].update(status="Attention required",action="Review the project hooks and host permissions.")
                    if info["preference"]=="enabled" and not info["pending"]:
                        info["nextAction"]="Check the project and /hooks in Codex. Use the manual command meanwhile."
                elif info["adapter"]=="ready" and not info["event"]:
                    info["trigger"]="trusted, execution unconfirmed"
            info["browser"]="unavailable"
            if config["driver"]:
                try:
                    import verify_capture as browser
                    probe=browser.request(config["driver"],"GET","/status")
                    if probe["ready"] is True:
                        info["browser"]="driver ready, render unverified"
                except Exception:
                    info["browser"]="driver did not confirm readiness"
            info["liveExecution"]="Run an ordinary edit to establish live evidence."
            if info["adapter"]=="manual":
                info["liveExecution"]="Automatic execution is unavailable."
                if info["hostCheck"]["status"]=="loaded" and info["preference"]=="enabled" and not info["pending"]:
                    info["nextAction"]="Review the local installation and rerun setup."
            elif info["hostCheck"]["status"]=="loaded" and not info["pending"]:
                if info["browser"]!="driver ready, render unverified":
                    info["nextAction"]="Connect the local build and driver before testing rendered comparisons."
                elif not info["event"]:
                    info["nextAction"]=info["liveExecution"]
        return info
    if cmd=="hook":
        event=hooks.event(root,home,config,args.host,payload)
        if event=="disabled":
            return {}
        if event=="Interrupt":
            saved=read_state(home)
            turn=digest([payload.get("session_id"),payload.get("turn_id")])
            if saved.get("pending") and turn in saved.get("pendingTurns",[]):
                saved["interrupted"]=saved["pending"]["id"]
                local(home,"interruptions").mkdir(mode=0o700,exist_ok=True)
                save(local(home,"interruptions/"+saved["interrupted"]+".json"),
                     dict(schema="interrupt/3",time=hooks.now(),editId=saved["interrupted"]))
                save(home/"state.json",saved)
            return {}
        turn=digest([payload.get("session_id"),payload["turn_id"]]) if payload.get("turn_id") else None
        session=digest(payload.get("session_id"))
        prior=read_state(home).get("completion",{})
        continuation=(payload.get("stop_hook_active") is True and prior.get("blocked")
                      and prior.get("session")==session and prior.get("installation")==config["setupAt"])
        if event=='Stop' and not continuation and (home/'style-repeat.json').exists():
            import styles
            styles.repeat(root,home,config,turn)
        result=run(root,home,config,event,observe=event=="PostToolUse",turn=turn,continuation=continuation)
        if event=="PostToolUse" or not result.get("affected"):
            return {}
        response=hooks.stop_response(payload,result["outcome"],
                                     hooks.stop_guidance(result))
        saved=read_state(home)
        saved["completion"]=dict(runId=result["runId"],blocked=response.get("decision")=="block",
                                 installation=config["setupAt"],session=session)
        save(home/"state.json",saved)
        return response
    if cmd=="dashboard":
        inventory(root,home,config,"audit",observe=True)
        from verify_reports import dashboard
        return dashboard(home)
    if cmd=="watch" and hooks.pref(root,config["file"])["status"]!="enabled":
        return {"disabled":True}
    return run(root,home,config,"watch" if cmd=="watch" else "manual",args.full)


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["setup","doctor","self-test","remove","hook","run","watch","dashboard","quick-check"])
    parser.add_argument("--project",type=Path,default=Path.cwd())
    parser.add_argument("--plan")
    parser.add_argument("--host",choices=["codex","claude","manual"])
    for name in ["file","origin","driver"]:
        parser.add_argument("--"+name)
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--probe-codex",action="store_true",help="Ask the installed Codex CLI to list active project hooks.")
    args=parser.parse_args()
    if args.probe_codex and args.action!="self-test":
        parser.error("--probe-codex requires self-test")
    payload={}
    try:
        root=args.project.resolve(strict=True)
        if args.action == "quick-check":
            # Looking for a saved check must not set up a project in the wrong folder.
            home = local(root, state.PRIVATE)
            require(local(home, "config.json").is_file(),
                    "No saved page check here. Choose the project with your edits or open its guided review.")
        home=state.storage(root)
        if args.action=="hook":
            payload=json.loads(sys.stdin.read(8*1024*1024))
            require(isinstance(payload,dict),"Invalid event.")
        if args.action=="watch":
            with state.lock(home,"watch.lock"):
                return watch(root,home,args)
        with state.lock(home,wait=0 if payload.get("hook_event_name")=="Interrupt" else 1):
            result=perform(root,home,args,payload)
        print(json.dumps(result))
        return {PASS:0,ADJUST:1,GAP:2}.get(result.get("outcome"),0)
    except (OSError,ValueError,KeyError,TypeError,AttributeError,RuntimeError,subprocess.SubprocessError,ImportError) as exc:
        if args.action=="hook":
            stop=isinstance(payload,dict) and payload.get("hook_event_name")=="Stop"
            print(json.dumps(hooks.stop_response(payload,GAP,"Check the adapter and run doctor.") if stop else {}))
            return 0
        print(json.dumps(dict(error=str(exc) if type(exc) is ValueError else
                              "Invalid inputs or inaccessible evidence. Review setup and the source plan.")))
        return 3


def watch(root,home,args):
    previous=None
    session=state.new_id()
    try:
        while True:
            try:
                with state.lock(home):
                    if not local(home,"config.json").exists():
                        if previous is not None:
                            return 0
                        raise ValueError("Run setup before watching.")
                    config=load(local(home,"config.json"))
                    if previous is None:
                        save(local(home,"watch-session.json"),dict(id=session))
                    current=snapshot(root,config)[1]
                    key=digest([current,file_hash(local(root,config["file"]))])
                    if key!=previous:
                        if hooks.pref(root,config["file"])["status"]!="enabled":
                            return 0
                        run(root,home,config,"watch",observe=True)
                        if previous is None:
                            print(json.dumps(dict(watching=True,revision=digest(current))),flush=True)
                    elif read_state(home).get("pending"):
                        result=perform(root,home,args,{})
                        print(json.dumps(result),flush=True)
                        if result.get("disabled"):
                            return 0
                    previous=key
            except ValueError as exc:
                if "changed during capture" in str(exc) or "changed while writing" in str(exc):
                    previous=None
                elif "writer" not in str(exc):
                    raise
            time.sleep(.35)
    except KeyboardInterrupt:
        return 0


if __name__=="__main__":
    sys.exit(main())
