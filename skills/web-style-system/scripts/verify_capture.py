"""Read-only, opt-in capture from a dedicated local WebDriver and an authorized local build."""
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import os
import re
import time
from urllib.parse import urlsplit

from verify_state import endpoint, chromium_binary, overlapping_ids, session_limit, comparable
from verify_state import context, correction_tokens, local, require, file_hash, atomic
import verify_layout
import verify_buttons
import verify_access
import list_controls


def driver_stage(method,path):
    if path=='/session':
        return 'startup'
    if method=='DELETE':
        return 'cleanup'
    if path.endswith('/url'):
        return 'navigation' if method=='POST' else 'route check'
    if path.endswith('/execute/sync'):
        return 'measurement'
    if path.endswith('/screenshot'):
        return 'screenshot'
    return 'browser configuration'


def HTTPConnection(*args, **kwargs):
    # Keep the network stack out of offline result lookup.
    from http.client import HTTPConnection as connection
    return connection(*args, **kwargs)


def valid_driver_value(value,depth=0):
    # Bound downstream traversal independently of the interpreter recursion limit.
    if depth>128:
        return False
    if isinstance(value,dict):
        value=value.values()
    elif isinstance(value,float):
        from math import isfinite
        return isfinite(value)
    elif not isinstance(value,list):
        return True
    return all(valid_driver_value(item,depth+1) for item in value)


def request(driver, method, path, data=None):
    from http.client import HTTPException
    stage=driver_stage(method,path)
    # Configuration and teardown can stall under concurrent browser load.
    # Allow one bounded wait, never replay a command or suppress a failed close.
    timeout=24 if method=="DELETE" or path.endswith(("/goog/cdp/execute","/window/rect")) else 12
    conn=HTTPConnection("127.0.0.1",urlsplit(endpoint(driver)).port,timeout=timeout)
    try:
        conn.request(method,path,json.dumps(data).encode() if data is not None else None,
                     {"Content-Type":"application/json"})
        response=conn.getresponse()
        require(response.status==200,f"Local driver {stage} request rejected. Check the driver and application.")
        from worksheet_io import parse_json
        invalid=f"Local driver {stage} returned an invalid response."
        limit=32*1024*1024
        body=response.read(limit+1)
        # HTTPResponse.read(n) can return a short body without raising IncompleteRead.
        remaining=response.length
        require(len(body)<=limit and not (isinstance(remaining,int) and remaining),invalid)
        try:
            payload=parse_json(body)
        except (ValueError,RecursionError):
            raise ValueError(invalid) from None
        require(isinstance(payload,dict) and 'value' in payload and 'error' not in payload,invalid)
        require(valid_driver_value(payload),invalid)
        if method=='DELETE' or (method=='POST' and path.endswith('/url')):
            require(payload=={"value":None},invalid)
        elif method=='POST' and path.endswith(('/goog/cdp/execute','/window/rect')):
            require(isinstance(payload['value'],dict) and 'error' not in payload['value'],invalid)
        return payload["value"]
    except TimeoutError:
        raise ValueError(f"Local driver {stage} timed out. Check load and session capacity.") from None
    except ConnectionRefusedError:
        raise ValueError(f"Local driver {stage} refused the connection. Check the dedicated driver.") from None
    except (OSError,HTTPException):
        raise ValueError(f"Local driver {stage} disconnected. Check the dedicated driver.") from None
    finally:
        conn.close()


# Arguments are data. Never evaluate source, markup, commands or scripts from a project record.
MEASURE = verify_buttons.measurement() + verify_layout.MEASURE_PAIR + verify_access.MEASURE_ACCESS + list_controls.MEASURE + """
const [rules, x, y] = arguments;
window.scrollTo({top:y,left:x,behavior:'instant'});
const root = document.documentElement;
const privatePage = document.querySelector('input,textarea,select,[contenteditable],iframe,video,canvas') &&
  !safeListFields(rules);
const settled = document.readyState==='complete' && document.fonts.status==='loaded'
  && !document.querySelector('[aria-busy=true]') && [...document.images].every(i=>i.complete && i.naturalWidth>0);
const proofs=[];
const findings=rules.map(rule=>{
  let nodes;
  try{nodes=document.querySelectorAll(rule.selector)}catch{return null}
  if(nodes.length!==1)return rule.visual?{instances:nodes.length}:null;
  const n=nodes[0], s=getComputedStyle(n), b=n.getBoundingClientRect();
  const visible = s.visibility==='visible' && Number(s.opacity)>0 && b.width>0 && b.height>0
    && b.top>=-0.5 && b.left>=-0.5 && b.bottom<=innerHeight+.5 && b.right<=innerWidth+.5;
  const fit=n.scrollWidth<=n.clientWidth+1 && n.scrollHeight<=n.clientHeight+1;
  const info={visible,fit,values:Object.fromEntries(rule.names.map(k=>[k,s.getPropertyValue(k)]))};
  if(rule.kinds && visible && !privatePage)info.usability=rule.kinds.map(kind=>{
    try{return usabilityMetrics(n,kind)}catch{return null}
  });
  if(rule.listControls && !privatePage)info.listControls=measureList(rule.listControls);
  if(rule.governed){
    if(rule.paths)info.objectSelector=rule.paths.find(path=>n.matches(path))||null;
    // Report only a single literal selector. Never return stylesheet text.
    info.declarations={};
    if(rule.correction)info.sheetHashes={};
    try {
      const sheetRules=[...document.styleSheets].flatMap(sheet=>[...sheet.cssRules]);
      if(rule.correction && (document.adoptedStyleSheets.length ||
          sheetRules.some(r=>r.styleSheet || r.cssRules?.length)))throw new Error("Unsupported source mapping");
      for(const k of rule.names){
        const matches=sheetRules.filter(r=>r.style?.getPropertyValue(k)&&r.selectorText&&n.matches(r.selectorText));
        if(matches.length===1 && !n.style.getPropertyValue(k) &&
           (matches[0].style.getPropertyValue(k)===info.values[k] ||
            (rule.tokens?.[k] && matches[0].style.getPropertyValue(k)==='var('+rule.tokens[k]+')')) &&
           /^[.#]?[A-Za-z][a-zA-Z0-9_-]*$/.test(matches[0].selectorText))
        {
          info.declarations[k]=matches[0].selectorText;
          if(rule.correction){
            const sheet=matches[0].parentStyleSheet;
            const owner=sheet.ownerNode;
            if(owner?.tagName==='STYLE' && !sheet.disabled && !sheet.media.length &&
               !matches[0].style.getPropertyPriority(k) && owner.textContent.length<=262144){
              const bytes=new TextEncoder().encode(owner.textContent);
              proofs.push(crypto.subtle.digest('SHA-256',bytes).then(buffer=>{
                info.sheetHashes[k]=[...new Uint8Array(buffer)].map(n=>n.toString(16).padStart(2,'0')).join('');
              }));
            }
          }
        }
      }
    }catch{info.declarations={}}
  }
  if(!privatePage && (rule.button || n.matches?.('button,[role="button"],input[type="button"],input[type="submit"],input[type="reset"]')))
    info.buttonFacts=visible ? buttonFacts(n) : null;
  if(rule.group)info.group=pair(n,rule.group);
  if(rule.access)info.access=access(n,s,b,rule,fit);
  if(rule.visual){
    info.bounds=[b.x,b.y,b.width,b.height];
    info.font=s.font;
    if(rule.mask)info.dynamic=rule.mask.map(selector=>{
      const matches=select(document,selector),el=matches[0];
      if(matches.length!==1||el.childElementCount||!el.matches('time,[data-wss-dynamic]'))return null;
      const r=el.getBoundingClientRect();return [r.x,r.y,r.width,r.height];
    });
    if(rule.mask)info.protected=[...document.querySelectorAll('button,a,[role],[tabindex],label')].map(e=>{
      const q=e.getBoundingClientRect();return [q.x,q.y,q.width,q.height]
    }).filter(q=>q[2]&&q[3]);
  }
  return info;
});
const measurement={ready:settled,safe:!privatePage, extent:root.scrollHeight,width:innerWidth,height:innerHeight,
  x:scrollX,y:scrollY,dpr:devicePixelRatio,zoom:visualViewport?.scale||1,findings,
  revision:document.querySelector('meta[name=wss-revision]')?.content,
  state:root.dataset.wssState, role:root.dataset.wssRole, theme:root.dataset.wssTheme,
  fixture:root.dataset.wssFixture, nested:[...document.querySelectorAll('body *')].some(
    n=>n.scrollHeight>n.clientHeight+1 && /auto|scroll/.test(getComputedStyle(n).overflowY))};
return proofs.length ? Promise.all(proofs).then(()=>measurement) : measurement;
"""


def scroll_offsets(ctx,extent):
    height=ctx["viewport"]["height"]
    y=ctx["scroll"]["y"]
    require(type(extent) is int and 0<extent<=height*80,"Review large or virtualized content separately.")
    last=max(0,extent-height)
    require(0<=y<=last,"Initial scroll position is outside this page.")
    return list(dict.fromkeys([y,*range(0,last,height),last]))


def inspect_pages(root,folder,plan,pages,model,revision,settings):
    from threading import Event
    # An expired client wait does not release a driver slot. Stop admitting
    # views in this batch while already-started sessions finish their cleanup.
    if '_capacity_unknown' not in settings:
        settings=dict(settings,_capacity_unknown=Event())
    # Serial writes can still collide, e.g. orders-ref and the reference
    # for orders. In that case use internal file stems for the entire run.
    numbered=overlapping_ids(pages)
    stems={p['id']:f'view{i}' if numbered else p['id'] for i,p in enumerate(pages)}
    captures=None
    def review(page):
        stem=stems[page['id']]
        row=inspect(root,folder,plan,page,model,revision,settings,stem,captures)
        if numbered:
            row['artifactStem']=stem
        return row

    workers=min(len(pages),session_limit(plan,settings))
    if workers<2:
        return list(map(review,pages))
    from concurrent.futures import ThreadPoolExecutor
    from threading import Lock
    settings=dict(settings,_start_gate=Lock(),_viewport_gate=Lock(),_quit_gate=Lock())
    with ThreadPoolExecutor(max_workers=workers) as pool:
        # Each inspection creates and closes its own browser. Keep plan order
        # and join all workers before the single writer publishes any report.
        if len(pages)>2*workers:
            # With three or more waves, queue one more review to fill slots
            # freed by quit while earlier reviews still validate their images.
            captures=pool
            with ThreadPoolExecutor(max_workers=workers+1) as reviews:
                return list(reviews.map(review,pages))
        return list(pool.map(review,pages))


@contextmanager
def _driver_phase(gate,wait):
    # Limit bursts, not concurrency. Never let a stalled peer indefinitely
    # hold up another command, particularly mandatory session cleanup.
    acquired=gate is not None and gate.acquire(timeout=wait)
    try:
        yield
    finally:
        if acquired:
            gate.release()


def capture_reason(error):
    return str(error) if type(error) is ValueError else "Browser capture failed. Check the local driver, render and image tools."


def capture(settings, ctx, revision, rules):
    probe=settings.get('_probe')
    if not probe:
        return _capture(settings,ctx,revision,rules)
    from preference_behavior import pinned
    require(ctx["engine"]=="chrome" and probe["origin"]==settings["origin"] and
            probe["path"]==ctx["page"] and probe["revision"]==revision,"Invalid fixture scope.")
    with pinned(probe) as isolated:
        result=_capture(dict(settings,origin=isolated,_probe=dict(probe,origin=isolated)),
                        ctx,revision,rules)
        result['preferenceObservation']['transport']='isolated exact response body'
        return result


def object_collector(settings):
    """Keep worksheet selectors in the driver's data arguments, never in executable source."""
    body=Path(__file__).with_name("collect-dom.js").read_text(encoding="utf-8")
    args=[]
    if "_measuredTargets" in settings:
        body=body.replace("const includeVisualCensus = false;", "const includeVisualCensus = true;")
        body=body.replace("const visualTargets = [];", "const visualTargets = arguments[0];")
        args.append(settings["_measuredTargets"])
    return "return (\n"+body+"\n);", args


def _capture(settings, ctx, revision, rules):
    import base64
    require(settings.get("driver") and settings.get("origin"),
            "No local browser configured. Connect the approved build and driver, then rerun.")
    driver, origin=endpoint(settings["driver"]),endpoint(settings["origin"])
    url=origin+ctx["page"]
    engine=ctx["engine"]
    require(engine in ("chrome","firefox","MicrosoftEdge"),"Use the approved browser engine.")
    options={"browserName":engine}
    binary=chromium_binary() if engine=="chrome" else None
    if binary:
        require(Path(binary).is_absolute() and Path(binary).is_file(),"Check the local Chromium executable.")
        options["goog:chromeOptions"]=dict(binary=binary,args=["--headless","--disable-background-networking"])
        # ChromeDriver waits for pending navigation before viewport setup.
        # Keep its deadline beyond both client waits (12 s and 24 s), but
        # inside the cleanup window so a queued DELETE can still complete.
        options["timeouts"]={"pageLoad":26000}
    uncertain=settings.get('_capacity_unknown')
    with _driver_phase(settings.get("_start_gate"),0.25):
        require(uncertain is None or not uncertain.is_set(),
                "Local driver session capacity unknown after startup or cleanup failure. Check the dedicated driver.")
        try:
            session=request(driver,"POST","/session",{"capabilities":{"alwaysMatch":options}})
            sid=session.get("sessionId") if isinstance(session,dict) else None
            require(isinstance(sid,str) and re.fullmatch("[A-Za-z0-9-]+",sid),"Local driver startup returned an invalid response.")
        except Exception:
            if uncertain is not None:
                uncertain.set()
            raise
    base="/session/"+sid
    def execute(js,args=None):
        return request(driver,"POST",base+"/execute/sync",{"script":js,"args":args or []})
    failure=None
    try:
        caps=session.get("capabilities")
        require(isinstance(caps,dict) and "browserName" in caps,
                "Local driver startup returned an invalid response.")
        require(caps["browserName"]==engine,"Browser engine mismatch.")
        require(isinstance(caps.get("browserVersion"),str) and caps["browserVersion"].strip(),
                "Local driver startup returned an invalid response.")
        w,h=ctx["viewport"]["width"],ctx["viewport"]["height"]
        if binary:
            # Desktop Chrome may clamp the outer window above the required CSS width.
            with _driver_phase(settings.get("_viewport_gate"),0.5):
                request(driver,"POST",base+"/goog/cdp/execute",dict(cmd="Emulation.setDeviceMetricsOverride",
                        params=dict(width=w,height=h,deviceScaleFactor=ctx["scale"],mobile=False)))
            # Wait for the initial renderer to present the viewport before the
            # single navigation. Never retry or accept a blank destination.
            ready=execute("""return new Promise(resolve => {
                const frame = () => requestAnimationFrame(() => resolve(
                    document.readyState === 'complete' &&
                    innerWidth === arguments[0] && innerHeight === arguments[1]));
                if (document.readyState === 'complete') frame();
                else window.addEventListener('load', frame, {once:true});
            })""",[w,h])
            require(ready is True,"Chromium startup viewport unavailable.")
        else:
            dw,dh=execute("return [outerWidth-innerWidth,outerHeight-innerHeight]")
            request(driver,"POST",base+"/window/rect",{"width":w+dw,"height":h+dh})
        if settings.get('_probe') and engine=='chrome':
            from preference_behavior import guard
            guard(driver,base,url)
        request(driver,"POST",base+"/url",{"url":url})
        mapping=settings.get('_usability')
        measured=None
        script=MEASURE
        if mapping:
            from usability_measure import PASSIVE, readings
            script=PASSIVE+'\n'+MEASURE
        queries=settings.get('_cascadeProbes')
        if queries:
            cascade=Path(__file__).with_name('style_cascade.js').read_text(encoding='utf8')
            script=cascade+'\n'+script.replace('const measurement={ready:', 'const measurement={styleObservation:styleCascade(arguments[3]),ready:')
        args=[]
        for r in rules:
            arg={"selector":r["rule"]["selector"],"names":list(r["expected"])}
            if mapping and r["id"] in mapping:
                arg["kinds"]=list(mapping[r["id"]].values())
            if settings.get("governance"):
                arg["governed"]=True
                if settings.get("correction"):
                    arg["correction"]=True
                    arg["tokens"]=correction_tokens(r["rule"], "_measuredPaths" in settings)
                    if "_measuredPaths" in settings:
                        arg["paths"]=settings["_measuredPaths"].get(r["id"],[])
            policy=r["rule"].get("actionGroup")
            if verify_layout.valid(policy):
                arg["group"]={k:policy[k] for k in ("members","clearance")}
            spec=r['rule']
            if verify_buttons.required(spec):
                arg["button"]=True
            if list_controls.valid(spec.get('listControls')):
                arg.update(listControls=spec['listControls'],syntheticLists=settings.get('syntheticLists') is True)
            if 'visual' in spec:
                arg['visual']=True
                if isinstance(spec['visual'],dict) and isinstance(spec['visual'].get('ignore'),list):
                    arg['mask']=[m.get('selector') for m in spec['visual']['ignore'] if isinstance(m,dict)]
            if isinstance(spec.get('accessibility'),list):
                arg.update(access=spec['accessibility'],role=spec.get('role'),
                           expanded=spec.get('expanded'),level=spec.get('level'))
            args.append(arg)
        x,y=ctx["scroll"]["x"],ctx["scroll"]["y"]
        def measure(top):
            nonlocal measured
            deadline=time.monotonic()+5
            while True:
                observed=request(driver,"GET",base+"/url")
                require(observed!="data:,","Unexpected navigation. Browser reported its blank startup URL. Check the local driver log.")
                require(observed==url,"Unexpected navigation. Review the local route.")
                data=execute(script,[args,x,top]+([queries] if queries else []))
                require(data["safe"],"Private or embedded content. Supply sanitized evidence for manual review.")
                if data["ready"] and data["y"]==top:
                    break
                require(time.monotonic()<deadline,"View did not settle. Check fonts, images and scrolling.")
                time.sleep(0.1)
            require((data["width"],data["height"],data["dpr"],data["zoom"],data["x"])==
                    (w,h,ctx["scale"],ctx["zoom"],x),"Capture dimensions or scale changed.")
            require(data.get("revision")==revision and all(data.get(k)==ctx[k] for k in
                    ("role","state","theme","fixture")),"Confirm the build revision and rendered context markers.")
            if mapping:
                current=readings(args,data["findings"],mapping,rules)
                if top==y:
                    # Fluctuating optional observations become a coverage gap, independently of V6.
                    measured=current if measured is None else {
                        k:v for k,v in measured.items() if current.get(k)==v}
            return data
        first=measure(y)
        # Only a trusted, in-process capture adapter can request active fixture checks.
        collect=settings.get('_styleCapture')
        if callable(collect):
            require(engine=='chrome' and not x and not y,'Unsupported preservation context.')
            record=collect(driver,base,execute,measure,first)
            if queries:
                record['styleObservation']=first['styleObservation']
            return dict(**record,context=ctx,revision=revision,engineVersion=caps['browserVersion'])
        extent=first["extent"]
        offsets=scroll_offsets(ctx,extent)
        images=[]
        extra={}
        if settings.get("_objects"):
            collector=object_collector(settings)
        for position in offsets:
            result=measure(position)
            if position==y:
                require(result==first,"Measurements changed before capture. Wait for a stable view and retry.")
            require(result["extent"]==extent and not result["nested"],"Review changing content or nested scrolling.")
            if position == y and settings.get("_objects"):
                extra["objectSample"]=execute(*collector)
            frame=request(driver,"GET",base+"/screenshot")
            if any(a.get('visual') for a in args):
                time.sleep(.1)
                require(measure(position)==result and request(driver,"GET",base+"/screenshot")==frame,
                        "Unstable visual capture. Wait for the page to settle.")
            images.append(base64.b64decode(frame,validate=True))
            require(measure(position)==result,"Measurements changed during capture.")
            if position == y and settings.get("_objects"):
                require(execute(*collector)==extra["objectSample"], "The object inventory changed during capture.")
        if queries:
            extra["styleObservation"]=first["styleObservation"]
        if settings.get('_probe') and engine=='chrome':
            from preference_behavior import check
            proof=check((driver,base),settings['_probe'])
            extra['preferenceObservation']=proof['observations']
        return dict(**extra,images=images,findings=first["findings"],covered=True,extent=extent,
                    **({"usability":measured} if measured else {}),
                    context=ctx,revision=revision,engineVersion=caps["browserVersion"],offsets=offsets)
    except Exception as exc:
        failure=capture_reason(exc)
        raise
    finally:
        try:
            with _driver_phase(settings.get("_quit_gate"),1):
                request(driver,"DELETE",base)
        except Exception:
            if uncertain is not None:
                uncertain.set()
            if failure is None:
                raise
            raise ValueError(failure+" Browser cleanup also failed. Check the dedicated driver.") from None


def matches(value, expected, tolerance):
    if str(value)==str(expected):
        return True
    if type(tolerance) not in (int,float) or tolerance<0:
        return False
    a,b=[re.fullmatch(r"(-?\d+(?:\.\d+)?)(px|em|rem|%)?",str(v)) for v in (value,expected)]
    return bool(a and b and a[2]==b[2] and abs(float(a[1])-float(b[1]))<=tolerance)


def measured_worksheet(sheet, ctx, settings):
    from object_capture import SELECTOR
    from object_review import CONTEXT
    conditions = [c for c in sheet["conditions"] if c["disposition"] != "excluded"
                  and all(ctx.get(k) == c.get(k) for k in (*CONTEXT, "viewId", "visualContext"))]
    ids = {c["id"] for c in conditions}
    rows = [r for r in sheet["rows"] if r["conditionId"] in ids]
    targets = {(r["objectId"], r["selector"]) for r in rows}
    settings["_measuredTargets"] = [dict(objectId=k, selector=s) for k,s in sorted(targets)]
    paths = settings["_measuredPaths"] = {}
    for row in rows:
        if row["decision"] == "approved" and SELECTOR.fullmatch(row["selector"]):
            paths.setdefault(row["styleId"], []).append(row["selector"])
    return dict(sheet, conditions=conditions, rows=rows)


def measured_objects(sheet, sample):
    """Bind each original selector to the independently enumerated path in this capture."""
    import audit_capture
    view = audit_capture.census(sample)
    require(view["dom"] and not view["gaps"], "Capture every visible object without gaps.")
    rows, aliases = [], {}
    for row in sheet["rows"]:
        obj, issue = audit_capture.resolve(view, row)
        require(not issue and obj["objectId"] == row["objectId"] and obj["targetSelector"] == row["selector"],
                "Confirm each worksheet object and its current selector.")
        aliases[row["selector"]] = obj["selector"]
        rows.append(dict(row,selector=obj["selector"]))
    return dict(sheet,rows=rows), aliases


def inspect(root,folder,plan,page,model,revision,settings,stem=None,captures=None):
    import verify_visual
    ctx=context(plan,page)
    key=page["id"]
    stem=stem or key
    result=dict(page=key,route=page["route"],context=ctx,revision=revision,checks=[],comparisons=[],concerns=[],images=[])
    if model and model.get("governance"):
        from governance_decisions import for_page
        model=for_page(model,model["governance"],key)
    rules={row["id"]:row for row in model["style"]["rules"]} if model else {}
    selected=[]
    lists=[]
    worksheet=(model or {}).get("objectWorksheet")
    sample=None
    def finish():
        if worksheet:
            from object_review import inspect_edit
            inspect_edit(worksheet,result,sample)
        if lists:
            result['listControls']=[row for item,spec in lists for row in
                list_controls.grade(item['id'],spec,item['listObserved'],item['listExpected'])]
        return result
    for rid in page["rules"] or [None]:
        rule=rules.get(rid)
        item=dict(id=key+":"+str(rid),ruleId=rid,expected=None,observed=None,outcome="Unverified",
                  reason="Resolve the applicable Phase 1 approval and page scope.")
        result["checks"].append(item)
        if rule and 'listControls' in rule.get('rule',{}):
            lists.append((item,rule['rule']['listControls']))
            item.update(listObserved=None,listExpected=None)
        if not rule or not rule.get("expected") or not rule.get("rule",{}).get("selector"):
            continue
        if rule.get("pages") and page["route"] not in rule["pages"]:
            continue
        control=rule["rule"].get("controlColorScope",{})
        if control and control.get("state")!=ctx["state"]:
            item["reason"]="Capture the approved control state separately."
            continue
        item.update(selector=rule["rule"]["selector"],expected=rule["expected"],scope=rule.get("scope"))
        if 'visual' in rule['rule']:
            item['visual']=dict(schema='visual/1',status='Unverified',tiles=[],reason='Missing capture.')
        if 'accessibility' in rule['rule']:
            item['access']=verify_access.grade(rule['rule']['accessibility'],{})
        if verify_buttons.required(rule['rule']):
            item['button']=verify_buttons.grade(None,{})
        selected.append((rule,item))
    if settings.get('_preferences'):
        import preference_runtime
        settings=preference_runtime.prepare(root,plan,page,settings,revision)
    if worksheet:
        settings=dict(settings,_objects=True)
        if model.get("measuredStandard") and settings.get("correction"):
            worksheet=measured_worksheet(worksheet,ctx,settings)
    if not selected and not settings.get('_probe') and not worksheet:
        return finish()
    try:
        if 'usability' in plan:
            from usability_measure import mappings
            settings=dict(settings,_usability=mappings(plan,page))
        if lists:
            settings=dict(settings,syntheticLists=plan.get('fictional') is True and model.get('fixture') is True
                          and bool(plan.get('standard',{}).get('sha256')))
        if settings.get('_cascade'):
            settings=dict(settings,_cascadeProbes=settings['_cascade'].get(key))
        args=(settings,ctx,revision,[rule for rule,_ in selected])
        observed=capture(*args) if captures is None else captures.submit(capture,*args).result()
        offsets=scroll_offsets(ctx,observed["extent"])
        require(observed["context"]==ctx and observed["revision"]==revision and observed["covered"] is True
                and len(observed["findings"])==len(selected) and len(observed["images"])==len(offsets)
                and observed.get("offsets",[0])==offsets,
                "Stale or incomplete render. Capture the complete scroll range again.")
        require(isinstance(observed.get("engineVersion"),str) and observed["engineVersion"].strip(),
                "Missing browser version. Check the driver and capture again.")
        from PIL import Image
        # Do not promote a partial image set to the next run's before capture.
        for data in observed["images"]:
            with Image.open(BytesIO(data)) as image:
                size=tuple(round(ctx["viewport"][k]*ctx["scale"]) for k in ("width","height"))
                require(image.size==size and image.format=="PNG","Capture dimensions differ from the approved viewport.")
                image.verify()
        for i,data in enumerate(observed["images"]):
            path=folder/f"{stem}-{i}.png"
            atomic(path,data)
            result["images"].append(dict(path=path.name,sha256=file_hash(path)))
        result.update(engineVersion=observed["engineVersion"],extent=observed["extent"],offsets=offsets)
        if worksheet:
            sample=observed.get("objectSample")
            if "_measuredTargets" in settings:
                worksheet,aliases=measured_objects(worksheet,sample)
        if 'styleObservation' in observed:
            result['styleObservation']=observed['styleObservation']
        if 'preferenceObservation' in observed:
            result['preferenceObservation']=observed['preferenceObservation']
        if settings.get('_usability') and observed.get('usability'):
            result["usability"]=observed["usability"]
    except Exception as exc:
        result["images"].clear()
        sample=None
        reason=capture_reason(exc)
        for _,item in selected:
            item["reason"]=reason
        return finish()
    for number,((rule,item),facts) in enumerate(zip(selected,observed["findings"])):
        item["reason"]="Resolve the selector in the recorded viewport and measure each approved property."
        spec=rule['rule']
        if isinstance(facts,dict) and 'visual' in spec and type(facts.get('instances'))==int:
            item.update(instances=facts['instances'],reason='Restore one visible target for the approved selector.',
                        outcome='Adjust')
            item['visual'].update(status='Adjust',reason=item['reason'])
            result['comparisons'].append(dict(check=item['id'],current=result['images'][0],reference=None))
            continue
        if not isinstance(facts,dict) or not (facts.get("visible") or
                ("actionGroup" in spec and facts.get("group")) or 'visual' in spec or 'accessibility' in spec):
            continue
        if facts.get("fit") is not True:
            result["concerns"].append(item["id"]+" may clip or overflow. Inspect readability.")
        actual=facts.get("values")
        if not isinstance(actual,dict) or not all(isinstance(actual.get(prop),str) and actual[prop]
                                                  for prop in rule["expected"]):
            continue
        item["observed"]={k:actual[k] for k in rule["expected"]}
        if settings.get("governance"):
            item["declarations"]=facts.get("declarations",{})
            if settings.get("correction"):
                item["sheetHashes"]=facts.get("sheetHashes",{})
                if "_measuredPaths" in settings:
                    item["objectSelector"]=facts.get("objectSelector") or aliases.get(item["selector"])
        different=[k for k,v in rule["expected"].items() if not matches(actual[k],v,rule.get("tolerance",{}).get(k))]
        refs=[ref for ref in model["references"].get(rule["id"],[]) if comparable(ref,ctx) and not ref.get("unavailable")
              and ref.get("engineVersion",result["engineVersion"])==result["engineVersion"]]
        pair=dict(check=item["id"],current=result["images"][0],reference=None)
        result["comparisons"].append(pair)
        if len(refs)==1:
            img=refs[0]["image"]
            try:
                data=local(root,img["path"]).read_bytes()
                require(sha256(data).hexdigest()==img["sha256"],"Stale reference.")
                require(Path(img["path"]).suffix.lower() in (".png",".jpg",".jpeg",".webp"),"Use a raster image.")
                with Image.open(BytesIO(data)) as image:
                    require(image.size==size and image.format in ("PNG","JPEG","WEBP"),"Mismatched reference.")
                    image.verify()
                dest=folder/(f"{stem}-ref-{number}"+Path(img["path"]).suffix)
                atomic(dest,data)
                require(file_hash(dest)==img["sha256"],"Stale reference.")
                pair["reference"]=dict(path=dest.name,sha256=img["sha256"])
            except (OSError,ValueError):
                pass
        if not pair["reference"]:
            item["reason"]="Supply one approved reference with matching capture conditions."
        elif settings.get("governance") and 'visual' not in spec and dest.suffix.lower()=='.png':
            # Inspection aid only. A pixel difference does not change the approved property test.
            tile=verify_visual.compare_tile(folder,f'{stem}-v5-{number}.png',pair['reference'],
                                             pair['current'],{'pixels':0},[],[])
            item['highlight']=tile['diff']
        if 'listControls' in spec:
            item['listObserved']=facts.get('listControls')
            if pair['reference'] and refs[0].get('engineVersion')==result['engineVersion']:
                item['listExpected']=refs[0].get('listControls')
        if different:
            item.update(outcome="Adjust",differences=different,
                        reason="Review the measured difference in "+", ".join(different)+".")
        elif not facts.get("visible") or facts.get("fit") is not True:
            item["reason"]="Confirm the target fits without clipping or overflow."
        elif pair["reference"]:
            item.update(outcome="Match",reason="Observed values match the approved rule.")
        if "actionGroup" in rule["rule"]:
            verify_layout.apply(item,rule["rule"]["actionGroup"],facts.get("group"))
        if 'visual' in spec:
            item['visual']=verify_visual.compare(root,folder,f'{stem}-v4-{number}',result,
                refs[0] if len(refs)==1 else None,pair,spec['visual'],facts)
        if 'accessibility' in spec:
            item['access']=verify_access.grade(spec['accessibility'],facts.get('access'))
        if 'buttonFacts' in facts or verify_buttons.required(spec):
            verify_buttons.apply(item,verify_buttons.policy(spec,rule['expected']),facts.get('buttonFacts'))
        verify_visual.combine(item)
    return finish()
