#!/usr/bin/env python3
"""Render a validated offline Phase 2 PAGE-AUDIT.pdf (or truthful prepared run brief).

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
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    AnchorFlowable, Flowable, HRFlowable, Image, KeepTogether, LongTable, PageBreak,
    Paragraph, SimpleDocTemplate, Spacer, TableStyle,
)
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


class FocusWindow(Flowable):
    """Clip a full capture in the PDF. Both sides use the same capture coordinates."""

    def __init__(self, image, bounds, focus, max_width, max_height):
        super().__init__()
        if not isinstance(focus, dict) or any(
            type(focus.get(k)) not in (int, float) or not isfinite(focus[k])
            for k in ("x", "y", "width", "height")
        ):
            raise ValueError("Supply finite focusBounds in capture coordinates.")
        x = focus["x"] - bounds.get("x", 0)
        y = focus["y"] - bounds.get("y", 0)
        w, h = focus["width"], focus["height"]
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > bounds["width"] or y + h > bounds["height"]:
            raise ValueError("The focus window must fit inside both captures.")
        scale = min(max_width / w, max_height / h)
        self.width, self.height = w * scale, h * scale
        self.left, self.top = x * scale, y * scale
        self.image = image
        self.image.drawWidth, self.image.drawHeight = bounds["width"] * scale, bounds["height"] * scale

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        window = canvas.beginPath()
        window.rect(0, 0, self.width, self.height)
        canvas.clipPath(window, stroke=0)
        self.image.drawOn(canvas, -self.left, self.height + self.top - self.image.drawHeight)
        canvas.restoreState()


def short(value, limit=160):
    """Bound first-page text. Full strings appear in the appendix."""
    return value if len(value) <= limit else value[:limit - 1].rstrip() + "…"


def comparison_table(data, finding, root, available, max_height, cell, *,
                     preview=False, linked=False, compact=False):
    pair = finding["comparison"]
    context = pair["context"]
    view = context["viewport"]
    bounds = context.get("imageCssBounds", view)
    max_width = available / 2 - 12
    reference, current = paired_figures(data, finding, pair, root, max_width, max_height)
    pictures = [current, reference]
    if preview and "focusBounds" in pair:
        pictures = [FocusWindow(img, bounds, pair["focusBounds"], max_width, max_height) for img in pictures]
    headings = [cell("Current", True), cell("Reference design", True)]
    rows = [headings, pictures]
    if preview and not compact:
        rows.append([cell(short(finding[k]["summary"], 68)) for k in ("current", "expected")])
    table = LongTable(rows, colWidths=[available / 2] * 2, hAlign="LEFT", splitInRow=1)
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (0, 1), (-1, 1), "CENTER"),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#f1f6f4")),
        ("LINEBEFORE", (1, 1), (1, 1), 4, colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    unit = "pt" if context.get("coordinateUnits") == "pdf-pt" else "CSS px"
    origin = "Fictional example" if context.get("origin") == "fictional-render" else "Comparison"
    scroll = context["scroll"]
    engine = short(context["engine"], 45) if preview else context["engine"]
    note = (f"{origin} · {engine} · {view['width']} × {view['height']} {unit} · "
            f"scroll {scroll['x']}, {scroll['y']}")
    if preview:
        note += " · Same scale"
    else:
        note += f" · {context['page']} · {context['state']} · {context['role']} · {context['fixture']}"
        if "imageCssBounds" in context:
            note += f" · capture {bounds['width']} × {bounds['height']} {unit} at {bounds['x']}, {bounds['y']}"
    content = [table, cell(note)]
    if not preview:
        content.insert(0, cell(f"{short(finding['id'], 50)} · Full comparison", True))
    if linked:
        content.insert(0, AnchorFlowable("full-comparison"))
    return KeepTogether(content)


def owner_summary(data, summary, root, styles, cell, available, banner):
    """One pending choice and the full audit's counts. Preserve long details in the appendix."""
    def paragraph(value, style="BodyText"):
        return Paragraph(escape(str(value)), styles[style])

    run = data["run"]
    style = data["style"]
    lead = next((f for f in data["findings"] if f["id"] == summary["firstFindingId"]), None)
    saved = summary.get("firstDecision") or {}
    history = data.get("decisionHistory", {})
    items = history.get("items", []) if isinstance(history, dict) else []
    revision = any(item["id"] == saved.get("id") and item["choice"] == "adjust" for item in items)
    identity = f"{short(data['project']['name'], 65)}   /   Phase 2   /   Style {short(style['version'], 40)}"
    story = [paragraph(identity, "Project"), paragraph(banner, "RunStatus"),
             paragraph(short(run["title"], 60), "Title" if len(run["title"]) <= 36 else "Heading1")]
    if lead:
        pair = lead.get("comparison", {})
        decision_id = saved.get("id") or lead["id"]
        scope = saved.get("scope") or lead.get("scope") or ", ".join(lead["pageIds"])
        terms = saved.get("terms") or lead["recommendation"]
        identifiers = list(dict.fromkeys([decision_id, lead["id"], *saved.get("members", [])]))
        # Keep the descriptions in the appendix when a long choice needs the extra rows.
        compact = (len(run["title"]) > 36 or len(lead["object"]) > 45 or len(terms) > 140 or
                   len(scope) > 90 or len(lead.get("impact", "")) > 100 or len(identifiers) > 3)
        if lead.get("impact"):
            story.append(paragraph(short(lead["impact"], 110), "Impact"))
        story.append(HRFlowable(width="100%", color=colors.HexColor("#ccdcd6"), spaceBefore=8))
        label = "Revision requested" if revision else "Pending decision"
        story.append(paragraph(f"{label}   /   {short(' · '.join(identifiers), 64)}   /   {short(lead['object'], 46)}"
                               f"   /   {short(lead['ruleId'], 40)}", "Heading2"))
        if pair.get("current") and pair.get("reference") and not pair.get("gap"):
            story.append(comparison_table(data, lead, root, available, 120 if compact else 144, cell,
                                          preview=True, compact=compact))
            story.append(Paragraph('<a href="#full-comparison"><u>Open full comparison</u></a>', styles["Link"]))
        else:
            reason = pair.get("gap") or "No paired images were supplied."
            story.append(paragraph("Comparison unavailable. " + short(reason), "RunStatus"))
            story.append(paragraph("Current. " + short(lead["current"]["summary"])))
            story.append(paragraph("Reference. " + short(lead["expected"]["summary"])))
        recommendation = [paragraph("Recommendation", "Action"),
                          paragraph(short(terms, 160), "Recommendation"),
                          paragraph("Scope · " + short(scope, 100), "Detail")]
        if pair.get("differences"):
            recommendation.append(paragraph(short(pair["differences"], 100), "Detail"))
        panel = LongTable([[recommendation]], colWidths=[available], spaceBefore=8, hAlign="LEFT")
        panel.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#E5F4ED")),
            *[(edge + "PADDING", (0, 0), (-1, -1), 12) for edge in ("LEFT", "RIGHT", "TOP", "BOTTOM")],
        ]))
        story.append(panel)
    elif run["kind"] == "run-brief":
        story.append(paragraph("No inspection has started.", "Impact"))
        story.append(paragraph("Zero recorded findings means the audit has not collected findings; "
                               "it is not a clean-site result."))
    else:
        if not data["findings"] and "visual" not in summary:
            story.append(paragraph("This audit has no recorded findings. Check coverage before drawing conclusions.", "Impact"))
        pending = [f for f in data["findings"] if f.get("recommendationStatus", "pending") == "pending"]
        if pending:
            finding = next((f for f in pending if f["id"] == summary.get("gapFindingId")), pending[0])
            gap = finding.get("comparison", {}).get("gap") or "No verified comparison is available."
            if saved:
                story.append(paragraph(short(saved["id"], 40) + " · " + short(saved["scope"]), "Heading2"))
            story.append(paragraph(short(finding["id"], 40) + " · " + short(gap), "Detail"))

    if not lead:
        story.append(paragraph("Scope", "Heading2"))
        story.append(paragraph(f"Recorded pages · {summary['discoveredPages']}   /   "
                               f"Roles · {short(', '.join(data['scope']['roles']))}"))
        views = ", ".join(f"{v['width']} × {v['height']}" for v in data["scope"]["viewports"])
        story.append(paragraph("Viewports · " + short(views) + " CSS px"))

    story.append(paragraph("Review progress", "Heading2"))
    if lead and not compact:
        page = next((p for p in data["pages"] if p["id"] in lead["pageIds"] and p.get("reason")), None)
        if page:
            story.append(paragraph(short(page["reason"], 100), "Action"))
    story.extend(paragraph(line, "Progress") for line in summary["progressLines"])
    decision = f"Which option do you prefer for {short(decision_id, 40)}?" if lead and not revision else "Next step"
    action, _, policy = summary["nextAction"].partition(". ")
    story.extend([HRFlowable(width="100%", color=colors.HexColor("#ccdcd6"), spaceBefore=4),
                  paragraph(decision, "Heading2"), paragraph(action + "." if policy else action, "Action")])
    if policy:
        story.append(paragraph(policy, "Detail"))
    story.append(Paragraph('<a href="#appendix"><u>Review all evidence and limits in the appendix</u></a>',
                           styles["Link"]))
    return story


def render_pdf(data: dict, root: Path, page_size="a4", *, summary: dict) -> tuple[bytes,dict]:
    normal, bold, embedded = register_fonts()
    size = {"a4": A4, "letter": letter}[page_size]
    width, height = size
    margin = 34
    available = width - 2 * (margin + 6)
    pine = colors.HexColor("#126453")
    ink = colors.HexColor("#132B2A")
    muted = colors.HexColor("#425C56")
    styles = getSampleStyleSheet()
    for name in ("Normal", "BodyText", "Heading1", "Heading2", "Heading3", "Title"):
        styles[name].fontName = bold if name in ("Heading1", "Heading2", "Heading3", "Title") else normal
        styles[name].textColor = ink
        styles[name].alignment = TA_LEFT
    styles["BodyText"].fontSize = 10.5
    styles["BodyText"].leading = 15
    styles["BodyText"].allowWidows = 0
    styles["Title"].fontSize = 26
    styles["Title"].leading = 32
    styles["Heading1"].fontSize = 18
    styles["Heading1"].leading = 23
    styles["Heading2"].fontSize = 13
    styles["Heading2"].leading = 17
    styles["Heading2"].spaceBefore = 12
    styles["Heading3"].fontSize = 11
    styles["Heading3"].leading = 15
    brief = data["run"]["kind"] == "run-brief"
    complete = data["run"]["status"] == "complete"
    for name, font, points, leading, color in [
        ("Project", bold, 11, 15, pine),
        ("RunStatus", bold, 9.5, 13, pine if complete else colors.HexColor("#984122")),
        ("Impact", normal, 12, 17, muted),
        ("Detail", normal, 9.5, 14, muted),
        ("Progress", normal, 10, 14, ink),
        ("Action", bold, 11, 15, pine),
        ("Link", bold, 9.5, 14, pine),
        ("Recommendation", normal, 11.5, 16, ink),
    ]:
        styles.add(ParagraphStyle(name, fontName=font, fontSize=points, leading=leading,
                                  textColor=color, spaceAfter=5))
    styles["Link"].spaceBefore = 4
    cell = ParagraphStyle("AuditCell", fontName=normal, fontSize=9.5, leading=13, textColor=muted)
    cell_bold = ParagraphStyle("AuditCellBold", parent=cell, fontName=bold, fontSize=10.5, textColor=ink)
    caption = styles["Detail"]

    def P(text, style="BodyText"):
        return Paragraph(escape(str(text)), styles[style])

    def C(text, head=False):
        return Paragraph(escape(str(text)).replace("\n", "<br/>"), cell_bold if head else cell)

    def values(props):
        return "   ·   ".join(f"{k} = {v}" for k, v in props.items())

    banner = ("RUN BRIEF - NOT EXECUTED" if brief else
              "AUDIT RESULTS - RECORDED SCOPE COMPLETE" if complete else
              "AUDIT RESULTS - COVERAGE GAPS REMAIN")
    story = owner_summary(data, summary, root, styles, C, available, banner)
    story.extend([PageBreak(), AnchorFlowable("appendix"), P("Appendix   /   Coverage and scope", "Heading1"),
                  P(data["run"]["title"], "Heading2"), P(data["project"]["name"]+" | "+data["project"]["url"]),
                  P("Run: "+data["run"]["id"]+" | "+data["run"]["createdAt"]+" | "+data["run"]["status"]),
                  P("Governing style: "+data["style"]["version"]+" ("+data["style"]["status"]+")"),
                  P("Style record: "+data["style"]["path"])])
    story.append(P("No application inspection or findings are claimed." if brief else
                   "Results apply only to the pages, roles, states, viewports and evidence listed here."))
    story.append(P("Application edits, branch creation, commits, pushes, Actions and deployment require their separate authorization."))
    story.append(P("Coverage summary", "Heading2"))
    for label, value in [
        ("Discovered ledger entries", summary["discoveredPages"]),
        ("Source-family seeds (not runtime inspections)", summary["sourceFamilySeeds"]),
        ("Runtime route/screen entries", summary["runtimePageEntries"]),
        ("Reviewed pages", summary["reviewedPages"]),
        ("Reviewed checks", summary["reviewedChecks"]),
        ("Page findings" if "visual" in summary else "Recorded findings", summary["findings"]),
        ("Discovery settled", "yes" if summary["discoveryComplete"] else "no"),
    ]:
        story.append(P(label + ": " + str(value)))
    visual = summary.get("visual", {})
    if visual:
        story.append(P(visual["note"], "Action"))
        for limit in data["visualAudit"]["limits"]:
            story.append(P(limit))
    if "inventoryReconciliation" in data:
        total_checks = summary["expectedChecks"]
        story.append(P(f"Local checks reviewed: {summary['reviewedChecks']} of {total_checks} expected."))
        links = data["inventoryReconciliation"]
        story.append(P(f"Inherited conditions mapped to current checks: {sum(bool(row['checkIds']) for row in links)} of {len(links)}. A mapping identifies a check to inspect."))
        for link in links:
            if link.get("reason"):
                story.append(P(link["id"] + " · " + link["reason"]))
    story.append(P("Initial review and full-page audit process","Heading2"))
    if data.get("notes"):
        for index,note in enumerate(data["notes"],1):story.extend([P(str(index)+". "+note),Spacer(1,6)])
    else:
        story.append(P("Read the selected style standard. Identify all pages and states. Inspect rendered objects without making changes."))
        story.append(P("Check coverage. Prepare this record and its AI handoff."))
    story.append(P("Governing rules","Heading2"))
    for r in data["style"]["rules"]:
        story.append(P(r["id"]+" - "+r["description"],"Heading3"))
        if r.get("expected"):story.append(P(values(r["expected"])))
    story.append(P("Discovery and scope","Heading2"))
    story.append(P("Allowed origins: "+", ".join(data["scope"]["allowedOrigins"])))
    story.append(P("Roles: "+", ".join(data["scope"]["roles"])))
    story.append(P("Viewports: "+", ".join(str(v["width"])+" x "+str(v["height"])+" CSS px" for v in data["scope"]["viewports"])))
    for s in data["scope"]["discoverySources"]:story.append(P(s["kind"]+" / "+s["status"]+": "+s["detail"]))
    story.append(PageBreak())
    story.append(P("Coverage by page", "Heading1"))
    story.append(P("A source entry alone does not count as a rendered inspection. The table lists planned and inspected states and roles."))
    rows=[[C(v,True) for v in ["Page / route or source key","Status / reason","Expected states / roles"]]]
    for p in data["pages"]:
        disposition = "Visual differences recorded" if p["id"] in visual.get("affected", []) else p["disposition"]
        rows.append([C(p["id"]+" - "+p["name"]+"\n"+p["route"]),
                     C(disposition+("\n"+p["reason"] if p.get("reason") else "")),
                     C("States: "+", ".join(p["expectedStates"])+"\nRoles: "+", ".join(p["roles"]))])
    if len(rows)==1:story.append(P("No pages are recorded yet. Discovery remains open."))
    else:
        table = LongTable(rows, colWidths=[available*.35, available*.3, available*.35], repeatRows=1,
                          hAlign="LEFT", splitInRow=1, spaceBefore=12, spaceAfter=18)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E5F4ED")),
            ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#ccdcd6")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        story.append(table)
    if not brief:
        story.append(P("Recorded checks and evidence","Heading1"))
        for p in data["pages"]:
            story.append(P(p["id"]+" - "+p["name"],"Heading2"))
            story.append(P("Discovery: "+p["discoveryEvidence"]))
            for c in p["checks"]:
                story.append(P(c["id"]+" | "+c["role"]+" / "+c["state"]+" | "+str(c["viewport"]["width"])+" x "+str(c["viewport"]["height"]),"Heading3"))
                status = c["disposition"]
                if status == "reviewed" and any(c["coverage"][k]["status"] not in ("complete", "not-applicable")
                                                for k in ("text", "controls", "scroll")):
                    status = "Partial coverage · Recorded as reviewed"
                story.append(P(status + (" - " + c["reason"] if c.get("reason") else "")))
                for group in ("text","controls","scroll"):
                    cov=c["coverage"][group];counts="counts not enumerated" if cov["status"]=="not-inspected" and cov["discovered"]==0 else str(cov["inspected"])+"/"+str(cov["discovered"]);story.append(P(group+": "+cov["status"]+" "+counts+( " - "+cov["reason"] if cov.get("reason") else "")))
                names = list(c["findingIds"])
                if c["id"] in visual.get("checks", []):
                    names.append("Visual differences recorded")
                story.append(P("Findings: "+(", ".join(names) or "none recorded")))
                for e in c["evidence"]:story.append(Paragraph(escape(e["note"]+(" | "+e["path"] if e.get("path") else "")),caption))
    story.append(PageBreak());story.append(P("Findings and recommended adjustments","Heading1"))
    story.append(P("Recommendation approval defaults to pending. Confirmed evidence records the observed appearance. This read-only audit does not implement or verify fixes."))
    if visual:
        story.append(P(visual["note"], "Action"))
        for group in data["visualAudit"]["findings"]:
            story.append(P(group["impact"] + " " + group["recommendation"]))
    elif not data["findings"]:
        story.append(P("No findings have been collected. Execute the audit before reaching conclusions." if brief else
                       "No findings are recorded. Interpret this only alongside the coverage ledger and uninspected or blocked states."))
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
        for key in ("impact", "scope"):
            if f.get(key):
                story.append(P(key.capitalize() + " · " + f[key]))
        story.append(P("Recommendation approval: " + f.get("recommendationStatus", "pending") + "."))
        if f.get("recommendationStatus", "pending") != "pending":
            choice = f["recommendationDecision"]
            story.append(P(f"Decision · {choice['scope']} · {choice['at']}"))
        if f["classification"] == "exception":
            approval = f["exceptionApproval"]
            story.append(P(f"Approved exception · {approval['scope']} · {approval['at']}"))
        story.append(P("Implementation/fix verification: not performed by this audit."))
        for group in ("current","expected"):
            if f[group].get("styles"):story.append(P(group+" values: "+values(f[group]["styles"])))
        if f.get("sharedComponent"):story.append(P("Shared component: "+f["sharedComponent"]))
        comparison = f.get("comparison", {})
        paired = set()
        if comparison.get("gap"):
            story.append(P("Comparison unavailable · " + comparison["gap"]))
        elif comparison.get("reference") and comparison.get("current"):
            paths = [comparison["reference"], comparison["current"]]
            story.append(comparison_table(data, f, root, available, height * .50, C,
                                          linked=f["id"] == summary["firstFindingId"]))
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
    story.append(P("Read AI-HANDOFF.md together with page-audit.json and this PDF. Existing CODEX-HANDOFF.md files remain valid. A run brief starts read-only inspection. Audit results inform a later plan. Neither grants permission to change or release the application."))
    for n in data.get("nextSteps",[]):story.append(P(n))
    buffer=BytesIO();doc=SimpleDocTemplate(buffer,pagesize=size,leftMargin=margin,rightMargin=margin,topMargin=56,bottomMargin=40,title=data["run"]["title"],author="Web Style System")
    def page_frame(canvas, doc):
        canvas.setStrokeColor(colors.HexColor("#ccdcd6"))
        canvas.line(margin + 6, height - 48, width - margin - 6, height - 48)
        canvas.setFont(bold, 13)
        canvas.setFillColor(pine)
        canvas.drawString(margin + 6, height - 36, "Web Style System")
        canvas.setFont(bold, 9)
        canvas.setFillColor(muted)
        canvas.drawRightString(width - margin - 6, height - 36, "PAGE AUDIT   /   PHASE 2")
        canvas.line(margin + 6, 32, width - margin - 6, 32)
        canvas.setFont(normal, 9)
        state = "Prepared, not executed" if brief else "Read-only audit   /   Owner acceptance is separate"
        canvas.drawString(margin + 6, 18, state)
        canvas.drawRightString(width - margin - 6, 18, str(doc.page))

    doc.build(story, onFirstPage=page_frame, onLaterPages=page_frame)
    return buffer.getvalue(),{**summary,"imagesEmbedded":images,"readingFontsEmbedded":embedded,"runKind":data["run"]["kind"],"runStatus":data["run"]["status"]}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("record",type=Path);parser.add_argument("--out",type=Path,required=True);parser.add_argument("--page-size",choices=["a4","letter"],default="a4");parser.add_argument("--node",default="node");args=parser.parse_args(argv)
    if args.out.exists():raise ValueError("Output exists; preserve it and choose a fresh PDF path.")
    node=shutil.which(args.node)
    if not node:raise ValueError("Node.js is required for the sibling page-audit validator.")
    validator=Path(__file__).with_name("page-audit.mjs")
    check=subprocess.run([node,str(validator),"summary",str(args.record.resolve())],capture_output=True,text=True,encoding="utf-8")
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
    result,summary=render_pdf(data,root,args.page_size,summary=json.loads(check.stdout))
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
