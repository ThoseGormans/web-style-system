"""Run with dedicated loopback ChromeDriver, no application credentials."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills/web-style-system/scripts"))
from verify_capture import request, chromium_binary
import preference_behavior as probe
from preference_store import applicable

# Expectations independent of observed markup.
CASES={
    "inline":"inline","navigation":"navigation","native":"inline","visible":"visible",
    "keyboard":"inline","icon":"inline","accordion":"inline","expanded":"inline",
    "nested":"inline","rows":"inline","rows-hidden":"invalid","rows-missing":"invalid","broken":"invalid","hidden":"invalid",
    "leak":"invalid","focus":"invalid","missing":"invalid",
    "partial":"unknown","unsafe":"unknown","changed":"unknown",
    "interstitial":"unknown","dom":"unknown","malformed":"unknown","fake-action":"unknown",
    "wire-crlf":"unknown","redirect-action":"unknown","submit-action":"unknown",
    "redirect-load":"unknown","guarded":"inline"
}


class Page(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def do_GET(self):
        self.server.requests.append(self.path)
        if self.path=="/redirect" or (self.server.case=="redirect-load" and self.path=="/orders.html"):
            self.send_response(302)
            self.send_header("Location",self.server.other+"/orders.html")
            self.end_headers()
            return
        if self.server.case=="interstitial" and self.path=="/orders.html":
            self.send_response(302)
            self.send_header("Location","/interstitial.html")
            self.end_headers()
            return
        if self.path not in ("/orders.html","/interstitial.html"):
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(self.server.page)

    def do_POST(self):
        self.server.submitted=True
        self.send_error(403)


def run(driver,server,case):
    origin=f"http://127.0.0.1:{server.server_port}"
    server.case=case
    server.requests=[]
    server.sink.requests=[]
    server.sink.submitted=False
    kind="inline" if case in ("changed","interstitial","dom","malformed","fake-action","wire-crlf",
                              "redirect-action","submit-action","redirect-load","guarded") else case
    revision="a"*64
    page=probe.fixture(kind,revision)
    if case=="changed":
        page=page.replace('id="trigger"', 'id="trigger" onclick="document.forms[0].submit()"')
    if case=="malformed":
        page=page.replace('aria-controls="panel"', 'aria-controls="unknown"')
    if case=="fake-action":
        page=page.replace('id="trigger"', '''id="trigger" onclick="location.href='/unapproved.html'"''')
    if case=="redirect-action":
        page=page.replace('id="trigger"', '''id="trigger" onclick="location.assign('/redirect')"''')
    if case=="submit-action":
        page=page.replace("form-action 'none'", "form-action "+server.other)
        page=page.replace('<h1>',f'<form id="fake" method="post" action="{server.other}/submit"></form><h1>')
        page=page.replace('id="trigger"', 'id="trigger" type="submit" form="fake"')
    if case=="wire-crlf":
        page=page.replace("\n","\r\n")
    server.page=server.sink.page=page.encode()
    plan=dict(origin=origin,path="/orders.html",fixture=kind,revision=revision)
    if case=="redirect-load":
        try:
            with probe.pinned(plan):
                raise AssertionError("Redirected source was admitted")
        except ValueError:
            assert server.requests==["/orders.html"],server.requests
            assert not server.sink.requests and not server.sink.submitted
            print(case,"refused before browser startup",flush=True)
            return
    if case=="guarded":
        with probe.pinned(plan) as isolated_origin:
            assert isolated_origin!=origin and isolated_origin!=server.other
            exercise(driver,server,case,isolated_origin,kind,revision)
        assert server.requests==["/orders.html"],server.requests
    else:
        exercise(driver,server,case,origin,kind,revision)
    assert not server.sink.submitted and not server.sink.requests,server.sink.requests


def exercise(driver,server,case,origin,kind,revision):
    options={"browserName":"chrome","goog:chromeOptions":{"binary":chromium_binary(),
             "args":["--headless","--disable-background-networking"]}}
    session=request(driver,"POST","/session",{"capabilities":{"alwaysMatch":options}})
    base="/session/"+session["sessionId"]
    try:
        assert session["capabilities"]["browserVersion"].startswith("151.")
        url=origin+"/orders.html"
        if case=="guarded":
            probe.guard(driver,base,url)
        else:
            request(driver,"POST",base+"/goog/cdp/execute",dict(cmd="Network.enable",params={}))
        request(driver,"POST",base+"/url",dict(url=url))
        def script(code):
            return request(driver,"POST",base+"/execute/sync",dict(script=code,args=[]))
        if case=="submit-action":
            assert script("""const button=document.getElementById('trigger');
                return [button.type,button.form.method,button.form.action]""")==["submit","post",server.other+"/submit"]
        if case=="dom":
            script("document.querySelector('#trigger').setAttribute('aria-controls','wrong')")
        if CASES.get(case)=="unknown":
            script("""window.eventLog=[];
                for(const name of ['keydown','click','submit','focusin'])
                    document.addEventListener(name,()=>window.eventLog.push(name),true);""")
        rule=dict(task="secondary details",decision="required",pattern="inline")
        result=probe.check((driver,base),dict(origin=origin,path="/orders.html",fixture=kind,
                        revision=revision,rule=rule))
        observed=result["observations"]
        expected=CASES[case.removeprefix("slim-")]
        print(case,result["outcome"],flush=True)
        assert not server.submitted
        if expected=="unknown":
            assert result["outcome"]=="Unverified" and not observed
            assert script("return window.eventLog") == []
            expected_path="/interstitial.html" if case=="interstitial" else "/orders.html"
            assert script("return location.href")==origin+expected_path
            assert [p for p in server.requests if p!="/favicon.ico"]==(
                ["/orders.html",expected_path] if case=="interstitial" else ["/orders.html"])
        for decision,pattern in [("required","inline"),("prohibited","inline"),
                                 ("required","navigation"),("required","visible")]:
            outcome=probe.evaluate(dict(rule,decision=decision,pattern=pattern),observed)["outcome"]
            match=(expected==pattern)==(decision=="required")
            target="Unverified" if expected=="unknown" else (
                "Match" if match and expected!="invalid" else "Adjust")
            assert outcome==target,(case,decision,pattern,target,result)
        if case=="inline":
            scoped=dict(rule,decision="prohibited",pages=["orders","shipments"],
                        exceptions=[dict(page="orders",expires="2030-01-01T00:00:00Z")])
            before="2029-12-31T23:59:59Z"
            assert not applicable(scoped,"orders",before)
            assert applicable(scoped,"shipments",before)
            assert applicable(scoped,"orders","2030-01-01T00:00:00Z")
            assert applicable(dict(scoped,exceptions=[]),"orders",before)
            assert probe.evaluate(scoped,observed)["outcome"]=="Adjust"
            assert not applicable(dict(scoped,decision="undecided"),"shipments",before)
        if case in ("rows-hidden","rows-missing"):
            assert [r["accessible"] for r in observed["rows"]]==[True,False],observed
        if expected=="invalid":
            assert probe.evaluate(dict(rule,decision="preferred"),observed)["mandatory"]
        if expected=="visible":
            assert probe.evaluate(dict(rule,variants=["visible"]),observed)["outcome"]=="Match"
        if expected not in ("unknown","invalid"):
            if not case.startswith("slim-"):
                assert all(observed["controls"][k] for k in ["navigation","drawer","date","tree","decoration","dropdown"])
            if case in ("native","inline","expanded","navigation"):
                request(driver,"POST",base+"/goog/cdp/execute",dict(cmd="Network.setBlockedURLs",params={"urls":[]}))
                request(driver,"POST",base+"/execute/sync",dict(script="""
                    if(location.hash==='#details')document.getElementById('back').click();
                    else document.getElementById('trigger').click();
                """,args=[]))
                request(driver,"POST",base+"/refresh",{})
                restored=request(driver,"POST",base+"/execute/sync",dict(script="""
                    return document.getElementById('panel').checkVisibility();
                """,args=[]))
                assert restored==(case=="expanded"),(case,restored)
            assert len(observed["rows"])==(2 if case=="rows" else 1)
            assert all(row["pattern"]==expected for row in observed["rows"])
    finally:
        request(driver,"DELETE",base)



if __name__=="__main__":
    assert __debug__ and chromium_binary()
    with ThreadingHTTPServer(("127.0.0.1",0),Page) as server, ThreadingHTTPServer(("127.0.0.1",0),Page) as sink:
        server.sink=sink
        server.other=f"http://127.0.0.1:{sink.server_port}"
        sink.case="destination"
        Thread(target=sink.serve_forever,daemon=True).start()
        server.submitted=False
        Thread(target=server.serve_forever,daemon=True).start()
        try:
            for case in sys.argv[2:] or [*CASES,"slim-inline","slim-visible","slim-icon",
                                         "slim-navigation","slim-missing","slim-expanded"]:
                run(sys.argv[1],server,case)
        finally:
            server.shutdown()
            sink.shutdown()
