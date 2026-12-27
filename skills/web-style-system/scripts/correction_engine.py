"""Opt-in correction coordinator. Every trial keeps the original measured ledger."""
from datetime import datetime, timezone
from hashlib import sha256

from correction_checks import consistent, complete

import correction_policy as policy
import correction_transaction as transaction
import verify
import verify_governance as governance
from correction_source import patch, sheet_hashes
from verify_state import correction_tokens, digest, local, require


def exceptions(registry):
    return {(page, e['rule']) for e in governance.exceptions(registry, datetime.now(timezone.utc))
            if e['status'] in ('Active','Expiring') for page in e['pages']}


def groups(data):
    """One shared declaration may supply several distinct field rules."""
    grouped={}
    for page in data['pages']:
        for check in page['checks']:
            if check['outcome']!='Adjust':
                continue
            differences=check.get('differences',[])
            prop=differences[0] if len(differences)==1 else None
            selector=data['correctionSources'].get(check['id'],{}).get(prop)
            key=(selector,prop) if selector else (None,check['id'])
            grouped.setdefault(key,[]).append((page['page'],check))
    return grouped


def describe(summary,event,targets,original):
    """Return only this run's decisions. Patches and grant details stay in the private journal."""
    if summary is None or event['original']!=original:
        return
    row={key:event[key] for key in ('status','affected','reason','changes')}
    row['rules']=sorted({check['ruleId'] for _,check in targets})
    if event['status']=='rolledBack':
        row['restorationVerified']=event['restorationVerified']
    summary.append(row)


def measured_scope(root, marker, targets, selector, name, original, change, token):
    """Intersect a separate correction grant with the current V12 occurrence selection."""
    import guided
    import implementation_cycle

    require(marker.get("checkpoint"), "A design approval alone cannot authorize a measured correction.")
    path = local(root, marker["checkpoint"], must_exist=True)
    state = guided.load(path)
    require(guided.project(state,path) == root and state["approvals"]["1"]["standardsSha256"] == marker["sha256"],
            "Restore the matching project and visual standard.")
    plan = implementation_cycle.active_plan(root,state)
    require(not plan["limits"], "Resolve open coverage and shared source questions before automatic correction.")
    contexts = {digest(check["context"]) for _, check in targets}
    selected = {}

    def measured(cid):
        ctx = plan["checkContexts"][cid]
        return digest({"scale":1,"zoom":1,**ctx}) if ctx else None

    binding = "var("+token+")" if token is not None else change["to"]
    for page, check in targets:
        matches = [e for e in plan["edits"] if e["ruleId"] == check["ruleId"]
                   and e["path"] == name and e["sourceSha256Before"] == original
                   and e["selector"] == selector == check["selector"] and not e["media"]
                   and e["objectSelector"] == check.get("objectSelector")
                   and e["binding"] == binding and all(e[k] == v for k,v in change.items())
                   and measured(e["checkId"]) == digest(check["context"])]
        require(len(matches) == 1 and all(measured(cid) in contexts for cid in matches[0]["impactedChecks"]),
                "Check the exact approved occurrence, declaration, condition and all shared consumers.")
        selected[page] = matches[0]
    require(len(selected) == len(targets) == len({e["rowId"] for e in selected.values()}),
            "Match each consumer to exactly one measured occurrence.")
    return selected


def worksheet_evidence(data, selected):
    """Keep the recorded gaps intact. Only a fully measured selected mismatch is a repair target."""
    if not selected:
        return data
    remaining = list(data["summary"]["coverageGaps"])
    pages = {p["page"]:p for p in data["pages"]}
    for page, edit in selected.items():
        report = pages[page]
        summary = report["objectReview"]
        rows = report["objectResults"]
        require(summary["scopeKnown"] is True and summary["open"] == len(rows) == 1
                and rows[0]["id"] == edit["rowId"] and rows[0]["objectId"] == edit["objectId"]
                and rows[0]["styleId"] == edit["ruleId"] and rows[0]["conditionId"] == edit["conditionId"]
                and rows[0]["decision"] == "approved" and rows[0]["status"] == "style changed"
                and rows[0]["differences"] == {edit["property"]:dict(actual=edit["from"],expected=edit["to"])},
                "Resolve incomplete worksheet evidence or additional differences first.")
        remaining.remove(page+" · "+report["objectGap"])
    return dict(data, summary=dict(data["summary"], coverageGaps=remaining))


def proposal(root,current,model,data,permission,key,targets,*,reviewed=None):
    selector,prop=key
    require(selector and prop,'Identify a unique measured source declaration.')
    measured = "measuredStandard" in model
    require(measured or complete(data),'Complete every required evidence check first.')
    require(not current['gaps'] and not current['differentIndex'],
            'Resolve source, reference and index gaps first.')
    registry=model['governance']
    active=exceptions(registry)
    observations=set()
    pages=set()
    for page,check in targets:
        rule=check['ruleId']
        decision=registry['rules'][page][rule]
        require(rule in permission['rules'] and decision['status']=='active'
                and decision['context']==digest(check['context'])
                and decision['expected']==check['expected']
                and check['binding']['decision']==decision['decision'],
                'Check rule authorization, variant and current decision.')
        require((page,rule) not in active,'An active exception covers this rule.')
        if 'button' in check and prop=='font-size':
            require(check['button']['status']=='Match' and
                    check['expected'][prop].endswith('px') and check['observed'][prop].endswith('px')
                    and float(check['expected'][prop][:-2]) >= float(check['observed'][prop][:-2]),
                    'Do not shrink a button label to make content fit.')
        if check.get('button',{}).get('status')=='Adjust':
            require(prop in {'padding','padding-left','padding-right','padding-top','padding-bottom',
                             'gap','column-gap','align-items','justify-content','text-align'},
                    'Repair button geometry only through approved spacing or alignment.')
        observations.add((check['observed'][prop],check['expected'][prop]))
        pages.add(page)
    require(len(observations)==1,'Conflicting approved variants or observations.')
    observed,expected=observations.pop()
    require(all(c['outcome']!='Unverified' for c in data['checks']),
            'Complete all affected measurements before correction.')
    files=[f for f in data['impact']['changes'] if f.endswith('.css')]
    require(len(files)==1 and files[0] in permission['files']
            and data['impact']['changes'][files[0]]=='edited','Require one authorized edited stylesheet.')
    name=files[0]
    consumers={k for k,v in current['pages'].items() if name in v}
    require(pages==consumers,'Review every consumer and conflicting variant before a shared correction.')
    hashes={p:sheet_hashes(root,current['pages'][p],name) for p in pages}
    for page,check in targets:
        require(check.get('sheetHashes',{}).get(prop) in hashes[page],
                'Map the measured stylesheet to its exact local source.')
    selected={c['id'] for _,c in targets}
    for page in data['pages']:
        for check in page['checks']:
            require((page['page'],check['ruleId']) not in active,'Review the exception on this consumer.')
            if check['id'] not in selected and data['correctionSources'].get(check['id'],{}).get(prop)==selector:
                raise ValueError('Review the sibling that also uses this declaration.')
    before=policy.source(root,name).read_bytes()
    require(sha256(before).hexdigest()==current['files'][name],'Source changed after capture.')
    specs={r['id']:r['rule'] for r in model['style']['rules']}
    tokens={correction_tokens(specs[c['ruleId']],measured).get(prop) for _,c in targets}
    require(len(tokens)==1,'Conflicting token choices.')
    change=dict(property=prop,**{'from':observed,'to':expected})
    token=tokens.pop()
    if measured:
        scoped=measured_scope(root,model['measuredStandard'],targets,selector,name,current['files'][name],change,token)
        require(complete(worksheet_evidence(data,scoped)), 'Complete every other evidence check first.')
        if reviewed is not None:
            reviewed.update(scoped)
    after=patch(before,selector,prop,observed,expected,token)
    return name,before,after,[change]


def process(root,home,config,plan,current,model,data,record,start,summary=None):
    permission=policy.current(root,home)
    if not model or not model.get('governance') or data['summary']['outcome']!=verify.ADJUST:
        return data,record,current
    initial=data['runId']
    grouped=groups(data)
    # Never add new causes from a correction. Refresh remaining targets after each verified patch.
    for key in tuple(grouped):
        targets=grouped.get(key)
        if not targets:
            continue
        affected=sorted({page for page,_ in targets})
        cause=digest([key,affected,sorted(data['impact']['changes'])])
        meta=dict(edit=data['editId'],cause=cause,rule=targets[0][1]['ruleId'],
                  original=data['runId'],affected=affected)
        try:
            reviewed={}
            name,before,after,changes=proposal(root,current,model,data,permission,key,targets,reviewed=reviewed)
        except (ValueError,KeyError,TypeError,OSError) as error:
            reason=str(error) if type(error) is ValueError else 'Review incomplete scope or source evidence.'
            event=transaction.skip(home,**meta,reason=reason)
            describe(summary,event,targets,data['runId'])
            continue

        def guard():
            return (verify.hooks.pref(root,config['file'])['status']=='enabled'
                    and permission==policy.current(root,home)
                    and verify.snapshot(root,config)[1]==current
                    and verify.correction_evidence(home,data['runId'])==data
                    and proposal(root,current,model,data,permission,key,targets)==(name,before,after,changes))

        from threading import Event
        # Rechecking the restored bytes uses the same driver as the attempted repair.
        recheck_config = dict(config, _capacity_unknown=Event())
        evidence={}
        def recheck(stage):
            new_plan,source,new_model,issue=verify.snapshot(root,config)
            expected=dict(current['files'])
            if stage=='corrected':
                expected[name]=sha256(after).hexdigest()
            require(not issue and source==dict(current,files=expected),
                    'Build or another editor changed the affected scope.')
            edit=dict(data['impact'],source=digest(source),originalRun=initial)
            fresh,entry=verify.measure(root,home,recheck_config,data['trigger'],data['full'],start,
                                       new_plan,source,new_model,issue,edit,None,True)
            require(verify.correction_evidence(home,fresh['runId'])==fresh,'Recheck evidence changed.')
            evidence[fresh['runId']]=(fresh,entry,source)
            fixed={c['id'] for _,c in targets} if stage=='corrected' else set()
            selector,prop=key
            active=exceptions(new_model['governance'])
            mapped=all(fresh['correctionSources'].get(c['id'],{}).get(prop)==selector
                       and c.get('sheetHashes',{}).get(prop) in sheet_hashes(root,source['pages'][p['page']],name)
                       for p in fresh['pages'] for c in p['checks'] if c['id'] in fixed)
            candidate = worksheet_evidence(fresh,reviewed) if stage=='restored' else fresh
            passed=(mapped and complete(candidate) and consistent(data['checks'],fresh['checks'],fixed)
                    and not fresh['summary']['fitConcerns']
                    and verify.correction_evidence(home,data['runId'])==data
                    and not any((p,c['ruleId']) in active for p,c in targets)
                    and (stage=='restored' or verify.hooks.pref(root,config['file'])['status']=='enabled'))
            if passed and fixed and 'measuredStandard' in model:
                # A newly paused or narrowed review cannot confirm an in-flight change.
                spec=next(r['rule'] for r in model['style']['rules'] if r['id']==targets[0][1]['ruleId'])
                scoped=measured_scope(root,model['measuredStandard'],targets,selector,name,current['files'][name],
                                      changes[0],correction_tokens(spec,True).get(prop))
                prior={c['id']:c for c in data['checks']}
                passed=scoped==reviewed and all(
                    c.get("objectSelector")==prior[c['id']].get("objectSelector") and
                    (c['id'] in fixed or c['observed']==prior[c['id']]['observed']) for c in fresh['checks'])
            return dict(run=fresh['runId'],passed=passed)

        event=transaction.execute(root,home,**meta,file=name,before=before,after=after,changes=changes,
                                  guard=guard,verify=recheck)
        describe(summary,event,targets,data['runId'])
        if event['status'] in ('verified','rolledBack'):
            require(event.get('restored') in evidence or event.get('corrected') in evidence,
                    'Interrupted publication. Reconcile the correction history before retrying.')
        if event['status']=='verified':
            data,record,current=evidence[event['corrected']]
            grouped=groups(data)
        elif event['status']=='rolledBack':
            require(event['restored'] in evidence,'Restored source requires a fresh manual review.')
            data,record,current=evidence[event['restored']]
            break
        elif event['status']!='preview':
            break
    return data,record,current


def restored_worksheet(original, restored, event):
    """Validate only restoration of the journaled discrepancy. Never create a new correction grant."""
    change, = event["changes"]
    approved = {}
    before = {p["page"]:p for p in original["pages"]}
    after = {p["page"]:p for p in restored["pages"]}
    require(before.keys() == after.keys(), "Restore the original set of measured consumers.")
    for key in event["affected"]:
        prior, current = before[key], after[key]
        row, = prior["objectResults"]
        require(all(prior[k] == current[k] for k in ("objectResults","objectReview","objectWorksheetSha256","objectGap"))
                and prior["objectWorksheetSha256"]
                and [c.get("objectSelector") for c in prior["checks"]] ==
                    [c.get("objectSelector") for c in current["checks"]]
                and any(c["ruleId"] == row["styleId"] and c.get("objectSelector")
                        and c["observed"][change["property"]] == change["from"]
                        and c["expected"][change["property"]] == change["to"] for c in prior["checks"]),
                "The restored objects differ from the original worksheet.")
        approved[key] = dict(change, rowId=row["id"], objectId=row["objectId"],
                             conditionId=row["conditionId"], ruleId=row["styleId"])
    require(complete(worksheet_evidence(original,approved)), "Restore the original measured evidence.")
    return worksheet_evidence(restored,approved)


def recover(root,home,config):
    """Resume only a documented interrupted transaction under the writer lock."""
    pending=[e for e in transaction.history(home) if e['status'] in transaction.ACTIVE]
    if not pending:
        return dict(recovered=0)
    require(len(pending)==1 and config['installation']==verify.hooks.fingerprint()
            and verify.hooks.pref(root,config['file'])['status']=='enabled',
            'Check the installation and active permissions before recovery.')
    event=pending[0]
    original=verify.correction_evidence(home,event['original'])
    saved=verify.read_state(home)
    require(original and original['editId']==event['edit'] and saved.get('pending')
            and saved['pending']['id']==event['edit'],'Recover the original journal first.')

    def recheck(stage):
        _,source,model,issue=verify.snapshot(root,config)
        require(stage=='restored' and source['files']==original['candidate']['hashes'],
                'Preserve concurrent edits and review the source manually.')
        result=verify.run(root,home,config,'manual',recovering=True)
        data=verify.correction_evidence(home,result['runId'])
        require(data and data['editId']==event['edit'],'Unexpected recovery sequence.')
        if not issue and (model or {}).get('measuredStandard'):
            data=restored_worksheet(original,data,event)
        return dict(run=result['runId'],passed=complete(data) and consistent(original['checks'],data['checks'],set()))

    records=transaction.recover(root,home,recheck)
    from verify_reports import dashboard
    dashboard(home)
    require(all(e['status']=='rolledBack' and e['restored'] and e.get('restorationVerified') is True for e in records),
            'Inspect the recovery history and verify again.')
    return dict(recovered=len(records),restored=records[0]['restored'])
