"""Set up my design standards. Assistant-facing bridge for approved local scope."""
import argparse
import base64
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from threading import Thread

import preference_behavior as behavior
import preference_store as store
from preference_choices import interpret
from preference_discovery import discover
from preference_view import render_review, render_result, _recommendations
import verify_state as state
from verify_state import local, require, digest, save, load, atomic


@contextmanager
def specimen(kind,revision,path='/orders.html'):
    """Serve only the exact built-in example on a fresh port, never a project directory."""
    body=behavior.fixture(kind,revision).encode()
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def do_GET(self):
            if self.path!=path:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    with HTTPServer(('127.0.0.1',0),Handler) as server:
        worker=Thread(target=server.serve_forever,args=(0.05,),daemon=True)
        worker.start()
        try:
            yield 'http://127.0.0.1:'+str(server.server_port)
        finally:
            server.shutdown()
            worker.join()


def image(kind,driver,ctx):
    from verify_capture import capture
    revision=digest([kind,ctx])
    require(ctx['engine']=='chrome','Use the approved local Chromium toolchain.')
    with specimen(kind,revision) as origin:
        observation=capture(dict(driver=driver,origin=origin),dict(ctx,page='/orders.html'),revision,[])
    return 'data:image/png;base64,'+base64.b64encode(observation['images'][0]).decode()


def proposal(root,home,driver=None,instruction=None,selected=None):
    """No inference of consent. Only propose identified, isolated secondary details."""
    source,plan=store._source(home)
    inventory=discover(root,plan)
    rows=store.history(home)
    current=rows[-1] if rows else None
    rebind=current and (current['action']=='disable' or current['scope']!=digest(plan))
    if rebind and not instruction:
        return dict(question='The scope changed or was disabled. Which affected lists should be reviewed again?')
    known={p for rule in (current or {}).get('rules',[]) for p in rule['pages']
           if rule['task']=='secondary details'}
    hint=interpret(instruction) if instruction else None
    if hint and 'question' in hint:
        return hint
    pages=[p for p in plan['pages'] if not selected or p['id'] in selected]
    require(pages and (not selected or len(set(selected))==len(pages)),'Choose authorized pages.')
    if hint and not selected and len(pages)>1:
        return dict(question='Which lists should this apply to?',pages=[p['id'] for p in pages])
    groups={}
    contexts=set()
    gaps=set(inventory['unknowns'])
    for page in pages:
        if page['id'] in known and not hint:
            continue
        html=local(root,page['file'],must_exist=True).read_text(encoding='utf8')
        kind=behavior.identify(html) if plan.get('fictional') else None
        if kind not in ('slim-inline','slim-visible','slim-navigation','slim-native','slim-icon'):
            gaps.add('No safe comparison for '+page['id']+'. Hold for guided review.')
            continue
        ctx=state.context(plan,page)
        contexts.add(f"{page['id']} · {ctx['role']} · {ctx['state']} · {ctx['theme']} · "
                     f"{ctx['viewport']['width']} × {ctx['viewport']['height']} · {ctx['engine']}")
        groups.setdefault((kind,digest({k:v for k,v in ctx.items() if k!='page'})),[]).append(page)
    if not groups:
        return dict(newChoices=0,version=current and current['version'],unknowns=sorted(gaps),
                    nextAction='Keep approved decisions. Review any unverified scope separately.')
    require(driver,'Connect a dedicated local Chromium driver to create proposal images.')
    choices=[]
    pictures={}
    for (kind,_),members in groups.items():
        ids=sorted(p['id'] for p in members)
        pick=hint or dict(decision='preferred',pattern='inline')
        pattern=pick.get('pattern','inline')
        proposal_kind=pick.get('alternative') or ('visible' if pick['decision']=='prohibited' and pattern!='visible'
                       else 'inline' if pick['decision']=='prohibited' else pattern)
        ctx=state.context(plan,members[0])
        pair=dict(current=image(kind,driver,ctx),proposed=image('slim-'+proposal_kind,driver,ctx),
                  description='Fictional list at rest. Same viewport. Navigation uses an in-page detail view.')
        options=[(pattern,pick['decision'])]
        if pick.get('alternative'):
            options.append((pick['alternative'],'required'))
        for option,decision in options:
            key='details-'+digest([ids,option])[:12]
            choice=dict(id=key,task='secondary details',family='disclosure',pages=ids,
                        decision=decision,pattern=option,reason={
                            'inline':'Details expand in the list.',
                            'navigation':'Open the details view and return to the list.',
                            'visible':'Keep details visible without activation.'}[option])
            if decision=='prohibited':
                choice['reason']='Flag this pattern. Keep details reachable through an approved alternative.'
            choices.append(choice)
            pictures[key]=pair
    require(source==store._source(home)[0],'Project changed while rendering. Start review again.')
    incoming={r['id'] for r in choices}
    pages={p for r in choices for p in r['pages']}
    superseded=[]
    for old in (current or {}).get('rules',[]):
        if old['task']!='secondary details' or old['family']!='disclosure':
            continue
        covered=pages.intersection(old['pages'])
        remaining=set(old['pages']).intersection(p['id'] for p in plan['pages'])
        if not covered and remaining:
            continue
        if old.get('exceptions') or old.get('variants') or old.get('tokens'):
            return dict(question='Review the existing exceptions, variants and tokens before replacing this choice.')
        if old['id'] not in incoming:
            if remaining!=covered:
                return dict(question='Review the remaining pages before splitting this choice.',pages=old['pages'])
            superseded.append(old['id'])
    preview=store.preview(home,choices,superseded=superseded,
        evidence=dict(name='Local review',contexts=sorted(contexts),unknowns=sorted(gaps),comparisons=pictures))
    require(preview['source']==source,'Review the current source again.')
    return preview


def guidance(home,pages):
    active=store.active(home)
    if not active:
        return dict(rules=[])
    store.validate_scope(active,store._source(home)[1])
    return dict(version=active['version'],rules=[r for r in active['rules']
                if any(store.applicable(r,p) for p in pages)],authority='Verify only')


def confirm(home,reviewed):
    pending=local(home,'preference-proposal.json',must_exist=True)
    proposal=load(pending)
    sheet=local(home,'preferences.html',must_exist=True)
    html=render_review(proposal).encode()
    def unchanged():
        return load(pending)==proposal and state.state_bytes(sheet)==html
    require(unchanged(),'The displayed proposal changed. Review again.')
    return store.record(home,proposal,reviewed,recheck=unchanged)


def current_result(root,home):
    import verify
    from importlib import import_module
    config=load(local(home,'config.json'))
    saved=verify.read_state(home)
    candidate=verify.snapshot(root,config)[1]
    require(saved.get('last') and not saved.get('pending') and candidate==saved['source'],'No fresh result.')
    latest=import_module('local-result').current_result(root,home)
    data=verify.receipt(home,saved['last'])
    active=store.active(home)
    require(latest and data and latest.get('runId')==data['runId']
            and active and store.identity_for(active)==candidate.get('preferences')
            and data['candidate']['revision']==digest(candidate) and data.get('preferences')
            and data['preferences']['receipt']==data['runId']
            and candidate.get('preferences')==data['preferences']['identity']
            and verify.snapshot(root,config)[1]==candidate
            and verify.read_state(home)==saved and load(local(home,'config.json'))==config,
            'Preference evidence unavailable.')
    from preference_runtime import controls
    return dict(data['preferences'],controls=controls(data['pages'],active['rules']))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['inventory','review','confirm','guide','result','disable','rollback'])
    parser.add_argument('--driver')
    parser.add_argument('--instruction')
    parser.add_argument('--page',action='append')
    parser.add_argument('--reviewed')
    parser.add_argument('--version')
    args=parser.parse_args()
    root=Path.cwd().resolve()
    home=state.storage(root) if args.action=='review' else local(root,state.PRIVATE,must_exist=True)
    pending=local(home,'preference-proposal.json')
    if args.action=='inventory':
        source,plan=store._source(home)
        result=discover(root,plan)
        require(source==store._source(home)[0],'Source changed during inventory.')
        return dict(controls=result['controls'],unknowns=result['unknowns'],authority='Discovery only')
    if args.action=='guide':
        require(args.page,'Choose affected pages.')
        return guidance(home,args.page)
    if args.action=='result':
        return current_result(root,home)
    if args.action=='confirm':
        record=confirm(home,args.reviewed)
        return dict(active=bool(record),version=record and record['version'],writes='No source permission granted.')
    ticket=dict(preparing=state.new_id())
    with state.lock(home):
        save(pending,ticket)
    if args.action=='review':
        config=local(home,'config.json')
        driver=args.driver or (load(config).get('driver') if config.exists() else None)
        view=proposal(root,home,driver,args.instruction,args.page)
        if 'reviewed' not in view:
            return view
    elif args.action=='disable':
        view=store.preview(home,[],action='disable')
    else:
        rows=[row for row in store.history(home) if row['version']==args.version]
        require(len(rows)==1,'Choose a recorded version.')
        view=store.preview(home,[],action='rollback',target=args.version,
                           evidence=dict(name='Historical comparisons',comparisons=rows[0]['images'],
                                         unknowns=['Historical evidence only. Fresh checks required.']))
    html=render_review(view)
    with state.lock(home):
        require(load(pending)==ticket,'Newer review started.')
        atomic(local(home,'preferences.html'),html.encode())
        save(pending,view)
    choices=len(view['changes'])
    if args.action=='review':
        choices=len(_recommendations(view['changes'],view['evidence']['comparisons']))
    return dict(action=args.action,reviewed=view['reviewed'],choices=choices,ruleCount=len(view['changes']),
                review=state.PRIVATE+'/preferences.html',automatic='Check doctor and live hook evidence separately.')


if __name__=='__main__':
    try:
        print(json.dumps(main()))
    except (ValueError,OSError,KeyError,TypeError,RuntimeError) as exc:
        print(json.dumps(dict(status='Unverified',reason='Check scope, proposal and local browser before retrying.')))
        raise SystemExit(2) from None
