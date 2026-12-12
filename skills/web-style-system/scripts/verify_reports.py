"""Offline projections of the verification ledger. Never grant acceptance or start a fix."""
from collections import Counter
from html import escape

from verify_state import atomic, load, local, read_json, file_hash, require


def values(obj):
    return ", ".join(f"{p} {v}" for p,v in obj.items()) if obj else "Unknown"


def declared(c):
    return "Source only: "+c["sourceHint"] if c.get("sourceHint") else ""


def context_line(page):
    ctx=page["context"]
    return " / ".join(map(str,[page["route"],ctx["role"],ctx["state"],ctx["fixture"],ctx["theme"],
        ctx["engine"],page.get("engineVersion","version unknown"),
        f'{ctx["viewport"]["width"]} x {ctx["viewport"]["height"]}',
        f'zoom {ctx["zoom"]}, scale {ctx["scale"]}, scroll {ctx["scroll"]["x"]}, {ctx["scroll"]["y"]}']))


def detail(page,check):
    return [f'{check["id"]} | {check["outcome"]}',"Approved: "+values(check["expected"]),
            "Rendered: "+values(check["observed"]),check["reason"]]


def explanation(data,page):
    paths=data["impact"]["affected"][page["page"]]
    return " · ".join(" → ".join(chain) for chain in paths) or "Full review or uncertain dependencies"


def excluded(data):
    names=", ".join(data["impact"]["excluded"])
    return (names+" | No dependency path to this change.") if names else "None"


def markdown(folder,data):
    summary=data["summary"]
    lines=["# "+summary["outcome"],summary["nextAction"],
           "Trigger: "+data["trigger"],"Source: "+data["candidate"]["revision"],"UTC: "+data["time"],
           "Excluded: "+excluded(data),*summary["coverageGaps"]]
    fixes=[]
    for page in data["pages"]:
        lines.extend(["## "+page["page"],context_line(page),explanation(data,page)])
        for check in page["checks"]:
            lines.extend([*detail(page,check),declared(check)])
            if check["outcome"]=="Adjust":
                fixes.extend([context_line(page),check["selector"],explanation(data,page),*detail(page,check)])
        for pair in page["comparisons"]:
            if pair["reference"]:
                lines.extend(["Approved reference | After this edit\n--- | ---\n"
                              f'![Approved reference]({pair["reference"]["path"]}) | '
                              f'![After this edit]({pair["current"]["path"]})'])
        if page["beforeReason"]:
            lines.append(page["beforeReason"])
        else:
            lines.append(f'![Before this edit]({page["before"]["path"]})')
        lines.extend(f'[Scroll capture {i+1}]({img["path"]})' for i,img in enumerate(page["images"]))
        lines.extend(page["concerns"])
    lines.extend(["## Review", "PDF: "+summary["pdf"],"Accessibility: "+summary["accessibility"],
                  "Owner acceptance pending. No release permission."])
    if fixes:
        atomic(folder/"AI-FIX-PROMPT.md",("\n\n".join([
            "# Proposed corrections", "Check the current source digest against "+data["candidate"]["revision"]+".",
            "Approved version "+data["standard"]["version"]+".",
            "Request separate approval before changing only these rules.",*fixes,
            "Preserve other decisions. Recheck all affected pages with new evidence. Stop if differences persist."])).encode())
    atomic(folder/"PAGE-VERIFICATION.md",("\n\n".join(lines)+"\n").encode())


def pdf(folder,data):
    from io import BytesIO
    from pathlib import Path
    import reportlab
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,PageBreak,KeepTogether
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.colors import HexColor
    fonts=Path(reportlab.__file__).parent/"fonts"
    pdfmetrics.registerFont(TTFont("VerifyRegular",str(fonts/"Vera.ttf")))
    pdfmetrics.registerFont(TTFont("VerifyBold",str(fonts/"VeraBd.ttf")))
    out=BytesIO()
    doc=SimpleDocTemplate(out,pagesize=(612,792),leftMargin=36,rightMargin=36,topMargin=58,bottomMargin=55,
                          title="Page verification",author="Web Style System",initialFontName="VerifyRegular")
    dark="#112e40"
    teal="#006354"
    amber="#893a13"
    summary=data["summary"]
    def p(value,size=11,color=dark,bold=False):
        return Paragraph(escape(str(value)),ParagraphStyle("copy",fontName="VerifyBold" if bold else "VerifyRegular",
                         fontSize=size,leading=size*1.22,spaceAfter=3,textColor=HexColor(color),splitLongWords=True))
    def frame(canvas,doc):
        canvas.setFont("VerifyBold",10)
        canvas.setFillColor(HexColor(teal))
        canvas.drawString(42,755,"WEB STYLE SYSTEM    /    PAGE VERIFICATION"+("    /    TRAINING" if data["fictional"] else ""))
        canvas.setStrokeColor(HexColor("#b4c9ce"))
        canvas.line(42,744,570,744)
        canvas.line(42,46,570,46)
        canvas.setFont("VerifyRegular",9)
        canvas.setFillColor(HexColor(dark))
        canvas.drawString(42,29,"Owner acceptance pending    /    No release permission")
        canvas.drawRightString(570,29,"Page "+str(doc.page))
    def row(cells,shaded=False):
        style=[("FONTNAME",(0,0),(-1,-1),"VerifyRegular"),("VALIGN",(0,0),(-1,-1),"TOP")]
        if shaded:
            style.extend([("BACKGROUND",(0,0),(-1,-1),HexColor("#e9f4f1")),
                          ("LEFTPADDING",(0,0),(-1,-1),10),("TOPPADDING",(0,0),(-1,-1),9),
                          ("BOTTOMPADDING",(0,0),(-1,-1),7)])
        return Table([cells],colWidths=[528/len(cells)]*len(cells),style=TableStyle(style))
    parts=[p(summary["outcome"],24,dark,True),p(summary["nextAction"],12),Spacer(1,9),
           row([p(f"{num}   {label}",12,teal if label=="Match" else amber,True)
                for label,num in summary["counts"].items()],shaded=True),Spacer(1,14),
           p("Change and scope",15,dark,True),
           p(data["trigger"]+"   /   "+data["time"]+"   /   "+data["candidate"]["branch"],10,teal)]
    for name,kind in data["impact"]["changes"].items():
        parts.append(p(kind+"  "+name))
    parts.extend([p("Excluded: "+excluded(data)),*[p(gap,10,amber) for gap in summary["coverageGaps"]]])
    for page in data["pages"]:
        parts.append(KeepTogether([Spacer(1,7),p(page["page"],14,teal,True),p(context_line(page),9),
            p(explanation(data,page).replace("→",">"),10)]))
        for c in page["checks"]:
            title,expected,measured,reason=detail(page,c)
            parts.append(KeepTogether([p(title,11,dark,True),p(expected+"    /    "+measured,10),p(declared(c),10,teal),p(reason,10)]))
        for issue in page["concerns"]:
            parts.append(p(issue,10,amber))
    parts.append(KeepTogether([Spacer(1,8),p("Review record",13,dark,True),
                  p("PDF inspection and accessibility review pending. See the ledger for image hashes.",10),
                  p(data["candidate"]["revision"],9)]))
    def raster(img):
        return Image(str(folder/img["path"]),width=247,height=485,kind="proportional")
    for page in data["pages"]:
        for pair in page["comparisons"]:
            parts.extend([PageBreak(),p(pair["check"],18,dark,True),p(context_line(page),10),
                          row([p("Approved reference",12,teal,True),p("After this edit",12,teal,True)],shaded=True),
                          row([raster(pair["reference"]) if pair["reference"] else p("Approved image unavailable."),
                               raster(pair["current"])])])
            if page["beforeReason"]:
                parts.append(p(page["beforeReason"],10))
        if page.get("before"):
            parts.extend([PageBreak(),p("Before this edit   /   "+page["page"],18,dark,True),
                          p("Earlier capture only. The approval remains separate."),raster(page["before"])])
    doc.build(parts,onFirstPage=frame,onLaterPages=frame)
    atomic(folder/"PAGE-VERIFICATION.pdf",out.getvalue())


def reports(folder,data):
    try:
        pdf(folder,data)
        data["summary"]["pdf"]="generated, inspection pending"
    except Exception:
        data["summary"]["pdf"]="unavailable, check documentation packages and report inputs"
    markdown(folder,data)


CSS="""
*{box-sizing:border-box} body{margin:0;background:#f2f5f5;color:#122d3d;font:1rem/1.52 system-ui,sans-serif;overflow-wrap:anywhere}
main,header>div{width:min(100% - 2rem,72rem);margin:auto} header{background:#112e40;color:white;padding:1.5rem 0 2rem}
.eyebrow{font-size:.79rem;letter-spacing:.1em;font-weight:750;text-transform:uppercase;color:#a1eddb}
h1{font-size:clamp(1.65rem,4vw,2.6rem);line-height:1.2;margin:.6rem 0}h2{margin:1.6rem 0 .65rem;font-size:1.3rem}
h3,p{margin:.4rem 0}a{color:#005e54;text-underline-offset:3px;font-weight:650}header a{color:white}
.grid,form{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr));gap:.8rem}
.grid>div,article{background:white;padding:1rem;border-radius:.55rem;border:1px solid #cad8da}
.grid b{display:block;font-size:1.38rem;line-height:1.25;margin-top:.3rem;color:#00584f}
article{margin:.7rem 0}article strong{color:#8b3908}article[data-status=Match] strong{color:#00614d}
small,.meta{color:#415f69;font-size:.9rem}label{font-weight:650}select,button{display:block;width:100%;max-width:100%;font:inherit;min-height:44px;padding:.4rem;color:inherit;border-radius:.35rem;border:1px solid #758990;background:white}
button{background:#005d54;color:white;font-weight:650;align-self:end;cursor:pointer}
:focus-visible{outline:3px solid #d34a00;outline-offset:3px;box-shadow:0 0 0 3px white}
nav{display:flex;gap:.4rem 1rem;flex-wrap:wrap;margin:.7rem 0}nav a{padding:.35rem 0}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.7rem}
img{display:block;box-sizing:content-box;width:calc(100% - 2px);height:auto;margin:.5rem 0;border:1px solid #cad8da}footer{padding:1rem 0 3rem}
[hidden]{display:none!important}@media(max-width:32rem){.grid{grid-template-columns:1fr 1fr;gap:.45rem}.grid>div{padding:.65rem}.grid b{font-size:1.1rem}}
"""
FILTER="""
const form=document.querySelector('form'), fields=[...form.querySelectorAll('select')];
const items=[...document.querySelectorAll('article')];
function filter(){
  let visible=0;
  for(const row of items){
    row.hidden=fields.some(f=>f.value && row.dataset[f.name]!==f.value);
    if(!row.hidden) visible++;
  }
  document.querySelector('#count').textContent=visible+' of '+items.length+' findings shown';
}
form.addEventListener('change',filter);
form.addEventListener('reset',()=>setTimeout(filter,0));
filter();
"""


def history(home):
    from verify import receipt
    rows=[]
    for entry in local(home,"edits").glob("*.json"):
        try:
            edit=load(entry)
            assert_fields=(edit["id"]==entry.stem and isinstance(edit["affected"],dict) and edit["time"])
            if not assert_fields:
                raise ValueError()
        except (ValueError,KeyError,TypeError,OSError):
            edit=dict(id=entry.stem,eligible=True,time="Unknown",affected={},trigger="unknown",changes={})
        try:
            result=receipt(home,load(local(home,"results/"+entry.name)))
            if result and (result["editId"]!=edit["id"] or result["candidate"]["revision"]!=edit["source"]):
                result=None
        except (ValueError,KeyError,TypeError,OSError):
            result=None
        rows.append((edit,result))
    return sorted(rows,key=lambda item:item[0]["time"],reverse=True)


def review_notes(home,run):
    """Attach dated independent observations without modifying or authorizing the underlying result."""
    folder=local(home,"runs/"+run["runId"])
    counts={"tests":"Unknown","inspection":"Unknown","source":""}
    try:
        note=read_json(local(folder,"review.json"))
        require(note["runId"]==run["runId"] and note["ledgerSha256"]==file_hash(folder/"page-verification.json"),
                "Wrong review revision.")
        from datetime import datetime
        stamp=datetime.fromisoformat(note["updated"])
        require(stamp.tzinfo is not None,"Include the review time zone.")
        counts["source"]="Independent review · "+stamp.isoformat()
    except (ValueError,OSError,KeyError,TypeError):
        return counts
    try:
        test=note["tests"]
        passed,total,skipped=(test[k] for k in ("passed","total","skipped"))
        require(all(type(n) is int and n>=0 for n in (passed,total,skipped))
                and passed+skipped<=total and total>0,"Invalid test totals.")
        source=local(folder,test["source"])
        require(source.parent==folder and source.suffix in {".txt",".json",".log"}
                and file_hash(source)==test["sha256"],"Test evidence changed.")
        counts.update(tests=f"{passed} / {total} · {skipped} skipped",
                      source=counts["source"]+" · "+source.name)
    except (ValueError,OSError,KeyError,TypeError):
        pass
    try:
        from pypdf import PdfReader
        path=local(folder,"PAGE-VERIFICATION.pdf")
        require(note["pdfSha256"]==file_hash(path),"PDF changed.")
        total=len(PdfReader(str(path)).pages)
        inspected=note["inspected"]
        require(isinstance(inspected,list) and len(set(inspected))==len(inspected)
                and all(type(n) is int and 1<=n<=total for n in inspected),"Invalid page numbers.")
        counts["inspection"]=f"{len(inspected)} / {total}"
    except Exception:
        pass
    return counts


def dashboard(home):
    from verify_hooks import now
    rows=history(home)
    eligible=[r for e,r in rows if e["eligible"]]
    n=len(eligible)
    missed=eligible.count(None)
    automatic=sum(1 for r in eligible if r and r["trigger"] in ("PostToolUse","Stop","watch"))
    def ratio(num,den):
        return f"{num} / {den}" if den else "Unknown"
    def esc(x):
        return escape(str(x),quote=True)
    def tiles(data):
        return '<div class="grid">'+''.join(f'<div>{esc(label)}<b>{esc(value)}</b></div>'
            for label,value in data)+'</div>'
    def links(run):
        directory="runs/"+run["runId"]+"/"
        files=[("PDF","PAGE-VERIFICATION.pdf"),("Report","PAGE-VERIFICATION.md"),
               ("Evidence","page-verification.json"),("Correction prompt","AI-FIX-PROMPT.md")]
        return '<nav aria-label="Evidence">'+''.join(f'<a href="{esc(directory+name)}">{label}</a>'
            for label,name in files if local(home,directory+name).is_file())+'</nav>'
    latest,last=rows[0] if rows else ({},None)
    summary=last["summary"] if last else {}
    headline=summary.get("outcome","Check missing or pending" if rows else "No changes recorded")
    action=summary.get("nextAction","Check the trigger and run a review. No result is available.")
    names=', '.join(latest.get("affected",{})) or "Scope unknown"
    chunks=['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
            '<meta name="referrer" content="no-referrer"><title>Page verification | Web Style System</title>',
            '<style>'+CSS+'</style></head><body><header><div><div class="eyebrow">Web Style System &nbsp; / &nbsp; Local verification</div>',
            f'<h1>{esc(headline)}</h1><p>{esc(", ".join(latest.get("changes",{})) or "Review")} &nbsp; · &nbsp; {esc(latest.get("trigger","Unknown"))}</p>',
            f'<p><b>Affected</b> &nbsp; {esc(names)}</p><p>{esc(action)}</p>',links(last) if last else "",
            '</div></header><main><h2>Did every edit get a result?</h2>',
            f'<p class="meta">All observed edit iterations · Edit journal and validated receipts · Updated {esc(now())}</p>',
            tiles([("Eligible edits",n),("Recorded",ratio(n-missed,n)),("Missed or pending",ratio(missed,n)),
                   ("Automatic",ratio(automatic,n)+(" · "+str(round(100*automatic/n))+"%" if n else ""))]),
            '<p class="meta">Edits that no monitor observed are unknown. A missing receipt cannot pass.</p>']
    seen=Counter()
    fields={"page":set(),"component":set(),"status":set(),"run":set()}
    cards=[]
    full=None
    latest_states={}
    for edit,run in rows:
        if run and run["full"] and full is None:
            full=run["summary"]["elapsedMs"]
        for page in (run["pages"] if run else ({"page":k} for k in edit["affected"] or ["Unknown"])):
            for check in page.get("checks",[dict(outcome="Missing",id="Pending",reason="Reconcile this edit.")]):
                cid=check["id"]
                if check["outcome"]=="Adjust":
                    seen[cid]+=1
                latest_states.setdefault(cid,check["outcome"])
                options=dict(page=page["page"],component=check.get("ruleId") or "Unresolved",status=check["outcome"],
                             run=run["runId"] if run else edit["id"])
                attrs=" ".join('data-'+k+'="'+esc(v)+'"' for k,v in options.items())
                for k,v in options.items():
                    fields[k].add(v)
                cards.extend([f'<article {attrs}><strong>{esc(options["status"])}</strong>',
                              f'<h3>{esc(options["page"])} · {esc(options["component"])}</h3>',
                              f'<small>{esc(edit["time"])} · {esc(options["run"][:10])}</small>'])
                if run:
                    cards.extend([f'<p>{esc(explanation(run,page))}</p>',
                        f'<p>Approved · {esc(values(check["expected"]))}<br>Rendered · {esc(values(check["observed"]))}</p>'])
                    if declared(check):
                        cards.append("<p>"+esc(declared(check))+"</p>")
                    for pair in page["comparisons"]:
                        if pair["check"]!=cid:
                            continue
                        # Reserve the capture's space before a lazy image loads during keyboard navigation.
                        viewport=page["context"]["viewport"]
                        image_ratio=f'{int(viewport["width"])} / {int(viewport["height"])}'
                        cards.append('<div class="pair">')
                        for name,title in (("reference","Approved reference"),("current","After this edit")):
                            image=pair[name]
                            src=esc('runs/'+run['runId']+'/'+image['path']) if image else ""
                            cards.append(f'<div>{title}'+(f'<a href="{src}"><img width="280" loading="lazy" style="aspect-ratio:auto {image_ratio}" src="{src}" alt="{title}"></a>' if image else '<p>Unavailable</p>')+'</div>')
                        cards.append('</div>')
                    if page.get("before"):
                        src=esc("runs/"+run["runId"]+"/"+page["before"]["path"])
                        cards.append(f'<a href="{src}">Before this edit</a>')
                cards.extend(['<p>'+esc(check["reason"])+'</p>',links(run) if run else "",'</article>'])
    if last:
        notes=review_notes(home,last)
        counts=summary["counts"]
        total=sum(counts.values())
        size=len(last["pages"])
        elapsed=summary["elapsedMs"]
        changed=last["impact"]["excluded"]
        try:
            repeat=load(home/"repeat.json")
            if repeat["runId"]!=last["runId"]:
                repeat={}
        except (ValueError,OSError,KeyError):
            repeat={}
        unresolved=sum(c["approval"]=="unresolved" for c in last["checks"])
        chunks.extend(['<h2>Latest review</h2>',f'<p class="meta">Verification ledger · {esc(last["time"])} · {esc(last["runId"][:10])}</p>',
            tiles([("Affected consumers",ratio(size,size+len(changed))),("Fresh checks",ratio(total,total)),
                   ("Reused checks",ratio(0,total)),("Unresolved approvals",ratio(unresolved,total)),
                   ("Last unchanged repeat",str(repeat["elapsedMs"])+" ms" if repeat else "Unknown"),
                   ("Repeat cache reuse",ratio(repeat.get("checks",0),total) if repeat else "Unknown"),*((k,ratio(v,total)) for k,v in counts.items()),
                   ("Elapsed",str(elapsed)+" ms"),("Latest full review",str(full)+" ms" if full is not None else "Unknown"),
                   ("Tests passed",notes["tests"]),("PDF pages inspected",notes["inspection"]),
                   ("Owner acceptance",summary["ownerAcceptance"]),("Tokens / cost","Unknown")]),
            '<p class="meta">'+esc(notes["source"])+'</p>',
            '<p>Excluded · '+esc(excluded(last))+'</p>',*('<p>'+esc(s)+'</p>' for s in summary['coverageGaps'])])
    chunks.extend(['<h2>Findings</h2>',f'<p class="meta">Latest record per check · {ratio(sum(x!="Match" for x in latest_states.values()),len(latest_states))} open · {sum(n>1 for n in seen.values())} recurring adjustments across all runs</p>',
        '<form aria-label="Filter findings">'])
    for key,options in fields.items():
        chunks.append(f'<label>{key.title()}<select name="{key}"><option value="">All</option>'+
                      "".join(f'<option value="{esc(v)}">{esc(v[:10] if key=="run" else v)}</option>' for v in sorted(options))+'</select></label>')
    chunks.extend(['<button type="reset">Clear filters</button></form><p id="count" role="status"></p>',
                   *cards,'<footer>Local evidence only. Visual acceptance and release require separate decisions.</footer>',
                   '</main><script>'+FILTER+'</script></body></html>'])
    atomic(local(home,"dashboard.html"),"\n".join(chunks).encode())
    return dict(path="dashboard.html",eligible=n,missed=missed,automatic=automatic)

