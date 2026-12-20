"""Optional local usability review. Never authorizes application changes."""
import json
import re
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import verify
import verify_state as state
from verify_state import local, require, digest, save, load, file_hash, atomic
from verify_metrics import safe, INVALID, read_history
from worksheet_io import parse_json


# Keep the public review helpers available without loading them on lookup.
def __getattr__(name):
    if name in ("analyze", "KINDS"):
        import usability_measure
        return getattr(usability_measure, name)
    if name in ("build", "CHOICES"):
        import usability_review
        return getattr(usability_review, name)
    raise AttributeError(name)


def now():
    return datetime.now(timezone.utc).isoformat()


def inventory(plan, source):
    from usability_measure import KINDS
    spec = plan['usability']
    require(spec['schema']=='usability-plan/1' and isinstance(spec['tasks'],list), 'Unknown task plan.')
    tasks = []
    pages = {p['id']:p for p in plan['pages']}
    for task in spec['tasks']:
        require(task.keys() <= {'id','page','component','task','kind','start','goal','rule','variant','cause'},
                'Task mappings cannot supply evidence.')
        page = pages[task['page']]
        require(task['rule'] in page['rules'] and task['kind'] in KINDS and
                re.fullmatch('[a-zA-Z0-9_-]{1,64}',task['id']), 'Check task mapping.')
        require(all(isinstance(task[k],str) and 0<len(task[k].strip())<=160 for k in
                    ('task','component','start','goal')), 'Specify the task and outcome.')
        ctx = state.context(plan,page)
        size = ctx['viewport']
        tasks.append(dict(task,role=ctx['role'],state=ctx['state'],conditions=digest(ctx),
                          standard=source['standard'],governance=source.get('governance'),
                          viewport=f"{size['width']}x{size['height']}"))
    require(len({t['id'] for t in tasks})==len(tasks), 'Duplicate task.')
    for key,p in pages.items():
        if not any(t['page']==key for t in tasks):
            ctx = state.context(plan,p)
            tasks.append(dict(id='missing:'+key,page=key,role=ctx['role'],state=ctx['state'],
                              viewport='{width}x{height}'.format(**ctx['viewport']),
                              kind='unknown',component='Unknown',task='Unmapped'))
    return safe(tasks)


def picture(home, folder, image, packed=None):
    raw = (local(folder,image['path'],must_exist=True).read_bytes() if packed is None
           else bytes(packed[image['path']]))
    checksum = sha256(raw).hexdigest()
    require(checksum==image['sha256'], 'Changed image.')
    if not raw.startswith(b'\x89PNG\r\n\x1a\n'):
        return None
    name = 'usability/'+checksum+'.png'
    dest = local(home,name)
    if dest.exists():
        require(file_hash(dest)==checksum,'Damaged comparison.')
    else:
        atomic(dest,raw)
    return name


def observations(home, data, tasks):
    folder = local(home,'runs/'+data['runId'],must_exist=True)
    import verify_images
    packed = verify_images.read(folder,data) if 'imageStore' in data else None
    pages = {p['page']:p for p in data['pages']}
    for task in tasks:
        page = pages.get(task['page'])
        if not page or not page['images'] or task['id'] not in page.get('usability',{}):
            continue
        check = next((c for c in page['checks'] if c['ruleId']==task['rule']),None)
        if not check:
            continue
        ref = next((x['reference'] for x in page['comparisons'] if x['check']==check['id']),None)
        yield dict(task,metrics=page['usability'][task['id']],style=check['outcome'],
                   evidence=picture(home,folder,page['images'][0],packed),
                   reference=picture(home,folder,ref,packed) if ref else None)


def history(home):
    path = local(home,'usability/history.json')
    if not path.exists():
        return dict(decisions=[],assessments=[],reviews=[],prevention=[],guidance=[])
    journal = load(path)
    require(isinstance(journal,dict) and isinstance(journal.get('reviews'),list)
            and 'previous' not in journal,'Invalid review journal.')
    def read(entry):
        # load resolves the entire path and rejects linked components. Only a
        # fixed-format content hash may supply the single filename here.
        require(re.fullmatch('[0-9a-f]{64}',entry),'Invalid review index.')
        return load(path.parent/(entry+'.json'), expected_digest=entry)

    reviews = journal['reviews']
    if reviews:
        # Validate older records in bounded batches. Discard their payloads and
        # read the selected review last, only after every earlier digest passes.
        def validate(index):
            read(reviews[index])

        try:
            for _ in read_history(validate, range(len(reviews) - 1), True):
                pass
        except RuntimeError as exc:
            raise ValueError("Could not verify the usability history.") from exc
        journal['previous'] = read(reviews[-1])
    return journal


def question(journal,report):
    """Return at most one new owner question. Never grant a permission."""
    from usability_review import CHOICES
    asked=journal.setdefault('questions',[])
    for f in report['findings']:
        if f.get('historical') or f['decision'] not in ('Pending','Expired','Withdrawn'):
            continue
        prior=[d for d in journal['decisions'] if d['id']==f['id'] and d['scope']==f['scope']]
        key=digest([f['id'],f['scope'],prior])
        if any(q['key']==key for q in asked):
            continue
        asked.append(dict(key=key,id=f['id'],revision=report['revision'],time=now()))
        return dict(f,choices=[choice for choice in CHOICES if choice!='Withdraw'])
    return None


def repetitions(journal):
    keys=[q['key'] for q in journal.get('questions',())]
    return len(keys)-len(set(keys)) if keys else None


def extensions(report):
    return ('json','md','pdf') if report['pdf'] else ('json','md')


def publish(home, plan, source, data, journal):
    from usability_measure import analyze
    from usability_review import build
    from usability_reports import export
    tasks = inventory(plan,source)
    folder = local(home,'usability')
    folder.mkdir(exist_ok=True,mode=0o700)
    report = build(tasks,observations(home,data,tasks),digest(source),now(),fixture=data['fictional'],
                   analyze=analyze,previous=journal.pop('previous',None),decisions=journal['decisions'],
                   assessments=journal['assessments'],prevention=journal['prevention'],
                   gaps=data['summary']['coverageGaps'],repeats=repetitions(journal),run=data['runId'])
    report['run']=data['runId']
    export(home,report)
    key = digest(report)
    save(local(folder,key+'.json'),report)
    if not journal['reviews'] or journal['reviews'][-1]!=key:
        journal['reviews'].append(key)
    journal['files']={ext:file_hash(local(folder,'report.'+ext)) for ext in extensions(report)}
    save(local(folder,'history.json'),journal)
    return report


def projection(home,revision,run):
    try:
        journal = history(home)
        report = journal['previous']
        require(report['revision']==revision and report['run']==run,'Stale report.')
        require(isinstance(journal['files'],dict) and journal['files'].keys()==set(extensions(report)),
                'Incomplete or unexpected usability exports.')
        for ext,checksum in journal['files'].items():
            path=local(home,'usability/report.'+ext)
            if ext=='json':
                raw=path.read_bytes()
                require(sha256(raw).hexdigest()==checksum and digest(parse_json(raw))==journal['reviews'][-1],
                        'Export does not match the selected review.')
            else:
                require(file_hash(path)==checksum,'Stale export.')
        for f in report['findings']:
            if (not f.get('historical') and f['outcome']!='Resolved' and f['revision']==revision and f.get('expiry')
                    and f['decision']!='Expired' and datetime.fromisoformat(f['expiry'])<=datetime.now(timezone.utc)):
                return None
            for v in f['views']:
                for k in ('evidence','reference','proposed'):
                    if v.get(k):
                        require(v[k]=='usability/'+file_hash(local(home,v[k]))+'.png','Changed image.')
        return safe(report)
    except INVALID:
        return None


def automatic(home,plan,source,data,first):
    journal = history(home)
    edit = data['impact']
    if edit.get('eligible') and not any(e['id']==edit['id'] for e in journal['prevention']):
        guided = any(g['revision']==edit['previous'] and set(edit['affected'])<=set(g['pages'])
                     and g['after']==len(journal['reviews']) for g in journal['guidance'])
        seeded=bool(plan.get('fictional') and plan['usability'].get('seededTrial') is True)
        journal['prevention'].append(dict(id=edit['id'],guided=guided,firstPass=first,seeded=seeded))
    publish(home,plan,source,data,journal)


def guidance(plan,source,model,page=None):
    tasks=inventory(plan,source)
    selected=[t for t in tasks if not page or t['page']==page]
    require(selected,'Unknown page.')
    relevant={t.get('rule') for t in selected}
    rules=[r for r in model['style']['rules'] if r['id'] in relevant]
    peers=[t for t in tasks if any(t['page']!=s['page'] and all(t.get(k)==s.get(k) for k in
           ('task','role','state','variant','viewport','kind')) for s in selected) and t['kind']!='unknown']
    consumers=[p['id'] for p in plan['pages'] if relevant.intersection(p['rules'])]
    return safe(dict(status='Proposed',revision=digest(source),tasks=selected,comparable=peers,
                     consumers=consumers,rules=rules,gaps=source['gaps'],
                     decisions={p:r for p,r in model.get('governance',{}).get('rules',{}).items() if p in consumers},
                     unresolved=[t['page'] for t in tasks if t['kind']=='unknown']))


def record(journal,report,args):
    from usability_review import CHOICES
    f=next((f for f in report['findings'] if f['id']==args.id and f['outcome']!='Resolved'),None)
    require(f and not f.get('historical') and f['scope']==args.scope and f['revision']==args.revision==report['revision'],
            'Review the current finding before responding.')
    event=dict(id=f['id'],scope=f['scope'],revision=f['revision'],time=now(),run=report.get('run'))
    if args.action=='assess':
        require(args.choice in ('Recommend','Retain') and f['assessment']=='Unverified',
                'One assessment per finding and revision.')
        # The assistant can interpret only an existing, measured tradeoff.
        require(args.reason in ('clarity','effort','accessibility','orientation','error recovery'),
                'Select a supported task concern.')
        event['text']=f"Assistant hypothesis · {args.choice} for {args.reason}. {f['tradeoff']}"
        journal['assessments'].append(event)
    else:
        require(args.choice in CHOICES and args.response and args.response.strip()
                and len(args.response)<=1000,'Specify one choice and exact response.')
        if args.expiry:
            require(datetime.fromisoformat(args.expiry)>datetime.now(timezone.utc),'Expected future expiry.')
        journal['decisions'].append(safe(dict(event,choice=args.choice,response=args.response,expiry=args.expiry)))


def execute(root,home,args):
    config=load(local(home,'config.json'))
    require(verify.hooks.pref(root,config['file'])['status']!='disabled','Verification disabled.')
    plan,source,model,problem=verify.snapshot(root,config)
    require(plan.get('usability') and not problem,'Enable a valid task plan and verify approvals.')
    saved=load(local(home,'state.json'))
    require(not saved.get('pending') and saved['source']==source,'Run verification for current sources.')
    journal=history(home)
    if args.action=='guide':
        guide=guidance(plan,source,model,args.page)
        previous=journal.get('previous',{})
        guide['priorFindings']=[{k:f[k] for k in ('id','decision','recommendation','scope','nextAction')}
            for f in previous.get('findings',[]) if f['outcome']!='Resolved' and
            any(v['page'] in guide['consumers'] for v in f['views']) and
            not f.get('historical') and previous['revision']==digest(source) and
            (not f.get('expiry') or datetime.fromisoformat(f['expiry'])>datetime.now(timezone.utc))]
        journal['guidance'].append(dict(revision=digest(source),after=len(journal['reviews']),
            pages=[t['page'] for t in guide['tasks'] if t['kind']!='unknown'],time=now(),pattern=digest(guide)))
        journal.pop('previous',None)
        local(home,'usability').mkdir(mode=0o700,exist_ok=True)
        save(local(home,'usability/history.json'),journal)
        return guide
    data=verify.receipt(home,saved.get('last'))
    require(data and data['candidate']['revision']==digest(source),'Missing current evidence.')
    if args.action in ('decide','assess','next'):
        report=projection(home,digest(source),data['runId'])
        require(report,'Refresh the usability review.')
        if args.action=='next':
            selected=question(journal,report)
        else:
            record(journal,report,args)
    require(verify.snapshot(root,config)[1]==source,'Concurrent edit.')
    report=publish(home,plan,source,data,journal)
    from verify_reports import dashboard
    dashboard(home)
    require(verify.snapshot(root,config)[1]==source,'Concurrent edit. Verify again.')
    if args.action=='next':
        return dict(question=selected)
    return report


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('guide','review','decide','assess','next'))
    for flag in ('page','id','scope','revision','choice','response','expiry','reason'):
        parser.add_argument('--'+flag)
    args=parser.parse_args()
    try:
        root=Path.cwd().resolve()
        home=local(root,state.PRIVATE,must_exist=True)
        with state.lock(home):
            result=execute(root,home,args)
        print(json.dumps(result))
        return 0
    except INVALID:
        print(json.dumps(dict(status='Unverified',action='Check task mapping, evidence, scope and verification status.')))
        return 3


if __name__=='__main__':
    raise SystemExit(main())
