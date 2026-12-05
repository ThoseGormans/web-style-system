#!/usr/bin/env python3
"""Render a validated offline Part 2 PAGE-AUDIT.pdf (or truthful prepared run brief).

Usage: python render-page-audit-pdf.py page-audit.json --out PAGE-AUDIT.pdf
Requires Node.js 22+ for the sibling validator, ReportLab and Pillow. No browser,
network access or application mutation occurs. Existing PDFs are not replaced.
"""
from __future__ import annotations
import argparse
from io import BytesIO
from math import isfinite
import json
from pathlib import Path
import shutil
import subprocess
import sys
from xml.sax.saxutils import escape

from PIL import Image as PillowImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, LongTable, TableStyle, PageBreak, Image, KeepTogether
from worksheet_io import file_hash, write_json
from worksheet_evidence import audit_capture_check


def local_file(root: Path, value: str) -> Path:
    if not isinstance(value, str) or not value or any(c in value for c in "\\:%?#\x00") or value.startswith("/") or any(p in ("", ".", "..") for p in value.split("/")):
        raise ValueError("Evidence must use a safe local relative path.")
    result=(root/value).resolve()
    if not result.is_relative_to(root.resolve()) or not result.is_file():
        raise ValueError("Missing or outside evidence: "+value)
    return result


def register_fonts():
    pairs=[(Path("C:/Windows/Fonts/arial.ttf"),Path("C:/Windows/Fonts/arialbd.ttf")),(Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))]
    for regular,bold in pairs:
        if regular.is_file() and bold.is_file():
            pdfmetrics.registerFont(TTFont("AuditReading",str(regular)))
            pdfmetrics.registerFont(TTFont("AuditReadingBold",str(bold)))
            return "AuditReading","AuditReadingBold",True
    return "Helvetica","Helvetica-Bold",False


def embedded_evidence(path, max_width, max_height, *, common_box=False):
    with PillowImage.open(path) as source:
        source.load()
        image_data = BytesIO()
        source.convert("RGB").save(image_data, format="PNG")
        width, height = source.size
    ratio = min(max_width / width, max_height / height)
    if not common_box:
        ratio = min(ratio, 1.5)
    image_data.seek(0)
    return Image(image_data, width=width * ratio, height=height * ratio)


def paired_figures(data, finding, pair, root, max_width, max_height):
    """Use one physical scale per capture coordinate unit, including different raster resolutions."""
    context = pair.get("context", {})
    audit_capture_check(data, finding, pair, root)
    bounds = context.get("imageCssBounds", context["viewport"])
    width, height = bounds["width"], bounds["height"]
    if any(type(v) not in (int, float) or not isfinite(v) or v <= 0 for v in (width, height)):
        raise ValueError("Use the measured capture dimensions for the comparison.")
    scale = min(max_width / width, max_height / height)
    pictures = []
    for side in ("reference", "current"):
        path = local_file(root, pair[side])
        with PillowImage.open(path) as capture:
            if abs(capture.width * height - capture.height * width) > width + height:
                raise ValueError("Image and caption geometry disagree. Record the measured crop or a comparison gap.")
        pictures.append(embedded_evidence(path, width * scale, height * scale, common_box=True))
    return pictures


def render_pdf(data: dict, root: Path, page_size="a4") -> tuple[bytes,dict]:
    normal,bold,embedded=register_fonts()
    size={"a4":A4,"letter":letter}[page_size]
    width,height=size; margin=40; available=width-2*margin
    styles=getSampleStyleSheet()
    for name in ("Normal","BodyText","Heading1","Heading2","Heading3","Title"):
        styles[name].fontName=bold if name in ("Heading1","Heading2","Heading3","Title") else normal
    styles["BodyText"].fontSize=11;styles["BodyText"].leading=15
    styles["Title"].fontSize=24;styles["Title"].leading=29
    styles["Heading1"].fontSize=19;styles["Heading1"].leading=24
    styles["Heading2"].fontSize=15;styles["Heading2"].leading=19
    styles["Heading3"].fontSize=12;styles["Heading3"].leading=16
    cell=ParagraphStyle("AuditCell",fontName=normal,fontSize=9.5,leading=12,textColor=colors.HexColor("#17253c"))
    cell_bold=ParagraphStyle("AuditCellBold",parent=cell,fontName=bold)
    caption=ParagraphStyle("AuditCaption",parent=styles["BodyText"],fontSize=9,leading=12,textColor=colors.HexColor("#526078"))
    banner=ParagraphStyle("AuditBanner",parent=styles["BodyText"],fontName=bold,fontSize=12,leading=16,backColor=colors.HexColor("#fff1c9"),borderPadding=10,spaceAfter=16)
    P=lambda text,style="BodyText":Paragraph(escape(str(text)),styles[style])
    C=lambda text,head=False:Paragraph(escape(str(text)),cell_bold if head else cell)
    story=[];brief=data["run"]["kind"]=="run-brief"
    result_banner="RUN BRIEF - NOT EXECUTED" if brief else "AUDIT RESULTS - RECORDED SCOPE COMPLETE" if data["run"]["status"]=="complete" else "AUDIT RESULTS - COVERAGE GAPS REMAIN"
    checks=[c for p in data["pages"] for c in p["checks"]]
    summary={"discoveredPages":len(data["pages"]),"sourceFamilySeeds":sum(p["route"].startswith("source-family:") for p in data["pages"]),"runtimePageEntries":sum(not p["route"].startswith("source-family:") for p in data["pages"]),"reviewedPages":sum(p["disposition"] in ("reviewed-no-change","reviewed-findings") for p in data["pages"]),"reviewedChecks":sum(c["disposition"]=="reviewed" for c in checks),"findings":len(data["findings"]),"discoveryComplete":data["scope"]["discoveryComplete"]}
    story.extend([Paragraph(escape(result_banner),banner),P(data["run"]["title"],"Title"),P(data["project"]["name"]+" | "+data["project"]["url"]),P("Run: "+data["run"]["id"]+" | "+data["run"]["createdAt"]+" | "+data["run"]["status"]),P("Governing style: "+data["style"]["version"]+" ("+data["style"]["status"]+")"),P("Style record: "+data["style"]["path"]),Spacer(1,12)])
    story.append(P("This is the prepared process and scope ledger. No application inspection or findings are claimed. Zero recorded findings means the audit has not collected findings; it is not a clean-site result." if brief else "These results apply only to the pages, roles, states, viewports and evidence recorded below. Findings and completion do not grant owner acceptance or permission to edit application code."))
    story.append(P("The PDF embeds its local evidence images and reading fonts when available. Physical page dimensions are separate from application CSS viewport measurements. It can be opened offline and zoomed on an iPhone."))
    story.append(P("Application edits, branch creation, commits, pushes, Actions and deployment require their separate authorization."))
    story.append(P("Coverage summary","Heading1"))
    for label,value in [("Discovered ledger entries",summary["discoveredPages"]),("Source-family seeds (not runtime inspections)",summary["sourceFamilySeeds"]),("Runtime route/screen entries",summary["runtimePageEntries"]),("Reviewed pages",summary["reviewedPages"]),("Reviewed checks",summary["reviewedChecks"]),("Recorded findings",summary["findings"]),("Discovery settled","yes" if summary["discoveryComplete"] else "no")]:story.append(P(label+": "+str(value)))
    if "inventoryReconciliation" in data:
        total_checks = sum(len(p["roles"]) * len(p["expectedStates"]) * len(data["scope"]["viewports"]) for p in data["pages"])
        story.append(P(f"Local checks reviewed: {summary['reviewedChecks']} of {total_checks} expected."))
        links = data["inventoryReconciliation"]
        story.append(P(f"Inherited conditions mapped to current checks: {sum(bool(row['checkIds']) for row in links)} of {len(links)}. A mapping identifies a check to inspect."))
        for link in links:
            if link.get("reason"):
                story.append(P(link["id"] + " · " + link["reason"]))
    story.append(PageBreak())
    story.append(P("Initial review and full-page audit process","Heading1"))
    if data.get("notes"):
        for index,note in enumerate(data["notes"],1):story.extend([P(str(index)+". "+note),Spacer(1,6)])
    else:story.append(P("Read the selected style standard, discover the full scope, inspect rendered objects and states read-only, reconcile coverage, then publish this record and its AI handoff."))
    story.append(P("Governing rules","Heading1"))
    for r in data["style"]["rules"]:
        story.append(P(r["id"]+" - "+r["description"],"Heading3"))
        if r.get("expected"):story.append(P(json.dumps(r["expected"],ensure_ascii=False)))
    story.append(P("Discovery and scope","Heading1"))
    story.append(P("Allowed origins: "+", ".join(data["scope"]["allowedOrigins"])))
    story.append(P("Roles: "+", ".join(data["scope"]["roles"])))
    story.append(P("Viewports: "+", ".join(str(v["width"])+" x "+str(v["height"])+" CSS px" for v in data["scope"]["viewports"])))
    for s in data["scope"]["discoverySources"]:story.append(P(s["kind"]+" / "+s["status"]+": "+s["detail"]))
    story.append(PageBreak())
    story.append(P("Every discovered page disposition","Heading1"))
    story.append(P("A source-discovered page is not a rendered inspection. States and roles below are explicit planned or inspected scope. Repeated components may share one finding, but all consumers remain mapped."))
    rows=[[C(v,True) for v in ["Page / route or source key","Status / reason","Expected states / roles"]]]
    for p in data["pages"]:rows.append([C(p["id"]+" - "+p["name"]+"\n"+p["route"]),C(p["disposition"]+("\n"+p["reason"] if p.get("reason") else "")),C("States: "+", ".join(p["expectedStates"])+"\nRoles: "+", ".join(p["roles"]))])
    if len(rows)==1:story.append(P("No pages are recorded yet. Discovery remains open."))
    else:
        table=LongTable(rows,colWidths=[available*.35,available*.3,available*.35],repeatRows=1,hAlign="LEFT")
        table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#eaf0f7")),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#ccd5e1")),("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]));story.append(table)
    if not brief:
        story.append(PageBreak());story.append(P("Recorded checks and evidence","Heading1"))
        for p in data["pages"]:
            story.append(P(p["id"]+" - "+p["name"],"Heading2"))
            story.append(P("Discovery: "+p["discoveryEvidence"]))
            for c in p["checks"]:
                story.append(P(c["id"]+" | "+c["role"]+" / "+c["state"]+" | "+str(c["viewport"]["width"])+" x "+str(c["viewport"]["height"]),"Heading3"))
                story.append(P(c["disposition"]+(" - "+c["reason"] if c.get("reason") else "")))
                for group in ("text","controls","scroll"):
                    cov=c["coverage"][group];counts="counts not enumerated" if cov["status"]=="not-inspected" and cov["discovered"]==0 else str(cov["inspected"])+"/"+str(cov["discovered"]);story.append(P(group+": "+cov["status"]+" "+counts+( " - "+cov["reason"] if cov.get("reason") else "")))
                story.append(P("Findings: "+(", ".join(c["findingIds"]) or "none recorded")))
                for e in c["evidence"]:story.append(Paragraph(escape(e["note"]+(" | "+e["path"] if e.get("path") else "")),caption))
    story.append(PageBreak());story.append(P("Findings and recommended adjustments","Heading1"))
    story.append(P("Recommendation approval defaults to pending. Confirmed evidence means the current appearance was observed; it does not mean the issue was repaired. This read-only audit does not implement or verify fixes."))
    if not data["findings"]:story.append(P("No findings have been collected. Execute the audit before reaching conclusions." if brief else "No findings are recorded. Interpret this only alongside the coverage ledger and uninspected or blocked states."))
    decisions = data.get("decisionHistory", {})
    if isinstance(decisions, dict) and decisions.get("items"):
        story.append(P("Choices reviewed with the owner", "Heading2"))
        for decision in decisions["items"]:
            story.append(P(f"{decision['id']} · {decision['choice']} · {', '.join(decision['members'])}"))
            if decision.get("terms"):
                story.append(P(decision["terms"]))
            if decision.get("scope"):
                story.append(P("Applies to " + decision["scope"]))
    images=0
    for f in data["findings"]:
        story.append(P(f["id"]+" - "+f["object"],"Heading2"))
        for line in [f["priority"]+" | "+f["kind"]+" | "+f["classification"]+" | rule "+f["ruleId"],"Pages: "+", ".join(f["pageIds"]),"Checks: "+", ".join(f["checkIds"]),"Selector: "+f["selector"],"Current ("+f["current"]["provenance"]+"): "+f["current"]["summary"],"Expected: "+f["expected"]["summary"],"Recommendation: "+f["recommendation"]]:story.append(P(line))
        story.append(P("Recommendation approval: "+f.get("recommendationStatus","pending")+". Implementation/fix verification: not performed by this audit."))
        for group in ("current","expected"):
            if f[group].get("styles"):story.append(P(group+" values: "+json.dumps(f[group]["styles"],ensure_ascii=False)))
        if f.get("sharedComponent"):story.append(P("Shared component: "+f["sharedComponent"]))
        comparison = f.get("comparison", {})
        paired = set()
        if comparison.get("gap"):
            story.append(P("Comparison unavailable · " + comparison["gap"]))
        elif comparison.get("reference") and comparison.get("current"):
            paths = [comparison["reference"], comparison["current"]]
            pictures = paired_figures(data, f, comparison, root, available/2 - 14, height*.52)
            context = comparison["context"]
            unit = "pt" if context.get("coordinateUnits") == "pdf-pt" else "CSS px"
            label = "Fictional illustration" if context.get("origin") == "fictional-render" else "Current local render"
            ref_label = "Approved fictional specimen" if context.get("origin") == "fictional-render" else "Approved reference"
            view = context["viewport"]
            scroll = context["scroll"]
            caption_text = (f"{context['page']} · {context['state']} · {context['role']} · {context['fixture']} · "
                            f"{context['engine']} · {view['width']} × {view['height']} {unit} · "
                            f"scroll {scroll['x']}, {scroll['y']}")
            if "imageCssBounds" in context:
                box = context["imageCssBounds"]
                caption_text += f" · capture {box['width']} × {box['height']} {unit} at {box['x']}, {box['y']}"
            pair_table = LongTable([[C(ref_label, True), C(label, True)], pictures],
                                   colWidths=[available/2, available/2], hAlign="LEFT")
            pair_table.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "TOP")]))
            story.append(KeepTogether([Paragraph(escape(caption_text), caption), pair_table]))
            if comparison.get("differences"):
                story.append(P(comparison["differences"]))
            images += 2
            paired.update(paths)
        for e in f["evidence"]:
            story.append(Paragraph(escape(e["note"]+(" | "+e["path"] if e.get("path") else "")),caption))
            if e.get("path") and e["path"] not in paired and Path(e["path"]).suffix.lower() in (".png",".jpg",".jpeg",".webp"):
                story.append(embedded_evidence(local_file(root,e["path"]), available, height-150));images+=1
        story.append(Spacer(1,12))
    story.append(P("AI handoff and next steps","Heading1"))
    story.append(P("Read AI-HANDOFF.md together with page-audit.json and this PDF. Existing CODEX-HANDOFF.md files remain valid legacy aliases. A run brief launches read-only inspection; an audit-result handoff prepares a later implementation plan. Neither grants application-change or release permission."))
    for n in data.get("nextSteps",[]):story.append(P(n))
    buffer=BytesIO();doc=SimpleDocTemplate(buffer,pagesize=size,leftMargin=margin,rightMargin=margin,topMargin=42,bottomMargin=40,title=data["run"]["title"],author="Web Style System")
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor("#ccd5e1"));canvas.line(margin,31,width-margin,31);canvas.setFont(normal,8);canvas.setFillColor(colors.HexColor("#526078"));canvas.drawString(margin,19,"Web Style System | "+data["run"]["status"]+" | "+("prepared, not executed" if brief else "acceptance separate"));canvas.drawRightString(width-margin,19,str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return buffer.getvalue(),{**summary,"imagesEmbedded":images,"readingFontsEmbedded":embedded,"runKind":data["run"]["kind"],"runStatus":data["run"]["status"]}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("record",type=Path);parser.add_argument("--out",type=Path,required=True);parser.add_argument("--page-size",choices=["a4","letter"],default="a4");parser.add_argument("--node",default="node");args=parser.parse_args(argv)
    if args.out.exists():raise ValueError("Output exists; preserve it and choose a fresh PDF path.")
    node=shutil.which(args.node)
    if not node:raise ValueError("Node.js is required for the sibling page-audit validator.")
    validator=Path(__file__).with_name("page-audit.mjs")
    check=subprocess.run([node,str(validator),"validate",str(args.record.resolve())],capture_output=True,text=True,encoding="utf-8")
    if check.returncode:raise ValueError(check.stderr.strip() or check.stdout.strip() or "Page audit validation failed.")
    data=json.loads(args.record.read_text(encoding="utf-8"))
    root = args.record.resolve().parent
    guided = "inventoryReconciliation" in data
    receipt = args.out.parent / "audit-build.json"
    if guided and receipt.exists():
        raise ValueError("Preserve the existing guided audit build and choose a fresh version folder.")
    def snapshot():
        rows = [*data["findings"], *(c for p in data["pages"] for c in p["checks"])]
        paths = {e["path"] for row in rows for e in row["evidence"] if e.get("path")}
        return dict(auditSha256=file_hash(args.record), evidence={p: file_hash(local_file(root,p)) for p in sorted(paths)})
    before = snapshot() if guided else None
    result,summary=render_pdf(data,root,args.page_size)
    if guided and before != snapshot():
        raise ValueError("The audit changed during PDF generation. Rebuild the current input.")
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open("xb") as f:f.write(result)
    if guided:
        write_json(receipt, {**before, "pdfSha256": file_hash(args.out)})
    print(json.dumps({"output":str(args.out),"bytes":len(result),**summary}))


if __name__=="__main__":
    try:main()
    except (ValueError,OSError,TypeError,KeyError) as e:raise SystemExit("Page audit PDF not generated: "+str(e))
