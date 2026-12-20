"""Measure only a fresh fictional V6 training project. No model or application writes."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / ".agents/skills/web-style-system/scripts"))
import demo
import verify
from verify_capture import chromium_binary, endpoint, MEASURE, request
from verify_state import digest, load, require, storage

CARDS = """
function box(node){
  const b=node.getBoundingClientRect(), s=getComputedStyle(node);
  const range=document.createRange();
  range.selectNodeContents(node);
  return {x:b.left,y:b.top,width:b.width,height:b.height,
          font:s.fontFamily,size:s.fontSize,weight:s.fontWeight,lineHeight:s.lineHeight,
          spacing:s.letterSpacing,color:s.color,align:s.textAlign,padding:s.padding,gap:s.gap,
          lines:new Set([...range.getClientRects()].map(r=>r.top)).size,
          fits:node.scrollWidth<=node.clientWidth+1 && node.scrollHeight<=node.clientHeight+1};
}
return {state:document.documentElement.dataset.wssState,
        reflow:document.documentElement.scrollWidth<=innerWidth,
        rows:[...document.querySelectorAll('article')].map(a=>({
          card:box(a),meta:box(a.firstElementChild),product:box(a.querySelector('.product')),
          location:a.querySelector('.location')?box(a.querySelector('.location')):null,
          badge:a.querySelector('em').textContent
        }))};
"""


def cards(send, js, navigate, size):
    results = {}
    for view in ("documents", "recent"):
        def measure(step, state):
            data = js(CARDS)
            results[view+"_"+step] = data
            rows = data["rows"]
            require(data["state"] == state and data["reflow"] and len(rows) == (0 if state=="loading" else 3),
                    "Unexpected state, count or viewport overflow at "+step)
            for row in rows:
                parts = [part for part in (row["meta"], row["product"], row["location"]) if part]
                require(all(p["fits"] and p["width"] > 0 and p["height"] > 0 for p in parts)
                        and all(a["y"]+a["height"] <= b["y"] for a,b in zip(parts,parts[1:])),
                        "Clipped or overlapping card fields at "+step)
            if state == "loading":
                return
            require(rows[2]["badge"] == {"saved":"Local", "pending":"Pending"}.get(state,"Synced"),
                    "Unexpected synchronization label.")
            if step in ("expanded","localized"):
                require(rows[1]["location"] is None and rows[2]["product"]["lines"] > 1
                        and rows[2]["card"]["height"] > rows[1]["card"]["height"], "Expected content-driven reflow.")
                return
            for field in ("product", "location", "card"):
                sample = rows[0][field]
                require(all({k:v for k,v in row[field].items() if k!="y"} ==
                            {k:v for k,v in sample.items() if k!="y"} for row in rows),
                        "Equivalent "+field+" measures differ at "+step)
                if field != "card":
                    require(sample["size"] == size and sample["lines"] == 1, "Unexpected approved field size.")
            if view=="recent":
                require(rows == results["documents_"+step]["rows"], "Cross-page variant detected.")

        navigate("/"+view+"_existing")
        measure("existing", "existing")
        for state in ("saved", "pending", "synced"):
            js("document.querySelector('#next').click()")
            measure(state, state)
        js("document.querySelector('#reopen').click()")
        measure("loading", "loading")
        js("document.querySelector('#next').click()")
        measure("reopened", "existing")
        navigate("/"+view+"_synced")
        send("refresh")
        measure("refreshed", "synced")
        js("""
        document.documentElement.lang='de';
        entries[1][1]='';
        entries[2]=['Höhenverstellbare Arbeitsleuchte mit auswechselbarem Leuchtmittel',
                    'Atelier · Arbeitsbereich mit Fenster','Handbuch'];
        draw('synced');
        """)
        measure("localized", "synced")
        js("""
        for(const n of document.querySelectorAll('main *')){
          if(n.matches('.product,.location,small,button')){
            const s=getComputedStyle(n);
            n.style.fontSize=2*parseFloat(s.fontSize)+'px';
            n.style.lineHeight='1.4';
          }
        }
        """)
        measure("expanded", "synced")
        require(results[view+"_expanded"]["rows"][0]["product"]["size"] == str(2*int(size[:-2]))+"px",
                "Text did not enlarge.")
    return results


def dialog(send, js, navigate, viewport):
    results = {}
    tab, shift, enter, escape = "\ue004", "\ue008", "\ue007", "\ue00c"

    def press(value, reverse=False):
        sequence = [("Down",value), ("Up",value)]
        if reverse:
            sequence = [("Down",shift), *sequence, ("Up",shift)]
        send("actions", actions=[dict(type="key", id="keyboard",
             actions=[dict(type="key"+action, value=key) for action,key in sequence])])

    def focused(name):
        keys = ["keyboard","fit","contrast","visibleFocus","obscured","target","label","name"]
        rule = dict(selector="#"+name, names=[], access=keys)
        access = js(MEASURE, [[rule],0,0])["findings"][0]["access"]
        require(js("return document.activeElement.id") == name and access["contrast"] >= 4.5
                and all(access[k] is True for k in keys if k!="contrast"), "Check focus and contrast for "+name)
        return access

    for width, height in ((320,710), (390,844), (1280,900)):
        viewport(width, height)
        for stack in (False,True):
            navigate("/dialog")
            if stack:
                js("document.querySelector('footer').style.width='160px'; balance()")
            cancel = focused("cancel")
            press(tab)
            delete = focused("delete")
            press(tab, reverse=True)
            focused("cancel")
            pair = js("""return [...document.querySelectorAll('footer button')].map(n=>{
                const b=n.getBoundingClientRect(); return [n.textContent,b.x,b.y,b.width,b.height]})""")
            a,b = pair
            require([a[0],b[0]] == ["Cancel","Delete"] and min(a[3:]+b[3:])>=46
                    and (a[1]==b[1] and a[2]+a[4]+12==b[2] if stack
                         else a[2]==b[2] and a[1]+a[3]+12==b[1] and a[3]==b[3]),
                    "Broken layout or unreadable actions.")
            for key in (escape, enter):
                if key==enter:
                    press(enter)
                    focused("cancel")
                press(key)
                require(js("return !modal.open && document.activeElement===opener && "
                           "!trash.childElementCount && document.querySelectorAll('article').length===6"),
                        "Unsafe cancellation or lost focus.")
            results[str(width)+("_stack" if stack else "_row")] = dict(pair=pair,cancel=cancel,delete=delete)
    return results


def persistence(send, js, navigate, size):
    """Independent synthetic save test. Use the same session when moving between consumers."""
    observations = {}

    def observe(step, state, item):
        data = js(CARDS)
        metadata = js("return document.querySelector('article:last-child small').firstChild.textContent")
        require(metadata == item+" · PDF" and data["state"] == state, "Incorrect record or state after "+step)
        require(len(data["rows"]) == 3 and all(r[field]["size"] == size for r in data["rows"]
                for field in ("product","location")), "Unexpected saved field typography.")
        observations[step] = dict(item=item, state=state, rows=data["rows"])

    # Synthetic persistence belongs only to this fresh headless session. The
    # eight frozen views are unchanged. Keep this exercise out of receipts.
    install = """
    document.addEventListener('DOMContentLoaded',()=>{
      if (location.origin !== ORIGIN || !['/documents_existing','/recent_existing'].includes(location.pathname)
          || document.querySelector('meta[name=wss-revision]')?.content !== REVISION) return;
      const key='folio-training-record';
      const restore=()=>{
        const saved=JSON.parse(sessionStorage.getItem(key));
        entries[2]=saved?.record || ['Desk lamp','Studio','Inventory'];
        draw(saved?.state || 'existing');
      };
      restore();
      advance.addEventListener('click',()=>{
        const state=document.documentElement.dataset.wssState;
        if(state==='existing'){restore(); return;}
        if(state==='saved') entries[2]=['Desk lamp','Studio','Receipt'];
        sessionStorage.setItem(key,JSON.stringify({state,record:entries[2]}));
        draw(state);
      });
    },{once:true});
    """
    source = install.replace("ORIGIN",json.dumps(js("return location.origin"))).replace(
        "REVISION",json.dumps(js("return document.querySelector('meta[name=wss-revision]').content")))
    send("goog/cdp/execute", cmd="Page.addScriptToEvaluateOnNewDocument", params=dict(source=source))
    navigate("/documents_existing")
    observe("initial", "existing", "Inventory")
    for state in ("saved", "pending", "synced"):
        js("document.querySelector('#next').click()")
        observe(state, state, "Receipt")
        send("refresh")
        observe("refresh_"+state, state, "Receipt")
    js("document.querySelector('#reopen').click()")
    require(js("return document.querySelectorAll('article').length") == 0, "Missing loading transition.")
    js("document.querySelector('#next').click()")
    observe("reopen", "synced", "Receipt")
    navigate("/recent_existing")
    observe("other_view", "synced", "Receipt")
    return observations



def exercise():
    demo.read_fixture(ROOT, original=True)
    config = load(storage(ROOT) / "config.json")
    plan, source, model, issue = verify.snapshot(ROOT, config)
    require(model and not issue and config["plan"]==".local/web-style-system/v2/training-plan.json",
            "Select the frozen fictional training plan.")
    driver, origin = endpoint(config["driver"]), endpoint(config["origin"])
    binary = chromium_binary()
    require(binary and Path(binary).is_file(), "Choose the authorized Chromium executable.")
    caps = {"browserName":"chrome", "timeouts":{"pageLoad":26000},
            "goog:chromeOptions":dict(binary=binary,args=["--headless","--disable-background-networking"])}
    session = request(driver, "POST", "/session", dict(capabilities=dict(alwaysMatch=caps)))
    base = "/session/"+session["sessionId"]

    def send(path, **params):
        return request(driver, "POST", base+"/"+path, params)

    def js(script, args=None):
        return send("execute/sync", script=script, args=args or [])

    def navigate(route):
        send("url", url=origin+route)
        require(request(driver,"GET",base+"/url")==origin+route and
                js("return document.querySelector('meta[name=wss-revision]').content")==digest(source),
                "Unexpected route or stale build.")

    def viewport(w,h):
        send("goog/cdp/execute", cmd="Emulation.setDeviceMetricsOverride",
             params=dict(width=w,height=h,deviceScaleFactor=1,mobile=False))

    try:
        if plan["pages"][0]["route"] == "/dialog":
            results = dialog(send, js, navigate, viewport)
        else:
            viewport(390,844)
            size = model["style"]["rules"][0]["expected"]["font-size"]
            results = cards(send, js, navigate, size)
            results["syntheticStorage"] = persistence(send, js, navigate, size)
        require(verify.snapshot(ROOT, config)[1] == source, "Source changed during exercise.")
        print(json.dumps(dict(build=session["capabilities"]["browserVersion"], revision=digest(source), results=results)))
    finally:
        request(driver, "DELETE", base)


if __name__ == "__main__":
    exercise()
