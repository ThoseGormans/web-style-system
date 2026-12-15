"""Read-only governance projection of validated, selected V9 evidence and V10 decisions.

The caller authenticates journal continuity and resolves evidence from the selected
checkout. This module never reads files, authorizes writes or authenticates actors.
"""
from copy import deepcopy
from datetime import datetime, timedelta

FIELDS = ('platform', 'policy', 'version', 'component', 'rule')
AUTOMATION = ('eligible', 'receipts', 'misses', 'duplicates', 'recoveries', 'repairs')


def _utc(value):
    if not isinstance(value, str) or 'T' not in value:
        raise ValueError('Expected a UTC timestamp.')
    at = datetime.fromisoformat(value)
    if at.utcoffset() != timedelta(0):
        raise ValueError('Expected UTC.')
    return at


def _ratio(n, d):
    rate = 'Unknown' if None in (n, d) else round(n * 100 / d, 2) if d else 'N/A'
    return dict(numerator=n, denominator=d, rate=rate)


def _evidence(app, item, now):
    if item.get('supported',True) is not True or item.get('requirements',['receipt'])!=['receipt']:
        return False
    evidence = item.get('evidence')
    if not evidence or evidence.get('current') is not True or app.get('unavailable'):
        return False
    if not evidence.get('id') or not item.get('decision') or item.get('conflict'):
        return False
    if item['platform'] != 'web' and evidence.get('native') is not True:
        return False
    scope = dict(app=app['id'], checkout=app.get('checkout'), revision=app.get('revision'),
                 **{k:item[k] for k in FIELDS})
    if not all(v and evidence.get(k)==v for k,v in scope.items()):
        return False
    try:
        observed = _utc(evidence.get('at'))
        return observed <= now and all(_utc(item[k]) <= observed for k in ('effective','at') if k in item)
    except ValueError:
        return False


def _matches(app, item, waiver):
    return (item['rule']=='TABLE-01' and not item.get('accessibility')
            and all(waiver.get(k)==item[k] for k in ('platform','policy','version','rule'))
            and waiver.get('adoption')==item['decision'] and waiver.get('app')==app['id'] and waiver.get('condition')==item['component']
            and waiver.get('evidence')==item['evidence']['id']
            and all(isinstance(waiver.get(k),str) and waiver[k].strip()
                    for k in ('reason','risk','mitigation','decision')))


def _history(item, now):
    prior = item.get('history', [])
    failed = resolved = False
    since = None
    for record in prior:
        if record['status']=='Adjust':
            failed = True
            since = since or record['at']
        elif record['status']=='Match':
            resolved |= failed
            since = None
    current = item['raw']
    item['resolved'] = current=='Match' and bool(since)
    item['recurring'] = current=='Adjust' and resolved
    item['ageDays'] = (now-_utc(since or item['evidence']['at'])).days if current=='Adjust' else None


def _application(app, now):
    items = app['obligations']
    pending = app.setdefault('decisions',[])
    waivers = app.setdefault('exceptions',[])
    for waiver in waivers:
        state = waiver.get('status')
        waiver['state'] = ('revoked' if state=='revoked' else 'expired'
                           if state=='expired' or now>=_utc(waiver['expiry']) else 'invalid')
    seen = set()
    for item in items:
        key = tuple(item[k] for k in FIELDS)
        if key in seen or type(item['mandatory']) is not bool:
            raise ValueError('Duplicate or ambiguous obligation.')
        seen.add(key)
        valid = _evidence(app,item,now)
        status = item['evidence'].get('status') if valid else None
        item['raw'] = status if status in ('Match','Adjust') else 'Unverified'
        if not valid:
            item['evidence'] = None
        failed = item['mandatory'] and item['raw']=='Adjust'
        eligible = [w for w in waivers if failed and w.get('status')=='active'
                    and w['state']=='invalid' and _matches(app,item,w)]
        item['excepted'] = len(eligible)==1
        item['exception'] = eligible[0] if item['excepted'] else None
        if item['excepted']:
            eligible[0]['state'] = 'active'
        item['blocked'] = failed and not item['excepted']
        _history(item,now)
    c = app['counts'] = dict(
        failures=sum(o['mandatory'] and o['raw']=='Adjust' for o in items),
        blockers=sum(o['blocked'] for o in items),
        gaps=sum(o['raw']=='Unverified' for o in items),
        pending=len(pending), exceptions=sum(o['excepted'] for o in items),
        advisories=sum(not o['mandatory'] and o['raw']=='Adjust' for o in items))
    unknown = bool(app.get('unavailable') or app.get('incomplete'))
    if c['blockers']:
        result = 'Blocked'
    elif unknown or c['gaps']:
        result = 'Incomplete'
    elif not items:
        result = 'Outside scope'
    elif pending:
        result = 'Decision pending'
    elif c['exceptions']:
        result = 'Meets policy with exceptions'
    else:
        result = 'Meets policy'
    app['outcome'] = result
    previous = app.get('previousOutcome')
    app['change'] = ('Unknown' if not previous else 'Unchanged' if previous==result
                     else previous+' to '+result)
    return unknown

def _total(apps,key):
    values = [(a.get('automation') or {}).get(key) for a in apps]
    return sum(values) if values and all(type(v) is int and v>=0 for v in values) else None


def _median(apps, key=None):
    samples = []
    for a in apps:
        values = ((a.get('timings') or {}).get(key) if key else a.get('decisionDurationsMs'))
        if values is None:
            return None
        samples.extend(values)
    if not samples:
        return 'N/A'
    samples.sort()
    mid = len(samples)//2
    return samples[mid] if len(samples)%2 else (samples[mid-1]+samples[mid])/2


def _causes(apps):
    groups = {}
    for a in apps:
        for o in a['obligations']:
            if o.get('cause') and o['raw']=='Adjust':
                groups.setdefault((o['rule'],o['cause']),[]).append(a['id'])
    return [dict(rule=rule,applications=len(set(ids)),obligations=len(ids))
            for (rule,_),ids in sorted(groups.items()) if len(set(ids))>1]


def evaluate(apps, now):
    """Evaluate a complete selected scope as of a UTC timestamp, without changing inputs."""
    instant = _utc(now)
    apps = deepcopy(apps)
    if len({a['id'] for a in apps}) != len(apps):
        raise ValueError('Repeated application.')
    unknown = False
    for a in apps:
        unknown |= _application(a,instant)
    items = [o for a in apps for o in a['obligations']]
    mandatory = [o for o in items if o['mandatory']]
    measured = [o for o in items if o['raw']!='Unverified']
    invited = [a for a in apps if a.get('invited') is True]
    known = all(type(a.get('invited')) is bool for a in apps)
    adopted = all(type(a.get('adopted')) is bool for a in invited)
    decisions = [d for a in apps for d in a['decisions']]
    exceptions = [e for a in apps for e in a['exceptions']]
    blocked = [o for o in items if o['blocked']]
    timings = sorted({k for a in apps for k in (a.get('timings') or {})})
    kpis = dict(
        adoption=_ratio(sum(a['adopted'] for a in invited) if known and adopted else None,
                        len(invited) if known else None),
        coverage=_ratio(sum(o['mandatory'] for o in measured),None if unknown else len(mandatory)),
        conformance=_ratio(sum(o['raw']=='Match' for o in measured),len(measured)),
        traceability=_ratio(len(measured),None if unknown else len(items)),
        sharedCauses=_causes(apps),
        blockerApps=sum(a['counts']['blockers']>0 for a in apps),
        recurring=sum(o['recurring'] for o in blocked),
        oldestDays=max((o['ageDays'] for o in blocked),default=None),
        overdue=sum(_utc(d['due'])<instant for d in decisions if d.get('due')),
        medianDecisionMs=_median(apps),
        expiring=sum(e['state']=='active' and _utc(e['expiry'])<=instant+timedelta(days=7)
                     for e in exceptions),
        expired=sum(e['state']=='expired' for e in exceptions),
        revoked=sum(e['state']=='revoked' for e in exceptions),
        renewed=sum(e.get('renewals',0)>1 for e in exceptions),
        automation={k:_total(apps,k) for k in AUTOMATION},
        timings={k:_median(apps,k) for k in timings})
    for key in ('failures','blockers','pending','gaps','advisories','exceptions'):
        kpis[key] = sum(a['counts'][key] for a in apps)
    return dict(generated=now, apps=apps, kpis=kpis)
