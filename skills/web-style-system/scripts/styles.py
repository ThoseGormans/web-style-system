"""Review and migrate the active local Verify project under separate write grants."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
from time import perf_counter

import verify
import verify_state as vs
from verify_state import digest, load, local, require, save
import style_authority as authority
import style_transaction as transaction
import style_preserve as preserve
import style_health


def capture(root,plan,revision,standard,folder,overlay=None):
    from style_render import render
    return render(root,plan,revision,standard,folder,overlay=overlay)


def state(root,home):
    config=load(local(home,'config.json'))
    return verify.snapshot(root,config)


def family(value):
    """Keep reviewed tokens within the same simple CSS value type."""
    if isinstance(value,str) and re.fullmatch(r'#(?:[a-fA-F0-9]{3,4}|[a-fA-F0-9]{6}|[a-fA-F0-9]{8})',value):
        return 'color'
    if isinstance(value,str) and re.fullmatch(r'[0-9]{1,7}(?:[.][0-9]{1,6})?(?:px|rem|em|%)?',value):
        return 'length' if value[-1] in 'xm%' else 'number'
    return None


def proposal(data,token,value,*,reuse=None,only=None,introduce=None,root_dir=None):
    sources={s['path'] for s in data['sources'] if s['ownership'] in ('application-owned','shared')
             and s['path'] in data['authority']['modules']}
    require(not only or len(set(only))==len(only),'Choose each declaration once.')
    require(not reuse or (only and not token and value is None),'Select exact literal IDs and one token.')
    if introduce is not None:
        require(not token and not reuse and only and value is None and
                re.fullmatch(r'--[a-zA-Z_][a-zA-Z0-9_-]{0,79}',introduce) and
                introduce not in data['tokens'],'Choose an unused semantic token and specific declarations.')
        selected=[d for d in data['declarations'] if d['id'] in only]
        require(len(selected)==len(only) and all(d['path'] in sources and d['consumers'] and not d['context']
                and not d['inline'] and not d['important'] and not d['selector'].startswith('@')
                and not d['property'].startswith('--') and family(d['value'])
                and d['value']==selected[0]['value'] for d in selected),'Select matching maintained literals.')
        literal=selected[0]['value']
        require(not any(d['property'].startswith('--') and d['value']==literal for d in data['declarations']),
                'Review the matching token for reuse before creating another.')
        entry=data['authority']['entry']
        source=vs.state_bytes(local(root_dir,entry,must_exist=True)).decode('utf8')
        eol='\r\n' if '\r\n' in source else '\n'
        inserted=eol+':root{'+introduce+':'+literal+';}'+eol
        edits=[dict(id='token-'+digest(introduce)[:16],path=entry,kind='define-token',start=len(source),
                    end=len(source),before='',after=inserted)]
        for d in selected:
            edits.append(dict(id=d['id'],kind='reuse-token',path=d['path'],start=d['valueStart'],
                              end=d['valueEnd'],before=literal,after='var('+introduce+')'))
        return edits
    if not token and not reuse:
        require(value is None,'Select a token for a value change.')
        options=[e for e in data['edits'] if e['path'] in sources and (not only or e['id'] in only)]
        require(not only or len(options)==len(only),'Review the exact cleanup candidates.')
        return options if only else options[:1]
    name=reuse or token
    rows=[d for d in data['declarations'] if d['property']==name]
    require(re.fullmatch('--[a-zA-Z_][a-zA-Z0-9_-]*',name) and len(rows)==1
            and rows[0]['selector']==':root' and rows[0]['path'] in sources
            and not rows[0]['context'] and not rows[0]['important'] and rows[0]['consumers']
            and family(rows[0]['value']),'Review a single maintained root token with a simple value.')
    root=rows[0]
    if reuse:
        # Equal values identify candidates. Only the selected IDs establish shared intent.
        selected=[d for d in data['declarations'] if d['id'] in only]
        require(len(selected)==len(only),'Review the exact source declarations.')
        edits=[]
        for d in selected:
            central=d['path'] in sources
            require((central or (d['ownership']=='application-owned' and len(d['consumers'])==1))
                    and d['path'].endswith('.css') and not d['property'].startswith('--')
                    and d['value']==root['value'] and not d['context'] and not d['important']
                    and not d['inline'] and not d['selector'].startswith('@') and d['consumers']
                    and set(d['consumers'])<=set(root['consumers']),'Review literal scope, value and ownership.')
            edits.append(dict(id=d['id'],kind='reuse-token' if central else 'local-token',path=d['path'],
                              start=d['valueStart'],end=d['valueEnd'],before=d['value'],after='var('+name+')'))
        return edits
    require(not only and family(value)==family(root['value']) and value!=root['value']
            and data['tokens'][token]['references'],'Review a different value of the same token type and its consumers.')
    return [dict(id=root['id'],kind='shared-token',path=root['path'],start=root['valueStart'],
                 end=root['valueEnd'],before=root['value'],after=value)]


def affected(data,edits,token):
    if token:
        return authority.trace(data,token)
    spans={(e['path'],e['start']) for e in edits}
    return authority.describe(data,[d for d in data['declarations'] if
        (d['path'],d['start']) in spans or (d['path'],d['valueStart']) in spans])


def validate_preview(home,request):
    """Refuse a lost or altered preview, even when original application bytes still match."""
    folder=local(home,request['proofPath'],must_exist=True)
    record=load(local(folder,'report.json',must_exist=True),expected_digest=request['proof'])
    require(record['status']=='Preview' and record['passed'] is True and not record['findings']
            and record['baseline']==request['baseline'] and record['revision']==request['revision'],
            'Preview no longer matches the review.')
    for row in record['artifacts']:
        for item,key in ((row,'preview'),(row['capture'],'image')):
            require(vs.file_hash(local(folder,item[key],must_exist=True))==item['sha256'],
                    'Changed preview evidence. Review a new batch.')


def evidence(home,data):
    key=digest(data)
    path=local(home,'style-inventory-'+key+'.json')
    if not path.exists():
        save(path,data)
    require(load(path)==data,'Style evidence changed.')
    style_health.record(home,dict(data,evidence=key))
    return path.name


def batch(root,home,plan,current,data,args):
    from style_render import permitted
    require(permitted(plan) and not data['gaps'] and not current['differentIndex']
            and not data['exceptions'] and not current.get('governance')
            and not any(f['kind'] in ('external-token','unapproved-local','authority-drift','circular-token',
                                       'undefined-token') for f in data['findings']),
            'Resolve coverage, ownership, governance or approval gaps before writing.')
    revision=digest(current)
    capture_ms=0
    verification_ms=0
    def check(snapshot):
        return state(root,home)[1]==snapshot
    def render(snapshot,overlay=None):
        nonlocal capture_ms
        start=perf_counter()
        bundle=capture(root,plan,digest(snapshot),current['standard'],local(home,'capture-'+vs.new_id()),overlay)
        capture_ms+=(perf_counter()-start)*1000
        require(bundle['revision']==digest(snapshot) and bundle['approval']==current['standard']
                and {p['id']:p['route'] for p in plan['pages']}=={c['id']:c['page'] for c in bundle['captures']}
                and bool(bundle.get('preview'))==bool(overlay) and check(snapshot),'Incomplete or changing source coverage.')
        return bundle
    if args.command=='preview':
        edits=proposal(data,args.token,args.value,reuse=args.reuse,only=args.only,introduce=args.introduce,root_dir=root)
        require(edits,'No eligible changes.')
        require(not args.targets or args.token,'Cleanup cannot authorize differences.')
        before=render(current)
        folder='original-'+vs.new_id()
        baseline=preserve.freeze(local(home,folder),before)
        _,overlay=transaction._build(root,home,edits,revision)
        candidate=render(current,overlay)
        allowed={}
        intended=vs.read_json(local(root,args.targets,must_exist=True)) if args.targets else {}
        require(isinstance(intended,dict),'Specify case IDs and expected element properties.')
        if args.token:
            for case in candidate['captures']:
                key=case['id']
                if key in intended:
                    allowed[key]=dict(approval='proposed-'+digest(intended),items=intended[key],
                                      imageSha256=vs.file_hash(Path(case['image'])))
            require(set(allowed)==set(intended),'Unknown target case.')
        trial=preserve.compare(local(home,folder),baseline,candidate,allowed)
        if not trial['passed'] or (args.token and not allowed):
            return dict(passed=False,status='Review the preview and exact intended properties.',comparison=trial)
        request=dict(revision=revision,folder=folder,baseline=baseline,allowed=allowed,
                     token=args.token,value=args.value,reuse=args.reuse,only=args.only,introduce=args.introduce,
                     proofPath=trial['path'],proof=digest(trial))
        preview=transaction.prepare(root,home,edits,digest(request))
        request['preview']=preview
        key=digest(request)
        save(local(home,'proposal-'+key+'.json'),request)
        impact=affected(data,edits,args.token)
        return dict(review=key,baseline=folder,comparison=trial,edits=edits,scopes=preview['requiredScopes'],
                    impact=impact['pages'],routes=impact['routes'],selectors=impact['selectors'],
                    counts=impact['counts'],targets=allowed)
    require(isinstance(args.reviewed,str) and re.fullmatch('[a-f0-9]{64}',args.reviewed),'Supply the approved batch digest.')
    request=load(local(home,'proposal-'+args.reviewed+'.json'),expected_digest=args.reviewed)
    preview=request.pop('preview')
    edits=proposal(data,request['token'],request['value'],reuse=request['reuse'],only=request['only'],
                   introduce=request.get('introduce'),root_dir=root)
    require(request['revision']==revision and preview['revision']==digest(request)
            and preview==transaction.prepare(root,home,edits,digest(request)),
            'Review the updated sources before changing them.')
    validate_preview(home,request)
    folder=local(home,request['folder'],must_exist=True)
    def compare(snapshot,allowed=None):
        nonlocal verification_ms
        captured=render(snapshot)
        start=perf_counter()
        proof=preserve.compare(folder,request['baseline'],captured,allowed)
        verification_ms+=(perf_counter()-start)*1000
        return proof
    require(bool(request['allowed'])==bool(request['token']),'Missing approved targets.')
    require(compare(current)['passed'],'Recheck the original baseline before applying.')
    require(not args.repeat_once or (plan.get('fictional') is True and preview['requiredScopes']==['consolidate']
            and len(edits)==1 and edits[0]['kind']=='duplicate-declaration'),
            'Only an identical duplicate can receive a one-time recurrence grant.')
    grant=transaction.authorize(root,home,preview,preview['reviewed'],args.scope,args.owner)
    expected=deepcopy(current)
    for row in preview['files']:
        expected['files'][row['path']]=row['after']
    started=perf_counter()
    def verify_batch():
        require(check(expected),'Unexpected source change.')
        outcome=compare(expected,request['allowed'])
        require(check(expected),'Source changed during comparison.')
        return outcome
    result=transaction.apply(root,home,preview,grant,verify_batch,guard=lambda:check(current),
                             restore_verify=lambda:compare(current))
    plan,after,model,problem=state(root,home)
    data2=authority.inspect(root,home,plan,after,model,full=True)
    if result['passed']:
        require(after==expected,'Review the source changed after verification.')
        updated=authority.register(home,plan,after,data2,authority.review(plan,after,data2),args.owner)
        authority.static_findings(data2,updated)
        bound=state(root,home)[1]
        data2['revision']=digest(bound)
        if args.repeat_once:
            for row in preview['files']:
                bound['files'][row['path']]=row['before']
            save(local(home,'style-repeat.json'),dict(id=vs.new_id(),source=digest(bound),batch=result['id'],
                 config=digest(load(local(home,'config.json'))),review=args.reviewed,owner=digest(args.owner)))
    else:
        data2['gaps'].append('Review unsuccessful batch and restoration evidence')
    proof=result.get('verification') or {}
    data2['extra']=dict(proof.get('metrics',{}),captureMs=round(capture_ms,2),
                        verificationMs=round(verification_ms,2),
                        rollbacks=int(result['status']=='rolledBack'),beforeBytes=data['metrics']['cssBytes'],
                        afterBytes=data2['metrics']['cssBytes'],cleanupMs=round(1000*(perf_counter()-started),2),
                        affectedPages=len(plan['pages']))
    data2['corrections']=[dict(id=result['id'],status=result['status'],path=f['path']) for f in preview['files']]
    result['inventory']=evidence(home,data2)
    import verify_reports
    verify.inventory(root,home,load(local(home,'config.json')),'manual',observe=True)
    verify_reports.dashboard(home)
    return result


def repeat(root,home,config,turn):
    """Consume one explicit grant for a repeated, byte-identical duplicate on a paired event."""
    file=local(home,'style-repeat.json')
    if not file.exists() or not turn:
        return
    record=load(file)
    spent=local(home,'style-spent-'+digest(record)+'.json')
    if spent.exists() or record['config']!=digest(config):
        return
    saved=verify.read_state(home)
    edit=saved.get('pending') or {}
    if (turn not in saved.get('pendingTurns',[]) or edit.get('trigger')!='PostToolUse'
            or saved.get('interrupted')==edit.get('id') or not edit.get('eligible')
            or edit.get('source')!=record['source']):
        return
    plan,current,model,problem=state(root,home)
    if problem or digest(current)!=record['source'] or current.get('governance') or plan.get('fictional') is not True:
        return
    original=load(local(home,'proposal-'+record['review']+'.json'),expected_digest=record['review'])
    prior=original['preview']
    require(prior['requiredScopes']==['consolidate'] and not original['allowed']
            and prior['reviewed']==record['batch'] and
            transaction._read(home,record['batch'])['status']=='verified','Invalid prior cleanup.')
    validate_preview(home,original)
    report=authority.inspect(root,home,plan,current,model,full=True)
    require(not report['gaps'] and not report['exceptions'] and authority.binding(home,plan,current),
            'Incomplete repeat evidence.')
    edits=proposal(report,None,None,only=original['only'])
    preview=transaction.prepare(root,home,edits,digest([edit['id'],record]))
    require(preview['edits']==prior['edits'] and preview['binding']==prior['binding']
            and all(a['after']==b['after'] for a,b in zip(preview['files'],prior['files'])),
            'Review the changed proposal.')
    save(spent,dict(edit=edit['id'],decision=digest(record)))
    def render(snapshot):
        bundle=capture(root,plan,digest(snapshot),current['standard'],local(home,'capture-'+vs.new_id()))
        require('preview' not in bundle and bundle['revision']==digest(snapshot) and
                state(root,home)[1]==snapshot,'Changed conditions during repeat.')
        return bundle
    before=render(current)
    require(preserve.compare(local(home,original['folder']),original['baseline'],before)['passed'],
            'Original appearance changed.')
    folder=local(home,'original-'+vs.new_id())
    baseline=preserve.freeze(folder,before)
    expected=deepcopy(current)
    for row in preview['files']:
        expected['files'][row['path']]=row['after']
    grant=transaction.authorize(root,home,preview,preview['reviewed'],['consolidate'],record['owner'])
    result=transaction.apply(root,home,preview,grant,lambda:preserve.compare(folder,baseline,render(expected)),
        guard=lambda:state(root,home)[1]==current,restore_verify=lambda:preserve.compare(folder,baseline,render(current)))
    updated=state(root,home)[1]
    data=authority.inspect(root,home,plan,updated,model,full=True)
    data['extra']=dict((result.get('verification') or {}).get('metrics',{}),attempts=1,
                       verified=int(result['passed']),rollbacks=int(result['status']=='rolledBack'))
    data['corrections']=[dict(id=result['id'],status=result['status'],path=f['path']) for f in preview['files']]
    evidence(home,data)
    require(result['passed'] and updated==expected,'Review unsuccessful repeat correction.')


def run(args):
    root=Path(args.project).resolve(strict=True)
    if args.command=='discover':
        import style_scan
        return style_scan.scan(root,args.source,None)
    home=vs.storage(root)
    with vs.lock(home):
        if args.command=='revoke':
            file=local(home,'style-repeat.json')
            if file.exists():
                save(local(home,'style-spent-'+digest(load(file))+'.json'),dict(revoked=True))
            return dict(status='Disabled')
        if args.command=='recover':
            return transaction.recover(root,home)
        transaction.require_settled(home)
        plan,current,model,problem=state(root,home)
        data=authority.inspect(root,home,plan,current,model,full=True)
        require(state(root,home)[1]==current,'Source changed during review.')
        if args.command=='explain':
            require(args.name,'Choose a token, selector or page ID.')
            return authority.trace(data,args.name)
        review=authority.review(plan,current,data) if 'authority' in data and not data['gaps'] else None
        if args.command=='bind':
            require(review and args.reviewed==review,'Review the exact complete inventory before binding.')
            return dict(approval=authority.register(home,plan,current,data,args.reviewed,args.owner)['approval'])
        try:
            record=authority.binding(home,plan,current)
        except ValueError:
            if args.command!='scan':
                raise
            record=None
        if record:
            authority.static_findings(data,record)
        if args.command=='scan':
            return dict(inventory=evidence(home,data),review=review,
                        bound=bool(record),pages=len(data['pages']),metrics=data['metrics'],
                        candidates=[e['id'] for e in data['edits']] if not data['gaps'] else [],
                        findings=len(data['findings']),gaps=data['gaps'])
        require(record and not problem,'Review and bind the inventory first.')
        if args.command=='suggest':
            return authority.suggest(data,args.name,args.value)
        return batch(root,home,plan,current,data,args)


def parse(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['discover','scan','suggest','explain','bind','preview','apply','recover','revoke'])
    parser.add_argument('--project',default='.')
    for name in ['token','reuse','introduce','value','targets','reviewed','owner','name']:
        parser.add_argument('--'+name)
    parser.add_argument('--source',action='append',help='Project-relative source directory for initial discovery.')
    parser.add_argument('--scope',action='append')
    parser.add_argument('--only',action='append',help='Exact declaration or cleanup ID. Repeat for each selection.')
    parser.add_argument('--repeat-once',action='store_true')
    args=parser.parse_args(argv)
    fields={'discover':{'source'},'apply':{'scope','repeat_once','owner','reviewed'},'bind':{'owner','reviewed'},
            'suggest':{'name','value'},'explain':{'name'},'preview':{'token','value','reuse','introduce','targets','only'}}
    for key,value in vars(args).items():
        if value is not None and value is not False:
            require(key in {'command','project'}|fields.get(args.command,set()),'Remove unrelated command options.')
    return args


if __name__=='__main__':
    try:
        result=run(parse())
        print(json.dumps(result,indent=2))
        if isinstance(result,dict) and result.get('passed') is False:
            raise SystemExit(1)
    except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,RuntimeError,ImportError) as exc:
        raise SystemExit(str(exc) if type(exc) is ValueError else 'Unverified. Inspect local source and evidence.')
