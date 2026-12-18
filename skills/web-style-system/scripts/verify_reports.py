"""Offline projections of the verification ledger. Never grant acceptance or start a fix."""
from html import escape

from verify_state import atomic, local, read_json, file_hash, require


import verify_lists
from verify_review import explain, owner_review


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
    button=check.get('button',{})
    facts=button.get('facts')
    geometry=['Button '+button['status']+' | Inside clearance L/R/T/B (px) '+
              ' / '.join(f'{v:.2f}' for v in facts['clear'])] if facts else []
    return [f'{check["id"]} | {check["outcome"]}',"Approved: "+values(check["expected"]),
            "Rendered: "+values(check["observed"]),check["reason"],*geometry]


def explanation(data,page):
    paths=data["impact"]["affected"][page["page"]]
    return " · ".join(" → ".join(chain) for chain in paths) or "Full review or uncertain dependencies"


def excluded(data):
    names=", ".join(data["impact"]["excluded"])
    return (names+" | No dependency path to this change.") if names else "None"


def plain(text):
    """External measurements and selectors are text, even inside a proposed fix."""
    return escape(" ".join(text.splitlines()),quote=False).replace("[","&#91;").replace("]","&#93;")


def markdown(folder,data):
    summary=data["summary"]
    lines=["# "+summary["outcome"],*owner_review(data),summary["nextAction"],
           "Trigger: "+data["trigger"],"Source: "+data["candidate"]["revision"],"UTC: "+data["time"],
           "Excluded: "+plain(excluded(data)),*map(plain,summary["coverageGaps"])]
    fixes=[]
    if data.get('governance'):
        lines.extend(['## Governance at review time',*map(plain,governance_notes(data))])
    for page in data["pages"]:
        lines.extend(["## "+page["page"],plain(context_line(page)),plain(explanation(data,page))])
        for check in page["checks"]:
            lines.extend([*map(plain,detail(page,check)),plain(declared(check))])
            for a in check.get('access',[]):
                lines.append(f"{a['criterion']} {a['severity']} · {a['check']} · {a['status']} · {a['observed']} · {a['action']}")
            for t in check.get('visual',{}).get('tiles',[]):
                lines.append(f"Scroll {t['offset']} · {t['changed']} changed pixels · {t['ignored']} ignored "
                             f"· [Differences]({t['diff']['path']}) · [Approved]({t['reference']['path']})")
            if check["outcome"]=="Adjust":
                fixes.extend([context_line(page),check["selector"],explanation(data,page),*detail(page,check)])
        for pair in page["comparisons"]:
            if pair["reference"] and pair.get("outcome") != "Adjust":
                lines.extend(["Approved reference | After this edit\n--- | ---\n"
                              f'![Approved reference]({pair["reference"]["path"]}) | '
                              f'![After this edit]({pair["current"]["path"]})'])
        if page["beforeReason"]:
            lines.append(page["beforeReason"])
        else:
            lines.append(f'![Before this edit]({page["before"]["path"]})')
        lines.extend(f'[Scroll capture {i+1}]({img["path"]})' for i,img in enumerate(page["images"]))
        lines.extend(map(plain,page["concerns"]))
        lines.extend(map(plain,verify_lists.notes(page)))
    lines.extend(["## Review", "PDF: "+summary["pdf"],"Accessibility: "+summary["accessibility"],
                  "Owner acceptance pending. No release permission."])
    if fixes:
        atomic(folder/"AI-FIX-PROMPT.md",("\n\n".join([
            "# Proposed corrections", "Check the current source digest against "+data["candidate"]["revision"]+".",
            "Approved version "+plain(data["standard"]["version"])+".",
            "Request separate approval before changing only these rules.",*map(plain,fixes),
            "Preserve other decisions. Recheck all affected pages with new evidence. Stop if differences persist."])).encode())
    atomic(folder/"PAGE-VERIFICATION.md",("\n\n".join(lines)+"\n").encode())


def governance_notes(data):
    for c in data['checks']:
        binding=c.get('binding')
        if binding:
            yield f"{c['id']} · {binding['version']} · decision {binding['decision']}"
        if c.get('highlight'):
            yield f"Difference image {c['highlight']['path']}"
    for e in data['governance']['exceptions']:
        yield f"{e['rule']} · {e['pages'][0]} · {e['status']} · expiry {e['expiry']}"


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
    if data.get('governance'):
        parts.extend(p(note,9,teal) for note in governance_notes(data))
    for page in data["pages"]:
        parts.append(KeepTogether([Spacer(1,7),p(page["page"],14,teal,True),p(context_line(page),9),
            p(explanation(data,page).replace("→",">"),10)]))
        for c in page["checks"]:
            title,expected,measured,reason,*geometry=detail(page,c)
            if c['outcome']=='Adjust':
                heading,note=explain(data,page,c)
                parts.append(KeepTogether([p(heading,11,amber,True),p(note,10)]))
            parts.append(KeepTogether([p(title,11,dark,True),p(expected+"    /    "+measured,10),p(declared(c),10,teal),p(reason,10),*[p(g,10) for g in geometry]]))
            for a in c.get('access',[]):
                parts.append(p(f"{a['criterion']} {a['severity']} / {a['check']} / {a['status']} / {a['observed']} / {a['action']}",9))
            for t in c.get('visual',{}).get('tiles',[]):
                parts.append(p(f"Scroll {t['offset']} / {t['changed']} changed pixels / {t['ignored']} ignored / {t['diff']['path']}",9))
        for note in verify_lists.notes(page):
            parts.append(p(note,9))
        for issue in page["concerns"]:
            parts.append(p(issue,10,amber))
    parts.append(KeepTogether([Spacer(1,8),p("Review record",13,dark,True),
                  p("PDF inspection and accessibility review pending. See the ledger for image hashes.",10),
                  p(data["candidate"]["revision"],9)]))

    class ReportImage(Image):
        def draw(self):
            # ReportLab can reuse a filename-backed PDF image without decoding
            # the full pixel buffer again for each occurrence in a table.
            self.canv.drawImage(self.filename,0,0,self.drawWidth,self.drawHeight,mask="auto")

    rasters={}
    def raster(img):
        # Share PDF resources only within this report. Validate every input,
        # including separately recorded copies of an approved reference.
        path=local(folder,img["path"],must_exist=True)
        checksum=file_hash(path)
        require(checksum==img["sha256"],"Report image changed.")
        source=rasters.setdefault(checksum,path)
        return ReportImage(str(source),width=247,height=485,kind="proportional")

    for page in data["pages"]:
        adjusted={c['id']:c for c in page['checks'] if c['outcome']=='Adjust'}
        for pair in page["comparisons"]:
            parts.extend([PageBreak(),p(pair["check"],18,dark,True),p(context_line(page),10)])
            if pair['check'] in adjusted:
                heading,note=explain(data,page,adjusted[pair['check']])
                parts.append(p(heading,11,amber,True))
                parts.append(p(note if len(note)<=300 else 'See the full findings for this comparison.',10))
            parts.extend([row([p("Approved reference",12,teal,True),p("After this edit",12,teal,True)],shaded=True),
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


FILTER="""
const form=document.querySelector('form'), fields=[...form.querySelectorAll('select')];
const items=[...document.querySelectorAll('article')];
function filter(){
  let visible=0;
  for(const row of items){
    row.hidden=row.dataset.outside==='yes' || fields.some(f=>f.value && row.dataset[f.name]!==f.value);
    if(!row.hidden) visible++;
  }
  document.querySelector('#count').textContent=visible+' of '+items.length+' findings shown';
}
form.addEventListener('change',filter);
form.addEventListener('reset',()=>setTimeout(filter,0));
filter();
"""


def review_notes(home,run):
    """Attach dated independent observations without modifying or authorizing the underlying result."""
    folder=local(home,"runs/"+run["runId"])
    counts={"tests":"Unknown","inspection":"Unknown","source":""}
    try:
        note=read_json(local(folder,"review.json",must_exist=True))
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


def dashboard(home,attempt=None):
    from verify_dashboard import render
    return render(home,attempt=attempt)

