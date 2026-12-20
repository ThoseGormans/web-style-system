"""Opt-in correction coordinator. Every trial keeps the original measured ledger."""
from datetime import datetime, timezone
from hashlib import sha256

from correction_checks import consistent, complete

import correction_policy as policy
import correction_transaction as transaction
import verify
import verify_governance as governance
from correction_source import patch, sheet_hashes
from verify_state import digest, require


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


def proposal(root,current,model,data,permission,key,targets):
    selector,prop=key
    require(selector and prop,'Identify a unique measured source declaration.')
    require(complete(data),'Complete every required evidence check first.')
    require(not current['gaps'] and not data['summary']['coverageGaps'] and not current['differentIndex'],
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
    tokens={specs[c['ruleId']].get('correctionTokens',{}).get(prop) for _,c in targets}
    require(len(tokens)==1,'Conflicting token choices.')
    after=patch(before,selector,prop,observed,expected,tokens.pop())
    return name,before,after,[dict(property=prop,**{'from':observed,'to':expected})]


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
            name,before,after,changes=proposal(root,current,model,data,permission,key,targets)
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
            passed=(mapped and complete(fresh) and consistent(data['checks'],fresh['checks'],fixed)
                    and not fresh['summary']['coverageGaps'] and not fresh['summary']['fitConcerns']
                    and verify.correction_evidence(home,data['runId'])==data
                    and not any((p,c['ruleId']) in active for p,c in targets)
                    and (stage=='restored' or verify.hooks.pref(root,config['file'])['status']=='enabled'))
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
        require(stage=='restored' and verify.snapshot(root,config)[1]['files']==original['candidate']['hashes'],
                'Preserve concurrent edits and review the source manually.')
        result=verify.run(root,home,config,'manual',recovering=True)
        data=verify.correction_evidence(home,result['runId'])
        require(data and data['editId']==event['edit'],'Unexpected recovery sequence.')
        return dict(run=result['runId'],passed=complete(data) and consistent(original['checks'],data['checks'],set()))

    records=transaction.recover(root,home,recheck)
    from verify_reports import dashboard
    dashboard(home)
    require(all(e['status']=='rolledBack' and e['restored'] and e.get('restorationVerified') is True for e in records),
            'Inspect the recovery history and verify again.')
    return dict(recovered=len(records),restored=records[0]['restored'])
