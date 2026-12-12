"""Loopback training site. Only the shipped example and a numeric table size are accepted."""
from hashlib import sha256
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler,HTTPServer
import json
from pathlib import Path
import re
import sys
import uuid

ROOT=Path(__file__).resolve().parent
if __name__=="__main__":
    sys.path.insert(0,str(ROOT/".agents/skills/web-style-system/scripts"))
import verify
from verify_state import atomic, context, digest, file_hash, load, local, require, storage

ROUTES=("orders","returns","shipments","about")
FILES=sorted(["site/"+p+".html" for p in ROUTES]+["site/base.css","site/about.css","site/table.css",
             "style/standard.css","style/approval.json","plan.json"])
FROZEN="88aca771e2965a44a5b739b8d186d34a5a737b08e8db08d742d58f06e37b392b"


def read_fixture():
    pinned=sha256()
    files={}
    for path in FILES:
        blob=local(ROOT,path).read_bytes()
        pinned.update(path.encode()+b"\0"+blob.replace(b"\r\n",b"\n"))
        files[path]=blob
    require(pinned.hexdigest()==FROZEN,"Use the unmodified training site.")
    css=local(ROOT,"site/header.css").read_bytes()
    normalized=re.sub(rb"font-size: 1[456]px;",b"font-size: 16px;",css)
    # Allow the editor's line ending for serving only. Hash and serve the actual bytes.
    require(normalized.replace(b"\r\n",b"\n")==files["style/standard.css"],"Use only the training sizes 14, 15 or 16 px.")
    files["site/header.css"]=css
    return files


def page_html(name):
    require(name in ROUTES,"Unknown route.")
    files=read_fixture()
    config=load(storage(ROOT)/"config.json")
    _,current,_,_=verify.snapshot(ROOT,config)
    require(current["files"]=={name:sha256(data).hexdigest() for name,data in files.items()
                               if name.startswith("site/")},"Changed training site.")
    def text(name):
        return files["site/"+name].decode()
    stylesheet=text(("about" if name=="about" else "table")+".css")
    for style in ("base","header"):
        stylesheet=stylesheet.replace('@import "./'+style+'.css";',text(style+".css"))
    result=re.sub(r"<link [^>]+>",lambda _:"<style>"+stylesheet+"</style>",text(name+".html"))
    return result.replace('<html lang="en">','<html lang="en" data-wss-role="guest" data-wss-state="default" '
            'data-wss-theme="light" data-wss-fixture="training"><meta name="wss-revision" content="'+
            digest(current)+'">').encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            require(self.headers.get("Host") in {name+":"+str(self.server.server_port)
                    for name in ("127.0.0.1","localhost")},"Local training only.")
            require(self.path in ("/"+name+".html" for name in ROUTES),"Unknown page.")
            html=page_html(self.path[1:-5])
        except Exception:
            self.send_error(404,"Unavailable training page")
            return
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def log_message(self,*args):
        pass


def server(port=8124):
    return HTTPServer(("127.0.0.1",port),Handler)


def preflight():
    """Check the native trial prerequisites. No turn, approval, reference or verification run."""
    home=storage(ROOT)
    with verify.state.lock(home):
        files=read_fixture()
        require(files["site/header.css"]==files["style/standard.css"],"Restore the original fixture first.")
        config=load(home/"config.json")
        require(config["host"]=="codex" and config["plan"]=="plan.json"
                and config["origin"]=="http://127.0.0.1:8124" and config["driver"],
                "Use the initial Codex setup with the local demo and dedicated driver.")
        info=verify.status(ROOT,home,config)
        require(info["watcher"]=="inactive","Stop the watcher before the native trial.")
        require(info["trigger"]!="manual" and not info["issue"],"Check the installation, preference and approval.")
        with verify.state.lock(home,"watch.lock"):
            host=verify.hooks.codex_probe(ROOT,config,check_session=True)
            session=host.get("session","not started")
            try:
                ready=verify.browser.request(config["driver"],"GET","/status")["ready"] is True
            except (OSError,ValueError,TypeError,KeyError,HTTPException):
                ready=False
            require(read_fixture()==files,"Training source changed. Retry in a fresh copy.")
            return dict(hostCheck=host["status"],session=session,driverReady=ready,watcher=info["watcher"],
                        readyForReference=host["status"]=="loaded" and session=="started" and ready,
                        liveEnforcement="unverified")


def reference():
    """Generate only the explicitly specified fictional 16 px standard. Never adopt an edited page."""
    home=storage(ROOT)
    with verify.state.lock(home):
        files=read_fixture()
        require(files["site/header.css"]==files["style/standard.css"],"Restore the original fixture first.")
        config=load(home/"config.json")
        require(config["plan"]=="plan.json" and config["origin"]=="http://127.0.0.1:8124"
                and config["driver"],"Set up the local demo and dedicated driver.")
        plan,current,model,issue=verify.snapshot(ROOT,config)
        require(model and not issue,"Restore training approval.")
        target=local(ROOT,verify.state.PRIVATE+"/training-plan.json")
        require(not target.exists(),"Reference exists. Use a fresh demo copy.")
        folder=local(home,"training-"+uuid.uuid4().hex)
        folder.mkdir(mode=0o700)
        refs=[]
        for page in plan["pages"][:3]:
            row=verify.browser.inspect(ROOT,folder,plan,page,model,digest(current),config)
            require(row["images"] and row["checks"][0]["observed"]=={"font-size":"16px"},
                    "Expected the original rendered 16 px value. Check browser and demo settings.")
            img=row["images"][0]
            refs.append(dict(context=context(plan,page),engineVersion=row["engineVersion"],
                        image=dict(path=(folder/img["path"]).relative_to(ROOT).as_posix(),sha256=img["sha256"])))
        require(verify.snapshot(ROOT,config)[1]==current,"Training source changed.")
        approval=folder/"training-standard.json"
        model["references"]["TABLE-01"]=refs
        atomic(approval,json.dumps(model,indent=2).encode())
        plan["standard"].update(file=approval.relative_to(ROOT).as_posix(),sha256=file_hash(approval))
        atomic(target,json.dumps(plan,indent=2).encode())
        return target.relative_to(ROOT).as_posix()


if __name__=="__main__":
    if sys.argv[1:]==["preflight"]:
        try:
            report=preflight()
        except (ValueError,OSError,KeyError,TypeError) as error:
            reason=str(error) if type(error) is ValueError else "Check the local demo installation and setup."
            report=dict(readyForReference=False,liveEnforcement="unverified",reason=reason)
        print(json.dumps(report))
        raise SystemExit(0 if report["readyForReference"] else 2)
    elif sys.argv[1:]==["reference"]:
        print(reference())
    elif sys.argv[1:]==["serve"]:
        with server() as http:
            print("Training pages on http://127.0.0.1:8124/orders.html",flush=True)
            http.serve_forever()
    else:
        raise SystemExit("Use demo.py serve, demo.py preflight or demo.py reference.")

