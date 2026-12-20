"""V11 bounded disclosure checks. Only exercise exact, self-contained fictional pages."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import re

from verify_state import endpoint, require

VARIANTS=("inline","navigation","visible","native","icon","unsafe","broken","partial",
          "hidden","missing","keyboard","focus","accordion","rows","rows-hidden","rows-missing","leak","expanded","nested")

VARIANTS+=tuple("slim-"+name for name in VARIANTS)


def fixture(kind,revision=None):
    """Finite inventory. Never interpolate project text, selectors or instructions."""
    require(kind in VARIANTS,"Unknown fixture.")
    if kind.startswith("slim-"):
        page=fixture(kind[5:],revision)
        return page[:page.index("<nav")]+page[page.index("</nav>")+6:]
    if revision is not None:
        require(re.fullmatch("[0-9a-f]{64}",revision),"Invalid revision.")
        return fixture(kind).replace('<html lang="en"><head>',
            '<html lang="en" data-wss-role="guest" data-wss-state="default" data-wss-theme="light" '
            f'data-wss-fixture="training"><head><meta name="wss-revision" content="{revision}">')
    items=[]
    for index in range(2 if kind.startswith("rows") else 1):
        suffix=str(index) if index else ""
        trigger="trigger"+suffix
        panel="panel"+suffix
        open_now=kind=="expanded"
        content=f'<div id="{panel}"><a href="#note">Delivery Thursday</a></div>'
        if kind=="navigation":
            body=f'<a id="trigger" href="#details">View details ›</a><article id="details"><h2>Order 142</h2>{content}<a id="back" href="#orders">Back to orders</a></article>'
        elif kind=="visible":
            body=content
        elif kind=="native":
            body=f'<details><summary id="trigger">Details</summary>{content}</details>'
        elif kind=="missing" or (kind=="rows-missing" and index==1):
            body="<span>Unavailable</span>"
        elif kind=="unsafe":
            body='<form><button id="trigger">Details</button></form>'
        else:
            attrs={"icon":'aria-label="Details"', "hidden":"hidden"}.get(kind,"")
            text="▼" if kind=="icon" else "Details"
            if kind=="rows-hidden" and index==1:
                attrs="hidden"
            tag="span" if kind=="keyboard" else "button"
            if tag=="span":
                attrs='role="button" tabindex="0"'
            control=(f'<{tag} id="{trigger}" {attrs} aria-controls="{panel}" '
                     f'aria-expanded="{str(open_now).lower()}">{text}</{tag}>')
            if kind=="accordion":
                control=f"<h2>{control}</h2>"
            if kind=="nested":
                control=f"<div><div>{control}</div></div>"
            if not open_now:
                content=content.replace("<div ", '<div style="opacity:0" ' if kind=="leak" else "<div hidden ")
            body=control+content
        items.append(f'<section data-row><strong>Order {142+index}</strong>{body}</section>')
    return """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Orders</title>
<style>
body{font:16px/1.5 Arial,sans-serif;margin:1rem;color:#122e41;background:#f2f6f5}
h1{font-size:24px} section{background:white;padding:1rem;border:1px solid #bdced0;border-radius:.6rem;margin-bottom:1rem}
a{color:#005951} button,[role=button]{font:inherit;color:white;background:#00665e;border:0;border-radius:.4rem;padding:.7rem}
strong{display:block;margin-bottom:.7rem} section div{margin-top:.7rem}
#details:not(:target){display:none}body:has(#details:target) :is([data-list],strong,#trigger,h1){display:none}
</style></head><body data-kind='""" + kind + """'>
<h1>Orders</h1>
<nav data-list><a href="#home">Home ›</a>
<button popovertarget="filters">Filters</button><aside popover id="filters">Open orders</aside>
<label>Date <input type="date"></label><span aria-hidden="true">›</span>
<ul role="tree" aria-label="Regions"><li role="treeitem" aria-expanded="false">East</li></ul>
<select aria-label="Sort"><option>Recent</option></select></nav>
"""+"".join(items)+"""
<script>
for(const button of document.querySelectorAll('[aria-controls]')){
 const target=document.getElementById(button.getAttribute('aria-controls'));
 const mode=document.body.dataset.kind;
 button.addEventListener(mode==='keyboard'?'keydown':'click',event=>{
   if(mode==='keyboard' && !['Enter',' '].includes(event.key))return;
   event.preventDefault();
   if(mode==='leak')target.style.opacity=target.style.opacity==='0'?'1':'0';
   else target.hidden=!target.hidden;
   if(mode!=='broken')button.setAttribute('aria-expanded',String(!target.hidden && target.style.opacity!=='0'));
   if(mode==='focus')button.blur();
 });
}
</script></body></html>"""


def identify(html_string):
    return next((key for key in VARIANTS if fixture(key)==html_string),None)


def result(outcome,reason,data):
    return dict(outcome=outcome,reason=reason,observations=data)


def evaluate(rule,data):
    if (rule.get("task")!="secondary details" or rule.get("pattern") not in ("inline","navigation","visible")
            or rule.get("decision") not in ("required","prohibited","allowed","preferred")
            or not data.get("complete") or not data.get("rows")):
        return result("Unverified","Incomplete disclosure scope.",data)
    pattern=rule["pattern"]
    decision=rule["decision"]
    if not all(row.get("accessible") for row in data["rows"]):
        return dict(result("Adjust","Restore reachable, keyboard-accessible details and accurate control state.",data),
                    mandatory=True)
    for row in data["rows"]:
        actual=row["pattern"]
        if decision in ("required","preferred") and actual in rule.get("variants",[]):
            continue
        if decision=="required" and actual!=pattern:
            return result("Adjust","Required details pattern missing.",data)
        if decision=="prohibited" and actual==pattern:
            return result("Adjust","Prohibited details pattern present.",data)
        if decision=="preferred" and actual!=pattern:
            return result("Adjust","Advisory only. Different valid details pattern.",data)
    return result("Match","Observed approved details behavior in the recorded scope.",data)



def _observe(read,key,pointer,index):
    start=read(index,True)
    states=[start]
    if not start["trigger"]:
        actual="visible" if start["panel"] else "missing"
        return dict(pattern=actual,accessible=start["panel"],states=states)
    valid=start["focus"] and start["named"] and start["linked"]
    navigation=start["role"]=="a"
    actual="missing"
    for action in (["Enter"] if navigation else ["Enter","Enter","Space","Space"]):
        if not states[-1]["focus"]:
            valid=False
            break
        key(action)
        current=read(index,False)
        states.append(current)
        if current["route"]:
            actual="navigation"
            valid=valid and navigation and current["panel"]
            break
        if current["panel"]!=states[-2]["panel"]:
            actual="inline"
        else:
            valid=False
        valid=valid and current["focus"]
    if actual=="navigation":
        pointer("#back")
        returned=read(index,False)
        states.append(returned)
        valid=valid and not returned["route"] and not returned["panel"] and returned["trigger"]
        pointer("#trigger")
        visit=read(index,False)
        states.append(visit)
        valid=valid and visit["route"] and visit["panel"] and not visit["trigger"]
    if actual=="inline":
        for _ in range(2):
            pointer("#trigger"+(str(index) if index else ""))
            clicked=read(index,False)
            if start["role"]!="button" or not start["keyboardOnly"]:
                valid=valid and clicked["panel"]!=states[-1]["panel"]
            states.append(clicked)
        valid=valid and start["role"] in ("button","summary") and all(
            state["expanded"]==str(state["panel"]).lower() for state in states)
    require(all(state["transition"] for state in states),"Unsettled.")
    return dict(pattern=actual,accessible=bool(valid and actual!="missing" and
                not any(state["leak"] for state in states)),states=states)


@contextmanager
def pinned(plan):
    """Check the authorized response once, without following redirects or serving a second read."""
    from http.client import HTTPConnection, HTTPException
    from urllib.parse import urlsplit
    from preferences import specimen
    path=plan['path']
    require(re.fullmatch(r"/[A-Za-z0-9_/-]+[.]html",path) and "//" not in path,"Unsupported path.")
    kind=plan['fixture']
    revision=plan.get('revision')
    expected=fixture(kind,revision).encode()
    origin=endpoint(plan['origin'])
    connection=HTTPConnection('127.0.0.1',urlsplit(origin).port,timeout=12)
    try:
        connection.request('GET',path,headers={'Host':urlsplit(origin).netloc})
        response=connection.getresponse()
        require(response.status==200 and response.headers.get_content_type()=='text/html'
                and response.headers.get_content_charset('utf-8')=='utf-8'
                and all(k.lower() in {'server','date','content-length','content-type','connection'}
                        and len(response.headers.get_all(k))==1 for k in response.headers)
                and response.headers.get('Content-Length',str(len(expected)))==str(len(expected))
                and response.read(len(expected)+1)==expected,'Unverified fictional response.')
    except HTTPException as exc:
        raise ValueError('Incomplete fixture response.') from exc
    finally:
        connection.close()
    # Immutable, self-contained fixtures only. No project headers, scripts or second origin fetch.
    with specimen(kind,revision,path) as origin:
        yield origin


def guard(driver,base,url):
    """Only the exact bounded fixture may load. Older CDP falls back to blocking all."""
    from verify_capture import request
    from urllib.parse import urlsplit
    parts=urlsplit(url)
    require(url==endpoint('http://'+parts.netloc)+parts.path and
            re.fullmatch(r"/[A-Za-z0-9_/-]+[.]html",parts.path) and "//" not in parts.path,
            "Unsupported fixture address.")
    def cdp(cmd,**params):
        request(driver,"POST",base+"/goog/cdp/execute",dict(cmd=cmd,params=params))
    cdp("Network.enable")
    cdp("Network.setBlockedURLs",urls=["*"],urlPatterns=[
        dict(urlPattern=url,block=False)])


def check(session,plan):
    """Final operation in a dedicated disposable Chromium session, never a user tab."""
    from verify_capture import request
    try:
        kind=plan["fixture"]
        rule=plan["rule"]
        require(kind in VARIANTS and kind.removeprefix("slim-") not in ("unsafe","partial"),"Unsafe or incomplete.")
        path=plan["path"]
        require(re.fullmatch(r"/[A-Za-z0-9_/-]+[.]html",path) and "//" not in path,"Route.")
        url=endpoint(plan["origin"])+path
        driver,base=session
        require(re.fullmatch("/session/[A-Za-z0-9-]+",base),"Session.")
        def cdp(cmd,**params):
            return request(driver,"POST",base+"/goog/cdp/execute",dict(cmd=cmd,params=params))
        def execute(script,args):
            return request(driver,"POST",base+"/execute/sync",dict(script=script,args=args))
        def key(action):
            space=action=="Space"
            for event in ("keyDown","keyUp"):
                cdp("Input.dispatchKeyEvent",type=event,key=" " if space else "Enter",code=action,
                    windowsVirtualKeyCode=32 if space else 13,
                    text=(" " if space else "\r") if event=="keyDown" else "")
        def pointer(selector):
            point=execute("""const node=document.querySelector(arguments[0]);
                node.scrollIntoView({block:'center'});
                const r=node.getBoundingClientRect();
                return [r.x+r.width/2,r.y+r.height/2]""",[selector])
            for event in ("mousePressed","mouseReleased"):
                cdp("Input.dispatchMouseEvent",type=event,x=point[0],y=point[1],button="left",clickCount=1)
        cdp("Network.setBlockedURLs",urls=["*"])

        tree=cdp("Page.getResourceTree")["frameTree"]
        frame=tree["frame"]
        require(frame["url"]==url and not tree.get("childFrames"),"Wrong page.")
        response=cdp("Network.getResponseBody",requestId=frame["loaderId"])
        source=fixture(kind,plan.get("revision"))
        require(not response.get("base64Encoded") and response["body"]==source,"Unrecognized source.")
        require(execute("""return location.href===arguments[0] && document.readyState==='complete'
            && document.documentElement.outerHTML===
            new DOMParser().parseFromString(arguments[1],'text/html').documentElement.outerHTML""",
            [url,source]) is True,"DOM changed.")
        script=Path(__file__).with_name("preference_probe.js").read_text(encoding="utf8")
        def read(index,focus):
            return execute(script,[index,focus])
        # Independently exercise approved non-row controls in the bounded fixture.
        negatives={} if kind.startswith("slim-") else execute("""const drawer=document.querySelector('[popovertarget]');
            const panel=document.getElementById('filters');
            drawer.click();
            const opened=panel.matches(':popover-open');
            drawer.click();
            const date=document.querySelector('input');
            date.focus();
            const picker=date.type==='date' && document.activeElement===date;
            const link=document.querySelector('nav a');
            link.click();
            return {drawer:opened && !panel.matches(':popover-open'),date:picker,
                navigation:location.hash==='#home',tree:!!document.querySelector('[role=tree]'),
                dropdown:!!document.querySelector('select'),decoration:!!document.querySelector('nav span')};
            """,[])
        require(all(negatives.values()),"Unsettled control.")
        rows=[_observe(read,key,pointer,i) for i in range(2 if kind.removeprefix("slim-").startswith("rows") else 1)]
        require(cdp("Page.getResourceTree")["frameTree"]["frame"]["loaderId"]==frame["loaderId"],
                "Page replaced.")
        return evaluate(rule,dict(complete=True,rows=rows,controls=negatives,source=sha256(source.encode()).hexdigest()))
    except (ValueError,KeyError,TypeError,OSError):
        return result("Unverified","Unknown source, unavailable session or incomplete disclosure scope.",{})
