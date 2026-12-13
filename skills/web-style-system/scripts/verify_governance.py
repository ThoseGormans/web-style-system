"""Project-local governance. Derive work from receipts without changing raw outcomes."""
from collections import Counter
from datetime import datetime, timedelta
import re

from verify_state import context, digest, local


def median(samples):
    """Median of validated, nonempty timing samples without loading statistics on every lookup."""
    ordered=sorted(samples)
    middle=len(ordered)//2
    if len(ordered)%2:
        return ordered[middle]
    return (ordered[middle-1]+ordered[middle])/2


def literal_source(root, paths, check):
    """Corroborate one direct browser declaration with a unique mapped literal."""
    if len(check.get('differences', [])) != 1:
        return None
    prop = check['differences'][0]
    value = check['observed'].get(prop)
    selector = check.get('declarations', {}).get(prop)
    if not selector or not re.fullmatch(r'[.#]?[A-Za-z][\w-]*', selector):
        return None
    if not re.fullmatch(r'\d+(?:\.\d+)?px', value or ''):
        return None
    matches = []
    for path in paths:
        if not path.endswith('.css'):
            continue
        try:
            css = re.sub(r'/\*.*?\*/', '', local(root, path).read_text(errors='replace'), flags=re.S)
        except (OSError,ValueError):
            return None
        for body in re.findall(r'(?:^|})\s*'+re.escape(selector)+r'\s*\{([^{}]*)\}', css):
            if re.search(r'(?:^|;)\s*'+re.escape(prop)+r'\s*:\s*'+re.escape(value)+r'\s*(?:;|$)',body):
                matches.append(path)
    return matches[0] if len(matches)==1 else None


def bind(root, current, registry, page, check):
    rule = registry['rules'].get(page, {}).get(check['ruleId'])
    if rule and rule['status']=='active':
        check['binding'] = dict(version=rule['version'],decision=rule['decision'],
                                source=literal_source(root,current['pages'][page],check),
                                expected=rule['expected'])
    check.pop('declarations',None)


def exception_state(item, now):
    if item.get('revoked') and datetime.fromisoformat(item['revoked']) <= now:
        return 'Revoked'
    end = datetime.fromisoformat(item['expires'])
    if now >= end:
        return 'Expired'
    return 'Expiring' if end-now <= timedelta(days=7) else 'Active'


def exceptions(registry, now):
    for e in registry['exceptions']:
        rule=registry['rules'].get(e['page'],{}).get(e['rule'])
        state=exception_state(e,now)
        if state in ('Active','Expiring') and not (rule and rule['status']=='active' and
                rule['version']==e['version'] and rule['decision']==e['decision'] and
                rule['context']==e['context'] and datetime.fromisoformat(e['at'])<=now):
            state='Inapplicable'
        yield dict(id=e['id'],rule=e['rule'],version=e['version'],pages=[e['page']],
                   expiry=e['expires'],reason=e['reason'],status=state)


def exempt(check, active):
    return bool((check['page'],check['rule']) in active and check['status']=='Adjust'
                and check.get('measured') and check.get('reference') and check.get('current')
                and all(a['status']=='Match' for a in check.get('access',[]))
                and check.get('visual',{}).get('status')!='Unverified')


def describe(values):
    return ', '.join(f'{k} {v}' for k,v in (values or {}).items()) or 'Unverified'


def view(row,check):
    ctx=check['context']
    vp=ctx['viewport']
    return dict(page=check['page'],run=row['run'],check=check['rule'],excepted=False,
                context=f"{vp['width']} × {vp['height']} · {ctx['state']} · {ctx['theme']} · {ctx.get('locale','locale unspecified')}")


def cause_key(c, binding):
    # No corroborating declaration means separate suspects, even with identical symptoms.
    source=binding.get('source')
    return digest([c['rule'],binding['decision'],binding['version'],c['expected'],source or c['page'],
                   c.get('differences') or c['reason'],{k:v for k,v in c['context'].items() if k!='page'}])


def track(history):
    causes={}
    previous={}
    changes=[]
    for row in history:
        if not row.get('origin') or row['duplicates']:
            continue
        changes=[]
        for c in row['checks']:
            binding=c.get('binding')
            if not binding or c['status']=='Unverified' or (c['status']=='Match' and not complete(row,c)):
                continue
            key=(c['page'],c['rule'],digest(c['context']),binding['decision'])
            prior=previous.get(key)
            previous[key]=c
            if prior and prior['observed']!=c['observed']:
                changes.append(describe(prior['observed'])+' → '+describe(c['observed']))
            if c['status']=='Match':
                for item in causes.values():
                    if key in item['outstanding']:
                        item['outstanding'].remove(key)
                        item['resolution'].append(view(row,c))
                        item['last']=row['at']
                        if not item['outstanding']:
                            item['status']='Resolved'
                continue
            cid=cause_key(c,binding)
            source=binding.get('source')
            expected=describe(c['expected'])
            reason='Restore '+expected+' in '+source+'.' if source else c['reason']
            item=causes.setdefault(cid,dict(id=cid,rule=c['rule'],version=binding['version'],
                decision=binding['decision'],expected=expected,source=source or 'Possible cause',
                confirmed=bool(source),first=row['at'],status='New',action=reason,
                property=', '.join(c.get('differences',[])),
                outstanding=set(),evidence={},resolution=[]))
            if item['status']=='Resolved':
                item.update(status='Recurring',evidence={})
            elif item.get('last') and item['lastRun']!=row['run'] and item['status']=='New':
                item['status']='Open'
            item.update(last=row['at'],lastRun=row['run'],actual=describe(c['observed']))
            item['outstanding'].add(key)
            item['evidence'][key]=view(row,c)
    return causes, list(dict.fromkeys(changes))


def complete(row,c):
    # A known, separate unmapped page in a full review has no images.
    missing=sum(2 for x in row['checks'] if not x['rule'] and not x.get('images'))
    return (row['validArtifacts']+missing==row['requiredArtifacts'] and
            bool(c.get('reference') and c.get('current')))


def evaluate(plan, registry, rows, at, revision, warnings):
    now=datetime.fromisoformat(at)
    scopes=list(exceptions(registry,now))
    active={(e['pages'][0],e['rule']) for e in scopes if e['status'] in ('Active','Expiring')}
    history=sorted((r for r in rows if not r.get('reused') and r.get('governanceId')==registry['identity']),
                   key=lambda r:r['sequence'])
    latest={}
    first={}
    gaps=list(warnings)
    unknown=bool(warnings or not history or history[-1]['source']!=revision)
    if unknown:
        gaps.append('Check the current source and decision history before relying on this review.')
    for row in history:
        for c in row['checks']:
            latest[c['page'],c['rule']]=(row,c)
            first.setdefault((c['page'],c['rule']),row['at'])
    causes,changes=track(history)
    counts=Counter()
    queue={}
    covered=set()
    waived=set()
    for page in plan['pages']:
        name=page['id']
        for rid in page['rules'] or [None]:
            key=(name,rid)
            row,c=latest.get(key,({},{}))
            rule=registry['rules'].get(name,{}).get(rid,{})
            state=rule.get('status','missing')
            binding=c.get('binding',{})
            valid=(state=='active' and row.get('origin') and not row['duplicates'] and
                   c.get('context')==context(plan,page) and binding.get('decision')==rule['decision']
                   and binding.get('version')==rule['version'] and c.get('expected')==rule['expected'])
            if rid and state!='active':
                qid=digest([rid,state])
                q=queue.setdefault(qid,dict(id=qid,rule=rid,reason=f'{rid} · {state} decision',pages=[],views=[],
                      first=first.get(key,at),expected='One scoped approval',actual=state,
                      action='Review the applicable rule and scope.',deferred=False,
                      choices=['Restore standard','Propose a variant','Defer']))
                q['pages'].append(name)
                q['first']=min(q['first'],first.get(key,at))
                if c.get('context') and row.get('run'):
                    q['views'].append(view(row,c))
            if rid and (not valid or not complete(row,c)):
                unknown=True
            status=c['status'] if valid else 'Unverified'
            counts[status]+=1
            if status=='Unverified' or not c.get('reference'):
                gaps.append(f"{name} · {rid or 'no rule'} · "+(c.get('reason','Missing evidence') if valid else 'Unverified'))
            elif c.get('measured'):
                covered.add(key)
            if valid and complete(row,c) and exempt(c,active):
                waived.add(key)
    for q in queue.values():
        scope=digest({page:registry['rules'][page][q['rule']] for page in q['pages']})
        choice=next((d for d in reversed(registry['deferred'])
                     if d['rule']==q['rule'] and d['scope']==scope),None)
        q['deferred']=bool(choice and (not choice.get('due') or now<datetime.fromisoformat(choice['due'])))
    impacted=set()
    active_causes=active_views=0
    for item in causes.values():
        outstanding=item.pop('outstanding')
        evidence=item.pop('evidence')
        item['views']=[]
        todo=0
        for key,v in evidence.items():
            v['resolved']=key not in outstanding
            v['excepted']=key[:2] in waived and latest[key[:2]][0]['run']==v['run'] and not unknown
            item['views'].append(v)
            if not v['resolved'] and not v['excepted']:
                impacted.add(v['page'])
                todo+=1
        active_causes+=int(todo>0)
        active_views+=todo
    states=Counter(c['status'] for c in causes.values())
    pending=[q for q in queue.values() if not q['deferred']]
    eligible=[r for r in rows if r['eligible']]
    durations=[r['internal'] for r in history if r.get('internal') is not None]
    outcome=history[-1]['outcome'] if history and history[-1]['source']==revision else 'Unknown'
    metrics=dict(required=sum(counts.values()),evaluated=len(covered),match=counts['Match'],adjust=counts['Adjust'],
        unverified=counts['Unverified'],activeCauses=active_causes,activeViews=active_views,affectedPages=len(impacted),
        pending=len(pending),oldestDays=max(((now-datetime.fromisoformat(q['first'])).days for q in pending),default=None),
        duplicates=len(queue)-len({q['id'] for q in queue.values()}),
        reusedDecisions=len({latest[k][1]['binding']['decision'] for k in covered}),new=states['New'],
        open=len(causes)-states['Resolved'],resolved=states['Resolved'],recurring=states['Recurring'],
        eligible=len(eligible),fresh=sum(bool(r.get('run')) for r in eligible),
        reuse=sum(bool(r.get('reused')) for r in rows),missed=sum(r['outcome']=='Missing' for r in eligible),
        duplicateReceipts=sum(r['duplicates'] for r in eligible),reviewCount=len(durations),
        reviewMs=median(durations) if durations else None,lookupMs=None,lookupCount=0,overheadPercent=None)
    return dict(schema='governance/5',status='Unknown' if unknown else 'Current',time=at,revision=revision,
        outcome='Verified for the recorded scope' if outcome=='Verified' else outcome,metrics=metrics,
        causes=list(causes.values()),owner=list(queue.values()),exceptions=scopes,gaps=list(dict.fromkeys(gaps)),
        change=' · '.join(changes) or ('No measured change' if len(history)>1 else 'No comparable review'))


def receipt_summary(data,registry):
    actions=[]
    for c in data['checks']:
        if c['outcome']!='Adjust':
            continue
        source=c.get('binding',{}).get('source')
        message=('Restore '+describe(c['expected'])+' in '+source+'.' if source else c['reason'])
        if message not in actions:
            actions.append(message)
    return dict(schema='governance/5',identity=registry['identity'],head=registry['head'],
                actions=actions,exceptions=list(exceptions(registry,datetime.fromisoformat(data['time']))))


def timings(home, rows, identity, revision):
    """Optional independent benchmark observations. Never feed verification."""
    from verify_metrics import INVALID, valid_number
    from verify_state import load
    try:
        data=load(local(home,'performance.v5.json'))
        if (data['schema']!='performance/5' or data['base']!='1f3801c'
                or data['revision']!=revision or data['identity']!=identity
                or not data['engine'] or not data['conditions']):
            return {}
        full={(r['run'],r['source']):r['internal'] for r in rows
              if r.get('full') and not r.get('reused') and not r['duplicates']
              and r.get('governanceId')==identity and r['engine']==data['engine']
              and r['conditions']==data['conditions']}
        pairs=data['pairs']
        n=len(pairs)
        if n<5 or any(len({p[k] for p in pairs if isinstance(p[k],str) and p[k]})!=n
                      for k in ('run','baseline')):
            return {}
        if not any(p['source']==revision for p in pairs):
            return {}
        current,base,lookup=zip(*[(full[p['run'],p['source']],p['v4Ms'],p['lookupMs']) for p in pairs])
        if not all(valid_number(v) and v>0 for v in current+base+lookup):
            return {}
        ratio=median(current)/median(base)
        if not valid_number(ratio*100):
            return {}
        return dict(lookupMs=median(lookup),lookupCount=n,pairedCount=n,overheadPercent=round(100*(ratio-1),2))
    except INVALID:
        return {}


def project(root,home,config,plan,saved,rows,warnings,snapshot=None):
    import verify
    from verify_hooks import now
    from verify_metrics import safe
    from verify_state import load
    at=now()
    _,current,model,problem=snapshot or verify.snapshot(root,config)
    registry=(model or {}).get('governance')
    if problem or not registry or saved['source']!=current or saved.get('pending'):
        return dict(schema='governance/5',status='Unknown',time=at,revision=digest(current),
                    gaps=['Recheck the current source, decisions and approval.'])
    revision=digest(current)
    result=evaluate(plan,registry,rows,at,revision,[*warnings,*current['gaps']])
    result['metrics'].update(timings(home,rows,registry['identity'],revision))
    if (load(local(home,'config.json'))!=config or load(local(home,'state.json'))!=saved
            or load(local(home,'decisions.v5.json'))['head']!=registry['head']):
        return dict(schema='governance/5',status='Unknown',time=at,gaps=['Concurrent update. Refresh.'])
    return safe(result)
