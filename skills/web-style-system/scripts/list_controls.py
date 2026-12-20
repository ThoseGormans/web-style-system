"""Opt-in list evidence. Compare to a scoped approval, never to another device or live data."""
from math import isfinite
import json
import re


TYPES = dict(previous="pagination", next="pagination", range="pagination", current="pagination",
             page="pagination", size="size", search="search", filter="filter", clear="filter",
             results="filter", sort="sort")
PROPERTIES = ("font-family font-size font-weight line-height letter-spacing text-align color background-color "
              "border-width border-style border-color border-radius padding margin gap opacity outline-style "
              "outline-width outline-color outline-offset box-shadow display order").split()


def discover(html):
    """Static candidates only. Keep markup, labels, URLs and input values out of the inventory."""
    from html.parser import HTMLParser
    found = []

    class Inventory(HTMLParser):
        def handle_starttag(self, tag, attrs):
            fields = dict(attrs)
            if tag not in ("input","button","select","a","th","span","output","div","nav","p"):
                return
            hints = " ".join(fields.get(k) or "" for k in ("id","role","aria-label","rel","type","data-list-control"))
            words = re.sub("[^a-z]+", " ", hints.lower()).split()
            if "aria-sort" in fields:
                role = "sort"
            else:
                role = next((key for key in ("clear","size","sort","results","filter","search","previous","next",
                                              "range","current","page") if key in words), None)
                if "prev" in words:
                    role = "previous"
                if "per" in words and "page" in words or "pagesize" in words:
                    role = "size"
            if role:
                found.append(dict(type=TYPES[role], role=role, tag=tag))

    parser = Inventory()
    parser.feed(html)
    parser.close()
    return found


def tests(role):
    names = {
        "range": ("text", "records"), "current": ("text",),
        "previous": ("name", "label", "boundary"), "next": ("name", "label", "boundary"),
        "page": ("name", "value", "options"), "size": ("name", "value", "options"),
        "search": ("name", "value"), "filter": ("name", "value", "options"),
        "clear": ("name", "label"), "sort": ("name", "label", "direction"), "results": ("text","records")
    }[role]
    if role in ("current","range","results"):
        return names
    return names+("control",) if role in ("previous","next","page") else names+("control","enabled")


def valid(spec):
    """One explicit view. No inferred capabilities, user scripts, or inherited design choices."""
    try:
        if (not isinstance(spec, dict) or set(spec) != {"component","variant","records","controls","expected"}
                or spec["component"] not in ("table","cards","grid")
                or not re.fullmatch(r"[a-zA-Z][\w-]{0,63}", spec["variant"])
                or not re.fullmatch(r"\[data-record\]|\.[a-zA-Z][\w-]{0,63}", spec["records"])):
            return False
        controls, state = spec["controls"], spec["expected"]
        if (not isinstance(controls, dict) or not controls or set(controls)-TYPES.keys()
                or not all(re.fullmatch(r"#[a-zA-Z][\w-]{0,63}", s) for s in controls.values())
                or len(set(controls.values())) != len(controls) or not isinstance(state, dict)):
            return False
        optional = {k for k in ("filter","sort","search") if k in controls}
        if "size" in controls:
            optional.add("options")
        if "names" in state:
            optional.add("names")
            names = state["names"]
            if (not isinstance(names,dict) or set(names)-controls.keys()
                    or any(not isinstance(v,str) or not v.strip() or len(v)>100 for v in names.values())):
                return False
        if "filter" in controls:
            optional.update(("filterOptions","filterLabels"))
            values = state["filterOptions"]
            labels = state["filterLabels"]
            if (not isinstance(values,list) or state["filter"] not in values or len(set(values))!=len(values)
                    or not isinstance(labels,list) or len(labels)!=len(values)
                    or any(not isinstance(v,str) or not v.strip() or len(v)>100 for v in labels)
                    or any(not isinstance(v,str) or len(v)>100 for v in values)):
                return False
        if set(state) != {"ids","total","page","size","labels"} | optional:
            return False
        page, size, total, ids = (state[k] for k in ("page","size","total","ids"))
        if (not all(type(n) is int and 0 <= n <= 1000000 for n in (page,size,total))
                or size < 1 or page < 1 or (page-1)*size >= max(1,total)
                or not isinstance(ids, list) or len(ids) != min(size,total-(page-1)*size)
                or len(set(ids)) != len(ids) or len(ids)>1000
                or any(not re.fullmatch(r"[\w-]{1,64}", s) for s in ids)):
            return False
        if "options" in state:
            options = state["options"]
            if (not isinstance(options, list) or size not in options or len(set(options)) != len(options)
                    or not all(type(n) is int and 1 <= n <= 1000000 for n in options)):
                return False
        labels = state["labels"]
        return (isinstance(labels, dict) and set(labels) == controls.keys() & {"previous","next","sort","clear"}
                and all(isinstance(v, str) and 0<len(v)<=100 for v in labels.values())
                and state.get("sort","ascending") in ("ascending","descending")
                and all(isinstance(state.get(k,""),str) and len(state.get(k,""))<=100 for k in ("filter","search")))
    except (KeyError, TypeError):
        return False


# Only declared synthetic form fields are eligible. Never return page text, options, IDs or field values.
MEASURE = r"""
function safeListFields(rules) {
  const fields = document.querySelectorAll('input,textarea,select,[contenteditable],iframe,video,canvas');
  return [...fields].every(n=>rules.some(rule=>{
    if(!rule.syntheticLists || !rule.listControls)return false;
    const {controls:c,expected:e}=rule.listControls;
    const only=k=>c[k] && n.matches(c[k]) && document.querySelectorAll(c[k]).length===1;
    if(n.hasAttribute('contenteditable') || n.form)return false;
    if(n.tagName==='INPUT')return only('search') && n.type==='search' && !n.list &&
        n.autocomplete==='off' && n.value===e.search && (!n.placeholder || n.placeholder===e.names?.search);
    const kind=['filter','size','page'].find(only);
    if(!kind || n.tagName!=='SELECT' || n.multiple || n.querySelector('optgroup'))return false;
    return [...n.options].every(o=>{
      if(o.childElementCount || o.label!==o.text)return false;
      if(kind==='filter')return e.filterLabels[e.filterOptions.indexOf(o.value)]===o.text;
      const value=Number(o.value);
      return String(value)===o.value && o.text===o.value && (kind==='size'?e.options.includes(value):
          Number.isInteger(value) && value>=1 && value<=Math.max(1,Math.ceil(e.total/e.size)));
    });
  }));
}
function measureList({controls:c,expected:e,records,component}){
  const selectors = Object.values(c);
  const order=[...document.querySelectorAll(selectors.join(','))];
  const pages=Math.max(1,Math.ceil(e.total/e.size)), start=(e.page-1)*e.size;
  const same=(a,b)=>a.length===b.length && a.every((v,i)=>v===b[i]);
  const clean=text=>text.replace(/\s+/g,' ').trim();
  const rows=[...document.querySelectorAll(records)];
  const ids=rows.map(el=>el.getAttribute('data-record'));
  const visible=n=>n.checkVisibility({opacityProperty:true,visibilityProperty:true}) &&
      n.offsetWidth>0 && n.offsetHeight>0 && !n.closest('[inert],[aria-hidden=true]');
  const result={};
  for(const [role,selector] of Object.entries(c)){
    const nodes=document.querySelectorAll(selector);
    if(nodes.length!==1){result[role]={count:nodes.length};continue}
    const n=nodes[0],r=n.getBoundingClientRect(),s=getComputedStyle(n);
    const style=Object.fromEntries(LIST_PROPERTIES.map(k=>[k,s.getPropertyValue(k)]));
    const text=clean(n.innerText||'');
    const aria=clean(n.getAttribute('aria-label')||'');
    const linked=(n.getAttribute('aria-labelledby')||'').split(/\s+/)
        .map(id=>document.getElementById(id)?.innerText||'').join(' ').trim();
    const label=[...n.labels||[]].map(l=>[...l.childNodes].filter(el=>el!==n)
        .map(el=>el.textContent).join(' ')).join(' ');
    const name=clean(linked || aria || label || (n.matches('button,a,[role=button]')?text:''));
    const checks={};
    const disabled=n.matches(':disabled')||n.getAttribute('aria-disabled')==='true';
    if(!['range','current','results'].includes(role)){
      checks.name=!!name && (!e.names?.[role]||name===e.names[role]);
      const [tag,semantic]=role==='search'?['input[type=search]','searchbox']:
          ['page','size','filter'].includes(role)?['select','combobox']:['button','button'];
      checks.control=n.matches(tag) && (!n.hasAttribute('role') || n.getAttribute('role')===semantic);
      if(!['previous','next','page'].includes(role))checks.enabled=!disabled && !n.readOnly && n.tabIndex===0;
    }
    if(role in e.labels)checks.label=text===e.labels[role] &&
      ['::before','::after'].every(p=>['none','normal'].includes(getComputedStyle(n,p).content));
    if(role==='previous'||role==='next'){
      checks.boundary=disabled===(role==='previous'?e.page===1:e.page===pages) &&
        (disabled?n.matches(':disabled'):n.tabIndex===0);
    }
    if(role==='range'||role==='results'){
      const resultText=e.total?e.total+(e.total===1?' result':' results'):'No results';
      checks.text=text===(role==='range'?(e.total?start+1:0)+'–'+(start+e.ids.length)+' of '+e.total:resultText);
      checks.records=same(ids,e.ids) && rows.every(visible);
    }
    if(role==='current'){
      const value=[...n.childNodes].map(el=>el.tagName==='SELECT'?el.value:el.textContent).join(' ');
      checks.text=clean(value)===e.page+' of '+pages;
    }
    if(['page','size','filter','search'].includes(role))checks.value=n.value===String(e[role]);
    if(role==='filter')checks.options=same([...n.options||[]].map(o=>o.value),e.filterOptions) &&
        [...n.options||[]].every((o,i)=>!o.disabled && o.text===e.filterLabels[i]);
    if(role==='page'||role==='size'){
      const options=[...n.options||[]];
      checks.options=(role!=='page'||(disabled===(pages===1) && (disabled?n.disabled:n.tabIndex===0))) &&
        options.length===(role==='page'?pages:e.options.length) &&
        options.every((o,i)=>!o.disabled && o.value===String(role==='page'?i+1:e.options[i]) && clean(o.text)===o.value);
    }
    if(role==='sort'){
      const header=n.closest('th,[role=columnheader]');
      checks.direction=(header?header.getAttribute('aria-sort')===e.sort:component!=='table') &&
        (aria||linked).toLowerCase().includes(e.sort);
    }
    result[role]={count:1,bounds:[r.left+scrollX,r.top+scrollY,r.width,r.height],order:order.indexOf(n),
      visible:visible(n) && r.left>=0 && r.right<=innerWidth,
      fit:n.scrollWidth<=n.clientWidth+1 && n.scrollHeight<=n.clientHeight+1,
      style,checks};
  }
  return result;
}
""".replace("LIST_PROPERTIES", json.dumps(PROPERTIES))


def complete(data, role):
    if not isinstance(data, dict) or type(data.get("count")) is not int or data["count"]!=1:
        return False
    style, checks, box = (data.get(k) for k in ("style","checks","bounds"))
    return (isinstance(box,list) and len(box)==4
            and all(type(n) in (int,float) and abs(n)<1e8 and isfinite(n) for n in box)
            and type(data.get("order")) is int and data["order"]>=0
            and all(type(data.get(k)) is bool for k in ("fit","visible"))
            and isinstance(style,dict) and set(style)==set(PROPERTIES)
            and all(isinstance(v,str) and v.strip() for v in style.values())
            and isinstance(checks,dict) and set(checks)==set(tests(role))
            and all(type(v) is bool for v in checks.values()))


def grade(check, spec, observed, expected):
    ok = valid(spec)
    controls = spec["controls"] if ok else {}
    rows = []
    for role, category in TYPES.items():
        now = observed.get(role) if isinstance(observed,dict) else None
        ref = expected.get(role) if isinstance(expected,dict) else None
        row = dict(check=check, component=spec["component"] if ok else "unknown",
                   variant=spec["variant"] if ok else "unknown", type=category, role=role,
                   selector=controls.get(role), status="Unverified", behavior="Unverified",
                   differences=[], reasons=[], observed=now, expected=ref)
        rows.append(row)
        if not ok:
            row["reasons"].append("Invalid list approval.")
        elif role not in controls:
            row.update(status="Absent", behavior="Absent")
        elif isinstance(now,dict) and type(now.get("count")) is int and now["count"]>=0 and now["count"]!=1:
            row.update(status="Adjust", differences=["instances"], reasons=["Missing or duplicate required control."])
        elif not complete(now,role):
            row["reasons"].append("Incomplete list measurement.")
        else:
            failures = [k for k,v in now["checks"].items() if not v]
            row.update(behavior="Adjust" if failures else "Match", reasons=failures)
            if not complete(ref,role) or not ref["fit"] or not ref["visible"] or not all(ref["checks"].values()):
                row["reasons"].append("Missing or invalid approved control reference.")
                continue
            changed = [k for k in PROPERTIES if now["style"][k]!=ref["style"][k]]
            changed.extend(k for k in ("bounds","order","fit","visible") if now[k]!=ref[k])
            row.update(status="Adjust" if changed else "Match", differences=changed)
    return rows


def repairable(rows, checks):
    """Only existing CSS checks can explain presentation deltas. Never patch behavior."""
    for row in rows:
        if row["behavior"] == row["status"] == "Absent":
            continue
        if row["behavior"] != "Match" or row["status"] not in ("Match","Adjust"):
            return False
        for key in row["differences"]:
            if key not in PROPERTIES or not any(
                    c.get("selector")==row["selector"] and c.get("outcome")=="Adjust"
                    and key in c.get("differences",[])
                    and c["observed"].get(key)==row["observed"]["style"][key]
                    and c["expected"].get(key)==row["expected"]["style"][key] for c in checks):
                return False
    return True
