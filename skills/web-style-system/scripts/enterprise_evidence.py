"""Bind policy obligations to existing, independently validated V9 reports."""
import base64
from pathlib import Path
from datetime import datetime

import portfolio
import portfolio_registry as registry
import verify
import verify_images
import verify_state as state
from verify_metrics import safe
from verify_state import local, digest, require


def _match(run, item):
    """Do not infer the outcome of a changed baseline or an ambiguous selector."""
    rows = [(p,c) for p in run['pages'] if p['page']==item['component']
            for c in p['checks'] if c['ruleId']==item['rule']]
    if len(rows)!=1 or rows[0][1].get('expected')!=item['expected']:
        return None
    page,check = rows[0]
    if not check.get('observed') or not set(item['expected'])<=check['observed'].keys():
        return None
    return page,check


def _records(home, run):
    """Use actual prior reports, never the cached portfolio or a foreign journal."""
    earlier = []
    for path in local(home,'results').glob('*.json'):
        entry = state.load(local(home,'results/'+path.name))
        if entry['runId']==run['runId']:
            continue
        prior = verify.history_receipt(home,state.load_snapshot(local(home,'edits/'+path.name)))
        require(prior['runId']==entry['runId'],'Ownership changed.')
        earlier.append(prior)
    return sorted(earlier,key=lambda r:datetime.fromisoformat(r['time']))


def _attach(app, item, home, run, prior, images):
    if item['platform']!='web' or item.get('conflict'):
        return
    start = datetime.fromisoformat(item['at'])
    item['history'] = []
    for old in prior:
        if start <= datetime.fromisoformat(old['time']) < datetime.fromisoformat(run['time']):
            match = _match(old,item)
            if match:
                item['history'].append(dict(at=old['time'],status=match[1]['outcome']))
    match = _match(run,item)
    if not match or datetime.fromisoformat(run['time'])<start:
        return
    page,check = match
    pairs = [p for p in page['comparisons'] if p['check']==check['id']]
    if len(pairs)!=1 or not all(pairs[0].get(k) for k in ('reference','current')):
        return
    pair = pairs[0]
    sheets = check.get('sheetHashes',{})
    if check['outcome']=='Adjust' and sheets and all(sheets.get(k) for k in item['expected']):
        item['cause'] = digest([item['policy'],item['version'],item['rule'],sheets,
                                item['expected'],check['observed']])
    fields = {k:item[k] for k in ('policy','version','component','rule','platform')}
    proof = dict(fields,app=app['id'],checkout=app['checkout'],revision=app['revision'],
                 at=run['time'],status=check['outcome'],current=True,receipt=run['runId'],
                 check=check['id'],reference=pair['reference']['sha256'],actual=pair['current']['sha256'])
    item['evidence'] = dict(proof,id=digest([proof,item['decision']]))
    for fact in app['comparisons']:
        if fact['evidence']==run['runId']+' / '+check['id'] and fact['task']==item['component']:
            item.update(approved=fact['approved'],observed=fact['observed'])
            break
    if images:
        folder = local(home,'runs/'+run['runId'],must_exist=True)
        item['images'] = {k:'data:image/png;base64,'+base64.b64encode(
            verify_images.image(folder,run,pair[key])).decode('ascii')
            for k,key in (('reference','reference'),('actual','current'))}


def _read(store, entry, app, images):
    """V9 validates source, ownership, artifacts, platform history and decisions first."""
    view = portfolio.inspect_app(store,entry,{})
    app['status'] = view['status']
    if view['status']!='current':
        # Missing proof does not erase an explicitly adopted, still-bound scope.
        app['unavailable'] = view['status']=='unavailable' or any(o['conflict'] for o in app['obligations'])
        return
    home = local(Path(entry['root']),state.PRIVATE)
    saved = state.load(local(home,'state.json'))
    run = verify.receipt(home,saved['last'])
    require(run and run['runId']==view['receipt'] and run['candidate']['revision']==view['source'],
            'Review changed during validation.')
    delivery = view['delivery']
    app.update(revision=view['source'],comparisons=view['comparisons'],mode=view['policy'],
               coverage=view['coverage'],automation=dict(eligible=delivery['eligible'],
               receipts=delivery['fresh'],misses=delivery['missed'],duplicates=delivery['duplicateReceipts'],
               repairs=view['repairs']['verified'],recoveries=None))
    prior = _records(home,run)
    for obligation in app['obligations']:
        _attach(app,obligation,home,run,prior,images)
    registry.recheck(store,entry)
    require(state.load(local(home,'state.json'))==saved,'Evidence changed.')


def application(store, entry, decisions, selected=None, images=False):
    policies = decisions.get('policies',[])
    def chosen(p):
        return (p.get('policy',p.get('id')),p['version'])==selected
    app = dict(id=entry['id'],name=entry['name'],checkout=entry['checkout'],revision=entry['revision'],
               platforms=entry['platforms'],decisions=decisions.get('pending',[]),
               exceptions=decisions.get('exceptions',[]),obligations=[],
               invited=any(map(chosen,decisions.get('invited',[]))) if selected else None,
               adopted=any(map(chosen,policies)) if selected else None)
    for policy in policies:
        for page in policy['pages']:
            item = {k:policy[k] for k in ('version','platform','rule','mandatory','severity','role',
                                        'decision','effective','review','expected','remedy','at')}
            item.update(policy=policy['id'],component=page,evidence=None,
                        conflict=policy['binding']!=digest(entry) or policy['platform'] not in entry['platforms'])
            app['obligations'].append(item)
    if entry['archived']:
        app.update(status='archived',unavailable=True)
    elif not policies:
        app.update(status='outside scope')
    else:
        try:
            candidate = dict(app,obligations=[dict(o) for o in app['obligations']])
            _read(store,entry,candidate,images)
            app = candidate
        except portfolio.ERRORS:
            app.update(status='unavailable',unavailable=True)

    return safe(app)
