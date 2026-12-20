"""Local source inventory and the approved application style entry point."""
from collections import Counter
from datetime import datetime, timezone
from time import perf_counter
import re

import verify_state as vs
from verify_state import digest, local, require, load, save

FILE='style-authority.json'


def issue(kind,path,prop,consumers,action,**details):
    return dict(id='css-'+digest([kind,path,prop,consumers,details.get('selector'),details.get('line')])[:20],
                kind=kind,path=path,property=prop,consumers=consumers,severity='high',
                classification='review',recommendation=action,**details)


def reachable(edges,entry):
    found=set()
    todo=[entry]
    while todo:
        name=todo.pop()
        if name not in found:
            found.add(name)
            todo.extend(edges.get(name,[]))
    return found


def category(d):
    prop=d['property']
    if prop.startswith('--'):
        return 'token'
    if prop.startswith(('font','text','line-','letter-')):
        return 'typography'
    if 'color' in prop or prop in ('background','stroke','fill'):
        return 'color'
    if prop.startswith(('padding','margin','gap','width','height','min-','max-')):
        return 'spacing'
    if prop.startswith(('outline','scroll-')) or 'focus' in d['selector']:
        return 'accessibility'
    return 'layout'


def definitions(report,entry,model):
    """Separate a proposed project map from the immutable approved design."""
    ownership={s['path']:s['ownership'] for s in report['sources']}
    maintained={'application-owned','shared','component-specific'}
    require(ownership.get(entry) in maintained and entry.endswith('.css'),
            'Select one maintained CSS entry point.')
    modules=sorted(p for p in reachable(report['edges'],entry) if ownership.get(p) in maintained)
    records=[]
    components={}
    standard=digest(model['style'])
    for decl in report['declarations']:
        if decl['path'] not in modules:
            continue
        key=decl['id']
        selector=decl['selector']
        scope=decl['context'] or ('application' if selector==':root' else selector)
        record=dict(id='def-'+digest(key)[:20],version=model['style']['version'],
                    standard=standard,approval=None,location=key,scope=scope,category=category(decl),
                    **{k:decl[k] for k in ('path','selector','context','property','line','consumers','value',
                                          'tokens','important')})
        records.append(record)
        if record['category']=='token':
            continue
        item=components.setdefault(selector,dict(id='component-'+digest(selector)[:20],
                                   consumers=set(),definitions=[],tokens=set(),contexts=set()))
        item['consumers'].update(decl['consumers'])
        item['definitions'].append(record['id'])
        item['tokens'].update(decl['tokens'])
        item['contexts'].add(decl['context'] or 'default')
    for item in components.values():
        for name in ('consumers','tokens','contexts'):
            item[name]=sorted(item[name])
    return dict(entry=entry,modules=modules,definitions=records,components=components)


def applicable(plan,model):
    """Limit collection to each effective page, state and approved property."""
    from governance_decisions import for_page
    expected={}
    if not model:
        return expected
    registry=model.get('governance')
    standard=digest(model['style'])
    for page in plan['pages']:
        page_id=page['id']
        effective=for_page(model,registry,page_id)
        state=vs.context(plan,page)['state']
        for rule in effective['style']['rules']:
            spec=rule.get('rule',{})
            if rule['id'] not in page['rules'] or not spec.get('selector'):
                continue
            if rule.get('pages') and page['route'] not in rule['pages']:
                continue
            if spec.get('controlColorScope') and spec['controlColorScope'].get('state')!=state:
                continue
            decision=registry['rules'][page_id][rule['id']]['decision'] if registry else standard
            for prop,value in (rule.get('expected') or {}).items():
                key=(page_id,spec['selector'],prop)
                detail=dict(expected=value,tolerance=rule.get('tolerance',{}).get(prop),
                            rule=rule['id'],approval=decision)
                require(key not in expected or expected[key]==detail,'Resolve competing approved properties.')
                expected[key]=detail
    return expected


def probes(report,plan,model,page,approved=None):
    result=[]
    if approved is None:
        approved=applicable(plan,model)
    for (key,selector,prop),detail in approved.items():
        if key!=page or not re.fullmatch('[a-z][a-z-]*',prop):
            continue
        rows=[d for d in report['declarations'] if d['property']==prop and page in d['consumers']]
        if len(rows)>200 or len(result)>=200:
            raise ValueError('Divide large cascade reviews into smaller conditions.')
        result.append(dict(selector=selector,property=prop,**detail,
                           candidates=[{k:d[k] for k in ('id','selector','value','important','path','line')}
                                       for d in rows]))
    return result


def resolve(report,queries,observation,page):
    from verify_capture import matches as conforms
    if not observation or len(observation.get('findings',[]))!=len(queries):
        report['gaps'].append('Missing cascade observations on '+page)
        return
    report.setdefault('rendered',{})[page]={k:observation[k] for k in ('sheets','runtime','shadows')}
    if observation['incomplete'] or observation['shadows']:
        report['gaps'].append('Inspect additional layers, shadow roots or inaccessible sheets on '+page)
    for q,obs in zip(queries,observation['findings']):
        matches=(obs or {}).get('matches',[])
        indices=[m.get('index') for m in matches]
        ranks=[m.get('rank') for m in matches]
        if (not obs or type(obs.get('winner')) is not int or not matches or
                obs['winner']!=indices[0] or not isinstance(obs.get('value'),str) or
                not all(type(i) is int and 0<=i<len(q['candidates']) for i in indices) or
                len(set(indices))!=len(indices) or
                not all(isinstance(r,list) and len(r)==5 and all(type(v) is int and v>=0 for v in r)
                        for r in ranks) or ranks!=sorted(ranks,reverse=True)):
            report['gaps'].append('Unresolved cascade on '+page+' for '+q['property'])
            continue
        winner=q['candidates'][obs['winner']]
        contenders=[q['candidates'][m['index']] for m in obs['matches']]
        exceptions=[row['id'] for row in report.get('exceptions',[]) if page in row['pages']
                    and row['rule']==q.get('rule') and row['status'] in ('Active','Expiring')]
        proof=dict(winner=winner,contenders=contenders,observed=obs['value'],expected=q['expected'],
                   exceptions=exceptions,rule=q.get('rule'),approval=q.get('approval'),tolerance=q.get('tolerance'),
                   reason='Author importance, ID, class, type specificity, then active CSSOM order',
                   ranks=[m['rank'] for m in obs['matches']],page=page)
        report.setdefault('proof',[]).append(proof)
        if not conforms(obs['value'],q['expected'],q.get('tolerance')):
            kind='confirmed-conflict' if len(contenders)>1 else 'rendered-deviation'
            report['findings'].append(issue(kind,winner['path'],q['property'],[page],
                'Review the winning declaration against the scoped approval.',line=winner['line'],
                selector=q['selector'],proof=proof,approval='required',status='Adjust'))


def inspect(root,home,plan,current,model,*,full=False):
    import style_scan
    start=perf_counter()
    options=plan.get('styleAuthority',{})
    key=digest([current['plan'],current['version'],current['standard'],current.get('engine'),current['branch']])
    path=local(home,'style-scan-cache.json')
    cache={}
    if not full and path.exists():
        try:
            previous=load(path)
            if previous['key']==key:
                cache=previous['cache']
        except (KeyError,ValueError,OSError):
            pass
    reused=bool(cache)
    data=style_scan.scan(root,plan['source'],plan['pages'],cache)
    data.update(revision=digest(current),complete=False)
    if not full:
        save(path,dict(key=key,cache=cache))
    data['gaps'].extend(current['gaps'])
    data['metrics'].update(aiCalls=0,tokenCount=0)
    data['conditions']={p['id']:vs.context(plan,p) for p in plan['pages']}
    data['exceptions']=[]
    if not model:
        data['gaps'].append('Unresolved design authority')
        return data
    entry=options.get('entry')
    if not entry:
        data['gaps'].append('Choose the application style entry point')
        return data
    dependency_start=perf_counter()
    authority=definitions(data,entry,model)
    data['authority']=authority
    for item in plan['pages']:
        if entry not in reachable(data['edges'],item['file']):
            data['gaps'].append('Missing shared entry on '+item['id'])
    roots=Counter(d['property'] for d in data['declarations'] if d['selector']==':root'
                  and d['property'].startswith('--') and not d['context'])
    for name,count in roots.items():
        if count>1:
            rows=[d for d in data['declarations'] if d['property']==name and d['selector']==':root' and not d['context']]
            data['findings'].append(issue('competing-authority',rows[0]['path'],name,
                sorted({k for d in rows for k in d['consumers']}),'Choose one unconditional token definition.',
                related=[d['id'] for d in rows],line=rows[0]['line'],selector=':root'))
            data['gaps'].append('Multiple unconditional definitions for '+name)
    data['metrics']['dependencyMs']=round((perf_counter()-dependency_start)*1000,3)
    keys={d['location'] for d in authority['definitions']}
    proposed=[d for d in data['declarations'] if d['id'] not in keys and d['property'].startswith('--')]
    if proposed:
        data['gaps'].append('Review token definitions outside the maintained entry')
    for d in proposed:
        data['findings'].append(issue('external-token',d['path'],d['property'],d['consumers'],
                               'Reconcile the token with the master entry.',line=d['line'],selector=d['selector']))
    exceptions=[]
    if model.get('governance'):
        from verify_governance import exceptions as active
        registry=model['governance']
        exceptions=list(active(registry,datetime.now(timezone.utc)))
        for row,source in zip(exceptions,registry['exceptions']):
            rule=registry['rules'].get(source['page'],{}).get(source['rule'],{})
            row.update(created=source['at'],approval=source['decision'],component=rule.get('component'),
                       condition=source['conditions'],standard=rule.get('expected'),
                       alternative=source.get('alternative'))
    data['exceptions']=exceptions
    m=data['metrics']
    m.update(approvedExceptions=sum(e['status'] in ('Active','Expiring') for e in exceptions),
             expiredExceptions=sum(e['status']=='Expired' for e in exceptions))
    targets=[d for d in data['declarations'] if not d['property'].startswith('--')]
    m['eligibleTokens']=len(targets)
    m['sharedTokens']=sum(bool(d.get('tokens')) and all(t in data['tokens'] and data['tokens'][t]['definitions']
                        for t in d['tokens']) for d in targets)
    selectors={d['selector'] for d in targets}
    m['eligibleComponents']=len(selectors)
    m['sharedComponents']=len({d['selector'] for d in targets if d['id'] in keys})
    m['incrementalMs' if reused else 'discoveryMs']=round((perf_counter()-start)*1000,3)
    return data


def trace(data,name):
    """Find aliases transitively and return each affected rule once."""
    names={name}
    rows=data['declarations']
    while True:
        extra={d['property'] for d in rows if d['property'].startswith('--') and names.intersection(d.get('tokens',[]))}
        if extra<=names:
            break
        names.update(extra)
    related=[d for d in rows if d['property'] in names or names.intersection(d.get('tokens',[]))
             or d['selector']==name or name in d['consumers']]
    return describe(data,related,aliases=sorted(names))


def describe(data,rows,**extra):
    pages=sorted({p for d in rows for p in d['consumers']})
    selectors=sorted({d['selector'] for d in rows})
    routes={data['conditions'][key]['page'] for key in pages}
    return dict(definitions=rows,selectors=selectors,pages=pages,gaps=data['gaps'],
                routes=sorted(routes),counts=dict(pages=len(pages),selectors=len(selectors),
                declarations=len(rows),files=len({d['path'] for d in rows})),**extra)


def suggest(data,name,value):
    require(name and isinstance(name,str),'Choose a property or selector to look up.')
    approved={d['location'] for d in data['authority']['definitions'] if d.get('approval')}
    matches=[d for d in data['declarations'] if d['id'] in approved and name in (d['property'],d['selector'])
             and (value is None or d['value']==value)]
    values={d['value'] for d in matches}
    if value:
        values.add(value)
    tokens=sorted({d['property'] for d in data['declarations'] if d['id'] in approved
                   and d['property'].startswith('--') and d['value'] in values and d['selector']==':root'
                   and not d['context'] and not d['important'] and len(data['tokens'][d['property']]['definitions'])==1})
    return describe(data,matches,tokens=tokens,decision='Review semantic use before linking any matching value.')


def static_findings(data,policy):
    """Require a decision on new hardcoded declarations, overrides and local rules."""
    def identity(d):
        return digest([d[k] for k in ('path','selector','property','context','value','important')])
    known=Counter(map(identity,policy['definitions']))
    modules=set(policy['modules'])
    records={row['location']:row for row in data.get('authority',{}).get('definitions',[])}
    hardcoded={f['related'][0] for f in data['findings'] if f['kind']=='hardcoded-value'}
    unapproved_inline=unapproved_literals=0
    for d in data['declarations']:
        key=identity(d)
        if known[key]:
            known[key]-=1
            if d['id'] in records:
                records[d['id']]['approval']=policy['approval']
            continue
        unapproved_inline+=int(d['inline'])
        unapproved_literals+=int(d['id'] in hardcoded)
        kind='authority-drift' if d['path'] in modules else 'unapproved-local'
        data['findings'].append(issue(kind,d['path'],d['property'],d['consumers'],
            'Reuse an approved definition or review the scoped change.',line=d['line'],selector=d['selector']))
    data['metrics'].update(unapprovedInline=unapproved_inline,unapprovedHardcoded=unapproved_literals)
    if (data['pages']!=policy['pages'] or data.get('authority',{}).get('modules')!=policy['modules'] or list(map(identity,data['declarations']))!=list(map(identity,policy['definitions']))):
        data['gaps'].append('Review changed declaration or stylesheet order')
    if any(known.values()):
        data['gaps'].append('Approved declarations missing or changed')


def binding(home,plan,current):
    path=local(home,FILE)
    if not path.exists():
        return None
    require(current.get('authority')==vs.file_hash(path),'The authority changed. Scan again.')
    record=load(path)
    require(record['plan']==digest(plan) and record['standard']==current['standard']
            and record['branch']==current['branch'] and record['root']==current['root'],
            'Review changed application, branch, plan or style approvals.')
    return record


def register(home,plan,current,data,reviewed,owner):
    """Record a new application binding. Never rewrite a Phase 1 decision."""
    record=dict(plan=digest(plan),standard=current['standard'],branch=current['branch'],
                root=current['root'],entry=data['authority']['entry'],
                modules=data['authority']['modules'],pages=data['pages'],definitions=data['declarations'])
    require(reviewed==digest([data['revision'],record]) and isinstance(owner,str) and owner.strip(),
            'Review the exact style inventory and record owner approval.')
    require(not data['gaps'],'Resolve discovery gaps before binding the stylesheet.')
    path=local(home,FILE)
    require(current.get('authority')==(vs.file_hash(path) if path.exists() else 'pending'),
            'The authority changed before publication.')
    previous=load(path) if path.exists() else None
    if previous:
        archive=local(home,'authority-'+digest(previous)+'.json')
        if not archive.exists():
            save(archive,previous)
        require(load(archive)==previous,'Damaged previous authority.')
    record.update(approval=reviewed,ownerDigest=digest(owner),at=datetime.now(timezone.utc).isoformat(),
                  previous=digest(previous) if previous else None)
    save(path,record)
    return record


def review(plan,current,data):
    return digest([data['revision'],dict(plan=digest(plan),standard=current['standard'],branch=current['branch'],
                root=current['root'],entry=data['authority']['entry'],
                modules=data['authority']['modules'],pages=data['pages'],definitions=data['declarations'])])


def hook_scan(root,home,plan,current,model,settings,affected):
    data=inspect(root,home,plan,current,model)
    record=binding(home,plan,current)
    if record:
        static_findings(data,record)
    else:
        data['gaps'].append('Review and bind the central stylesheet before enforcement')
    approved=applicable(plan,model)
    queries={p:probes(data,plan,model,p,approved) for p in affected}
    return data,dict(settings,_cascade=queries)


def finish(home,report,pages,queries,edit):
    import style_health
    prior=style_health.snapshot(home,report['revision'])
    if prior and prior.get('current',{}).get('corrections'):
        row=prior['current']
        report['corrections']=row['corrections']
        retained='attempts verified rollbacks beforeBytes afterBytes capturedPages equivalentPages unexpectedPixels layoutShifts functionalRegressions accessibilityRegressions approvedDifferences approvedPixels cleanupMs'
        report['extra']={k:row['metrics'][k] for k in retained.split() if k in row['metrics']}
    verified=0
    for row in pages:
        page=row['page']
        observed=row.pop('styleObservation',None)
        prior_gaps=len(report['gaps'])
        if queries.get(page):
            resolve(report,queries[page],observed,page)
        else:
            report['gaps'].append('No mapped style observation on '+page)
        if len(report['gaps'])==prior_gaps and row['checks'] and all(c['outcome']=='Match' for c in row['checks']):
            verified+=1
    m=report['metrics']
    issues=[f for f in report['findings'] if f['kind'] in
            ('external-token','authority-drift','unapproved-local','confirmed-conflict','rendered-deviation','competing-authority','circular-token','undefined-token')]
    m.update(affectedPages=len(edit['affected']),verifiedPages=verified,
             conflicts=sum(f['kind']=='confirmed-conflict' for f in issues),
             assessed=len(report['declarations']))
    if not report.get('proof'):
        m.pop('conflicts',None)
    if len(pages)==len(report['pages']) and not report['gaps'] and verified==len(pages):
        covered={(p['winner']['id'],p['page']) for p in report.get('proof',[])}
        report['complete']=bool(covered) and not issues and not report['findings'] and all(
            d['consumers'] and all((d['id'],page) in covered for page in d['consumers'])
            for d in report['declarations'])
        if report['complete']:
            m['compliant']=m['assessed']
    if report.get('extra') and verified!=report['extra'].get('capturedPages'):
        report['extra'].pop('equivalentPages',None)
    if issues:
        report['gaps'].append('Review changed or conflicting rules in Style Health')
    key=digest(report)
    file=local(home,'style-inventory-'+key+'.json')
    if not file.exists():
        save(file,report)
    require(load(file)==report,'Style inspection record changed.')
    style_health.record(home,dict(report,evidence=key))
    return list(dict.fromkeys(report['gaps']))
