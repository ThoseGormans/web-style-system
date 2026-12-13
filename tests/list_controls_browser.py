"""Run read-only measurement against controlled in-memory mutations in a disposable Chromium tab.

Supply an already running dedicated loopback driver and WSS_CHROMIUM_BINARY.
This is a negative capture test. It is not a native edit or authorization test.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import sys
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/web-style-system/scripts"))
sys.path.insert(0, str(ROOT / "examples/verify-v6-lists"))
import demo
import list_controls
from verify_capture import MEASURE, request
from verify_state import require


def run(driver, origin, spec):
    options = dict(binary=os.environ["WSS_CHROMIUM_BINARY"], args=["--headless","--disable-background-networking"])
    caps = {"browserName":"chrome", "goog:chromeOptions":options}
    session = request(driver,"POST","/session",{"capabilities":{"alwaysMatch":caps}})
    path = "/session/"+session["sessionId"]

    def execute(script, args):
        return request(driver,"POST",path+"/execute/sync",dict(script=script,args=args))

    def measure(synthetic=True):
        rule = dict(selector="#range", names=["font-size"], listControls=spec, syntheticLists=synthetic)
        measured = execute(MEASURE, [[rule],0,0])
        require("PRIVATE_CANARY" not in json.dumps(measured), "Raw content escaped the browser.")
        return measured["findings"][0].get("listControls") if measured["safe"] else None

    try:
        request(driver,"POST",path+"/goog/cdp/execute",dict(cmd="Emulation.setDeviceMetricsOverride",
                params=dict(width=390,height=844,deviceScaleFactor=1,mobile=False)))
        request(driver,"POST",path+"/url",{"url":origin+"/"})
        require(measure(False) is None,"A non-fictional page allowed form capture.")
        ref = measure()
        require(ref and list_controls.valid(spec),"Invalid training list.")
        rows = list_controls.grade("documents:List",spec,ref,ref)
        for row in rows:
            require(row["status"] == row["behavior"] == "Match", "Reference failure: "+row["role"]+" "+str(row["reasons"]))
        print("Chromium", session["capabilities"]["browserVersion"], "matched",len(rows),"controls")
        cases = [
            ("[data-record]", "n.dataset.record='PRIVATE_CANARY'", "range", "records"),
            ("#filter", "n.value='Blue'", "filter", "value"),
            ("#clear", "n.textContent='PRIVATE_CANARY'", "clear", "label"),
            ("#sort", "n.setAttribute('aria-label','Name descending')", "sort", "direction"),
            ("#next", "n.disabled=true", "next", "boundary"),
            ("#previous", "n.remove()", "previous", "instances"),
            ("#page", "n.value='2'", "page", "value"),
            ("#size", "n.options[1].remove()", "size", "options"),
            ("#results", "n.textContent='2 results'", "results", "text"),
            ("#current", "n.hidden=true;n.style.display='none'", "current", "visible"),
            ("#search", "n.setAttribute('aria-label','PRIVATE_CANARY')", "search", "name"),
            ("#search", "n.type='password'", None, "privacy"),
            ("#search", "n.value='PRIVATE_CANARY'", None, "privacy"),
            ("#search", "n.after(document.createElement('select'))", None, "privacy"),
            ("#filter", "n.selectedOptions[0].text='PRIVATE_CANARY'", None, "privacy"),
            ("#page", "n.selectedOptions[0].text='PRIVATE_CANARY'", None, "privacy"),
            ("#size", "n.selectedOptions[0].text='PRIVATE_CANARY'", None, "privacy"),
            ("#clear", "n.disabled=true", "clear", "enabled"),
            ("#search", "n.disabled=true", "search", "enabled"),
            ("#filter", "n.disabled=true", "filter", "enabled"),
            ("#size", "n.disabled=true", "size", "enabled"),
            ("#sort", "n.disabled=true", "sort", "enabled"),
            ("#next", "n.setAttribute('role','heading')", "next", "control"),
        ]
        for selector,mutation,role,key in cases:
            request(driver,"POST",path+"/url",{"url":origin+"/"})
            execute("const n=document.querySelector(arguments[0]);"+mutation,[selector])
            observed = measure()
            if role:
                rows = list_controls.grade("documents:List",spec,observed,ref)
                row = next(r for r in rows if r["role"]==role)
                require(key in row["differences"]+row["reasons"], "Missed "+selector+" "+key)
                require(not list_controls.repairable(rows,[]), "Unsafe correction.")
            else:
                require(observed is None, "Unapproved input captured.")
            print(selector,key,"blocked")
    finally:
        request(driver,"DELETE",path)


def main(driver):
    files = demo.inputs()
    rules = json.loads(files["style/approval.json"])["style"]["rules"]
    spec = next(r["rule"]["listControls"] for r in rules if r["id"]=="DocumentsList")
    html = files["site/documents.html"].replace(b'<link rel="stylesheet" href="./pager.css">',
                                                b"<style>"+demo.PAGER+b"</style>")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!="/" or self.headers.get("Host")!="127.0.0.1:"+str(self.server.server_port):
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'")
            self.end_headers()
            self.wfile.write(html)

        def log_message(self,*args):
            pass

    with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            run(driver, "http://127.0.0.1:"+str(server.server_port), spec)
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main(sys.argv[1])
