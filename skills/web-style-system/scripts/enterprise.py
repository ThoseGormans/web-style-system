"""Optional governance. No discovery, project writes or release operations."""
import sys
sys.dont_write_bytecode = True
from datetime import datetime
from pathlib import Path
import json

import enterprise_policy as policy
import enterprise_evaluation as evaluation
import portfolio_registry as registry
from verify_state import atomic, digest, local, lock, require, save, load

SNAPSHOT = 'enterprise-snapshot.v10.json'


def _scope(store, ids, now):
    rows = registry.entries(store)
    doc,raw = policy.snapshot_with_bytes(store,now)
    require(doc['enabled'],'Enterprise governance disabled.')
    chosen = [e for e in rows if ids is None or e['id'] in ids]
    require(chosen and (ids is None or len(chosen)==len(ids)),'Select registered applications once.')
    return chosen,doc,digest([rows,doc['events'],doc['simulated']]),raw


def _durations(events, app):
    start, samples = {},[]
    for e in events:
        p=e['payload']
        key=(p.get('policy',p.get('id')),p['version'])
        if e['action']=='draft' and app in p['invited']:
            start[key]=datetime.fromisoformat(e['at'])
        if key in start and (e['action']=='reject' or
                (e['action'] in ('adopt','defer') and p['app']==app)):
            samples.append((datetime.fromisoformat(e['at'])-start.pop(key)).total_seconds()*1000)
    return samples


def _comparable(app):
    return digest([app['checkout'], sorted(set(o['decision'] for o in app['obligations']))])


def _review_payload(store, key, name, version, now):
    app=lookup(store,[key],now=now)['apps'][0]
    require(any(o['policy']==name and o['version']==version for o in app['obligations']),
            'Choose an active policy version.')
    proof=digest([app['revision'],app['outcome'],app['obligations'],app['decisions']])
    return dict(app=key,policy=name,version=version,evidence=proof,
                scope=_comparable(app),outcome=app['outcome'])


def review(store,key,name,version,reviewed=None,actor=None):
    payload=_review_payload(store,key,name,version,policy.utc())
    if reviewed is None:
        return policy.preview(store,'evaluate',payload)
    return policy.record(store,'evaluate',payload,reviewed,actor)


def _build(store, ids, selected, now, images):
    from enterprise_evidence import application
    rows,doc,anchor,raw=_scope(store,ids,now)
    apps=[]
    for entry in rows:
        key=entry['id']
        app=application(store,entry,doc['apps'].get(key,{}),selected,images)
        app['decisionDurationsMs']=_durations(doc['events'],key)
        for event in reversed(doc['events']):
            p=event['payload']
            if event['action']=='evaluate' and p['app']==key and p.get('scope')==_comparable(app):
                app['previousOutcome']=p['outcome']
                app['previousReview']=event['at']
                break
        apps.append(app)
    entries=registry.entries(store)
    policy.confirm_snapshot(store,raw)
    require(anchor==digest([entries,doc['events'],doc['simulated']]),'Selection changed during evaluation.')
    return dict(schema='governance/10',anchor=anchor,apps=apps,selected=selected,
                simulated=doc['simulated'],observed=now)


def _report(data,now,mode):
    result=evaluation.evaluate(data['apps'],now)
    result.update({k:data[k] for k in ('schema','selected','simulated','observed')})
    result['mode']=mode
    return result


def lookup(store,ids=None,selected=None,*,now=None):
    at=policy.utc(now)
    return _report(_build(store,ids,selected,at,False),at,'validated')


def snapshot(store,*,now=None):
    at=policy.utc(now)
    data=load(local(store,SNAPSHOT,must_exist=True))
    rows,doc,anchor,_=_scope(store,None,at)
    require(data['schema']=='governance/10' and data['anchor']==anchor and data['observed']<=at
            and [a['id'] for a in data['apps']]==[r['id'] for r in rows]
            and data['simulated']==doc['simulated']
            and policy._summary(doc,data['observed'])[1]==doc['apps'],
            'Snapshot scope or active obligations changed. Refresh.')
    return _report(data,at,'snapshot')


def refresh(store,selected=None):
    registry.entries(store)
    with lock(store,'registry.lock'):
        at=policy.utc()
        data=_build(store,None,selected,at,False)
        result=_report(data,at,'snapshot')
        _confirm(store,data,None)
        save(local(store,SNAPSHOT),data)
        return result


def _confirm(store,data,ids):
    latest=_build(store,ids,data['selected'],policy.utc(),False)
    def comparable(batch):
        return digest([batch['anchor'],[dict(app,obligations=[
            {k:v for k,v in row.items() if k!='images'} for row in app['obligations']])
            for app in batch['apps']]])
    require(comparable(latest)==comparable(data),'Checkout or evidence changed during publication.')
    require(_report(data,latest['observed'],'snapshot')['kpis']==_report(data,data['observed'],'snapshot')['kpis'],
            'Time boundary crossed. Review again.')


def dashboard(store,selected=None):
    from enterprise_dashboard import render
    registry.entries(store)
    with lock(store,'registry.lock'):
        at=policy.utc()
        data=_build(store,None,selected,at,True)
        html=render(_report(data,at,'snapshot')).encode('utf8')
        target=local(store,'enterprise.html')
        _confirm(store,data,None)
        atomic(target,html)
        return target.name


def export(store,ids,actor,selected=None,reviewed=None):
    import enterprise_export as bundle
    from enterprise_authority import require_role
    require(selected is None,'Policy selector only applies to live adoption metrics.')
    require(ids,'Choose an explicit review scope.')
    registry.entries(store)
    def prepare():
        at=policy.utc()
        require_role(actor,'export',policy.snapshot(store,at)['simulated'],apps=ids)
        data=_build(store,ids,selected,at,False)
        return data,_report(data,at,'snapshot')
    if reviewed is None:
        _,report=prepare()
        return bundle.preview(report,actor)
    with lock(store,'registry.lock'):
        data,report=prepare()
        original=reviewed['included']
        require(original['evaluated']<=report['generated'],'Invalid preview time.')
        report['generated']=original['evaluated']
        require(bundle.project(report,actor)==original,'Review scope changed.')
        return bundle.publish(store,report,actor,reviewed['reviewed'],lambda:_confirm(store,data,ids))


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('store',type=Path)
    parser.add_argument('action',choices=('lookup','snapshot','refresh','dashboard','preview','export','review'))
    parser.add_argument('--app',action='append')
    parser.add_argument('--policy',nargs=2,metavar=('ID','VERSION'))
    parser.add_argument('--reviewed')
    parser.add_argument('--fictional-owner')
    args=parser.parse_args()
    store=args.store.absolute()
    selected=tuple(args.policy) if args.policy else None
    require(not args.app or args.action in ('lookup','preview','export','review'),'Unsupported selection.')
    if args.action=='lookup':
        result=lookup(store,args.app,selected)
    elif args.action=='snapshot':
        require(not selected,'Snapshot retains its original selection.')
        result=snapshot(store)
    elif args.action in ('refresh','dashboard'):
        result=(refresh if args.action=='refresh' else dashboard)(store,selected)
    else:
        from enterprise_authority import fixture
        actor=fixture('owner',args.fictional_owner) if args.fictional_owner else None
        if args.action=='review':
            require(args.app and len(args.app)==1 and selected,'Choose one application and policy.')
            result=review(store,args.app[0],*selected,args.reviewed,actor)
        else:
            result=export(store,args.app,actor,selected,json.load(sys.stdin) if args.action=='export' else None)
    print(json.dumps(result,allow_nan=False))


if __name__=='__main__':
    try:
        main()
    except (TypeError,ValueError,KeyError,AttributeError,OSError,RuntimeError):
        raise SystemExit('Review unavailable. Check enrollment, identity, scope, history and evidence.')
