"""Scope and evidence bridge. The existing writer remains the only receipt producer."""
from pathlib import Path
from verify_state import digest, local, require
import preference_store as store


def bind(home, current):
    rows=store.history(home)
    if rows:
        row=rows[-1]
        current['preferenceHead']=row['digest']
        if row['action']!='disable':
            current['preferences']=store.identity_for(row)


def inputs(root, plan, current, home):
    """Bind rules to this read. Browser work is allowed only for known fixture bytes."""
    active=store.active(home)
    require(active and store.identity_for(active)==current['preferences'],'Preference changed during lookup.')
    store.validate_scope(active,plan)
    pages={p['id'] for p in plan['pages']}
    mapped={p['file'] for p in plan['pages']}
    extra=[name for name in current['files'] if Path(name).suffix.lower() in ('.html','.htm')
           and name not in mapped]
    pending=[]
    from preference_discovery import discover
    unknown=[x for x in discover(root,plan)['unknowns'] if x!='New page needs scope review']
    if unknown:
        pending.append('Review unmapped patterns')
    if extra:
        pending.clear()
        unknown.append(f'{len(extra)} unmapped page(s). Review inventory before extending scope.')
        pending.append('Review new page patterns')
    for rule in active['rules']:
        if set(rule['pages'])-pages:
            unknown.append('Approved page missing from the plan.')
        if rule['decision']=='undecided':
            pending.append(f"{rule['task']} · {', '.join(rule['pages'])} ({rule['id']})")
    return dict(version=active['version'],identity=current['preferences'],rules=active['rules'],
                pending=sorted(set(pending)),unknowns=sorted(set(unknown)))


def prepare(root,plan,page,settings,revision):
    from preference_behavior import identify
    rules=[r for r in settings['_preferences']['rules'] if store.applicable(r,page['id'])]
    if not rules or not plan.get('fictional'):
        return settings
    try:
        path=local(root,page['file'],must_exist=True)
        name=identify(path.read_text(encoding='utf8'))
    except (OSError,ValueError):
        return settings
    if not name:
        return settings
    return dict(settings,_probe=dict(origin=settings['origin'],path=page['route'],fixture=name,
                                     rule=rules[0],revision=revision))


def _checks(row):
    """Read the ordered trace produced by preference_behavior._observe."""
    states=row.get('states',[])
    pattern=row.get('pattern')
    def check(family,category,passed,reason):
        return dict(family=family,category=category,advisory=False,reason=reason,
                    outcome='Unverified' if passed is None else 'Match' if passed else 'Adjust')
    unavailable=check('04','state',None,'Capture the complete interaction sequence.')
    flags=('panel','trigger','focus','named','linked','route','transition','leak')
    if not states or not all(isinstance(s,dict) and all(type(s.get(k)) is bool for k in flags)
                             and s['transition'] and 'expanded' in s and 'role' in s for s in states):
        return [unavailable]
    start=states[0]
    if not start['trigger']:
        return [check('04','state',start['panel'] and pattern=='visible','Details must be reachable.')]
    nav=pattern=='navigation'
    roles=('a',) if nav else ('button','summary')
    checks=[check('05','role',start['role'] in roles and start['named'] and start['linked'],
                  'Use a named control linked to the details.'),
            check('12','focus',not any(s['leak'] for s in states),'Keep hidden details out of focus.')]
    if nav and len(states)==4:
        _,visit,back,click=states
        checks.extend([
            check('12','keyboard',start['focus'] and visit['route'] and visit['panel'],
                  'Enter must open the details view.'),
            check('02','navigation',not start['route'] and not back['route'] and back['trigger']
                  and not back['panel'],'Back must restore the list.'),
            check('05','action',click['route'] and click['panel'] and not click['trigger'],
                  'Pointer activation must open details.'),
            check('04','state',not start['panel'] and not visit['trigger'],
                  'Show one view at a time.')])
    elif pattern=='inline' and len(states)==7:
        toggles=[a['panel']!=b['panel'] for a,b in zip(states,states[1:])]
        checks.extend([
            check('12','keyboard',all(s['focus'] for s in states[:5]) and all(toggles[:4]),
                  'Enter and Space must toggle details and retain focus.'),
            check('04','state',all(s['expanded']==str(s['panel']).lower() for s in states),
                  'Expanded state must track panel visibility.')])
        if not start.get('keyboardOnly'):
            checks.append(check('05','action',all(toggles[4:]),'Pointer activation must toggle details.'))
    else:
        checks.append(unavailable)
    return checks


def _observed(page,proof):
    """Only the bounded fixture provides a known mapping from trace index to HTML ID."""
    from hashlib import sha256
    from preference_behavior import VARIANTS,fixture
    from preference_discovery import control_id
    if not proof.get('complete') or not proof.get('source') or not page.get('revision'):
        return []
    kind=next((k for k in VARIANTS if sha256(fixture(k,page['revision']).encode()).hexdigest()
               ==proof['source']),None)
    if not kind:
        return []
    kind=kind.removeprefix('slim-')
    rows=proof.get('rows',[])
    if len(rows)!=(2 if kind.startswith('rows') else 1):
        return []
    observations=[]
    for i,row in enumerate(rows):
        if kind=='missing' or (kind=='rows-missing' and i==1):
            continue
        tag={'navigation':'a','keyboard':'span','native':'summary','visible':'div'}.get(kind,'button')
        html_id='panel' if kind=='visible' else 'trigger'+(str(i) if i else '')
        observations.append((control_id(page['page'],tag,html_id,i),row,_checks(row)))
    return observations


def controls(pages,rules):
    from preference_behavior import evaluate
    groups=[]
    for page in pages:
        applicable=[r for r in rules if r['task']=='secondary details' and store.applicable(r,page['page'])]
        if not applicable or not page['images']:
            continue
        proof=page.get('preferenceObservation',{})
        for key,row,checks in _observed(page,proof):
            for rule in applicable:
                result=evaluate(rule,dict(proof,rows=[row]))
                if result['outcome']=='Match' and any(c['outcome']=='Unverified' for c in checks):
                    result=dict(outcome='Unverified',reason='Capture complete control evidence.')
                checks.append(dict(category='pattern',family='04',rule=rule['id'],
                                   advisory=not result.get('mandatory') and rule['decision'] in ('allowed','preferred'),
                                   outcome=result['outcome'],reason=result['reason']))
            groups.append(dict(page=page['page'],controlId=key,obligations=checks))
    return groups



def project(rows,rules,pending,unknowns):
    from preference_behavior import evaluate
    checks=[]
    for page in rows:
        proof=page.get('preferenceObservation',{}) if page['images'] else {}
        observed=_observed(page,proof) if proof and page.get('revision') else []
        issues=[c for _,_,items in observed for c in items if c['outcome']!='Match']
        for rule in rules:
            if not store.applicable(rule,page['page']):
                continue
            result=evaluate(rule,proof)
            if rule['task']=='secondary details' and page.get('revision'):
                failure=next((c for c in issues if c['outcome']=='Adjust'),None)
                if failure:
                    result=dict(failure,mandatory=True)
                elif (issues or not observed) and result['outcome']=='Match':
                    result=dict(outcome='Unverified',reason='Capture complete control evidence.')
            checks.append(dict(page=page['page'],rule=rule['id'],task=rule['task'],
                               outcome=result['outcome'],reason=result['reason'],
                               advisory=not result.get("mandatory") and rule['decision'] in ('allowed','preferred'),
                               cause=digest([page['file'],rule['id'],proof.get('source')])
                               if proof.get('source') and page.get('file') else None))
    return dict(checks=checks,pending=pending,unknowns=unknowns)


def attach(data,scope,plan):
    pages=data['pages']
    files={p['id']:p['file'] for p in plan['pages']}
    report=project([dict(row,file=files[row['page']]) for row in pages],
                   scope['rules'],scope['pending'],scope['unknowns'])
    report.update(version=scope['version'],identity=scope['identity'],receipt=data['runId'])
    data['preferences']=report
    summary=data['summary']
    gaps=summary['coverageGaps']
    gaps.extend(report['unknowns'])
    if any(c['outcome']=='Unverified' for c in report['checks']):
        gaps.append('Preference behavior unverified. Review the affected controls.')
    failures=[c for c in report['checks'] if c['outcome']=='Adjust' and not c['advisory']]
    if failures:
        summary.update(outcome='Needs adjustment',nextAction=failures[0]['reason'])
    elif gaps and summary['outcome']=='Verified for the recorded scope':
        summary.update(outcome='Incomplete',nextAction=gaps[0])
    report['status']=summary['outcome']
