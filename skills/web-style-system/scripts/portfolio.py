"""Optional local portfolio. Explicit refresh writes only to the separate private store."""
import sys
if __name__=='__main__':
    sys.dont_write_bytecode = True

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import json
import re
from importlib.util import module_from_spec, spec_from_file_location
import subprocess

import portfolio_registry as registry
import verify_state as state
from verify_state import local, require
from verify_metrics import safe, INVALID

SUMMARY = 'portfolio.v9.json'
ERRORS = INVALID + (RuntimeError, subprocess.SubprocessError, AttributeError)
def read_result(root, home, check_binding):
    spec = spec_from_file_location('local_result', Path(__file__).with_name('local-result.py'))
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    return reader.current_result(root,home,check_binding=check_binding)


def now():
    return datetime.now(timezone.utc).isoformat()


def public(entry):
    return safe({k:entry[k] for k in ('id','name','checkout','branch','revision','platforms')})


def current(store, entry):
    """Validate the original single-application contract, without changing its CLI."""
    return _read_bound(store,registry.recheck(store,entry))


def _read_bound(store,entry):
    root = Path(entry['root'])
    home = local(root,state.PRIVATE)
    result = read_result(root,home,lambda: registry.recheck(store,entry))
    require(result and result.get('runId'), 'No validated receipt.')
    return result


def coverage(platform, status, counts=None, required=None):
    fresh = 0
    if counts is not None:
        fresh = counts['Match'] + counts['Adjust']
        required = sum(counts.values())
    return dict(platform=platform,status=status,counts=counts,fresh=fresh,required=required)


def finding(app, platform, task, status, evidence, history, severity='medium'):
    key = state.digest([app,platform,task,evidence])
    return dict(id=key,task=task,platform=platform,severity=severity,status=status,
                detail='Review this check in the project dashboard.',history=history,evidence=evidence)


def platform_rows(app, projection):
    rows = []
    for name in app['platforms']:
        cells = [row[name] for row in projection['rows'] if row[name]['status']!='Excluded']
        counts = Counter(status for c in cells for status in c['checks'].values())
        require(set(counts) <= {'Match','Adjust','Unverified'}, 'Unknown platform status.')
        if counts:
            if all(c['availability']!='supported' for c in cells):
                status = 'unsupported'
            elif counts['Match'] or counts['Adjust']:
                status = 'current'
            elif any(c.get('captured') or any(f['message'].startswith('Mapping changed.')
                      for f in c['findings']) for c in cells):
                status = 'stale'
            else:
                status = 'never-verified'
            rows.append(coverage(name,status,dict.fromkeys(('Match','Adjust','Unverified'),0)|dict(counts)))
        else:
            rows.append(coverage(name,'unsupported'))
    for f in projection['findings']:
        if f['platform'] not in app['platforms']:
            continue
        cell = next(r[f['platform']] for r in projection['rows'] if r['id']==f['task'])
        app['findings'].append(finding(app['id'],f['platform'],f['task'],cell['status'],
            f['id'], 'Review scoped platform decisions',f['priority'].lower()))
    return rows


def comparisons(run):
    """Only measured, allowlisted visual values. No markup, CSS URLs or private image bytes."""
    facts = []
    lengths = r'-?(?:[0-9]{1,4}(?:[.][0-9]{1,6})?)(?:px|em|rem|%)?'
    colors = r'#[a-fA-F0-9]{3,8}|rgba?[(][0-9., %/]{5,48}[)]'
    for page in run['pages']:
        for check in page['checks']:
            binding = check.get('binding') or {}
            for key,expected in (check.get('expected') or {}).items():
                if key not in ('font-size','font-weight','line-height','letter-spacing','color','background-color'):
                    continue
                observed = (check.get('observed') or {}).get(key)
                pattern = colors if key.endswith('color') else lengths
                if not all(isinstance(v,str) and re.fullmatch(pattern,v) for v in (expected,observed)):
                    continue
                facts.append(dict(task=page['page'],rule=check['ruleId'],property=key,
                    approved=expected,observed=observed,status=check['outcome'],
                    evidence=run['runId']+' / '+check['id'],decision=binding.get('decision')))
    return facts


def delivery(rows, interrupted=None):
    edits = [r for r in rows if r['eligible']]
    hooks = [r for r in edits if r['observer'] in ('PostToolUse','Stop','watch')]
    return dict(eligible=len(hooks),fresh=sum(bool(r.get('run')) and r.get('origin') in
                ('PostToolUse','Stop','watch') for r in hooks),
                missed=sum(r.get('outcome')=='Missing' for r in hooks),
                duplicateReceipts=sum(r['duplicates'] for r in hooks),
                manual=sum(r.get('origin')=='manual' for r in edits),
                interrupted=interrupted,nativeConfirmed=None)


def journal_metrics(root,home,saved):
    from verify_metrics import records, INVENTORY_GAP
    plan = state.read_plan(root,state.load(local(home,'config.json'))['plan'])
    warnings = set()
    rows = records(home,plan,saved,warnings,dashboard=False)
    require(INVENTORY_GAP not in warnings,'Incomplete edit inventory.')
    count = 0
    for row in rows:
        if not row['eligible'] or row['observer'] not in ('PostToolUse','Stop','watch'):
            continue
        marker = local(home,'interruptions/'+row['id']+'.json')
        if marker.exists():
            require(state.load(marker)['editId']==row['id'], 'Unbound interruption marker.')
            count += 1
    return delivery(rows,count)


def measures(apps):
    active = [a for a in apps if a['status']!='archived']
    def sums(group, keys):
        result = {}
        for key in keys:
            values = [a.get(group,{}).get(key) for a in active]
            result[key] = sum(values) if values and None not in values else None
        return result
    rules = Counter(r['status'] for a in active for r in a.get('rules',[]))
    if rules:
        rules['currently pinned'] = sum(bool(r['pinnedVersions']) for a in active for r in a.get('rules',[]))
    ages = [a.get('decisionAgeDays') for a in active if a.get('decisions')!=0]
    return dict(delivery=sums('delivery',('eligible','fresh','missed','duplicateReceipts',
                                         'manual','interrupted','nativeConfirmed')),
                repairs=sums('repairs',('attempted','verified','failed','rollbacks','interruptions')),
                recurring=total(active,'recurring'),exceptions=total(active,'exceptions'),
                decisionAgeDays=max(ages,default=None) if None not in ages else None,
                adoption=dict(rules) if all(a.get('rules') is not None for a in active) else None)


def project(store, entry, app):
    import correction_policy
    from shared_standards import summary
    root = Path(entry['root'])
    home = local(root,state.PRIVATE)
    result = current(store,entry)
    saved = state.load(local(home,'state.json'))
    import verify
    run = verify.receipt(home,saved['last'])
    require(run and run['runId']==result['runId'] and run['candidate']['revision']==result['revision'],
            'Review changed during validation.')
    policy = correction_policy.current(root,home)
    if policy['mode']!='verify':
        correction_policy.validate(root,home,policy)
    shared = summary(store,entry)
    gov = result.get('governance',{})
    m = gov.get('metrics',{})
    app.update(status='current', verified=run['time'], policy=policy['mode'], source=result['revision'],
               receipt=result['runId'], comparisons=comparisons(run), decisions=m.get('pending'), decisionAgeDays=m.get('oldestDays'),
               recurring=m.get('recurring'), exceptions=len(gov['exceptions']) if 'exceptions' in gov else None,
               rules=shared,shared=', '.join(f"{r['standard']} {r['version']} · {r['status']}" +
               (' · pinned ' + ' / '.join(r['pinnedVersions']) if r['pinnedVersions'] else ' · no shared pin') +
               (' · recheck source' if r['changed'] is not False else '') for r in shared) or 'No recorded adoption')
    corrections = result.get('corrections',{}).get('metrics',{})
    app['repairs'] = {k:corrections.get(k) for k in ('attempted','verified','failed','rollbacks','interruptions')}
    app['delivery'] = journal_metrics(root,home,saved)
    if 'platforms' in result:
        require(result['platforms'],'Unverifiable platform history.')
        app['coverage'] = platform_rows(app,result['platforms'])
    else:
        counts = result['counts']
        if m:
            require(gov['status']=='Current','Incomplete decision history.')
            counts = {k:m[k.lower()] for k in ('Match','Adjust','Unverified')}
        app['coverage'] = [coverage(p,'current',counts) if p=='web' else coverage(p,'never-verified')
                           for p in entry['platforms']]
        for cause in gov.get('causes',[]):
            for view in cause['views']:
                if not view['resolved']:
                    app['findings'].append(finding(entry['id'],'web',view['page'],'Adjust',
                        view['run']+' / '+view['check'],cause['decision']+
                        (' · exception' if view['excepted'] else ' · '+cause['status'])))
        for page in run['pages']:
            for check in page['checks']:
                status = check['outcome']
                if status=='Match' or (status=='Adjust' and m):
                    continue
                app['findings'].append(finding(entry['id'],'web',page['page'],status,
                    run['runId']+' / '+check['id'],'Raw check · '+str(check['ruleId'])))
    app['defects'] = m['open'] if m and not result.get('platforms') else sum(
        row['status']=='Adjust' for row in app['findings'])
    app['next'] = 'Inspect findings' if app['findings'] else 'Review coverage'
    registry.recheck(store,entry)
    require(state.load(local(home,'state.json'))==saved, 'Review changed.')
    return safe(app)


def total(rows, field):
    return None if any(row.get(field) is None for row in rows) else sum(row[field] for row in rows)


def inspect_app(store, entry, prior):
    app = dict(public(entry),verified=prior.get('verified'), observed=prior.get('observed'),
               policy='Unknown', shared='Unknown', findings=[], decisions=None, defects=None)
    status = 'archived' if entry['archived'] else 'unavailable'
    if not entry['archived']:
        try:
            registry.recheck(store,entry)
            app['observed'] = now()
            home = local(Path(entry['root']),state.PRIVATE)
            status = 'never-verified'
            if local(home,'state.json').exists():
                status = 'stale'
                app = project(store,entry,app.copy() | {'findings':[]})
                status = 'current'
        except ERRORS:
            pass
    if status!='current':
        old = {c['platform']:c['required'] for c in prior.get('coverage',[])}
        app.update(status=status,coverage=[coverage(p,status,required=old.get(p)) for p in entry['platforms']],
                   next={'archived':'Restore association','unavailable':'Check checkout identity',
                         'never-verified':'Review setup','stale':'Check source and evidence'}[status])
    app.update(fresh=total(app['coverage'],'fresh'),required=total(app['coverage'],'required'))
    return app


def aggregate(apps):
    active = [a for a in apps if a['status']!='archived']
    return {k:total(active,k) for k in ('fresh','required','defects','decisions')}


def check_snapshot(app):
    def number(value):
        return type(value) is int and value>=0

    invalid = 'Inconsistent observation. Refresh from original evidence.'
    live = app['status']=='current'
    require(app['status'] in ('current','never-verified','stale','archived','unavailable')
            and 'dashboard' not in app and isinstance(app['coverage'],list)
            and [c['platform'] for c in app['coverage']]==app['platforms'],invalid)
    if live:
        require(re.fullmatch('[a-f0-9]{32}',app.get('receipt','')) and
                re.fullmatch('[a-f0-9]{64}',app.get('source','')),invalid)
        for fact in app['comparisons']:
            require(set(fact)=={'task','rule','property','approved','observed','status','evidence','decision'}
                    and fact['evidence'].startswith(app['receipt']+' / ')
                    and fact['status'] in ('Match','Adjust','Unverified')
                    and (fact['decision'] is None or re.fullmatch('[a-f0-9]{64}',fact['decision']))
                    and all(isinstance(fact[k],str) and 0<len(fact[k])<=160
                            for k in ('task','rule','property','approved','observed')),invalid)
        require(app.get('verified') and app.get('source') and app.get('receipt') and app.get('observed'),invalid)
    else:
        require(not app['findings'] and not app.get('receipt') and 'comparisons' not in app,invalid)
    for c in app['coverage']:
        require(c['required'] is None or number(c['required']),invalid)
        if c['counts'] is not None:
            counts = c['counts']
            require(c['status']=='current' or (c['status'] in ('unsupported','stale','never-verified')
                    and c['fresh']==0),invalid)
            require(live and set(counts)=={'Match','Adjust','Unverified'} and
                    all(number(v) for v in counts.values()) and
                    c==coverage(c['platform'],c['status'],counts),invalid)
        else:
            require(c['counts'] is None and c['fresh']==0 and
                    (c['status'] in ('unsupported','never-verified') if live else c['status']==app['status']),invalid)
    for key in ('fresh','required'):
        require(total(app['coverage'],key)==app[key],invalid)
    seen = set()
    for item in app['findings']:
        key = state.digest([app['id'],item['platform'],item['task'],item['evidence']])
        require(key not in seen and key==item['id'] and item['platform'] in app['platforms'],invalid)
        seen.add(key)


def saved(store):
    path = local(store,SUMMARY)
    if not path.exists():
        return {}
    data = state.load(path)
    for app in data['apps']:
        check_snapshot(app)
    require(data.get('bindings')==[state.digest(a) for a in data['apps']], 'Snapshot ownership changed.')
    require(data['schema']=='portfolio/9' and data['totals']==aggregate(data['apps'])
            and data['measures']==measures(data['apps']),
            'Invalid portfolio summary.')
    return safe(data)


def snapshot(store, app_id=None):
    rows = registry.entries(store)
    report = saved(store)
    require(report and report['registry']==state.digest(rows), 'Refresh this portfolio.')
    require([public(a) for a in rows]==[public(a) for a in report['apps']], 'Wrong association.')
    if app_id:
        report['apps'] = [a for a in report['apps'] if a['id']==app_id]
        require(report['apps'], 'Unknown application.')
        report['totals'] = aggregate(report['apps'])
        report['measures'] = measures(report['apps'])
        report['bindings'] = [state.digest(a) for a in report['apps']]
    report['mode'] = 'snapshot'
    return report


def validate(store, app_id=None):
    rows = registry.entries(store)
    selected = [row for row in rows if not app_id or row['id']==app_id]
    require(not app_id or selected, 'Unknown application.')
    try:
        prior = {(a['id'],a['checkout']):a for a in saved(store).get('apps',[])}
    except ERRORS:
        # A broken derived cache must never block inspection of independent original records.
        prior = {}
    apps = [inspect_app(store,row,prior.get((row['id'],row['checkout']),{})) for row in selected]
    require(registry.entries(store)==rows,'Registration changed during review.')
    return safe(dict(schema='portfolio/9',mode='validated',generated=now(),registry=state.digest(rows),
                     bindings=[state.digest(a) for a in apps],apps=apps,totals=aggregate(apps),measures=measures(apps)))


def refresh(store):
    registry.entries(store)
    with state.lock(store,'registry.lock'):
        data = validate(store)
        for app in data['apps']:
            check_snapshot(app)
        state.save(local(store,SUMMARY),data)
        return data


def dashboard(store):
    from portfolio_dashboard import render
    registry.entries(store)
    with state.lock(store,'registry.lock'):
        report = snapshot(store)
        state.atomic(local(store,'portfolio.html'),render(report).encode())
        return dict(file='portfolio.html',generated=report['generated'],mode='snapshot')


def operation():
    # Keep the ordinary single-app path free of command parser and dashboard setup.
    if len(sys.argv)==4 and sys.argv[2]=='open' and not sys.argv[1].startswith('-'):
        store = Path(sys.argv[1]).absolute()
        entry = registry.resolve(store,sys.argv[3])
        result = _read_bound(store,entry)
        print(json.dumps(dict(public(entry),result=result),allow_nan=False))
        return 0
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('store',type=Path)
    actions = parser.add_subparsers(dest='action',required=True)
    add = actions.add_parser('register')
    add.add_argument('root',type=Path)
    add.add_argument('name')
    add.add_argument('platforms',nargs='+')
    add.add_argument('--independent',action='store_true')
    for name in ('list','refresh','dashboard'):
        actions.add_parser(name)
    for name in ('lookup','validate','open','archive','restore','unregister','relink','rename'):
        p = actions.add_parser(name)
        p.add_argument('id',nargs='?' if name in ('lookup','validate') else None)
        if name in ('rename','relink'):
            p.add_argument('value')
    args = parser.parse_args()
    store = args.store.absolute()
    cmd = args.action
    try:
        if cmd=='register':
            output = public(registry.register(store,args.root,args.name,args.platforms,independent=args.independent))
        elif cmd=='list':
            output = [dict(public(e),archived=e['archived']) for e in registry.entries(store)]
        elif cmd in ('lookup','validate'):
            output = (snapshot if cmd=='lookup' else validate)(store,args.id)
        elif cmd in ('refresh','dashboard'):
            output = (refresh if cmd=='refresh' else dashboard)(store)
        elif cmd=='open':
            entry = registry.resolve(store,args.id)
            output = dict(public(entry),result=_read_bound(store,entry))
        else:
            values = [args.value] if cmd in ('rename','relink') else []
            output = public(getattr(registry,cmd)(store,args.id,*values))
        print(json.dumps(output,allow_nan=False))
        return 0
    except ERRORS:
        print(json.dumps(dict(status='Unverified',next='Check registry, project binding and evidence.')))
        return 2


if __name__=='__main__':
    try:
        raise SystemExit(operation())
    except ERRORS:
        print(json.dumps(dict(status='Unverified',next='Check registry, project binding and evidence.')))
        raise SystemExit(2)
