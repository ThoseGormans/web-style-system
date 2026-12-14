"""V7 projection over validated measurements. No writer or model access."""
from datetime import datetime
from verify_metrics import safe
from verify_state import digest, require

RANK = ('blocker','high','medium','low')
CHOICES = {'Approve proposal':'Approved', 'Revise':'Revise', 'Keep current design':'Kept',
           'Defer':'Deferred', 'Withdraw':'Withdrawn'}
FIELDS = ('id','page','component','task','role','state','viewport','kind')


def comparison(view):
    before, after = view['metrics'], view.get('proposalMetrics')
    if not after or not view.get('proposed'):
        return None
    if view['kind']=='steps' and before['completed'] and after['completed'] and all(
            before[k]==after[k] for k in ('required','protectedMask')):
        return {label:[before[key],after[key]] for label,key in
                [('actions','actions'),('errors','errors'),('recovery','recoveries')]}
    if view['kind']=='fit' and after['ordered'] and after['clear'] and all(
            before[k]==after[k] for k in ('firstText','secondText','fontA','fontB','gap','available','rtl')):
        return {'lines':[before['lines'],after['lines']]}
    return None


def build(required, views, revision, timestamp, *, fixture, analyze, previous=None, decisions=(),
          assessments=(), gaps=(), evaluation=None, safety=None, prevention=(), trials=(), repeats=None, run=None):
    """Only a fully remeasured scope can close a prior cause."""
    manifest = {r['id']:r for r in required}
    require(len(manifest)==len(required), 'Duplicate view ID.')
    domain = digest([fixture, sorted((r['id'],digest(r)) for r in required)])
    same = previous and previous.get('domain')==domain
    prior = previous if same else {}
    missing = list(gaps)
    complete, seen, causes = set(), set(), {}
    for v in views:
        key = v['id']
        require(key not in seen and key in manifest, 'Unknown or duplicate observation.')
        seen.add(key)
        base = manifest[key]
        require(all(v[k]==base[k] for k in FIELDS), 'Mismatched view conditions.')
        if not v.get('evidence') or not v.get('metrics'):
            continue
        try:
            observations = analyze(v)
        except (KeyError,ValueError,TypeError,ArithmeticError):
            continue
        complete.add(key)
        for obs in observations:
            require(obs['priority'] in RANK and obs['protect'] and obs['verify'], 'Incomplete recommendation.')
            code = obs['code']
            # Shared attribution requires an explicit, mapped common source.
            cause = base.get('cause') or key
            identity = 'U-'+digest([cause,code,v['kind'],v['task'],v['role'],v.get('variant')])[:16]
            details = {k:v[k] for k in FIELDS}
            details.update({k:v.get(k) for k in ('reference','evidence','proposed')})
            details.update(measurement=obs['measurement'],style=v.get('style','Unverified'),
                           comparison=comparison(v))
            finding = causes.setdefault(identity,dict(
                **{k:obs[k] for k in ('code','priority','observation','measurement','recommendation',
                                      'confidence','impact','protect','tradeoff','verify')},
                **{k:v[k] for k in FIELDS if k!='id'},
                id=identity,revision=revision,rule=base.get('rule') or obs.get('rule') or 'No recorded standard',
                style=details['style'],views=[],comparison=details['comparison'],assessment='Unverified',
                decision='Pending',ownerResponse='',reused=False,nextAction='Review evidence with the owner.'))
            finding['views'].append(details)
            if RANK.index(obs['priority']) < RANK.index(finding['priority']):
                finding['priority']=obs['priority']
            if details['style']=='Adjust' or (details['style']=='Unverified' and finding['style']=='Match'):
                finding['style']=details['style']
    for key in sorted(manifest.keys()-complete):
        missing.append(key+' · Unverified task view or missing capture')
    last = {f['id']:f for f in prior.get('findings',[])}
    for fid,f in causes.items():
        f['views'].sort(key=lambda x:x['id'])
        f['scope']=digest([domain,fid,f['rule'],f['recommendation'],
                           [[v['id'],v['measurement'],v['style'],v['reference'],v['evidence'],v['proposed']] for v in f['views']]])
        earlier = last.get(fid)
        f['outcome']='New' if not earlier else 'Recurring' if earlier['outcome']=='Resolved' else 'Unresolved'
        if earlier and previous['revision']==revision and earlier['scope']==f['scope']:
            f['outcome']=earlier['outcome']
        for assessment in reversed(assessments):
            if (assessment['id'],assessment['scope'],assessment['revision'])==(fid,f['scope'],revision):
                f['assessment']=assessment['text']
                break
        for decision in reversed(decisions):
            if decision['id']!=fid or decision['scope']!=f['scope']:
                continue
            expiry = decision.get('expiry')
            state = CHOICES[decision['choice']]
            if expiry and datetime.fromisoformat(expiry)<=datetime.fromisoformat(timestamp):
                state='Expired'
            valid = state not in ('Withdrawn','Expired')
            f.update(decision=state,ownerResponse=decision['response'],expiry=expiry,
                     reused=valid and (decision['revision']!=revision or
                                       bool(decision.get('run') and run and decision['run']!=run)),
                     nextAction=('Review the changed decision.' if not valid else
                                 'Separate implementation permission required.' if state=='Approved' else
                                 'Revise the proposal.' if state=='Revise' else 'Preserve the owner decision.'))
            break
    for fid,f in last.items():
        if fid in causes:
            continue
        # Every mapped consumer of this cause needs current evidence. Other tasks
        # remain in the coverage denominator without blocking this resolution.
        members={manifest[v['id']].get('cause') or v['id'] for v in f['views']}
        affected={k for k,r in manifest.items() if (r.get('cause') or k) in members}
        resolved = f['outcome']=='Resolved' or affected <= complete
        causes[fid] = dict(f,historical=True,outcome='Resolved' if resolved else 'Unresolved',
                           nextAction='Retain historical evidence.' if resolved else 'Unverified. Recapture the affected views.')
    findings = sorted(causes.values(),key=lambda f:(f['outcome']=='Resolved',RANK.index(f['priority']),f['id']))
    report = dict(schema='usability/1',domain=domain,revision=revision,fixture=fixture,required=len(required),
                  period=dict(start=timestamp[:10],end=timestamp[:10],samples=len(complete)),
                  prior={k:prior[k] for k in ('period','metrics')} if prior and prior['revision']!=revision else prior.get('prior'),
                  comparable=bool(same),scope=f'{len(required)} required task views',findings=findings,
                  gaps=missing,inventory=[{**{k:r[k] for k in FIELDS},'reviewed':key in complete}
                                         for key,r in manifest.items()])
    from usability_metrics import metrics
    report['metrics']=metrics(report,evaluation,safety,trials,prevention,repeats)
    return safe(report)
