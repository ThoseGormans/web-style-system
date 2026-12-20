"""Exercise the pinned list fixture only, using a dedicated loopback Chromium."""
import base64
import json
from pathlib import Path
import sys
import uuid

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / ".agents/skills/web-style-system/scripts"))
import demo
import verify
from verify_capture import chromium_binary, endpoint, request
from verify_state import atomic, digest, file_hash, load, local, require, storage

# Independent expectations, including the tie spanning both pages.
ASC = "123456789"
DESC = "987234561"

OBSERVE = """
const el=id=>document.getElementById(id), sort=el('sort'), page=el('page');
const records=[...document.querySelectorAll('[data-record]')];
return {
  ids:records.map(row=>row.dataset.record),
  visible:records.every(row=>row.getBoundingClientRect().height>0 &&
    row.firstElementChild.textContent===row.dataset.record),
  range:el('range').textContent, results:el('results').textContent,
  current:(page ? page.value+' ' : '')+el('total').textContent,
  previous:el('previous').disabled, next:el('next').disabled,
  size:el('size')?.value||null, options:el('size')?[...el('size').options].map(o=>o.value):[],
  pages:page?[...page.options].map(o=>o.value):[], pageDisabled:page?.disabled??null,
  group:el('filter').value, query:el('search').value,
  sort:sort?.textContent||null, direction:sort?.getAttribute('aria-label')||null,
  header:sort?.closest('th')?.getAttribute('aria-sort')||null
};
"""

LAYOUT = """
const nodes=[...document.querySelectorAll('main button,select,input,#range,#current')];
const bounds=nodes.map(n=>n.getBoundingClientRect());
const clear=nodes.every((n,i)=>nodes.every((o,j)=>{
  const a=bounds[i], b=bounds[j];
  return n.contains(o)||o.contains(n)||a.right<=b.left||a.left>=b.right||a.bottom<=b.top||a.top>=b.bottom;
}));
return {clear, reflow:document.documentElement.scrollWidth<=innerWidth,
  boxes:nodes.map((n,i)=>{
    const b=bounds[i];
    return {id:n.id,x:b.x,y:b.y,w:b.width,h:b.height,
      fits:n.scrollWidth<=n.clientWidth+1 && n.scrollHeight<=n.clientHeight+1,
      uncovered:b.top>=document.querySelector('header').getBoundingClientRect().bottom};
  })};
"""

FOCUS = """
const node=document.activeElement, box=node.getBoundingClientRect(), style=getComputedStyle(node);
return {id:node.id, visible:node.matches(':focus-visible') && parseFloat(style.outlineWidth)>=2 &&
  box.top>=document.querySelector('header').getBoundingClientRect().bottom && box.bottom<=innerHeight &&
  document.elementFromPoint(box.x+box.width/2,box.y+box.height/2)===node};
"""


def exercise():
    demo.read_fixture(ROOT)
    home = storage(ROOT)
    config = load(home / "config.json")
    _, source, model, issue = verify.snapshot(ROOT, config)
    require(model and not issue and config["plan"] in ("plan.json", ".local/web-style-system/v2/training-plan.json"),
            "Use the dedicated list training plan.")
    driver, origin = endpoint(config["driver"]), endpoint(config["origin"])
    binary = chromium_binary()
    require(binary and Path(binary).is_file(), "Choose the authorized Chromium executable.")
    folder = local(home, "list-checks-"+uuid.uuid4().hex)
    folder.mkdir(mode=0o700)
    evidence = dict(revision=digest(source), checks=[], images={}, layouts={}, keyboard=[])
    caps = {"browserName":"chrome", "timeouts":{"pageLoad":26000},
            "goog:chromeOptions":dict(binary=binary, args=["--headless","--disable-background-networking"])}
    session = request(driver, "POST", "/session", dict(capabilities=dict(alwaysMatch=caps)))
    base = "/session/"+session["sessionId"]
    evidence["build"] = session["capabilities"]["browserVersion"]

    def send(path, **params):
        return request(driver, "POST", base+"/"+path, params)

    def js(script, *args):
        return send("execute/sync", script=script, args=list(args))

    def navigate(route):
        send("url", url=origin+route)
        require(request(driver, "GET", base+"/url")==origin+route and
                js("return document.querySelector('meta[name=wss-revision]').content")==digest(source),
                "Unexpected route or stale build.")

    def image(name):
        path = folder / (name+".png")
        atomic(path, base64.b64decode(request(driver, "GET", base+"/screenshot"), validate=True))
        evidence["images"][name] = file_hash(path)

    def dimensions(width, height, scale=1):
        send("goog/cdp/execute", cmd="Emulation.setDeviceMetricsOverride",
             params=dict(width=width, height=height, deviceScaleFactor=scale, mobile=False))
        require(js("return [innerWidth,innerHeight,devicePixelRatio]")==[width,height,scale], "Wrong viewport.")

    def click(name):
        js("document.getElementById(arguments[0]).click()", name)

    def select(name, value):
        js("""const node=document.getElementById(arguments[0]); node.value=arguments[1];
              node.dispatchEvent(new Event(node.type==='search'?'input':'change',{bubbles:true}))""", name, value)

    def press(key, expected):
        send("actions", actions=[dict(type="key", id="keys",
             actions=[dict(type=t, value=key) for t in ("keyDown", "keyUp")])])
        observed = js(FOCUS)
        evidence["keyboard"].append(observed)
        require(observed == dict(id=expected,visible=True), "Unexpected keyboard focus at "+expected+": "+str(observed))

    def check(ids=ASC, page=1, size=5, group="all", query="", descending=False):
        observed = js(OBSERVE)
        total = len(ids)
        pages = max(1, (total+size-1)//size)
        first = (page-1)*size
        order = "descending" if descending else "ascending"
        expected = dict(ids=["r"+i for i in ids[first:first+size]], visible=True,
                        range=f"{first+1 if total else 0}–{min(first+size,total)} of {total}",
                        results="No results" if not total else "1 result" if total==1 else f"{total} results",
                        current=f"{page} of {pages}", previous=page==1, next=page==pages,
                        size=str(size) if docs else None, options=["5","15"] if docs else [],
                        pages=[str(i+1) for i in range(pages)] if docs else [], pageDisabled=pages==1 if docs else None,
                        group=group, query=query, sort=("Name ↓" if descending else "Name ↑") if sortable else None,
                        direction="Name "+order if sortable else None, header=order if route=="/orders" else None)
        evidence["checks"].append(dict(view=route, expected=expected, observed=observed))
        require(observed==expected, f"{route}: expected {expected}, saw {observed}")

    try:
        for route in ("/orders", "/documents", "/gallery"):
            docs = route=="/documents"
            sortable = route!="/gallery"
            for w,h,scale in ((320,710,1),(390,844,1),(1280,900,1),(640,450,2)):
                dimensions(w,h,scale)
                name = f"{route[1:]}-{w}x{h}-{scale}"
                if sortable:
                    navigate("/gallery")
                    navigate(route+"#original")
                    require(js("return document.getElementById('range').textContent")==
                            ("1–9 of 9" if docs else "1–5 of 9"), "Missing original example.")
                    js("document.querySelector('.bar').scrollIntoView({block:'end'})")
                    require(js("""return ['previous','next'].every(id=>{
                               const r=document.getElementById(id).getBoundingClientRect();
                               return r.top>=44 && r.bottom<=innerHeight;
                               })"""), "Missing original buttons.")
                    image(name+"-original")
                    # A new document, rather than fragment navigation.
                    navigate("/gallery")
                navigate(route)
                check()
                image(name)
                layout = js(LAYOUT)
                evidence["layouts"][name] = layout
                require(layout["clear"] and layout["reflow"] and all(
                    b["uncovered"] and b["fits"] and (b["id"] in ("range","current") or min(b["w"],b["h"])>=44)
                    for b in layout["boxes"]), "Overlap, clipping or small target at "+name+": "+str(layout))
                boxes = {b["id"]:b for b in layout["boxes"]}
                require(boxes["previous"]["y"]==boxes["next"]["y"] and
                        boxes["previous"]["h"]==boxes["next"]["h"]==44, "Wrapped pager at "+name)
                if route=="/orders":
                    require(boxes["previous"]["y"]<=boxes["range"]["y"]<boxes["previous"]["y"]+44,
                            "Unexpected separate range at "+name)
                js("document.getElementById('search').focus()")
                for control in ["filter","clear"]+(["sort"] if sortable else [])+(["size","page"] if docs else [])+["next"]:
                    press("\ue004", control)
                press("\ue007","previous")
                check(page=2)
                press("\ue007","next")
                check()
            dimensions(390,844)
            navigate(route)
            send("goog/cdp/execute", cmd="Emulation.setPageScaleFactor", params=dict(pageScaleFactor=2))
            require(js("return visualViewport.scale")==2, "Pinch zoom disabled.")
            image(route[1:]+"-zoom")
            send("goog/cdp/execute", cmd="Emulation.setPageScaleFactor", params=dict(pageScaleFactor=1))
            click("previous")
            check()
            click("next")
            click("next")
            check(page=2)
            select("filter","Gold")
            check("789", group="Gold")
            select("search","Atlas")
            check("", group="Gold", query="Atlas")
            click("clear")
            check()
            for query, ids in (("Dune","9"), ("Atlas","23456"), ("a","1234568"), ("","123456789")):
                select("search",query)
                check(ids,query=query)
            select("filter","Blue")
            check("123456",group="Blue")
            click("next")
            check("123456",page=2,group="Blue")
            send("refresh")
            check("123456",page=2,group="Blue")
            click("clear")
            check()
            send("back")
            check("123456",page=2,group="Blue")
            click("clear")
            check()
            if sortable:
                click("sort")
                check(DESC,descending=True)
                click("next")
                check(DESC,page=2,descending=True)
                click("sort")
                check()
            if docs:
                select("size","15")
                check(size=15)
                select("search","a")
                select("filter","Blue")
                click("sort")
                check("234561",size=15,group="Blue",query="a",descending=True)
                select("size","5")
                check("234561",group="Blue",query="a",descending=True)
                select("page","2")
                check("234561",page=2,group="Blue",query="a",descending=True)
                click("previous")
                check("234561",group="Blue",query="a",descending=True)
                click("next")
                check("234561",page=2,group="Blue",query="a",descending=True)
                click("clear")
                check(DESC,descending=True)
                navigate("/gallery")
                navigate(route+"#saved")
                check()
                select("size","15")
                navigate("/gallery")
                navigate(route+"#saved")
                check(size=15)
                navigate("/gallery")
                navigate(route)
                check()
                require(js("return sessionStorage.getItem('folio-documents-size')")=="15",
                        "Matched view overwrote saved size.")
        require(verify.snapshot(ROOT, config)[1]==source, "Source changed during exercise.")
    finally:
        request(driver, "DELETE", base)
        atomic(folder / "measurements.json", demo.encode(evidence))
    print(json.dumps(dict(build=evidence["build"], checks=len(evidence["checks"]), images=len(evidence["images"]),
                          evidence=folder.relative_to(ROOT).as_posix())))


if __name__ == "__main__":
    exercise()
