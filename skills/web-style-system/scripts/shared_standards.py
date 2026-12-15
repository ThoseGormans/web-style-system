"""Preview shared intent, record one explicit application decision in the existing V5 journal."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import tempfile
from types import SimpleNamespace

import governance_decisions as decisions
import portfolio_registry as registry
from verify_governance import exceptions
from verify_metrics import safe
from verify_state import PRIVATE, digest, load, local, lock, read_json, read_plan, require, standard as model_for

ID = r'[A-Za-z0-9_][A-Za-z0-9_-]{0,63}'
VERSION = r'[A-Za-z0-9_][A-Za-z0-9._-]{0,79}'
MARK = re.compile(rf'shared/9 ({ID}) ({VERSION}) ([a-f0-9]{{64}}) ([a-f0-9]{{64}})')
ACTIONS = {'adopt','defer','reject','rollback'}
INVALID = (ValueError, OSError, KeyError, TypeError, AttributeError, RecursionError)


def _candidate(store, app, name):
    require(re.fullmatch(ID,name), 'Invalid standard identifier.')
    path = local(store, f'shared/{name}.json', must_exist=True)
    require(path.is_file() and path.stat().st_nlink == 1 and path.stat().st_size <= 1048576,
            'Use a private, regular local candidate file.')
    doc = safe(read_json(path))
    require(set(doc)=={'schema','standard','version','intent','participants'} and doc['schema']=='shared/9'
            and doc['standard']==name and re.fullmatch(VERSION,doc['version'])
            and isinstance(doc['intent'],str) and 0<len(doc['intent'].strip())<=300
            and isinstance(doc['participants'],dict) and app in doc['participants'],
            'Invalid standard or no participation.')
    mapping = doc['participants'][app]
    require(set(mapping)=={'pages','rule','expected'} and isinstance(mapping['expected'],dict),
            'Supply the exact application mapping.')
    # A change confined to another application must not invalidate this mapping.
    return dict(doc, participants={app:mapping})


def _owner(entry):
    return digest([entry['id'],entry['checkout']])


def _history(reg, entry):
    for event in reg['history']:
        p = event['preview']['proposal']
        mark = MARK.fullmatch(p['reason'])
        if mark and mark[3]==_owner(entry) and p['kind'] in ACTIONS | {'replace'}:
            yield event, p, mark


def _origins(reg,entry):
    # V5 assigns the rollback its own decision ID even when restoring a shared pin.
    origins = {}
    for event,p,_ in _history(reg,entry):
        if event['disposition']=='recorded' and p['kind']=='rollback':
            origins[event['id']] = origins.get(p['target'],p['target'])
    return origins


def summary(store, entry):
    """Report only explicit decisions. Never infer conformance or mutate a pin."""
    root = Path(entry['root'])
    home = local(root,PRIVATE)
    config = load(local(home,'config.json'))
    if not config.get('governance'):
        return []
    reg = decisions.execute(root,home,SimpleNamespace(action='inspect'))
    rows = {}
    active = {}
    origins = _origins(reg,entry)
    for event,p,mark in _history(reg,entry):
        name,version,_,fingerprint = mark.groups()
        # A later proposal can have a different scope or leave an older pin in force.
        pins = active.setdefault(name,set())
        if event['disposition']=='recorded' and p['kind'] in ('adopt','replace'):
            for page in p['pages']:
                binding = reg['rules'].get(page,{}).get(p['rule'],{})
                decision = binding.get('decision')
                if binding.get('status')=='active' and origins.get(decision,decision)==event['id']:
                    pins.add(binding['version'])
        try:
            changed = digest(_candidate(store,entry['id'],name)) != fingerprint
        except INVALID:
            changed = None
        status = 'rejected' if event['disposition']=='rejected' else {
            'adopt':'adopted','replace':'adopted','defer':'deferred','reject':'rejected','rollback':'rolled-back'}[p['kind']]
        rows[name] = dict(standard=name,version=version,status=status,changed=changed,consumers=len(p['pages']),
                          at=event['at'],pinnedVersions=sorted(pins))
    return list(rows.values())


def _prepare(store, entry, name, action):
    require(action in ACTIONS and 'web' in entry['platforms'], 'Choose a web decision.')
    root = Path(entry['root'])
    home = local(root,PRIVATE)
    cfg = load(local(home,'config.json'))
    plan = read_plan(root,cfg['plan'])
    require(digest(plan)==cfg['planHash'], 'Refresh setup first.')
    model = model_for(root,plan)
    reg = decisions.read(root,home,cfg,plan,model)
    require(reg is not None, 'Enable governance explicitly first.')
    now = datetime.now(timezone.utc)
    if action=='rollback':
        # Restore the prior pin even if the shared source has disappeared.
        origins = _origins(reg,entry)
        def current(page,key):
            decision = reg['rules'].get(page,{}).get(key,{}).get('decision')
            return origins.get(decision,decision)
        prior = next(((event,p,mark) for event,p,mark in reversed(list(_history(reg,entry)))
                      if mark[1]==name and event['disposition']=='recorded' and p['kind'] in ('adopt','replace')
                      and all(current(page,p['rule'])==event['id']
                              for page in p['pages'])),None)
        require(prior, 'Select a current adoption.')
        event,p,mark = prior
        targets = {r['decision'] for r in event['preview']['before'].values()}
        require(len(targets)==1, 'Restore narrower decisions individually.')
        version,intent = mark[2],'Restore earlier decision'
        proposal = dict(kind=action,rule=p['rule'],pages=p['pages'],reason=p['reason'],target=targets.pop())
        expected = {}
    else:
        candidate = _candidate(store,entry['id'],name)
        version,intent = candidate['version'],candidate['intent']
        mapping = candidate['participants'][entry['id']]
        expected = mapping['expected']
        proposal = dict(kind=action,rule=mapping['rule'],pages=mapping['pages'],
                        reason=f"shared/9 {name} {version} {_owner(entry)} {digest(candidate)}")
        if action=='adopt':
            proposal.update(version=version,expected=expected)
    decisions.proposal_shape(proposal)
    pages,key = proposal['pages'],proposal['rule']
    base = decisions.bindings(plan,model)
    owned = {event['id'] for event,p,mark in _history(reg,entry)
             if mark[1]==name and event['disposition']=='recorded' and p['kind'] in decisions.CHANGES
             and p['rule']==key and set(p['pages'])==set(pages)}
    active = {x['pages'][0] for x in exceptions(reg,now)
              if x['rule']==key and x['status'] in ('Active','Expiring')}
    conflicts,components,missing = [],set(),[]
    for page in pages:
        binding = reg['rules'].get(page,{}).get(key)
        if not binding:
            conflicts.append(page)
            missing.append(page)
            continue
        components.add(binding['component'])
        previous = binding['decision'] in owned
        if previous and action=='adopt' and version!=binding['version']:
            proposal['kind']='replace'
        if ((action=='adopt' and version==binding['version']) or binding['status']!='active' or page in active or
                (action!='rollback' and not previous and binding['decision']!=base[page][key]['decision'])):
            conflicts.append(page)
        if not decisions.for_page(model,reg,page)['references'].get(key) or (
                action=='adopt' and expected!=base[page][key]['expected']):
            missing.append(page)
    result = dict(application=entry['id'],checkout=entry['checkout'],branch=entry['branch'],
                  revision=entry['revision'],platforms=entry['platforms'],scope='web',standard=name,
                  version=version,intent=intent,action=action,rule=key,expected=expected,
                  components=sorted(components),affected=pages,estimatedChecks=len(pages),
                  missingEvidence=missing,conflicts=conflicts,reviewed=None)
    if conflicts and action in ('adopt','rollback'):
        return result,None
    view = decisions.preview(root,home,cfg,plan,model,reg,proposal,now)
    if action=='rollback':
        result['expected'] = {page:r['expected'] for page,r in view['after'].items()}
        result['missingEvidence'] = view['newlyUncovered']
    result['reviewed'] = digest([result,view])
    return result,view


def preview(store, app_id, standard, action='adopt'):
    return _prepare(store,registry.resolve(store,app_id),standard,action)[0]


def record(store, app_id, standard, action, reviewed, owner, *, fictional_consent=False, consent=False):
    with registry.bound(store,app_id) as entry:
        root = Path(entry['root'])
        home = local(root,PRIVATE)
        with lock(home):
            result,view = _prepare(store,entry,standard,action)
            require(view and reviewed==result['reviewed'], 'Resolve conflicts or preview again.')
            registry.recheck(store,entry)
            with tempfile.NamedTemporaryFile(dir=home,suffix='.json',delete=False) as f:
                path = Path(f.name)
                f.write(json.dumps(view['proposal']).encode())
            try:
                args = SimpleNamespace(action='record',proposal=path.relative_to(root).as_posix(),
                    owner=owner,reviewed=digest(view),reject=action=='reject',consent=consent,
                    fictional_consent=fictional_consent)
                registry.recheck(store,entry)
                if action!='rollback':
                    mark = MARK.fullmatch(view['proposal']['reason'])
                    require(digest(_candidate(store,app_id,standard))==mark[4], 'Preview the changed source again.')
                return decisions.execute(root,home,args)
            finally:
                local(root,path.relative_to(root).as_posix()).unlink()


def narrow(previous, current, reg, delta):
    """Narrow only after proving a complete old projection from V5 before-images."""
    from verify_state import impact
    if not previous.get('governance') or current.get('governance')!=reg['identity']:
        return delta
    rules = {page:dict(rows) for page,rows in reg['rules'].items()}
    changed = set()
    for event in reversed(reg['history']):
        view = event['preview']
        p = view['proposal']
        if event['disposition']=='rejected' or p['kind'] not in decisions.CHANGES:
            continue
        if not MARK.fullmatch(p['reason']):
            break
        for page,before in view['before'].items():
            key = p['rule']
            if page not in current['pages'] or rules.get(page,{}).get(key,{}).get('decision')!=event['id']:
                return delta
            rules[page][key] = before
            changed.add(page)
        if digest(rules)==previous['governance']:
            scoped = impact(dict(previous,governance=current['governance']),current)
            if scoped['invalidate'] or scoped['gaps']:
                return delta
            for page in changed:
                scoped['affected'].setdefault(page,[])
            scoped['invalidate'] = True
            scoped['excluded'] = sorted(set(current['pages'])-set(scoped['affected']))
            return scoped
    return delta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['preview','record'])
    parser.add_argument('store',type=Path)
    parser.add_argument('application')
    parser.add_argument('standard')
    parser.add_argument('action',choices=sorted(ACTIONS))
    parser.add_argument('--reviewed')
    parser.add_argument('--owner')
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument('--consent',action='store_true')
    flags.add_argument('--fictional-consent',action='store_true')
    args = parser.parse_args()
    scope = (args.store.absolute(),args.application,args.standard,args.action)
    try:
        if args.mode=='preview':
            output = preview(*scope)
        else:
            output = record(*scope,args.reviewed,args.owner,consent=args.consent,
                            fictional_consent=args.fictional_consent)
        print(json.dumps(output))
    except INVALID:
        print(json.dumps(dict(status='Unverified',reason='Check identity, governance, scope and owner consent.')))
        return 2
    return 0


if __name__=='__main__':
    raise SystemExit(main())
