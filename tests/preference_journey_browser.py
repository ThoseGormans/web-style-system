"""Real disposable Chromium integration. Simulated owner, manual driver, no native delivery credit."""
import base64
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import time
import sys
from threading import Thread

S=Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'
sys.path.insert(0,str(S))
import verify
import verify_state as state
import preference_behavior as behavior
import preferences


def create(root,kind,driver):
    root.mkdir()
    (root/'site').mkdir()
    (root/'style').mkdir()
    (root/'site/orders.html').write_bytes(behavior.fixture(kind).encode())
    ctx=dict(role='guest',state='default',theme='light',fixture='training',
             viewport=dict(width=390,height=844),scroll=dict(x=0,y=0),scale=1,zoom=1,engine='chrome')
    page=dict(id='orders',file='site/orders.html',route='/orders.html',rules=['TITLE'])
    plan=dict(schema='verify-plan/2',fictional=True,source=['site'],context=ctx,pages=[page],
              standard=dict(kind='standalone',file='style/approval.json'))
    css=root/'style/title.css'
    css.write_text('h1 { font-size: 24px; }')
    image=root/'style/title.png'
    image.write_bytes(base64.b64decode(preferences.image(kind,driver,state.context(plan,page)).split(',')[1]))
    # Only the independent inherited heading is approved, no disclosure decision.
    model=dict(kind='standalone',fixture=True,style=dict(status='approved',version='training',
               path='style/title.css',cssSha256=state.file_hash(css),
               approval=dict(by='Fictional',at='2026-12-01T00:00:00Z',scope='Orders heading size only'),
               rules=[dict(id='TITLE',expected={'font-size':'24px'},rule=dict(selector='h1'))]),
               references=dict(TITLE=[dict(context=state.context(plan,page),engineVersion='151.0.7922.34',
                    image=dict(path='style/title.png',sha256=state.file_hash(image)))]))
    (root/'style/approval.json').write_text(json.dumps(model))
    (root/'plan.json').write_text(json.dumps(plan))


class Page(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def do_GET(self):
        if getattr(self.server,'unavailable',False):
            self.send_error(503)
            return
        if self.path!='/orders.html':
            self.send_error(404)
            return
        root=self.server.root
        home=root/state.PRIVATE
        config=state.load(home/'config.json')
        source=(root/'site/orders.html').read_bytes().decode()
        kind=behavior.identify(source)
        if not kind or not kind.startswith('slim-'):
            self.send_error(404)
            return
        revision=state.digest(verify.snapshot(root,config)[1])
        raw=behavior.fixture(kind,revision).encode()
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def exercise(root,driver,initial,instruction,changed):
    create(root,initial,driver)
    home=root/state.PRIVATE
    def call(script,*args,expected=0):
        before=time.perf_counter()
        p=subprocess.run([sys.executable,'-B',S/script,*args],cwd=root,capture_output=True,timeout=120)
        print(root.name,script,args[0],p.returncode,round(time.perf_counter()-before,3),flush=True)
        assert p.returncode==expected,(args,p.returncode,p.stdout[:300],p.stderr[-160:])
        return json.loads(p.stdout)
    def command(*args):
        return call('preferences.py',*args)
    with ThreadingHTTPServer(('127.0.0.1',0),Page) as server:
        server.root=root
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            call('verify.py','setup','--host','manual','--plan','plan.json','--driver',driver,
                 '--origin',f'http://127.0.0.1:{server.server_port}')
            css=state.file_hash(root/'site/orders.html')
            review=command('review','--instruction',instruction)
            assert review['choices']==1
            if 'instead' in instruction:
                assert review['ruleCount']==2
                rendered=(root/review['review']).read_text(encoding='utf8')
                assert rendered.count('<article data-choice=')==1
                assert rendered.count('<figure>')==2
            assert command('confirm','--reviewed',review['reviewed'])['active']
            assert command('review')['newChoices']==0
            assert state.file_hash(root/'site/orders.html')==css
            assert command('guide','--page','orders')['rules']
            for i,kind in enumerate([initial,changed,initial]):
                if i:
                    (root/'site/orders.html').write_bytes(behavior.fixture(kind).encode())
                res=call('verify.py','run',*(['--full'] if not i else []),expected=1 if i==1 else 0)
                assert (home/res['preferenceReview']).is_file()
                proof=command('result')
                assert proof['receipt']==res['runId']
                assert len(list((home/'results').glob('*.json')))==i+1
                assert any(c['outcome']=='Adjust' for c in proof['checks'])==(i==1)
                assert res['counts']['Match']==1
                print(root.name,kind,proof['status'],flush=True)
            # A visually unchanged report with one altered byte cannot support current lookup.
            import os
            artifact=home/res['preferenceReview']
            content=artifact.read_bytes()
            stamp=artifact.stat()
            try:
                artifact.write_bytes(content[:-1]+bytes([content[-1]^1]))
                os.utime(artifact,ns=(stamp.st_atime_ns,stamp.st_mtime_ns))
                call('preferences.py','result',expected=2)
            finally:
                artifact.write_bytes(content)
            assert command('result')['receipt']==res['runId']
            if root.name=='Harbor':
                revised=command('review','--instruction','Require always visible details')
                assert command('confirm','--reviewed',revised['reviewed'])['version']=='v2'
                call('preferences.py','result',expected=2)
                call('verify.py','run',expected=1)
                rollback=command('rollback','--version','v1')
                assert command('confirm','--reviewed',rollback['reviewed'])['version']=='v3'
                call('preferences.py','result',expected=2)
                restored=call('verify.py','run')
                assert command('result')['receipt']==restored['runId']!=res['runId']
                assert artifact.read_bytes()==content
                print('PASS rollback retains original artifact and issues fresh receipt',flush=True)
            (root/'site/new.html').write_text('<task-panel></task-panel>')
            call('preferences.py','result',expected=2)
            call('verify.py','run',expected=2)
            assert command('result')['unknowns']
            assert command('review')['unknowns']
            (root/'site/new.html').unlink()
            server.unavailable=True
            try:
                call('verify.py','run','--full',expected=2)
                assert all(c['outcome']=='Unverified' for c in command('result')['checks'])
            finally:
                server.unavailable=False
            call('verify.py','run','--full')
            assert all(c['outcome']=='Match' for c in command('result')['checks'])
            off=command('disable')
            assert not command('confirm','--reviewed',off['reviewed'])['active']
            assert not command('guide','--page','orders')['rules']
            ordinary=call('verify.py','run','--full')
            assert 'preferenceReview' not in ordinary and ordinary['counts']['Match']==1
        finally:
            server.shutdown()
            thread.join()


if __name__=='__main__':
    folder=Path(sys.argv[1]).resolve()
    folder.mkdir()
    clean=folder/'Fresh'
    clean.mkdir()
    (clean/'site').mkdir()
    (clean/'site/orders.html').write_bytes(behavior.fixture('slim-inline').encode())
    plan=dict(schema='verify-plan/2',fictional=True,source=['site'],
              context=dict(role='guest',state='default',theme='light',fixture='training',
                           viewport=dict(width=390,height=844),scroll=dict(x=0,y=0),scale=1,zoom=1,engine='chrome'),
              pages=[dict(id='orders',file='site/orders.html',route='/orders.html',rules=[])],
              standard=dict(kind='standalone',file='style/approval.json'))
    (clean/'plan.json').write_text(json.dumps(plan))
    def start(*args):
        return json.loads(subprocess.check_output([sys.executable,'-B',S/'preferences.py',*args],cwd=clean))
    from preference_discovery import discover
    before=time.perf_counter()
    assert discover(clean,plan)['candidates']
    print('Discovery seconds',round(time.perf_counter()-before,3),flush=True)
    before=time.perf_counter()
    draft=start('review','--driver',sys.argv[2])
    print('Clean review seconds',round(time.perf_counter()-before,3),flush=True)
    assert draft['choices']==1
    assert start('confirm','--reviewed',draft['reviewed'])['active']
    assert start('review')['newChoices']==0
    assert not (clean/'style/approval.json').exists()
    print('PASS clean discovery and restart without style consent',flush=True)
    exercise(folder/'Harbor',sys.argv[2],'slim-inline','Require expanders','slim-visible')
    exercise(folder/'Papertrail',sys.argv[2],'slim-navigation',
             "I don't want expandable rows. Open a separate details page instead.",'slim-inline')
    print('PASS two projects, independent decisions, changed behavior, recovery, stale refusal and opt-out')
