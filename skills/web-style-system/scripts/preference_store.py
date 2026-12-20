"""Project-private preference decisions. One atomic envelope, no application writes."""
from copy import deepcopy
from datetime import datetime, timezone
import json
import re

import verify_state as state
from verify_state import digest, local, require, load, save
from verify_metrics import safe

FILE = 'preferences.v11.json'
MARKER = 'preferences.v11.bound'
DECISIONS = {'required','preferred','allowed','prohibited','undecided'}
PATTERNS = {'inline':'expand details here','navigation':'open details page','visible':'always show details'}
FIELDS = {'id','family','task','pattern','decision','pages','reason'}


def _utc(value):
    if value is None:
        return datetime.now(timezone.utc)
    if isinstance(value,str):
        value=datetime.fromisoformat(value)
    require(isinstance(value,datetime) and value.tzinfo and value.utcoffset()==timezone.utc.utcoffset(None),
            'Use a UTC timestamp.')
    return value


def applicable(rule,page,now=None):
    at=_utc(now)
    return (rule['decision']!='undecided' and page in rule['pages'] and
            not any(x['page']==page and at<_utc(x['expires']) for x in rule.get('exceptions',[])))


def _text(value):
    return isinstance(value,str) and value.strip() and value.isprintable() and len(value)<=500


def _validate(rules,pages):
    safe(rules)
    seen=set()
    for r in rules:
        require(isinstance(r,dict) and FIELDS<=r.keys()<=FIELDS|{'exceptions','tokens','variants'} and
                all(_text(r[k]) for k in FIELDS-{'pages'}) and
                re.fullmatch(r'[A-Za-z0-9_-]+',r['id']) and r['id'] not in seen and
                r['decision'] in DECISIONS and r['pattern'] in PATTERNS,'Review the preference fields.')
        seen.add(r['id'])
        scope=r['pages']
        require(isinstance(scope,list) and scope and all(_text(p) and p in pages for p in scope)
                and len(set(scope))==len(scope),'Select each mapped page once.')
        variants=r.get('variants',[])
        require(isinstance(variants,list) and all(_text(v) for v in variants),'Invalid variant.')
        excluded=set()
        require(isinstance(r.get('exceptions',[]),list),'Invalid exception list.')
        for x in r.get('exceptions',[]):
            require(isinstance(x,dict) and set(x)=={'page','reason','expires'} and _text(x['reason'])
                    and x['page'] in scope and x['page'] not in excluded and _text(x['expires'])
                    and _utc(x['expires']),'Invalid exception.')
            excluded.add(x['page'])
        tokens=r.get('tokens',{})
        require(isinstance(tokens,dict) and (not tokens or r['decision'] in ('preferred','required')),
                'Only approved design tokens may be projected.')
        for k,v in tokens.items():
            require(re.fullmatch(r'--[a-zA-Z][a-zA-Z0-9-]*',k) and _text(v) and
                    re.fullmatch(r'#[0-9a-fA-F]{6}|[0-9]+(?:\.[0-9]+)?(?:px|rem|em|%)?',v),
                    'Use named color or numeric tokens only.')
    for i,r in enumerate(rules):
        for other in rules[:i]:
            if (r['task'].casefold()==other['task'].casefold() and set(r['pages'])&set(other['pages'])
                    and 'undecided' not in (r['decision'],other['decision'])):
                require(r['pattern']!=other['pattern'] and
                        not {r['decision'],other['decision']}=={'required'},
                        'Conflicting task choices. Narrow the scope or revise the decision.')


def _outputs(version,rules,images):
    guide=['Design preferences '+version,'Verify only. No permission to modify source.']
    css=['/* '+version+' | optional tokens only */']
    for r in rules:
        guide.extend(['',r['id']+' - '+r['task']+' - '+', '.join(r['pages']),
                      r['decision']+' - '+PATTERNS[r['pattern']],r['reason']])
        for x in r.get('exceptions',[]):
            guide.append(f"Except {x['page']} through {x['expires']} (exclusive) - {x['reason']}")
        if r.get('variants'):
            guide.append('Variants: '+', '.join(r['variants']))
        pair=images.get(r['id'],{})
        for key in ('current','proposed'):
            value=pair.get(key)
            if isinstance(value,str) and re.fullmatch(r'data:image/png;base64,[a-zA-Z0-9+/]+=*',value):
                guide.append(f"![{key.capitalize()}]({value})")
        if r.get('tokens'):
            css.append('[data-design-choice="'+r['id']+'"] {')
            css.extend('  '+key+': '+value+';' for key,value in sorted(r['tokens'].items()))
            css.append('}')
    from html import escape
    lines=[s if re.fullmatch(r'!\[(Current|Proposed)\]\(data:image/png;base64,[a-zA-Z0-9+/]+=*\)',s)
           else escape(s).replace('[','&#91;') for s in guide]
    return dict(guide='\n\n'.join(lines),css='\n'.join(css),
                rules=json.dumps(dict(version=version,rules=rules),sort_keys=True,indent=2))


def _project(home):
    root=home.parents[2]
    require(local(root,state.PRIVATE,must_exist=True)==home and
            local(home,'.gitignore',must_exist=True).read_text().strip()=='*','Use private verification storage.')
    stat=root.stat()
    branch=state.branch(root)
    require(branch!='unknown','Unknown checkout.')
    return digest([str(root),stat.st_dev,stat.st_ino,branch])


def history(home):
    path=local(home,FILE)
    marker=local(home,MARKER)
    checkpoint=local(home,'state.json')
    source=load(checkpoint).get('source',{}) if checkpoint.exists() else {}
    expected=source.get('preferenceHead')
    if not path.exists() and not marker.exists():
        require(not expected and not source.get('preferences'),'Missing recorded preferences.')
        return []
    project=_project(home)
    require(marker.exists(),'Missing preference binding.')
    binding=load(marker)
    require(binding['project']==project,'Foreign preferences.')
    if not path.exists():
        require(binding['head'] is None and not expected and not source.get('preferences'),'Missing preference history.')
        return []
    rows=load(path)
    require(isinstance(rows,list) and rows,'Incomplete preferences.')
    previous=None
    for n,row in enumerate(rows,1):
        require(row['project']==project and row['version']=='v'+str(n) and row['previous']==previous
                and row['digest']==digest({k:v for k,v in row.items() if k!='digest'}),
                'Preference history changed.')
        previous=row['digest']
    require(previous in (binding['head'],binding.get('publishing')),'Unexpected preference revision.')
    require(not expected or any(row['digest']==expected for row in rows),
            'Preference history predates verified evidence.')
    latest=rows[-1]
    require(latest['outputs']==_outputs(latest['version'],latest['rules'],latest['images']),'Stale preference outputs.')
    return rows


def active(home):
    rows=history(home)
    if rows and rows[-1]['action']!='disable':
        return rows[-1]
    return None


def identity(home,now=None):
    return identity_for(active(home),now)


def identity_for(row,now=None):
    if row:
        at=_utc(now)
        return digest([row['digest'],[[r['id'],p] for r in row['rules']
                                     for p in r['pages'] if applicable(r,p,at)]])
    return None


def _source(home):
    root=home.parents[2]
    config=local(home,'config.json')
    cfg=load(config) if config.exists() else {}
    name=cfg.get('plan','plan.json')
    plan=state.read_plan(root,name)
    if cfg:
        require(cfg['root']==digest(str(root)) and cfg['planHash']==digest(plan),'Review the current plan.')
    standard=local(root,plan['standard']['file'])
    if not cfg and not standard.exists() and all(not p['rules'] for p in plan['pages']):
        model=None  # Discovery-only plan, no style verification claim.
    else:
        model=state.standard(root,plan)
    return digest([cfg,state.snapshot(root,plan),model]),plan


def validate_scope(active,plan):
    require(active['scope']==digest(plan),'Plan changed. Review affected preferences again.')


def preview(home,rules,*,actor='owner',evidence=None,action='approve',target=None,superseded=None):
    """Caller must display this exact proposal before passing the reviewed digest."""
    project=_project(home)
    rows=history(home)
    if action=='disable':
        source,plan=None,None
    else:
        source,plan=_source(home)
        pages={p['id'] for p in plan['pages']}
    require(_text(actor) and isinstance(rules,list),'Provide owner and choices.')
    require(evidence is None or isinstance(evidence,dict),'Invalid comparison evidence.')
    safe([actor,evidence])
    changes=deepcopy(rules)
    current={r['id']:r for r in rows[-1]['rules']} if rows else {}
    replaced=[] if superseded is None else list(superseded)
    require(not replaced or (action=='approve' and isinstance(superseded,list) and
            all(_text(k) and k in current for k in replaced) and len(set(replaced))==len(replaced)),
            'Name each superseded decision once.')
    if action=='approve':
        require(changes and target is None,'Show the choices first.')
        _validate(changes,pages)
        incoming={r['id'] for r in changes}
        require(not incoming.intersection(replaced),'Use new identifiers for superseding choices.')
        for key in replaced:
            old=current.pop(key)
            covered={p for r in changes if r['task']==old['task'] and r['family']==old['family']
                     and r['decision']!='undecided' for p in r['pages']}
            require(set(old['pages']) & pages <= covered,'Show replacements for all remaining pages.')
        if rows and (rows[-1]['action']=='disable' or rows[-1]['scope']!=digest(plan)):
            require(current.keys()<=incoming,
                    'Show all prior choices to rebind after a scope change or opt-out.')
        for rule in changes:
            key=rule['id']
            if key in current:
                old=current[key]
                require(old['task']==rule['task'] and old['family']==rule['family']
                        and old['pattern']==rule['pattern'] and old['pages']==rule['pages'],
                        'Use explicit supersession to change a choice scope or pattern.')
                require(rule['decision']!='undecided' or current[key]['decision']=='undecided',
                        'Omit a deferred revision to keep the existing approval.')
            current[key]=rule
    elif action=='rollback':
        selected=[r for r in rows if r['version']==target and r['action']!='disable']
        require(not changes and selected,'Choose a recorded version.')
        validate_scope(selected[0],plan)
        current={r['id']:r for r in selected[0]['rules']}
        changes=list(current.values())
    else:
        require(action=='disable' and not changes and target is None and rows
                and rows[-1]['action']!='disable','Invalid preference action.')
    combined=list(current.values())
    if action!='disable':
        _validate(combined,pages)
    version='v'+str(len(rows)+1)
    prior=rows[-1]['rules'] if rows else []
    removed=[r for r in prior if r['id'] not in current or action=='disable']
    revised=[r for r in prior if r['id'] in current and current[r['id']]!=r]
    comparisons=(evidence or {}).get('comparisons',{})
    require(isinstance(comparisons,dict) and all(isinstance(pair,dict) for pair in comparisons.values()),
            'Invalid comparison record.')
    images={k:v for k,v in rows[-1]['images'].items() if k in current} if rows else {}
    for r in changes:
        images[r['id']]={k:comparisons.get(r['id'],{}).get(k) for k in ('current','proposed')}
    result=dict(version=version,rules=combined,changes=changes,outputs=_outputs(version,combined,images),
                scope=digest(plan),images=images,removed=removed,revised=revised,superseded=replaced,
                actor=actor,action=action,target=target,source=source,project=project,evidence=deepcopy(evidence),
                previous=rows[-1]['digest'] if rows else None)
    result['reviewed']=digest(result)
    return result


def _comparisons(proposal):
    from base64 import b64decode
    from hashlib import sha256
    from platform_evidence import validate_png
    evidence=proposal['evidence'] or {}
    for rule in proposal['changes']:
        if rule['decision']=='undecided':
            continue
        pair=evidence.get('comparisons',{}).get(rule['id'],{})
        for side in ('current','proposed'):
            url=pair.get(side)
            require(isinstance(url,str) and url.startswith('data:image/png;base64,')
                    and len(url)<=16000000,'Show current and proposed PNGs before approval.')
            raw=b64decode(url.partition(',')[2],validate=True)
            try:
                validate_png(raw,sha256(raw).hexdigest())
            except (OSError,SyntaxError) as exc:
                raise ValueError('Invalid preference comparison.') from exc


def record(home,proposal,reviewed,*,recheck=None):
    """Publish the confirmed generation only after rebuilding from the current inputs."""
    with state.lock(home):
        _comparisons(proposal)
        changes=proposal['changes'] if proposal['action']=='approve' else []
        fresh=preview(home,changes,actor=proposal['actor'],evidence=proposal['evidence'],
                      action=proposal['action'],target=proposal['target'],superseded=proposal['superseded'])
        require(fresh==proposal and reviewed==fresh['reviewed'],'Review the changed proposal before confirming.')
        rows=history(home)
        require(fresh['previous']==(rows[-1]['digest'] if rows else None),'Stale preference history.')
        fresh['evidence']=digest(fresh['evidence'])
        fresh['at']=_utc(None).isoformat()
        fresh['digest']=digest(fresh)
        # During publication either complete generation remains independently readable.
        marker=local(home,MARKER)
        save(marker,dict(project=fresh['project'],head=fresh['previous'],publishing=fresh['digest']))
        require(_project(home)==fresh['project'] and history(home)==rows and
                (fresh['action']=='disable' or _source(home)[0]==fresh['source']),
                'Preference inputs changed during publication.')
        require(recheck is None or recheck() is True,'The reviewed sheet changed. Review again.')
        save(local(home,FILE),rows+[fresh])
        save(marker,dict(project=fresh['project'],head=fresh['digest']))
        return active(home)
