"""Optional local review catalog. Existing V9 and V5 records remain authoritative."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

import portfolio_registry as registry
from enterprise_authority import fixture, require_role, PERMISSIONS
from verify_metrics import safe
from verify_state import local, require, digest, save, load_snapshot, state_bytes, lock, read_json

FILE = 'enterprise.v10.json'
ERROR = 'Invalid enterprise journal. Preserve and inspect the last complete backup.'
REF = {'policy','version'}
SCOPE = REF | {'app'}
FIELDS = {'id','version','rule','platform','pages','mandatory','severity','role','remedy','purpose',
          'effective','review','dependencies','evidence','invited','reason','expected'}
ACTIONS = {
    'draft':FIELDS,'review':REF,'approve':REF,'reject':REF|{'reason'},
    'adopt':SCOPE,'defer':SCOPE|{'reason'},'withdraw':SCOPE|{'reason'},'rollback':SCOPE|{'reason'},
    'exception':SCOPE|{'condition','evidence','expiry','risk','mitigation','reason'},
    'revoke':SCOPE|{'target','reason'},'expire':SCOPE|{'target'},
    'evaluate':SCOPE|{'evidence','scope','outcome'}
}


def utc(value=None):
    if value is None:
        value = datetime.now(timezone.utc)
    if isinstance(value,str):
        value = datetime.fromisoformat(value)
    require(isinstance(value,datetime) and value.tzinfo is not None and value.utcoffset().total_seconds()==0,
            'Use UTC timestamps.')
    return value.isoformat(timespec='microseconds').replace('+00:00','Z')


def _path(store):
    return local(registry._path(store),FILE)


def _read(store):
    return _read_with_bytes(store)[0]


def _read_with_bytes(store):
    path = _path(store)
    if not path.exists():
        return None, None
    doc, raw = load_snapshot(path)
    require(isinstance(doc,dict) and doc.get('schema')=='enterprise/10' and
            all(type(doc.get(k)) is bool for k in ('enabled','simulated','independent'))
            and isinstance(doc.get('events'),list),ERROR)
    last = ''
    for event in doc['events']:
        require(isinstance(event,dict) and event.get('previous')==last and
                event.get('id')==digest({k:v for k,v in event.items() if k!='id'}) and
                event.get('action') in ACTIONS and doc['simulated'] and
                event.get('actor',{}).get('simulated') is True, ERROR)
        last = event['id']
    return doc, raw


def enable(store, *, fictional=False, independent=True):
    require(type(fictional) is bool and type(independent) is bool,ERROR)
    path = _path(store)
    with lock(path.parent,'registry.lock'):
        doc = _read(store) or dict(schema='enterprise/10',events=[],simulated=fictional,independent=independent)
        require(doc['simulated']==fictional and doc['independent']==independent,
                'Simulation mode and separation of duties are immutable.')
        save(path,dict(doc,enabled=True))


def disable(store):
    path = _path(store)
    with lock(path.parent,'registry.lock'):
        doc = _read(store)
        if doc:
            save(path,dict(doc,enabled=False))


def _id(value):
    return isinstance(value,str) and re.fullmatch(r'[a-zA-Z0-9_][a-zA-Z0-9._-]{0,95}',value)


def _payload(action,p):
    require(action in ACTIONS and isinstance(p,dict) and ACTIONS[action]<=set(p)
            and set(p)<=ACTIONS[action]|({'variants'} if action=='draft' else {'outcome'} if action=='evaluate' else set()),
            'Select the exact operation fields.')
    safe(p)
    for key in set(p)-{'pages','mandatory','expected','invited','dependencies','variants','evidence'}:
        require(isinstance(p[key],str) and 0<len(p[key].strip())<=300 and p[key].isprintable(),
                'Use public labels and short reasons.')
    if 'outcome' in p:
        require(p['outcome'] in ('Blocked','Incomplete','Decision pending','Meets policy with exceptions',
                                 'Meets policy','Outside scope'),'Unknown evaluation outcome.')
    if action!='draft':
        require('evidence' not in p or _id(p['evidence']), 'Select an exact evidence identifier.')
        return
    for key in ('pages','invited','dependencies','evidence'):
        values = p[key]
        require(isinstance(values,list) and (values or key=='dependencies')
                and all(_id(x) for x in values) and len(values)==len(set(values)), 'Invalid policy list.')
    require(all(_id(p[k]) for k in ('id','rule','version')) and type(p['mandatory']) is bool
            and p['platform'] in ('web','ios','android') and p['role'] in PERMISSIONS
            and p['severity'] in ('low','medium','high','critical')
            and p['id'] not in p['dependencies'] and p['evidence']==['receipt']
            and utc(p['effective'])<utc(p['review']), 'Unsupported policy requirement or schedule.')
    variants = p.get('variants',{})
    require(isinstance(variants,dict) and set(variants)<=set(p['invited']), 'Uninvited variant.')
    for mapping in [p['expected'],*variants.values()]:
        require(isinstance(mapping,dict) and mapping and all(_id(k) and isinstance(v,str)
                and v.strip() and v.isprintable() and len(v)<=160 for k,v in mapping.items()),
                'Use explicit property values.')
        require(mapping.keys()==p['expected'].keys(),'Variants cannot remove required properties.')


def _summary(doc,now):
    catalog,apps,stack,exceptions = {},{},{},{}
    for e in doc['events']:
        a,p = e['action'],e['payload']
        name,version = p.get('policy',p.get('id')),p['version']
        key = (name,version)
        if a=='draft':
            catalog[key] = dict(policy=p,state=a,author=e['actor']['alias'],draft=e['id'],bindings=e['bindings'],votes={})
            for app in p['invited']:
                apps.setdefault(app,dict(invited=[],policies=[],pending=[],exceptions=[]))
            continue
        item = catalog[key]
        rule = item['policy']
        if a in ('review','approve','reject'):
            item.update(state=a,reviewer=e['actor']['alias'])
            continue
        app = p['app']
        if a in ('adopt','defer','withdraw','rollback'):
            item['votes'][app] = a
        if a in ('adopt','withdraw','rollback'):
            history = stack.setdefault((app,name),[])
            if a=='withdraw':
                history.clear()
            elif a=='rollback':
                history.pop()
                history[-1].update(at=e['at'],decision=e['id'],binding=e['binding'])
            else:
                history.append(dict(rule,decision=e['id'],binding=e['binding'],
                                    at=max(e['at'],utc(rule['effective'])),
                                    expected=rule.get('variants',{}).get(app,rule['expected'])))
        if a=='exception':
            exceptions[e['id']] = dict(p,decision=e['id'],rule=rule['rule'],platform=rule['platform'],
                                       adoption=e['adoption'],status='active' if now<utc(p['expiry']) else 'expired')
        if a in ('revoke','expire'):
            exceptions[p['target']]['status'] = 'revoked' if a=='revoke' else 'expired'
    for (app,name),history in stack.items():
        current = next((r for r in reversed(history) if r['at']<=now),None)
        if current:
            apps[app]['policies'].append(current)
            bindings = {r['binding'] for r in apps[app]['policies']}
            apps[app]['binding'] = current['binding'] if len(bindings)==1 else None
    grants = {}
    for x in exceptions.values():
        key = (x['app'],x['adoption'],x['condition'],x['evidence'])
        x['renewals'] = grants.get(key,0)
        grants[key] = x['renewals']+1
        apps[x['app']]['exceptions'].append(x)
    for (name,version),item in catalog.items():
        rule = item['policy']
        for app in rule['invited']:
            target = apps[app]
            if item['state']=='approve':
                target['invited'].append(dict(policy=name,version=version))
            if item['state']=='reject' or item['votes'].get(app) in ('adopt','withdraw','rollback'):
                continue
            reason = {'draft':'review','review':'approve','approve':'adopt'}[item['state']]
            target['pending'].append(dict(policy=name,version=version,role='reviewer' if reason=='review' else 'owner',
                                          due=rule['review'],reason=item['votes'].get(app,reason)))
    return catalog,apps,stack


def snapshot(store, now=None):
    return snapshot_with_bytes(store, now)[0]


def confirm_snapshot(store, raw):
    """Confirm the same validated journal within one evaluation, even on timestamp reuse."""
    path = _path(store)
    require(path.exists() and state_bytes(path) == raw, 'Policy changed during evaluation.')


def snapshot_with_bytes(store, now):
    doc, raw = _read_with_bytes(store)
    if not doc or not doc['enabled']:
        return dict(enabled=False,simulated=False,events=[],apps={}), raw
    now = utc(now)
    require(not doc['events'] or now>=doc['events'][-1]['at'], 'Clock precedes recorded history.')
    return dict(enabled=True,simulated=doc['simulated'],events=doc['events'],apps=_summary(doc,now)[1]), raw


def _preflight(store,doc,action,p,now):
    _payload(action,p)
    catalog,apps,stack = _summary(doc,now)
    name,version = p.get('policy',p.get('id')),p['version']
    item = catalog.get((name,version))
    previous,adoption = None,None
    if action=='draft':
        require(item is None, 'Use a new immutable policy version.')
        rule = p
        previous = next((v['policy'] for (k,_),v in reversed(catalog.items()) if k==name),None)
        require(all(any(k==d and v['state']=='approve' for (k,_),v in catalog.items())
                    for d in p['dependencies']), 'Missing approved dependency.')
    else:
        require(item, 'Unknown policy version.')
        rule = item['policy']
        allowed = {'review':('draft',),'reject':('draft','review'),'approve':('review',)}
        require(item['state'] in allowed.get(action,('approve',)), 'Required review or approval missing.')
    scope = [p['app']] if 'app' in p else rule['invited']
    require(set(scope)<=set(rule['invited']),'Application outside invitation.')
    bindings = {}
    affected = []
    for app in scope:
        entry = registry.resolve(store,app)
        require(rule['platform'] in entry['platforms'], 'Unsupported application platform.')
        bindings[app] = digest(entry)
        if action in ('review','approve','adopt'):
            require(item['bindings'][app]==bindings[app], 'Checkout changed. Propose a new version.')
        view = apps.get(app,dict(policies=[],exceptions=[]))
        active = next((r for r in view['policies'] if r['id']==name),None)
        history = stack.get((app,name),[])
        proposal = rule
        if 'app' in p:
            previous = active
            if action in ('adopt','defer'):
                require(app not in item['votes'] or item['votes'][app]=='defer', 'Already decided.')
                require(not history or active==history[-1], 'Resolve scheduled adoption first.')
                require(now<utc(rule['review']), 'Review expired. Publish a new version.')
                if active:
                    require(not active['mandatory'] or rule['mandatory'], 'Cannot silently downgrade a mandate.')
            else:
                require(active and active['version']==version and active['binding']==bindings[app],
                        'Current adoption and checkout required.')
                adoption = active['decision']
                if action in ('withdraw','rollback'):
                    require(active==history[-1], 'Resolve scheduled adoption first.')
                    if action=='rollback':
                        require(len(history)>1,'No earlier adoption.')
                        proposal = history[-2]
                    else:
                        require(not any(name in r['dependencies'] for r in view['policies'])
                                and not any(name in h[-1]['dependencies'] for (key,_),h in stack.items()
                                            if key==app and h),
                                'Dependent policy still active.')
                if action=='exception':
                    require(rule['rule']=='TABLE-01' and rule['mandatory'] and p['condition'] in rule['pages']
                            and now<utc(p['expiry'])<=utc(rule['review']), 'Exception outside permitted scope.')
                    require(not any(x['adoption']==adoption and x['status']=='active'
                                    and x['condition']==p['condition'] for x in view['exceptions']),
                            'Review and revoke the existing exception first.')
                if action in ('revoke','expire'):
                    status = 'active' if action=='revoke' else 'expired'
                    require(any(x['decision']==p['target'] and x['status']==status and x['adoption']==adoption
                                for x in view['exceptions']) and not any(
                                e['payload'].get('target')==p['target'] for e in doc['events']),
                            'Wrong exception, scope or time.')
        expected = proposal.get('variants',{}).get(app,proposal['expected'])
        conflicts = []
        for (other,ident),versions in stack.items():
            if other!=app or ident==name or not versions:
                continue
            for r in versions:
                if r not in view['policies'] and r!=versions[-1]:
                    continue
                if (proposal['rule']==r['rule'] and proposal['platform']==r['platform']
                        and set(proposal['pages']).intersection(r['pages']) and expected!=r['expected']):
                    conflicts.append(ident)
        if action in ('adopt','rollback'):
            require(not conflicts,'Conflicting policy. Resolve through a reviewed change.')
            require(set(proposal['dependencies'])<={r['id'] for r in view['policies']},
                    'Adopt dependencies first.')
        affected.append(dict(app=app,platform=proposal['platform'],pages=proposal['pages'],
                             conflicts=conflicts,exceptions=[x['decision'] for x in view['exceptions']
                             if x['policy']==name and x['status']=='active'],renew=proposal['evidence']))
    if action=='evaluate':
        from enterprise import _review_payload
        require(p==_review_payload(store,p['app'],name,version,now),'Review evidence changed.')
    details = dict(action=action,payload=p,before=previous,policy=rule,affected=affected,
                   bindings=bindings,adoption=adoption,head=digest(doc))
    return dict(details,reviewed=digest(details)),item


def preview(store,action,payload,now=None):
    doc = _read(store)
    require(doc and doc['enabled'],'Enterprise governance disabled.')
    return _preflight(store,doc,action,payload,utc(now))[0]


def record(store,action,payload,expected_digest,actor,now=None):
    path = _path(store)
    with lock(path.parent,'registry.lock'):
        doc = _read(store)
        require(doc and doc['enabled'],'Enterprise governance disabled.')
        identity = require_role(actor,action,doc['simulated'],apps=[payload['app']] if 'app' in payload else [])
        at = utc(now)
        events = doc['events']
        require(not events or at>=events[-1]['at'], 'Clock precedes recorded history.')
        view,item = _preflight(store,doc,action,payload,at)
        require(view['reviewed']==expected_digest,'Stale proposal. Preview again.')
        if action in ('review','approve','reject') and doc['independent']:
            require(actor.alias!=item['author'] and actor.alias!=item.get('reviewer'),
                    'Independent decision required.')
        previous = view['before']
        event = dict(action=action,payload=payload,at=at,actor=identity,reviewed=expected_digest,
                     previous=events[-1]['id'] if events else '',adoption=view['adoption'],
                     bindings=view['bindings'], binding=view['bindings'].get(payload.get('app')),
                     previousVersion=previous['version'] if previous else None)
        event['id'] = digest(event)
        require(digest(_read(store))==view['head'] and all(digest(registry.resolve(store,k))==v
                for k,v in view['bindings'].items()),'Changed during decision.')
        events.append(event)
        save(path,doc)
        return event


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('store',type=Path)
    parser.add_argument('command',choices=['enable','disable','snapshot','preview','record'])
    parser.add_argument('--fictional',action='store_true')
    parser.add_argument('--operation',choices=ACTIONS)
    parser.add_argument('--payload',type=Path)
    parser.add_argument('--reviewed')
    parser.add_argument('--role',choices=PERMISSIONS)
    parser.add_argument('--alias')
    parser.add_argument('--app',action='append',default=[])
    args = parser.parse_args()
    store = args.store.absolute()
    if args.command=='enable':
        enable(store,fictional=args.fictional)
    elif args.command=='disable':
        disable(store)
    elif args.command=='snapshot':
        print(json.dumps(snapshot(store)))
    else:
        require(args.operation and args.payload,'Supply operation and public JSON payload.')
        payload = read_json(args.payload)
        if args.command=='preview':
            print(json.dumps(preview(store,args.operation,payload)))
        else:
            require(args.fictional,'Verified identity unavailable.')
            actor = fixture(args.role,args.alias,args.app)
            print(json.dumps(record(store,args.operation,payload,args.reviewed,actor)))


if __name__=='__main__':
    try:
        main()
    except (OSError,KeyError,TypeError,ValueError,AttributeError,RecursionError):
        raise SystemExit('Policy operation refused. Check identity, scope, history and reviewed digest.')
