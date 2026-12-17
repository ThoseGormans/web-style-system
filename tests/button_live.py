"""Disposable browser correction trial. Supply a dedicated loopback ChromeDriver URL."""
import json
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from verify_state_test import SCRIPTS, ROOT, vs
import correction_policy
import correction_transaction
import verify
import verify_capture

CSS = """button {
  display: inline-grid;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  width: 220px;
  min-height: 48px;
  padding-top: 12px;
  padding-bottom: 12px;
  padding-left: 18px;
  padding-right: 18px;
  font-size: 16px;
  font-family: sans-serif;
  border: 1px solid;
}
"""
PAGE = """<!doctype html><html lang="en" data-wss-role="guest" data-wss-state="default"
data-wss-theme="light" data-wss-fixture="training"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="actions.css"><body><button>Save changes!</button></body></html>"""
RULE = dict(id='BUTTON-01', expected={'padding-left':'18px','padding-right':'18px'},
            rule=dict(selector='button',buttonGeometry={}))


def document(root,revision):
    css=(root/'site/actions.css').read_text()
    return PAGE.replace('<link rel="stylesheet" href="actions.css">',
                        f'<meta name="wss-revision" content="{revision}"><style>{css}</style>')


def trial(root,driver,origin):
    for name in ('site','style'):
        (root/name).mkdir()
    source=root/'site/actions.css'
    source.write_text(CSS,encoding='utf8',newline='\n')
    (root/'site/actions.html').write_text(PAGE)
    plan=vs.read_json(ROOT/'examples/verify-v2/plan.json')
    plan['pages']=[dict(id='actions',route='/actions.html',file='site/actions.html',rules=[RULE['id']])]
    plan['context']['viewport']=dict(width=320,height=710)
    (root/'plan.json').write_text(json.dumps(plan))
    context=vs.context(plan,plan['pages'][0])
    reference=root/'style/approved.png'
    ref=verify_capture.capture(dict(driver=driver,origin=origin),context,'reference',[RULE])
    reference.write_bytes(ref['images'][0])
    standard=root/'style/standard.css'
    standard.write_bytes(source.read_bytes())
    model=vs.read_json(ROOT/'examples/verify-v2/style/approval.json')
    model['style'].update(rules=[RULE],cssSha256=vs.file_hash(standard),version='button-trial')
    model['style']['approval']['scope']='Fictional Save changes control only'
    model['references']={RULE['id']:[dict(context=context,engineVersion=ref['engineVersion'],
        image=dict(path='style/approved.png',sha256=vs.file_hash(reference)))]}
    approval=root/'style/approval.json'
    approval.write_text(json.dumps(model))
    original=vs.file_hash(approval)
    def run(script,*args):
        subprocess.run([sys.executable,'-B',SCRIPTS/script,*args],cwd=root,check=True,stdout=subprocess.DEVNULL)
    args=['--driver',driver,'--origin',origin] if driver else []
    run('verify.py','setup','--plan','plan.json','--host','manual','--project',str(root),*args)
    run('governance_decisions.py','enable')
    home=root/vs.PRIVATE
    config=vs.load(home/'config.json')
    baseline=verify.run(root,home,config,'manual',full=True)
    if baseline['counts']['Match']!=1:
        raise RuntimeError(baseline['counts'])
    correction_policy.configure(root,home,'automatic',[RULE['id']],['site/actions.css'])
    source.write_bytes(CSS.replace('padding-left: 18px','padding-left: 2px').encode())
    verify.run(root,home,config,'PostToolUse',observe=True,turn='fixture')
    result=verify.run(root,home,config,'Stop',turn='fixture')
    events=correction_transaction.history(home)
    print(ref['engineVersion'],result['counts'],[(e['status'],e.get('reason')) for e in events])
    if (len(events)!=1 or events[0]['status']!='verified' or result['counts']['Match']!=1
            or source.read_bytes()!=standard.read_bytes() or vs.file_hash(approval)!=original):
        raise RuntimeError('Correction or integrity check failed')
    dashboard=vs.read_json(home/'dashboard-summary.v3.json')
    counters=dashboard['buttons']
    view=dashboard['corrections']['events'][0]['views'][0]
    if (counters['attempts']!=1 or counters['verified']!=1 or not view['buttonFailure']
            or view['status']!='Adjust' or view['result']!='Match'):
        raise RuntimeError('Incorrect correction attribution')
    from PIL import Image, ImageChops
    def pixels(name):
        with Image.open(vs.local(home,view[name],must_exist=True)) as image:
            return image.convert('RGB')
    before,broken,after=map(pixels,['reference','original','corrected'])
    if (ImageChops.difference(before,after).getbbox() or not ImageChops.difference(before,broken).getbbox()):
        raise RuntimeError('Unexpected rendered comparison')
    print('Verified correction and pixel comparison',counters)
    return home


def main(driver):
    vs.endpoint(driver)
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder).resolve()
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path!='/actions.html' or self.headers.get('Host')!=origin[7:]:
                    return self.send_error(404)
                revision='reference'
                config=root/vs.PRIVATE/'config.json'
                if config.exists():
                    revision=vs.digest(verify.snapshot(root,vs.load(config))[1])
                body=document(root,revision).encode()
                self.send_response(200)
                self.send_header('Content-Type','text/html; charset=utf-8')
                self.send_header('Cache-Control','no-store')
                self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self,*args):
                pass

        with HTTPServer(('127.0.0.1',0),Handler) as server:
            origin='http://127.0.0.1:'+str(server.server_port)
            worker=threading.Thread(target=server.serve_forever,daemon=True)
            worker.start()
            try:
                trial(root,driver,origin)
            finally:
                server.shutdown()
                worker.join()


if __name__=='__main__':
    main(sys.argv[1])
