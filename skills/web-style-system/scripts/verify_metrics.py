
"""Reduce local, integrity-checked evidence to a portable allowlist for the shared calculator."""
from collections import Counter
from datetime import date, datetime, timezone
import json
import os
import re
import subprocess

from verify_state import read_batch
from verify_state import HERE, context, digest, file_hash, load, load_snapshot, local, read_json, read_plan, require
from worksheet_io import scan_private

INVALID = (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError)
FILES = {'PAGE-VERIFICATION.pdf':'PDF', 'PAGE-VERIFICATION.md':'Report', 'AI-FIX-PROMPT.md':'Correction prompt'}
ORIGINS = ('Stop','PostToolUse','watch','manual')
INVENTORY_GAP = 'Missing or unreadable edit record. Totals cover known observations only.'


def time_string(value):
    t = datetime.fromisoformat(value)
    require(t.tzinfo is not None, 'Time zone missing.')
    return t.astimezone(timezone.utc).isoformat(timespec='milliseconds')


def safe(value):
    scan_private(value)
    text = json.dumps(value, ensure_ascii=True)
    # The serialized text is ASCII. Only scan for boundaries if a possible
    # drive separator or home directory occurs anywhere, including in keys.
    folded = text.lower()
    possible_path = ':/' in text or ':\\' in text or '/users/' in folded or '/home/' in folded
    # This is a presence check. The final allowed character before @ proves
    # a nonempty local part without rescanning every suffix of a long label.
    require(not (possible_path and re.search(r'(?i)\b[a-z]:[/\\]|/(users|home)/', text))
            and ('@' not in text or not re.search(r'[\w.+-]@[\w.-]+\.\w+', text)),
            'Private path or identifier.')
    return value


def valid_number(n):
    # Keep counts exact in the JavaScript calculator and reject infinities and NaN.
    return type(n) in (float,int) and 0<=n<2**53


def public_label(value):
    if not isinstance(value,str) or not value.strip() or not value.isprintable() or re.search(r'[?#@\\]',value):
        return False
    try:
        safe(value)
    except ValueError:
        return False
    return True


def exclusive_usage(usage):
    """Keep independent timings and token counts when optional pricing is unusable."""
    if not (isinstance(usage,dict) and usage.get('scope')=='exclusive-turn' and usage.get('source')=='client'
            and public_label(usage.get('model'))
            and all(type(usage.get(k)) is int and valid_number(usage[k]) for k in ('input','cached','output'))
            and usage['input']>=usage['cached']):
        return None
    tokens={k:usage[k] for k in ('input','cached','output','model')}
    try:
        priced=date.fromisoformat(usage.get('pricingDate'))
    except (TypeError,ValueError):
        return tokens
    if (priced.isoformat()==usage['pricingDate'] and valid_number(usage.get('cost'))
            and public_label(usage.get('pricingSource')) and public_label(usage.get('currency'))):
        tokens.update({k:usage[k] for k in ('cost','pricingSource','pricingDate','currency')})
    return tokens


def observation(folder, ledger):
    """Optional host measurements. Never trust cumulative counters or assign a thread total."""
    try:
        record=read_json(local(folder,'observation.v3.json',must_exist=True))
        require(record['ledgerSha256']==file_hash(ledger) and record['runId']==folder.name
                and record['schema']=='observation/3' and record['scope']=='single-edit','Wrong observation.')
        result={k:record[k] for k in ('turn','receipt') if valid_number(record.get(k))}
    except INVALID:
        return {}
    if usage:=exclusive_usage(record.get('usage')):
        result['usage']=usage
    return result


def picture(img, prefix):
    if not img:
        return None
    name=img['path']
    require(re.fullmatch(r'[\w-]+\.(?:png|jpe?g|webp)',name,re.I),'Invalid image name.')
    return prefix+name


def check_rows(run, prefix):
    style=run.get('standard') or {}
    impact=run['impact']
    standard=impact['standard'] if 'standard' in impact else digest(style)
    rules={rule['id']:rule for rule in style.get('rules',[])}
    checks=[]
    for page in run['pages']:
        ctx=page['context']
        key=page['page']
        require(page['revision']==run['candidate']['revision'] and ctx['page']==page['route'],
                'Inconsistent page context.')
        pairs={p['check']:p for p in page['comparisons']}
        for c in page['checks']:
            rule=rules.get(c['ruleId'],{})
            if run.get('governance') and 'binding' in c:
                rule=dict(rule,expected=c['binding']['expected'])
            pair=pairs.get(c['id'],{})
            expected=c['expected']
            actual=c['observed']
            measured=bool(expected and actual and page['images'] and page.get('engineVersion')
                          and c['context']==ctx==pair.get('context') and c['evidence']==page['images']
                          and pair.get('current')==page['images'][0] and rule.get('expected')==expected
                          and all(isinstance(actual.get(k),str) and actual[k] for k in expected))
            status=c['outcome']
            spec=rule.get('rule',{})
            absent='visual' in spec and type(c.get('instances'))==int and c['instances']!=1
            if absent:
                require(status=='Adjust' and not actual and page['images'] and page.get('engineVersion')
                        and c['context']==ctx==pair.get('context') and c['evidence']==page['images']
                        and pair.get('current')==page['images'][0],'Missing presence evidence.')
            require(status in ('Match','Adjust','Unverified') and (not actual or measured)
                    and (status=='Unverified' or measured or absent)
                    and (status!='Match' or pair.get('reference')), 'Invalid check evidence.')
            fit='Unknown' if not measured else ('Review' if any(x.startswith(c['id']+' ') for x in page['concerns'])
                                                else 'Confirmed')
            component=rule.get('component') or c.get('selector') or c['ruleId']
            if 'actionGroup' in rule.get('rule',{}):
                layout=c.get('layout')
                if layout:
                    import verify_layout
                    require(layout==verify_layout.evaluate(rule['rule']['actionGroup'],layout['facts'])
                            and (not layout['problems'] or status=='Adjust'),'Invalid action pair.')
                    if layout['problems']:
                        fit='Review'
                else:
                    require(status!='Match','Missing action pair.')
                    fit='Unknown'
            # A shared rule across routes is one issue per comparable role, state and property.
            group=digest([standard,component,c['ruleId'],
                          {k:v for k,v in ctx.items() if k!='page'}])
            checks.append(dict(page=key,rule=c['ruleId'],status=status,measured=measured,component=component,
                               context=ctx,group=group,fit=fit,approval=c['approval'],reason=c['reason'],
                               expected=expected,observed=actual,tolerance=rule.get('tolerance',{}),
                               differences=c.get('differences',[]),reference=picture(pair.get('reference'),prefix),
                               current=picture(pair.get('current'),prefix),before=picture(page.get('before'),prefix),
                               images=[picture(img,prefix) for img in page['images']]))
            if status == 'Adjust':
                from verify_review import explain
                checks[-1]['description'] = explain(run, page, c)[1]
            if 'button' in c:
                import verify_buttons
                geometry=c['button']
                require(isinstance(geometry,dict)
                        and geometry==verify_buttons.grade(geometry.get('facts'),verify_buttons.policy(spec,expected))
                        and (geometry['status']=='Unverified' or measured)
                        and (geometry['status']=='Match' or status!='Match')
                        and (geometry['status']!='Adjust' or status=='Adjust'), 'Invalid button evidence.')
                checks[-1]['button']=geometry
            if c.get('layout'):
                checks[-1]['layout']=c['layout']
            row=checks[-1]
            if run.get('governance') and 'binding' in c:
                row['binding']=c['binding']
                if c.get('highlight'):
                    img=c['highlight']
                    require(run['artifacts'][img['path']]==img['sha256'],'Missing highlighted difference.')
                    row['highlight']=picture(img,prefix)
            if 'baseOutcome' in c:
                row['baseOutcome']=c['baseOutcome']
            if 'accessibility' in spec and expected:
                import verify_access
                access=c['access']
                require(access==verify_access.grade(spec['accessibility'],{a['check']:a['observed'] for a in access}),
                        'Invalid accessibility evidence.')
                row['access']=access
            if 'visual' in spec and expected:
                visual=c['visual']
                tiles=visual['tiles']
                require(visual['schema']=='visual/1' and visual['status'] in ('Match','Adjust','Unverified'),
                        'Invalid visual status.')
                if visual['status']=='Match':
                    require(tiles and [t['offset'] for t in tiles]==page['offsets'] and not visual['missing']
                            and not any(t['exceeds'] for t in tiles)
                            and visual['policy']==spec['visual']
                            and all(abs(x)<=spec['visual']['geometry'] for x in visual['delta']),
                            'Incomplete visual proof.')
                views=[]
                for tile in tiles:
                    i=page['offsets'].index(tile['offset'])
                    require(tile['current']==page['images'][i] and (i or tile['reference']==pair['reference'])
                            and tile['exceeds']==(tile['changed']>spec['visual']['pixels']),
                            'Inconsistent visual comparison.')
                    for img in [tile['diff']]+([tile['reference']] if i else []):
                        require(run['artifacts'][img['path']]==img['sha256'],'Missing comparison artifact.')
                    views.append(dict(tile,**{k:picture(tile[k],prefix) for k in ('current','reference','diff')}))
                row['visual']=dict(visual,tiles=views,required=len(page.get('offsets',[])) or 1,
                                   noReference=measured and not pair.get('reference'))
            if 'visual' in row or 'access' in row:
                states=[x['status'] for x in row.get('access',[])]
                if 'visual' in row:
                    states.append(row['visual']['status'])
                require((status!='Match' or set(states)=={'Match'}) and
                        ('Adjust' not in states or status=='Adjust'),'Inconsistent extended status.')
    require(run['checks']==[c for p in run['pages'] for c in p['checks']] and
            set(run['impact']['affected'])=={p['page'] for p in run['pages']},'Inconsistent ledger.')
    return checks


def evidence(home, edit, run, *, dashboard=True):
    rid=run['runId']
    require(re.fullmatch('[0-9a-f]{32}',rid) and run['editId']==edit['id'] and run['impact']==edit,
            'Invalid receipt owner.')
    prefix='runs/'+rid+'/'
    if 'imageStore' in run:
        prefix='exports/'+rid+'/'
        if dashboard:
            import verify_images
            verify_images.check_export(local(home,'exports/'+rid,must_exist=True),run)
    folder=home/'runs'/rid
    links={FILES[k]:prefix+k for k in run['artifacts'] if k in FILES}
    links['Evidence']='runs/'+rid+'/page-verification.json'
    checks=check_rows(run,prefix)
    summary=run['summary']
    count=Counter(c['status'] for c in checks)
    require(all(summary['counts'][k]==count[k] for k in ('Match','Adjust','Unverified'))
            and valid_number(summary['elapsedMs']),'Invalid counts or timing.')
    expected=edit.get('expected')
    if expected is not None:
        require(Counter((p,r) for p,rules in expected.items() for r in rules)==
                Counter((c['page'],c['rule']) for c in checks),'Wrong check scope.')
    outcome=summary['outcome']
    if outcome=='Verified for the recorded scope':
        require(checks and count['Match']==len(checks) and not summary['coverageGaps'],'Unsupported pass.')
        outcome='Verified'
    require(outcome in ('Verified','Needs adjustment','Incomplete'),'Unknown outcome.')
    style=run.get('standard') or {}
    engine=', '.join(sorted({p['engineVersion'] for p in run['pages'] if p.get('engineVersion')}))
    artifacts=3+int(count['Adjust']>0)
    valid=len(links)
    for c in checks:
        if 'visual' in c:
            artifacts+=c['visual']['required']*2-1
            valid+=sum(1+int(i['offset']!=c['context']['scroll']['y']) for i in c['visual']['tiles'])
    for page in run['pages']:
        # Require the scroll capture set plus an approved reference for each required comparison.
        artifacts+=max(1,len(page['images']))+len(page['checks'])
        valid+=len(page['images'])+sum(bool(p['reference']) for p in page['comparisons'])
    result=dict(run=rid,links=links,origin=run['trigger'] if run['trigger'] in ORIGINS else 'unknown',
                checks=checks,outcome=outcome,action=summary['nextAction'],full=run['full'],
                version=style.get('version'),approvalScope=style.get('approval',{}).get('scope'),
                exceptions=style.get('exceptions',[]),deferrals=style.get('deferrals',[]),
                owner=summary.get('ownerAcceptance','Unknown'),engine=engine,
                internal=summary['elapsedMs'],validArtifacts=valid,requiredArtifacts=artifacts,
                conditions=digest([p['context'] for p in run['pages']])[:10])
    if dashboard:
        from verify_reports import review_notes
        result.update(notes=review_notes(home,run),**observation(folder,folder/'page-verification.json'))
        if any("objectReview" in page for page in run["pages"]):
            from object_review import _example, totals
            objects=totals(run["pages"])
            require(objects is not None and (not objects["open"] and objects["scopeKnown"]
                    or outcome != "Verified"), "Incomplete object coverage cannot pass.")
            if objects["open"] and "openRows" not in objects:
                # Earlier receipts have all private results but only 3 preview rows.
                # Project safe identifiers without copying selectors or measured values.
                objects["openRows"]=[_example(dict(r,pageId=p["page"],state=p["context"]["state"]),r["status"])
                                     for p in run["pages"] for r in p["objectResults"]
                                     if r["status"]!="verified"]
            result["objectReview"]=objects
            # Keep page-level evidence separate. A matched rule cannot clear a kept
            # sibling, and one open view must not invalidate every page in an edit.
            result["objectPages"]=[dict(page=p["page"], open=p["objectReview"]["open"],
                                        scopeKnown=p["objectReview"]["scopeKnown"])
                                   for p in run["pages"]]
    if dashboard and 'receipt' not in result and run['trigger'] in ('Stop','PostToolUse','watch'):
        # Timestamp of first observation through the original receipt write is only an estimate.
        when=(home/'results'/(edit['id']+'.json')).stat().st_mtime
        delay=when-datetime.fromisoformat(edit['time']).timestamp()
        if 0<=delay<86400:
            result.update(receipt=round(delay*1000,2),estimated=True)
    if run.get('governance'):
        result['governanceId']=run['governance']['identity']
    import verify_lists
    problems = verify_lists.gaps(run['pages'], style)
    require(all(p in summary['coverageGaps'] for p in problems), 'Missing list coverage gap.')
    if dashboard and any(p.get('listControls') or p.get('listCandidates') for p in run['pages']):
        import list_metrics
        views = list_metrics.views(run, prefix, checks)
        if views:
            result['listControls'] = views
    return safe(result)


def gap(row, edit, plan, outcome):
    rules=edit.get('expected')
    if rules is None:
        known={p['id']:p['rules'] or [None] for p in plan['pages']}
        rules={p:known[p] for p in row['affected'] if p in known}
    row['scopeUnknown']=not rules or set(rules)!=set(row['affected']) or bool(edit.get('gaps'))
    checks=[dict(page=page,rule=rule,measured=False,status=outcome)
            for page,ids in rules.items() for rule in ids]
    row.update(checks=checks,outcome=outcome,validArtifacts=0,requiredArtifacts=3+len(rules)+len(checks),
               action='Check the trigger and review the current source. Preserve the earlier gap.')


def read_history(read, edits, parallel):
    return read_batch(read, edits, parallel)


def records(home, plan, state, warnings, current_only=False, dashboard=True):
    from verify import history_receipt
    source=state.get('source',{})
    pending=state.get('pending') or {}
    current_revision=digest(source)
    interruptions={p.stem for p in local(home,'interruptions').glob('*.json')}
    results={p.stem:p for p in local(home,'results').glob('*.json')}
    rows=[]
    # The sequence belongs to the working copy across branches, before filtering.
    sequences=set()
    last_sequence=state.get('sequence',0)
    edits=list(local(home,'edits').glob('*.json'))
    # An unmatched receipt may duplicate any run. Resolve ownership in full.
    skip_history=current_only and results.keys()<={p.stem for p in edits}
    def read(path):
        notes=set()
        order=None
        try:
            edit_snapshot=load_snapshot(path)
            edit=edit_snapshot[0]
            require(edit['id']==path.stem and re.fullmatch('[0-9a-f]{32}',edit['id'])
                    and type(edit['eligible']) is bool and isinstance(edit['affected'],dict)
                    and re.fullmatch('[0-9a-f]{64}',edit['source']),'Invalid edit.')
            seq=edit.get('sequence',0)
            require(type(seq) is int,'Invalid order.')
            if 'sequence' in edit or edit.get('schema')=='edit/3':
                # A lost checkpoint can restart numbering. Keep readable history by ID.
                order=seq
            if edit.get('root',source.get('root'))!=source.get('root') or edit.get('branch',source.get('branch'))!=source.get('branch'):
                notes.add('Other branch or working copy excluded.')
                return order,None,notes
            row=safe(dict(id=edit['id'],eligible=edit['eligible'],at=time_string(edit['time']),sequence=seq,
                          source=edit['source'],observer=edit.get('trigger','unknown'),origin=None,
                          changes=edit['changes'],affected=list(edit['affected']),paths=edit['affected'],
                          excluded=edit.get('excluded',[]),gaps=edit.get('gaps',[]),links={},duplicates=0,
                          version=edit.get('version'),retryOf=edit.get('retryOf'),renamed=edit.get('renamed',{})))
            # Lookup still needs every journal entry for sequence, branch and
            # time ordering. Only explicit older owners can skip report I/O.
            if (skip_history and path.stem in results and edit.get('schema')=='edit/3' and 0<seq<last_sequence
                    and 'root' in edit and 'branch' in edit):
                return order,row,notes
            if path.stem in results:
                try:
                    run=history_receipt(home,edit_snapshot)
                    if run['candidate']['branch']!=source.get('branch'):
                        notes.add('Another branch excluded.')
                        return order,None,notes
                    row.update(evidence(home,edit,run,dashboard=dashboard))
                    row['scopeUnknown']=bool(row['gaps'])
                except INVALID:
                    notes.add('Invalid receipt or altered evidence. Review the affected source again.')
                    gap(row,edit,plan,'Invalid')
            else:
                outcome='Unknown'
                if path.stem in interruptions and load(home/'interruptions'/path.name)['editId']==path.stem:
                    outcome='Missing'
                elif path.stem==pending.get('id') and edit.get('schema')=='edit/3':
                    outcome='Pending' if row['observer'] in ('PostToolUse','watch') else 'Unknown'
                elif edit.get('schema')=='edit/3' and seq<state.get('sequence',0):
                    outcome='Missing'
                gap(row,edit,plan,outcome)
            if ('branch' not in edit or 'root' not in edit) and not row['origin'] and edit['source']!=current_revision:
                # Without a validated candidate or exact current snapshot, V2 cannot
                # establish which branch owns an observation with no usable receipt.
                notes.add('Unattributed historical edit excluded. Check its original working copy.')
                notes.add(INVENTORY_GAP)
                return order,None,notes
            row['kind']='shared' if len(row['affected'])>1 else 'one page'
            if row.get('full'):
                row['kind']='full'
            elif not row['eligible']:
                row['kind']='unresolved repeat'
            elif row['source']==edit.get('original'):
                row['kind']='restored'
            return order,row,notes
        except INVALID:
            notes.add(INVENTORY_GAP)
            return order,None,notes

    for seq,row,notes in read_history(read,edits,not current_only):
        warnings.update(notes)
        if seq is not None:
            if not 0<seq<=last_sequence or seq in sequences:
                warnings.add(INVENTORY_GAP)
            sequences.add(seq)
        if row is not None:
            rows.append(row)
    if len(sequences)!=last_sequence:
        warnings.add(INVENTORY_GAP)
    rows.sort(key=lambda r:(r['at'],r['sequence'],r['id']))
    known=set()
    by_run={}
    for row in rows:
        if row['eligible'] and row['source'] in known and not row.get('full'):
            row['kind']='restored'
        known.add(row['source'])
        if row.get('run'):
            by_run[row['run']]=row
    for path in results.values():
        if not (home/'edits'/path.name).is_file():
            try:
                rec=load(path)
                if rec['runId'] in by_run and rec==load(results[by_run[rec['runId']]['id']]):
                    by_run[rec['runId']]['duplicates']+=1
                    continue
                warnings.add('Unmatched result excluded.')
            except INVALID:
                warnings.add('Damaged result excluded.')
            if re.fullmatch('[0-9a-f]{32}',path.stem):
                warnings.add(INVENTORY_GAP)
    if current_only:
        # Never return a metadata-only row if the clock and journal disagree.
        return rows[-1:] if rows and rows[-1]['sequence']==last_sequence else []
    repeats=list(local(home,'repeats').glob('*.json'))
    if not repeats and (home/'repeat.json').exists():
        repeats=[home/'repeat.json']
    for path in repeats:
        try:
            rep=load(path)
            owner=by_run[rep['runId']]
            require(owner['outcome']=='Verified' and rep['checks']==len(owner['checks'])
                    and valid_number(rep['elapsedMs']),'Invalid reuse.')
            rows.append(dict(owner,id='repeat-'+digest(path.stem),at=time_string(rep['time']),eligible=False,
                             reused=rep['checks'],internal=rep['elapsedMs'],kind='unchanged',origin='manual',
                             retryOf=owner['id'],receipt=None,turn=None,usage=None))
        except INVALID:
            warnings.add('Invalid repeat excluded.')
    times={f.stem:f for f in local(home,'timings').glob('*.json')}
    def timing(row):
        try:
            sample=load(times[row['id']])
            require(sample['schema']=='timing/3' and sample['id']==row['id'] and sample['run']==row['run']
                    and valid_number(sample['generation']),'Unrelated sample.')
            return row,sample['generation']
        except INVALID:
            return row,None

    measured=[row for row in rows if row['id'] in times]
    for row,generation in read_history(timing,measured,True):
        if generation is None:
            warnings.add('Invalid timing sample excluded.')
        else:
            row['generation']=generation
    return sorted(rows,key=lambda r:(r['at'],r['sequence'],r['id']))


def inventory(plan, source, rows):
    pages=[]
    for p in plan['pages']:
        key=p['id']
        ctx=context(plan,p)
        reviews=[r for r in rows if not r.get('reused') and key in r['affected']]
        latest=reviews[-1] if reviews else {}
        checks=[c for c in latest.get('checks',[]) if c['page']==key]
        worksheet=next((v for v in latest.get('objectPages',[]) if v['page']==key),None)
        if not worksheet and latest.get('objectReview'):
            worksheet=(latest['objectReview'] if len(latest['affected'])==1
                       else dict(open=None, scopeKnown=False))
        objects={}
        if worksheet:
            objects=dict(objectOpen=worksheet['open'],objectScopeKnown=worksheet['scopeKnown'])
        states = [(c.get('rule'), c['status']) for c in checks]
        for view in latest.get('listControls', []):
            if view['page'] == key:
                states.extend((view['rule'], role[field]) for role in view['roles']
                              for field in ('status', 'behavior') if role[field] != 'Absent')
        historical=next((r for r in reversed(reviews) if any(c['measured'] and c['page']==key
                         and c['context']==ctx for c in r['checks'])),None)
        deleted=p['file'] not in source.get('files',{})
        status='Unknown'
        if latest:
            status=latest['outcome']
            if any(c.get('context',ctx)!=ctx for c in checks) or deleted:
                status='Stale'
            elif latest['origin']:
                status=next((v for v in ('Adjust','Unverified') if any(value == v for _,value in states)),'Match')
                if status=='Match' and worksheet and (worksheet['open'] or worksheet['scopeKnown'] is not True):
                    status='Unverified'
        excluded=bool(rows and key in rows[-1]['excluded'])
        pages.append(dict(id=key,route=p['route'],context=ctx,contextId=digest([key,ctx]),
                          deleted=deleted,hasRules=bool(p['rules']),renamed=latest.get('renamed',{}).get(p['file']),
                          status='Excluded' if excluded else status,result=status,latest=latest.get('id'),
                          evidence=historical['id'] if historical else None,
                          measured=sum(c['measured'] for c in checks),required=len(p['rules'] or [None]),
                          unresolved=len({rule for rule,value in states if value != 'Match'}),
                          dependencies=list(source.get('pages',{}).get(key,{})),**objects))
    return safe(pages)


def summarize(data):
    # Run the very same module that drives offline date and trigger changes.
    program="""import {summarize} from './verify_metrics.mjs';
import {readFileSync} from 'node:fs';
process.stdout.write(JSON.stringify(summarize(JSON.parse(readFileSync(0,'utf8')))));"""
    proc=subprocess.run(['node','--input-type=module','-e',program],cwd=HERE,
                        input=json.dumps(data,allow_nan=False).encode(),timeout=30,capture_output=True)
    require(proc.returncode==0,'Cannot calculate dashboard metrics. Check Node and the local records.')
    return json.loads(proc.stdout)


def collect(home):
    from verify_hooks import now
    root=home.parents[2]
    config=load(local(home,'config.json'))
    require(config['root']==digest(str(root)),'Wrong project.')
    plan=read_plan(root,config['plan'])
    require(digest(plan)==config['planHash'],'Plan changed. Review setup.')
    state=load(local(home,'state.json'))
    source=state['source']
    require(source['root']==config['root'],'Wrong working copy.')
    warnings=set()
    rows=records(home,plan,state,warnings)
    last=next((r for r in reversed(rows) if not r.get('reused')),None)
    freshness='Unknown'
    if last:
        freshness='Current at refresh' if last['origin'] and last['source']==digest(source) else 'Stale'
        if last['outcome'] in ('Unknown','Pending'):
            freshness=last['outcome']
    pages=inventory(plan,source,rows)
    if INVENTORY_GAP in warnings:
        freshness='Unknown'
        for item in pages:
            item.update(status='Stale',result='Unknown',measured=0,unresolved=item['required'])
        for row in rows:
            row['inventoryUnknown']=True
    result=summarize(dict(schema='dashboard/3',fictional=bool(plan.get('fictional')),updated=now(),
                          revision=digest(source),freshness=freshness,rows=rows,warnings=sorted(warnings),
                          pages=pages,gaps=source['gaps'],
                          basis='Scoped edit journal, validated receipts and rendered checks. Manual baselines and unchanged retries excluded.'))
    if config.get('governance'):
        import verify_governance
        result['governance']=verify_governance.project(root,home,config,plan,state,rows,warnings)
    if plan.get("usability"):
        from usability import projection
        result['usability']=projection(home,digest(source),last['run']) if freshness=='Current at refresh' else None
    if "platforms" in plan:
        from platform_compare import projection
        result["platforms"] = projection(home, plan["platforms"])
    return result
