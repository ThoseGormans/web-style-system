"""Disposable loopback dialog. Serve fixed markup and layout declarations only."""
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parent
if __name__=="__main__":
    sys.path.insert(0,str(ROOT/".agents/skills/web-style-system/scripts"))
import verify
from verify_state import digest, load, local, require, storage

MARKUP="a5f5a475710fb20415b27fd069a88cc7aedcee72c356dc3a58aa831636ff6b7b"


def page_html():
    files={p:local(ROOT,p).read_bytes() for p in ('site/dialog.html','site/actions.css')}
    html=files['site/dialog.html'].replace(b'\r\n',b'\n')
    css=files['site/actions.css']
    require(sha256(html).hexdigest()==MARKUP and len(css)<4096 and
            re.fullmatch(rb'[a-zA-Z0-9\s.#:;%{}(),*/_>+-]+',css) and b'url' not in css.lower(),
            "Use the shipped markup and local layout declarations.")
    config=load(storage(ROOT)/"config.json")
    _,current,_,_=verify.snapshot(ROOT,config)
    require(current['files']=={k:sha256(v).hexdigest() for k,v in files.items()},"Changed fixture.")
    return html.replace(b'REVISION',digest(current).encode()).replace(
        b'<link rel="stylesheet" href="./actions.css">',b'<style>'+css+b'</style>')


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            require(self.headers.get("Host") in {name+":"+str(self.server.server_port)
                    for name in ("127.0.0.1","localhost")},"Local training only.")
            require(self.path=="/dialog","Unknown page.")
            html=page_html()
        except Exception:
            self.send_error(404,"Unavailable training page")
            return
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def log_message(self,*args):
        pass


def server(port=8124):
    return ThreadingHTTPServer(("127.0.0.1",port),Handler)


if __name__=="__main__" and sys.argv[1:]==["serve"]:
    with server() as http:
        http.serve_forever()
