#!/usr/bin/env python3
"""Build the public, fictional Cedar Studio owner packets and README thumbnails.

This documentation build consumes reviewed local demo screenshots. It never
opens a browser, authenticates, crawls a website, modifies an application or
deploys a project. ReportLab, Pillow, pypdf and pypdfium2 are optional build-only
dependencies. Run from any directory with ``python tools/build-demo-docs.py``.
"""
from __future__ import annotations

import argparse
import html
import hashlib
import json
import os
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab import __file__ as reportlab_file
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs/assets"
CAPTURES = ASSETS / "screenshots"
OUTPUT = ROOT / "docs/examples/cedar-studio"
INSPECTION = ROOT / ".local/publication-pdf-review"
W, H = A4
M = 43
CW = W - M * 2
PINE = colors.HexColor("#14594C")
TEXT = colors.HexColor("#1B2C29")
MUTED = colors.HexColor("#52665F")
BG = colors.HexColor("#F5F6F2")
LINE = colors.HexColor("#D4DFD6")
PALE = colors.HexColor("#E8F0E8")
CLAY = colors.HexColor("#A13F28")
AMBER = colors.HexColor("#8C5A00")
WHITE = colors.white
PAGES = ("overview", "projects", "project", "invoices", "settings")
PDF_NAMES = (
    "01-STYLE-STANDARD.pdf", "02-PAGE-AUDIT.pdf",
    "03-IMPLEMENTATION-REVIEW.pdf", "04-RELEASE-HANDOFF.pdf",
)


def register_fonts():
    """Use an installed embedded TTF, with ReportLab's redistributable fallback."""
    bundled = Path(reportlab_file).parent / "fonts"
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    choices = {
        "WSS": [windows / "segoeui.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"), bundled / "Vera.ttf"],
        "WSSBold": [windows / "segoeuib.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), bundled / "VeraBd.ttf"],
        "WSSMono": [windows / "consola.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"), bundled / "Vera.ttf"],
    }
    for name, candidates in choices.items():
        selected = next((p for p in candidates if p.is_file()), None)
        if selected is None:
            raise SystemExit(f"An embeddable TrueType font is required: {name}")
        pdfmetrics.registerFont(TTFont(name, str(selected)))
    pdfmetrics.registerFontFamily("WSS", normal="WSS", bold="WSSBold", italic="WSS", boldItalic="WSSBold")


def para(c, text, x, top, width, size=10.8, leading=None, color=TEXT, bold=False):
    style = ParagraphStyle("body", fontName="WSSBold" if bold else "WSS", fontSize=size,
                           leading=leading or size * 1.42, textColor=color, spaceAfter=0)
    p = Paragraph(text, style)
    _, height = p.wrap(width, H)
    if top - height < 58:
        raise ValueError(f"Text would cross the page footer: {re.sub('<[^>]+>', '', text)[:90]}")
    p.drawOn(c, x, top - height)
    return top - height


def heading(c, title, number, title2=None):
    c.setFillColor(BG)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(PINE)
    c.roundRect(M, H - 53, 22, 22, 6, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("WSSBold", 11)
    c.drawCentredString(M + 11, H - 46, str(number))
    c.setFillColor(PINE)
    c.setFont("WSSBold", 9)
    c.drawString(M + 33, H - 45, "WEB STYLE SYSTEM  /  CEDAR STUDIO")
    c.setFillColor(TEXT)
    c.setFont("WSSBold", 25)
    c.drawString(M, H - 99, title)
    if title2:
        para(c, title2, M, H - 115, CW, 10.3, color=MUTED)
    return H - (156 if title2 else 127)


def footer(c, stage, page, total):
    c.setStrokeColor(LINE)
    c.line(M, 41, W - M, 41)
    c.setFillColor(MUTED)
    c.setFont("WSS", 8)
    c.drawString(M, 25, f"Fictional example  |  {stage}")
    c.drawRightString(W - M, 25, f"{page:02d} / {total:02d}")
    c.showPage()


def label(c, text, x, y, width=156, fill=PALE, color=PINE):
    c.setFillColor(fill)
    c.roundRect(x, y - 25, width, 25, 6, fill=1, stroke=0)
    c.setFillColor(color)
    c.setFont("WSSBold", 8.5)
    c.drawString(x + 10, y - 16, text)


def section(c, title, y):
    return para(c, title, M, y, CW, 15.5, bold=True) - 12


def box(c, x, top, width, height, fill=WHITE):
    c.setFillColor(fill)
    c.setStrokeColor(LINE)
    c.roundRect(x, top - height, width, height, 10, fill=1, stroke=1)


def picture(c, file, x, top, width, max_height=None, crop=None):
    """Render actual screenshot bytes; a crop is explicitly a visual-detail crop."""
    image = Image.open(file).convert("RGB")
    if crop:
        crop = tuple(int(v * (image.width if i % 2 == 0 else image.height)) for i, v in enumerate(crop))
        image = image.crop(crop)
    available_width = width
    height = width * image.height / image.width
    if max_height and height > max_height:
        width *= max_height / height
        height = max_height
    x += (available_width - width) / 2
    c.setFillColor(WHITE)
    c.setStrokeColor(LINE)
    c.roundRect(x - 4, top - height - 4, width + 8, height + 8, 6, fill=1, stroke=1)
    c.drawImage(ImageReader(image), x, top - height, width=width, height=height, mask="auto")
    return top - height, width, height


def shot(variant, page, viewport="desktop"):
    return CAPTURES / f"{variant}-{page}-{viewport}.jpg"


def measurements():
    file = CAPTURES / "measurements.json"
    if not file.is_file():
        return []
    data = json.loads(file.read_text(encoding="utf-8-sig"))
    return data.get("objects", []) if isinstance(data, dict) else []


def measured(selector, page=None):
    for value in measurements():
        if not isinstance(value, dict) or value.get("selector") != selector:
            continue
        context = str(value.get("page", "")).lower()
        if page and page not in context:
            continue
        computed = value.get("computed", {})
        if isinstance(computed, dict):
            return value
    return None


def type_value(selector, page=None):
    value = measured(selector, page)
    if value:
        computed = value["computed"]
        size, weight = computed.get("fontSize"), computed.get("fontWeight")
        if size and weight:
            return f"{size} / {weight}"
    return "See selected rule"


def body_size():
    value = measured("body")
    return value["computed"].get("fontSize", "the selected body size") if value else "the selected body size"


def standard_label():
    file = ROOT / "examples/cedar-studio/style-standard.json"
    if file.is_file():
        data = json.loads(file.read_text(encoding="utf-8-sig"))
        name = data.get("name", data.get("title", data.get("project", "Cedar Studio")))
        version = data.get("version", data.get("styleVersion", ""))
        return f"{name} {version}".strip()
    return "style-standard.json"


def metric_exception():
    file = ROOT / "examples/cedar-studio/style-standard.json"
    if file.is_file():
        data = json.loads(file.read_text(encoding="utf-8-sig"))
        value = next((v for v in data.get("exceptions", []) if v.get("selector") == ".metric-value"), None)
        if value:
            return ("Metric figure", f"{value['size']} / exception", f"{value['id']}: figure only; .metric-value")
    return None


def color_value(value):
    """Retain measured CSS values, shortening ordinary RGB to a readable hex."""
    found = re.fullmatch(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", str(value))
    if found:
        return "#" + "".join(f"{int(v):02X}" for v in found.groups())
    return str(value)


def annotation_sheet(c, y):
    """Numbered arrows use real screenshot coordinates and measured DOM boxes."""
    file = shot("after", "overview")
    image = Image.open(file)
    available = CW - 6
    scale = min(available / image.width, 324 / image.height)
    width, height = image.width * scale, image.height * scale
    raw = json.loads((CAPTURES / "measurements.json").read_text(encoding="utf-8-sig"))
    viewport = raw.get("viewport", {})
    if isinstance(viewport, str):
        found = re.search(r"(\d+)\s*[x×]\s*(\d+)", viewport)
        viewport = {"width": int(found[1]), "height": int(found[2])} if found else {}
    css_width, css_height = viewport.get("width", image.width), viewport.get("height", image.height)
    sx, sy = width / float(css_width), height / float(css_height)
    x = M + (CW - width) / 2
    c.setStrokeColor(LINE)
    c.setFillColor(WHITE)
    c.roundRect(x - 4, y - height - 4, width + 8, height + 8, 6, fill=1, stroke=1)
    c.drawImage(ImageReader(image), x, y - height, width, height)
    keys = [(".page-title", "Page title"), (".button.primary", "Primary action"), (".card", "Repeated card")]
    chosen = []
    for selector, title in keys:
        value = measured(selector, "overview")
        if value and isinstance(value.get("box"), dict):
            chosen.append((selector, title, value))
    if len(chosen) != len(keys):
        raise ValueError("Measured overview H1, primary button and card bounds are required for the style atlas")
    palette = [PINE, CLAY, colors.HexColor("#416F91")]
    positions = []
    for index, (selector, title, value) in enumerate(chosen, 1):
        bounds = value["box"]
        bx = x + float(bounds["x"]) * sx
        by = y - float(bounds["y"]) * sy
        bw, bh = float(bounds["width"]) * sx, float(bounds["height"]) * sy
        if bx < x - 1 or bx + bw > x + width + 1 or by > y + 1 or by - bh < y - height - 1:
            raise ValueError(f"Measured {selector} is outside its viewport screenshot")
        color = palette[index - 1]
        c.setStrokeColor(color)
        c.setLineWidth(1.25)
        c.roundRect(bx - 2, by - bh - 2, bw + 4, bh + 4, 3, fill=0, stroke=1)
        cx, cy = bx + max(7, min(bw / 2, 35)), by + 9
        c.setFillColor(color)
        c.circle(cx, cy, 8, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("WSSBold", 8.5)
        c.drawCentredString(cx, cy - 3, str(index))
        c.setStrokeColor(color)
        c.line(cx, cy - 8, cx, by + 1)
        p = c.beginPath()
        p.moveTo(cx, by)
        p.lineTo(cx - 3, by + 4)
        p.lineTo(cx + 3, by + 4)
        p.close()
        c.setFillColor(color)
        c.drawPath(p, fill=1, stroke=0)
        positions.append((selector, title, value, color))
    top = y - height - 25
    for index, (selector, title, value, color) in enumerate(positions, 1):
        computed = value["computed"]
        if selector == ".card":
            properties = [("padding", computed.get("padding")), ("radius", computed.get("borderRadius")),
                          ("surface", color_value(computed.get("backgroundColor")))]
        else:
            properties = [("font-size", computed.get("fontSize")), ("font-weight", computed.get("fontWeight")),
                          ("color", color_value(computed.get("color")))]
            if selector == ".button.primary":
                properties += [("background", color_value(computed.get("backgroundColor"))),
                               ("radius", computed.get("borderRadius"))]
        details = "; ".join(f"{name}: {value}" for name, value in properties if value is not None)
        top = para(c, f"{index}. {title}  |  {html.escape(selector)}", M, top, CW, 10.3, bold=True, color=color) - 4
        top = para(c, html.escape(details), M, top, CW, 9.4) - 12
    return top


def button_strip(c, y):
    """Show real controls alone, without adding a reconstructed app frame."""
    full = shot("after", "settings", "desktop-full")
    scroll = shot("after", "settings", "desktop-scroll1")
    value = measured(".button.primary", "settings")
    if full.is_file() and value:
        image = Image.open(full)
        bounds = value["box"]
        ratio = image.width / 1280
        left = max(0, (float(bounds["x"]) - 110) * ratio)
        top = max(0, (float(bounds["y"]) - 12) * ratio)
        right = min(image.width, (float(bounds["x"]) + float(bounds["width"]) + 12) * ratio)
        bottom = min(image.height, (float(bounds["y"]) + float(bounds["height"]) + 12) * ratio)
        crop = (left / image.width, top / image.height, right / image.width, bottom / image.height)
        return picture(c, full, M + 3, y, CW - 6, max_height=min(155, y - 112), crop=crop)
    if scroll.is_file():
        # This reviewed Cedar capture deliberately centers the enabled Cancel/Save pair.
        return picture(c, scroll, M + 3, y, CW - 6, max_height=min(155, y - 112),
                       crop=(0.435, 0.868, 0.65, 0.95))
    raise ValueError("An actual settings full-scroll or scroll1 capture is required for button specimens")


def table(c, headers, rows, y, widths=None, size=9.4, row_padding=18):
    widths = widths or [CW / len(headers)] * len(headers)
    x = M
    head_h = 31
    c.setFillColor(PINE)
    c.roundRect(M, y - head_h, CW, head_h, 6, fill=1, stroke=0)
    for text, width in zip(headers, widths):
        para(c, html.escape(str(text)), x + 9, y - 9, width - 18, size, color=WHITE, bold=True)
        x += width
    y -= head_h
    for index, row in enumerate(rows):
        paragraphs = []
        row_h = 0
        for text, width in zip(row, widths):
            p = Paragraph(html.escape(str(text)).replace("\n", "<br/>"), ParagraphStyle(
                "cell", fontName="WSS", fontSize=size, leading=size * 1.36, textColor=TEXT))
            _, h = p.wrap(width - 18, H)
            paragraphs.append(p)
            row_h = max(row_h, h + row_padding)
        if y - row_h < 58:
            raise ValueError("Table would cross the page footer")
        c.setFillColor(WHITE if index % 2 == 0 else PALE)
        c.rect(M, y - row_h, CW, row_h, fill=1, stroke=0)
        x = M
        for p, width in zip(paragraphs, widths):
            _, h = p.wrap(width - 18, H)
            p.drawOn(c, x + 9, y - row_padding / 2 - h)
            x += width
        c.setStrokeColor(LINE)
        c.line(M, y - row_h, W - M, y - row_h)
        y -= row_h
    return y - 20


def note(c, title, body, y, color=PINE):
    p = Paragraph(body, ParagraphStyle("note", fontName="WSS", fontSize=10, leading=14, textColor=TEXT))
    _, h = p.wrap(CW - 28, H)
    total = h + 50
    box(c, M, y, CW, total, fill=PALE)
    para(c, title, M + 14, y - 12, CW - 28, 10, color=color, bold=True)
    p.drawOn(c, M + 14, y - 34 - h)
    return y - total - 20


def bullet_list(c, items, y, width=CW):
    for item in items:
        c.setFillColor(PINE)
        c.circle(M + 3, y - 6, 2.2, fill=1, stroke=0)
        y = para(c, item, M + 15, y, width - 15, 10.5) - 11
    return y


def cover(c, n, title, subtitle, variant, page, total, stage, notice):
    y = heading(c, title, n, subtitle)
    label(c, stage.upper(), M, y, 197)
    y -= 48
    bottom, _, _ = picture(c, shot(variant, page), M + 3, y, CW - 6, max_height=335)
    y = bottom - 27
    y = para(c, "A shared system, not another isolated redesign.", M, y, CW, 17, bold=True) - 12
    y = para(c, notice, M, y, CW, 11.2, color=MUTED) - 20
    note(c, "This packet is for a human owner", "Read the illustrated rules, evidence and decisions first. The paired Codex prompt carries the selected version and boundaries into the next stage.", y)
    footer(c, stage, 1, total)


def open_pdf(name):
    path = OUTPUT / name
    c = canvas.Canvas(str(path), pagesize=A4, pageCompression=1)
    c.setTitle("Web Style System - " + name.replace(".pdf", "").replace("-", " "))
    c.setAuthor("Web Style System")
    c.setSubject("Fictional Cedar Studio demonstration; no private application design or data")
    return c


def build_style():
    total = 5
    stage = "01 / Define the style"
    c = open_pdf(PDF_NAMES[0])
    cover(c, 1, "The style standard", "A visual rulebook for Cedar Studio - a fictional creative-project workspace.", "after", "overview", total, stage,
          "The sample standard gives the owner one place to choose brand colors, typography, component roles and responsive symmetry. These values are examples, not universal rules for other websites.")

    y = heading(c, "Brand and typography", 1, f"{standard_label()} | Illustration only; real owner approval must be recorded.")
    swatches = [("Primary / actions", "#14594C"), ("Page surface", "#F5F6F2"), ("Reading text", "#1B2C29"), ("Accent / emphasis", "#A13F28")]
    gap, width = 12, (CW - 36) / 4
    for index, (name, value) in enumerate(swatches):
        x = M + index * (width + gap)
        c.setFillColor(colors.HexColor(value))
        c.setStrokeColor(LINE)
        c.roundRect(x, y - 58, width, 58, 8, fill=1, stroke=1)
        para(c, name, x, y - 69, width, 9.1, bold=True)
        para(c, value, x, y - 99, width, 9.4, color=MUTED)
    y -= 148
    y = section(c, "One role, one defined size", y)
    type_rows = [
        ("H1", type_value(".page-title"), "Principal page title; .page-title"),
        ("H2", type_value(".section-title"), "Major section; .section-title"),
        ("H3", type_value(".subsection-title"), "Subsection; .subsection-title"),
        ("Body", type_value("body"), "Reading text, chart labels, help and table cells"),
        ("Form label/value", type_value("input", "settings"), "Named weight; label and input keep the body size"),
        ("Table heading", type_value(".data-table th"), "Column labels; .data-table th"),
        ("Button label", type_value(".button.primary"), "Primary, secondary and destructive actions"),
    ]
    if metric_exception():
        type_rows.append(metric_exception())
    y = table(c, ["Role", "App CSS", "Usage / class"], type_rows, y, [84, 108, CW - 192], row_padding=14)
    body = measured("body")
    if body and body["computed"].get("fontFamily"):
        y = para(c, "Measured font stack: " + html.escape(body["computed"]["fontFamily"]), M, y, CW, 9.5, color=MUTED) - 15
    y = note(c, "Separate application values from document typography", "The table describes CSS pixels in the application. This PDF uses its own readable document scale. A screenshot of a browser at a phone-sized viewport is not a native Safari test.", y)
    para(c, "Core brand roles are shown here. Semantic chart/status colors remain named in the stylesheet. Muted text keeps the body size; weight and color provide hierarchy.", M, y, CW, 10.5)
    footer(c, stage, 2, total)

    y = heading(c, "Controls that mean the same thing", 1, "Style carries meaning. Keep wording, task order, validation and permissions intact.")
    y = table(c, ["Role", "Treatment", "Use / avoid"], [
        ("Primary", f"Pine fill; white label; {type_value('.button.primary')}", "Save, Create or the main progression. Avoid competing primary actions."),
        ("Secondary", "White fill; pine text and border", "Cancel, Back or an alternative action. Enabled is not disabled."),
        ("Destructive", "Clay emphasis + explicit label", "Only for a destructive consequence. Keep confirmation and undo behavior."),
        ("Link", "Pine text; recognizable decoration", "Navigation to a destination. Do not turn plain text into a fake link."),
        ("Selected", "Named selected-state treatment", "Tabs, filters and active navigation preserve their interaction semantics."),
        ("Disabled / busy", "Distinct, tested state", "Retain disabled semantics and readable feedback; never imply success."),
    ], y, [87, 158, CW - 245])
    y = section(c, "Actual button-only specimen", y)
    bottom, _, _ = button_strip(c, y)
    y = para(c, f"Enlarged crop of enabled Cancel and Save settings controls, not a reconstruction. Primary: .button.primary, {type_value('.button.primary', 'settings')}; Secondary: .button.secondary. The original form order and action semantics are preserved.", M, bottom - 18, CW, 9.5, color=MUTED) - 14
    field = measured("input", "settings")
    if field:
        props = field["computed"]
        para(c, f"Measured form input: {type_value('input', 'settings')}; padding {html.escape(str(props.get('padding')))}; radius {html.escape(str(props.get('borderRadius')))}; border {html.escape(color_value(props.get('borderColor')))}. Reuse the input family instead of improvising each field.", M, y, CW, 9.4)
    footer(c, stage, 3, total)

    y = heading(c, "Tables, headers and footers", 1, "Named variants make legitimate differences deliberate and reusable.")
    y = table(c, ["Family", "Shared rule", "Intentional difference"], [
        ("Data table", f"{body_size()} head/body; clear header; aligned columns", "Project lists favor scanning, status and row actions."),
        ("Report / ledger", "Same body type; stable headings and rules", "Currency aligns right; totals use tabular numbers and emphasis."),
        ("Compact table", f"Same {body_size()} body; named density token", "Smaller approved cell padding, never unreadably smaller text."),
        ("Global header", "One brand mark, shell and action alignment", "Responsive navigation may collapse at a defined breakpoint."),
        ("Global footer", "One reading size, gutter and link treatment", "Page content length may differ; no forced content clipping."),
    ], y, [88, 190, CW - 278])
    y = section(c, "Actual report-table specimen", y)
    bottom, _, _ = picture(c, shot("after", "invoices"), M + 3, y, CW - 6, max_height=min(235, y - 112),
                           crop=(0.16, 0.53, 0.98, 0.99))
    y = para(c, f"Rendered invoice crop. .report-table th: {type_value('.report-table th', 'invoices')}; .report-table td: {type_value('.report-table td', 'invoices')}. Approve column alignment, density and mobile overflow together; different jobs can use named table families.", M, bottom - 18, CW, 9.5, color=MUTED) - 17
    y = para(c, "Shared footer / .app-footer", M, y, CW, 10.2, bold=True) - 9
    picture(c, shot("after", "overview", "desktop-footer"), M + 3, y, CW - 6, max_height=43,
            crop=(0.168, 0.91, 0.98, 1.0))
    footer(c, stage, 4, total)

    y = heading(c, "The page, annotated", 1, "Measured DOM bounds and computed CSS values identify the actual rendered objects.")
    y = annotation_sheet(c, y)
    y = para(c, "Symmetry belongs to declared groups: compare common edges, gaps and card padding at the same responsive breakpoint. Equal cards must remain readable; mobile reflow must not shrink the body token or hide fit failures. Headers and footers reuse the shared shell.", M, y, CW, 9.5, color=MUTED) - 19
    para(c, 'Next: record the owner-selected version and per-rule decisions, then use <a href="https://github.com/ThoseGormans/web-style-system/blob/main/docs/examples/cedar-studio/01-CODEX-AUDIT-PROMPT.md" color="#14594C"><b>01-CODEX-AUDIT-PROMPT.md</b></a> to start the scoped page audit. A style proposal is not permission to modify the site.', M, y, CW, 10)
    footer(c, stage, 5, total)
    c.save()


def audit_findings():
    file = ROOT / "examples/cedar-studio/page-audit.json"
    if not file.exists():
        return []
    data = json.loads(file.read_text(encoding="utf-8-sig"))
    findings = data.get("findings", []) if isinstance(data, dict) else []
    return findings if isinstance(findings, list) else []


def build_audit():
    total = 4
    stage = "02 / Audit the pages"
    c = open_pdf(PDF_NAMES[1])
    cover(c, 2, "Where the interface drifts", "A scoped visual audit against the frozen Cedar Studio example standard.", "before", "overview", total, stage,
          "The deliberately inconsistent Before pages demonstrate the kind of drift this skill finds. Findings link the page, object, expected rule and evidence instead of issuing a vague instruction to make the site consistent.")
    y = heading(c, "Page-by-page review map", 2, "Five fictional templates; desktop and phone-sized contexts. This is not a production crawl.")
    y = table(c, ["Page", "Objects to inspect", "Expected standard"], [
        ("Overview", "Page title, KPI cards, chart labels, activity", "Type hierarchy; equal sibling edges/gaps; semantic chart colors"),
        ("Projects", "Data table, status, row links, toolbar", "Approved data-table family; body-size text; recognizable links"),
        ("Project detail", "Page heading, summary, action group, milestones", "Shared shell; primary/secondary roles; aligned sections"),
        ("Invoices", "Report table, currency, totals, status", "Approved report-table family; numerical alignment; stable header"),
        ("Settings", "Form labels, help, inputs, buttons, feedback", "One body size; clear focus; correct enabled/disabled meaning"),
    ], y, [83, 200, CW - 283])
    y = note(c, "Every scoped context needs a disposition", "Reviewed with no change, adjustment required, blocked, source-only and uninspected are different outcomes. Keep unseen dynamic records and states explicit. A screenshot of the first viewport is not a full-page audit.", y)
    para(c, "The walkthrough preserves content, routes and action order. Forms and interactive states require their own permitted checks; static sample captures do not prove authenticated workflows, database behavior or accessibility conformance.", M, y, CW, 10.5)
    footer(c, stage, 2, total)

    y = heading(c, "From observation to an actionable rule", 2, "A finding should be specific enough for an owner to understand and an engineer to verify.")
    findings = audit_findings()
    candidate_rows = []
    for finding in findings:
        if not isinstance(finding, dict):
            continue
        code = finding.get("id", "Example")
        page = finding.get("page", finding.get("route", finding.get("pageId", "Scoped page")))
        observed = finding.get("summary", finding.get("title", finding.get("observed", "See the machine-readable ledger")))
        if isinstance(observed, dict):
            observed = "; ".join(f"{k}: {v}" for k, v in list(observed.items())[:3])
        rule = finding.get("ruleId", "")
        candidate_rows.append((str(code), str(page), str(observed)[:130] + (f" | {rule}" if rule else "")))
    if not candidate_rows:
        candidate_rows = [
            ("Example TYPE", "Overview", "The same intended heading role uses a different size from the frozen H1 token."),
            ("Example TABLE", "Projects", "Table heading/body values differ from the approved data-table family."),
            ("Example ALIGN", "Project detail", "Sibling actions and cards use inconsistent edges or gaps."),
            ("Example SHELL", "Invoices", "Header/footer presentation drifts from the shared shell."),
            ("Example FORM", "Settings", "Help and button labels use a different size from the body token."),
        ]
    y = table(c, ["ID", "Page", "Observation / expected rule"], candidate_rows, y, [42, 79, CW - 121], size=9, row_padding=14)
    y = section(c, "A finding also carries", y)
    y = bullet_list(c, [
        "Stable selector, route, viewport, state and scroll context; observed values and screenshot evidence.",
        "Selected style version, expected rule and affected shared consumers.",
        "Separate approval, implementation, verification and owner-acceptance facts.",
    ], y)
    para(c, "The JSON ledger remains the complete machine-readable source. This owner PDF is a readable summary, not a replacement for exact selectors or coverage records.", M, y, CW, 9.5, color=MUTED)
    footer(c, stage, 3, total)

    y = heading(c, "The handoff to implementation", 2, "An audit authorizes findings. The owner separately authorizes the changes.")
    bottom, _, _ = picture(c, shot("before", "projects"), M + 3, y, CW - 6, max_height=265,
                           crop=(0.15, 0.12, 0.98, 0.82))
    y = bottom - 28
    y = table(c, ["Owner receives", "Codex receives"], [
        ("PAGE-AUDIT.pdf: where and why adjustments are needed", "Frozen style version + rule IDs + actual audit ledger"),
        ("Affected-page list with gaps and decisions", "Bound selectors/consumers and ordered implementation batches"),
        ("Clear approval choices, including geometry limits", "Local behavior, fit and before/after acceptance checks"),
    ], y, [CW / 2, CW / 2], size=9.5)
    note(c, "Next prompt", 'Use <a href="https://github.com/ThoseGormans/web-style-system/blob/main/docs/examples/cedar-studio/02-CODEX-IMPLEMENTATION-PROMPT.md" color="#14594C"><b>02-CODEX-IMPLEMENTATION-PROMPT.md</b></a> after selecting the concrete changes. Bind it to this standard and audit. Do not infer a new branch, commit, push or deployment from the audit.', y)
    footer(c, stage, 4, total)
    c.save()


def comparison_page(c, title, page, n, total, stage, text):
    y = heading(c, title, 3, "Same synthetic content, page, desktop viewport and crop. Only the approved visual scope changes.")
    for variant, caption in [("before", "BEFORE / DELIBERATE DRIFT"), ("after", "AFTER / EXAMPLE STANDARD")]:
        label(c, caption, M, y, 235, fill=PALE if variant == "after" else colors.HexColor("#F3E5DD"), color=PINE if variant == "after" else CLAY)
        y -= 37
        crop = (0.16, 0.48, 0.98, 0.99) if page == "invoices" else (0.16, 0.12, 0.98, 0.62)
        bottom, _, height = picture(c, shot(variant, page), M + 3, y, CW - 6, max_height=205, crop=crop)
        y = bottom - 24
    para(c, text, M, y, CW, 10.2)
    footer(c, stage, n, total)


def build_implementation():
    total = 5
    stage = "03 / Align and verify"
    c = open_pdf(PDF_NAMES[2])
    cover(c, 3, "The implementation review", "Compare the actual demo renders, explain the differences and keep acceptance explicit.", "after", "project", total, stage,
          "The After pages reuse one style system across the fictional site. Shared tokens and named component variants align typography, controls, tables, headers, footers and repeated layouts without rewriting the sample content.")
    comparison_page(c, "Overview: a shared visual rhythm", "overview", 2, total, stage,
                    "The comparison checks page hierarchy, aligned sibling cards, repeated gutters and the common shell. The page values and ordering are unchanged. A real project records exact tolerances and fixes text fit instead of shrinking the body token.")
    comparison_page(c, "Data tables: one reading scale", "projects", 3, total, stage,
                    "The project table uses the approved data-table header and body roles, a recognizable link treatment and consistent cell padding. Columns, row content, filtering controls and action order stay the same. A shared family prevents per-page type drift.")
    comparison_page(c, "Reports: preserve a named variant", "invoices", 4, total, stage,
                    "The report table follows the selected typography, header treatment, currency alignment and total-row emphasis. Data, report and compact tables may remain different named families; consistent usage matters more than making unlike jobs look identical.")
    y = heading(c, "What the review can establish", 3, "Local visual verification is evidence. It is not owner acceptance or a deployment.")
    bottom, _, _ = picture(c, shot("after", "settings", "mobile"), M + 3, y, 196, max_height=410)
    x, width = M + 219, CW - 219
    ty = y
    evidence_path = CAPTURES / "browser-evidence.json"
    evidence = json.loads(evidence_path.read_text(encoding="utf-8-sig")) if evidence_path.is_file() else {}
    captures = len(evidence.get("captures", []))
    footers = len(evidence.get("footerChecks", []))
    rendered = f"Five fictional templates at desktop and phone-sized viewports; {captures} primary captures and {footers} footer checks recorded." if captures else "Inspect all scoped page families and responsive contexts. Check labels, role sizes, fit and visible states."
    for title, body in [
        ("Rendered evidence", rendered),
        ("Preservation", "Compare the same content and state. Keep icons, imagery, validation and task order intact."),
        ("Recovery semantics", "Unresolved information is not automatically a failed request. Keep real failures and recovery actionable."),
        ("Honest status", "Applied, measured, verified, owner-accepted and released are separate statuses."),
    ]:
        ty = para(c, title, x, ty, width, 10.5, bold=True, color=PINE) - 6
        ty = para(c, body, x, ty, width, 10.1) - 17
    y = min(bottom, ty) - 27
    note(c, "Owner decision", 'Review the paired renders and open findings. Then select what to accept or revise. <a href="https://github.com/ThoseGormans/web-style-system/blob/main/docs/examples/cedar-studio/03-CODEX-RELEASE-PROMPT.md" color="#14594C"><b>03-CODEX-RELEASE-PROMPT.md</b></a> is a release brief, not permission to deploy; a separate explicit release instruction is required.', y)
    footer(c, stage, 5, total)
    c.save()


def build_release():
    total = 3
    stage = "04 / Authorized release"
    c = open_pdf(PDF_NAMES[3])
    cover(c, 4, "The release handoff", "SIMULATED EXAMPLE - Cedar Studio has not been deployed by this packet.", "after", "overview", total, stage,
          "This final example shows the owner what an authorized release record should contain. The demonstration publishes a reusable skill and fictional documentation, not a hosted application or a real customer's design.")
    y = heading(c, "A release needs observable proof", 4, "Example checklist. Every production-specific field below remains pending in this fictional packet.")
    y = table(c, ["Evidence", "Record after authorization", "Demo status"], [
        ("Authorized destination", "Named repository, branch and environment", "Not selected"),
        ("Complete queued work", "Included files, exclusions and local validation", "Template only"),
        ("Immutable source", "Pushed commit and tested source agreement", "No app release"),
        ("Deployment identity", "Deployment ID / source commit / allowed domain", "Not deployed"),
        ("Basic availability", "Approved-domain availability and key asset checks", "Not executed"),
        ("Owner acceptance", "Human visual and usability decision", "Pending"),
    ], y, [118, 245, CW - 363], size=9.2)
    y = section(c, "Keep implementation and release separate", y)
    y = bullet_list(c, [
        "A green local check does not authorize a push, preview environment or deployment.",
        "Follow the target project's current branch, complete-work and release rules.",
        "Release the same committed source that was validated; record any exclusions.",
        "Verify only the authorized destination. Preserve unresolved findings and coverage limits.",
    ], y)
    para(c, "No real customer records, private application screenshots, hostnames or deployment credentials appear in this sample release record.", M, y, CW, 10, color=MUTED)
    footer(c, stage, 2, total)
    y = heading(c, "The owner can see what is next", 4, "Every packet ends with a readable decision and a concrete Codex continuation.")
    y = note(c, "For the owner", "The application is ready for the decision named in the real release record - not a claim that every page, device or workflow is automatically accepted. Review screenshots, unverified states and remaining findings before selecting the next action.", y)
    y = table(c, ["If the owner chooses...", "The next Codex task is..."], [
        ("Revise the style", "Create a new style-pack version, explain changed rules and re-audit affected consumers."),
        ("Fix remaining findings", "Continue the original IDs with exact evidence and locally verified implementation batches."),
        ("Authorize a release", "Follow the repository's authorized release procedure and record actual deployment proof."),
        ("Keep it local", "Preserve the tested changes and handoff; do not publish the application."),
    ], y, [170, CW - 170], size=10)
    y = section(c, "What this public demonstration intentionally omits", y)
    y = para(c, "The private application that motivated this workflow is still in development and is not shown. Cedar Studio is made-up material designed to explain the method safely. No stage in these examples grants approval to modify or publish someone else's application.", M, y, CW, 11) - 24
    para(c, 'Continue with <a href="https://github.com/ThoseGormans/web-style-system/blob/main/docs/examples/cedar-studio/04-CODEX-CONTINUATION-PROMPT.md" color="#14594C"><b>04-CODEX-CONTINUATION-PROMPT.md</b></a>. Carry forward the chosen style version, actual findings, open coverage and current authorization instead of restarting from an unbounded make-it-better prompt.', M, y, CW, 10.5, color=MUTED)
    footer(c, stage, 3, total)
    c.save()


def inspect_and_render():
    import pypdfium2 as pdfium
    from pypdf import PdfReader
    import pdfplumber

    INSPECTION.mkdir(parents=True, exist_ok=True)
    pages = []
    results = []
    for index, name in enumerate(PDF_NAMES, 1):
        path = OUTPUT / name
        document = pdfium.PdfDocument(str(path))
        reader = PdfReader(str(path))
        image_draws = 0
        off_page = []
        footer_overlap = []
        unembedded = set()
        with pdfplumber.open(path) as measured:
            for page_number, page in enumerate(measured.pages, 1):
                image_draws += len(page.images)
                for char in page.chars:
                    if char["x0"] < -0.1 or char["x1"] > page.width + 0.1 or char["top"] < -0.1 or char["bottom"] > page.height + 0.1:
                        off_page.append(page_number)
                    if char["bottom"] > page.height - 55 and char["top"] < page.height - 40:
                        footer_overlap.append(page_number)
        for page in reader.pages:
            for ref in page.get("/Resources", {}).get("/Font", {}).values():
                font = ref.get_object()
                if font.get("/Subtype") == "/Type0":
                    fonts = [v.get_object() for v in font.get("/DescendantFonts", [])]
                else:
                    fonts = [font]
                for value in fonts:
                    descriptor = value.get("/FontDescriptor")
                    if descriptor is None:
                        continue  # ReportLab's unused base-font resource does not draw text.
                    descriptor = descriptor.get_object()
                    if not any(key in descriptor for key in ("/FontFile", "/FontFile2", "/FontFile3")):
                        unembedded.add(str(value.get("/BaseFont")))
        for n, page in enumerate(document):
            image = page.render(scale=1.4).to_pil().convert("RGB")
            file = INSPECTION / f"{index:02d}-page-{n + 1:02d}.png"
            image.save(file)
            pages.append((f"{index:02d} / {n + 1:02d}", file))
            if n == 0:
                image.thumbnail((700, 990), Image.Resampling.LANCZOS)
                image.save(ASSETS / f"sample{index:02d}-preview.png")
        results.append({"file": str(path.relative_to(ROOT)).replace("\\", "/"), "pages": len(reader.pages),
                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size,
                        "embeddedImageDraws": image_draws, "outOfPageTextPages": sorted(set(off_page)),
                        "footerOverlapPages": sorted(set(footer_overlap)),
                        "unembeddedFonts": sorted(unembedded), "visualInspection": "pending-agent-review"})
        document.close()
    tw, th = 248, 372
    cols = 4
    sheet = Image.new("RGB", (cols * tw, ((len(pages) + cols - 1) // cols) * th), "#e8ede7")
    draw = ImageDraw.Draw(sheet)
    for index, (caption, file) in enumerate(pages):
        image = Image.open(file)
        image.thumbnail((tw - 18, th - 30), Image.Resampling.LANCZOS)
        x, y = (index % cols) * tw, (index // cols) * th
        sheet.paste(image, (x + (tw - image.width) // 2, y + 22))
        draw.text((x + 10, y + 5), caption, fill="#14594c")
    sheet.save(INSPECTION / "contact-sheet.png")
    source_captures = [{"file": str(p.relative_to(ROOT)).replace("\\", "/"),
                        "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                       for p in sorted(CAPTURES.glob("*.jpg")) if "-scroll" not in p.name and "-footer" not in p.name]
    (INSPECTION / "QUALITY.json").write_text(json.dumps({"documents": results, "captureInputs": source_captures}, indent=2) + "\n", encoding="utf-8")
    if any(v["outOfPageTextPages"] or v["footerOverlapPages"] or v["unembeddedFonts"] for v in results):
        raise SystemExit("PDF structure check failed; inspect .local/publication-pdf-review/QUALITY.json")
    print(json.dumps({"pdfs": results, "contactSheet": str((INSPECTION / "contact-sheet.png").relative_to(ROOT))}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render-only", action="store_true", help="Render and inspect already generated PDFs.")
    args = parser.parse_args()
    register_fonts()
    ASSETS.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if not args.render_only:
        required = [shot(v, p, viewport) for v in ("before", "after") for p in PAGES
                    for viewport in ("desktop", "mobile")]
        required += [CAPTURES / "measurements.json", CAPTURES / "browser-evidence.json",
                     shot("after", "overview", "desktop-footer")]
        if not any(shot("after", "settings", size).is_file() for size in ("desktop-full", "desktop-scroll1")):
            required.append(shot("after", "settings", "desktop-scroll1"))
        missing = [str(file.relative_to(ROOT)) for file in required if not file.is_file()]
        if missing:
            raise SystemExit("Reviewed demo captures are required before generating the owner PDFs:\n" + "\n".join(missing))
        build_style()
        build_audit()
        build_implementation()
        build_release()
    inspect_and_render()


if __name__ == "__main__":
    main()
