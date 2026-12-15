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


def project(rows,rules,pending,unknowns):
    from preference_behavior import evaluate
    checks=[]
    for page in rows:
        for rule in rules:
            if not store.applicable(rule,page['page']):
                continue
            proof=page.get('preferenceObservation',{}) if page['images'] else {}
            result=evaluate(rule,proof)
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
