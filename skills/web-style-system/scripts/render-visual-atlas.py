#!/usr/bin/env python3
"""Render an annotated, offline visual style atlas from sanitized local evidence.

Usage:
  python render-visual-atlas.py MANIFEST.json --out GUIDE.pdf
      [--page-size a3|a4|letter] [--css-appendix]

Requires reportlab and Pillow. It never launches a browser or requests a URL.
Default page size is landscape A3. Existing output files are never replaced.

Input contract (paths use forward slashes and stay inside the manifest directory):
{
  "schemaVersion": "1.0", "title": "Visual style guide", "version": "1.0",
  "status": "Proposed", "project": {"name": "Project", "url": "https://..."},
  "notes": ["Global provenance and native PDF printing caveats."],  // optional
  "stylesheet": "styles/site.css",  // optional; required by --css-appendix
  "sheets": [{
    "id": "edit", "title": "Edit page", "status": "Proposed",
    "page": "/items/example/edit", "state": "default",
    "presentation": "annotated",  // default; or specimens-only
    "coordinateUnits": "css-px",  // default; or pdf-pt for native PDF pages
    "viewport": {"width": 390, "height": 844},
    "image": "captures/edit.png",
    "imageCssBounds": {"x": 0, "y": 0, "width": 390, "height": 844},
    "notes": ["Actual local render; sample data."],
    "callouts": [{
      "id": "title", "title": "Page title", "ruleId": "R-page-title",
      "selector": ".page-title",
      "bounds": {"x": 16, "y": 80, "width": 330, "height": 32},
      "styles": {"font-family": "system-ui", "font-size": "26px"},
      "css": ".page-title { font-size: 26px; }",  // optional exact excerpt
      "useWhen": "One live page title.", "enlarge": true
    }],
    "reference": {  // optional; creates a separately labeled comparison page
      "image": "captures/reference.png", "label": "Saved QA reference",
      "viewport": {"width": 390, "height": 844}, "state": "default",
      "notes": ["Data differ; no pixel match claimed."]
    }
  }]
}

imageCssBounds defaults to the entire declared viewport/page. Its coordinates
use coordinateUnits: css-px by default, pdf-pt for native PDF pages. All bounds
have a TOP-LEFT origin and y increases downward, including pdf-pt. Convert native
bottom-left PDF rectangles before writing the manifest. imageCssBounds can also
describe a cropped capture's origin/extent. Actual raster dimensions are read
from the image: declared coordinates and raster pixels are never assumed equal.
Bounds must intersect the captured area. Partially visible targets are labeled.
Sheet notes and partial-capture notes appear in the annotated page header; global
notes appear on the cover. Native point labels never imply CSS measurement. Each
page has at most five callouts and fewer when the content needs more space.
Long callouts continue without dropping styles or CSS. enlarge=true adds an
actual raster crop, not a reconstructed button/table. CSS text may wrap visually;
the separate source stylesheet remains the authoritative copyable code.
presentation=specimens-only renders an actual crop and its details for EVERY
callout, regardless of enlarge. It never prints the full source screenshot or
reference-context image. Use this for component-only button/control catalogs.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

try:
    from PIL import Image
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A3, A4, letter, landscape
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
except ImportError as exc:
    if __name__ == "__main__" and any(flag in sys.argv for flag in ("--help", "-h")):
        print(__doc__)
        raise SystemExit(0)
    raise SystemExit("Visual atlas requires reportlab and Pillow in the selected Python runtime.") from exc


PALETTE = ["#1e5ca7", "#b03227", "#286a43", "#8050a0", "#9a640d"]
INK, MUTED, EDGE, PAPER = "#17253c", "#526078", "#ccd5e1", "#f5f7fa"
PAGE_SIZES = {"a3": landscape(A3), "a4": landscape(A4), "letter": landscape(letter)}
FORBIDDEN_KEY = re.compile(r"^(password|passwd|credentials?|cookies?|authorization|access_token|refresh_token|id_token|session_token|storageState)$", re.I)
SECRET_VALUE = re.compile(r"\b(?:password|passwd|access_token|refresh_token|id_token)\s*[:=]\s*\S+|\bBearer\s+[A-Za-z0-9._~+/-]{8,}|https?://[^\s/]+:[^\s/@]+@", re.I)
TOKEN_VALUE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")


def _required_text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(name + " must be a nonempty string.")


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _rect(value, name):
    if not isinstance(value, dict) or any(not _number(value.get(key)) for key in ("x", "y", "width", "height")) or value["width"] <= 0 or value["height"] <= 0:
        raise ValueError(name + " needs finite x/y and positive width/height.")
    return value


def _viewport(value, name):
    if not isinstance(value, dict) or any(not _number(value.get(key)) or value[key] <= 0 for key in ("width", "height")):
        raise ValueError(name + " needs positive finite width and height.")


def _notes(value, name):
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ValueError(name + " must be an array of strings.")


def safe_local_path(root, value, suffixes=None):
    if not isinstance(value, str) or not value or re.search(r"[:\\\x00-\x1f]", value):
        raise ValueError("Use a relative local path with forward slashes, not a URL or absolute path.")
    relative = Path(value)
    if relative.is_absolute() or any(part in ("..", ".") for part in relative.parts):
        raise ValueError("Local evidence paths may not traverse directories.")
    resolved = (root / relative).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError("Local evidence must stay inside the manifest directory.")
    if not resolved.is_file():
        raise ValueError("A local evidence/source file is missing.")
    if suffixes and resolved.suffix.lower() not in suffixes:
        raise ValueError("Unsupported local evidence/source format.")
    return resolved


def capture_rect(sheet):
    return sheet.get("imageCssBounds", {"x": 0, "y": 0, "width": sheet["viewport"]["width"], "height": sheet["viewport"]["height"]})


def intersection(bounds, capture):
    left, top = max(bounds["x"], capture["x"]), max(bounds["y"], capture["y"])
    right = min(bounds["x"] + bounds["width"], capture["x"] + capture["width"])
    bottom = min(bounds["y"] + bounds["height"], capture["y"] + capture["height"])
    if right <= left or bottom <= top:
        return None
    return {"x": left, "y": top, "width": right - left, "height": bottom - top}


def partially_captured(bounds, capture):
    epsilon = 1e-7 * max(capture["width"], capture["height"], 1)
    return (bounds["x"] < capture["x"] - epsilon or bounds["y"] < capture["y"] - epsilon
            or bounds["x"] + bounds["width"] > capture["x"] + capture["width"] + epsilon
            or bounds["y"] + bounds["height"] > capture["y"] + capture["height"] + epsilon)


def rect_label(bounds):
    number = lambda value: f"{value:.2f}".rstrip("0").rstrip(".")
    return ", ".join(f"{key}={number(bounds[key])}" for key in ("x", "y", "width", "height"))


def validate_manifest(data, root):
    if not isinstance(data, dict) or data.get("schemaVersion") != "1.0":
        raise ValueError("schemaVersion must be 1.0.")
    for key in ("title", "version", "status"):
        _required_text(data.get(key), key)
    if not isinstance(data.get("project"), dict):
        raise ValueError("project must contain a name and optional safe URL.")
    _required_text(data["project"].get("name"), "project.name")
    if data["project"].get("url"):
        _required_text(data["project"]["url"], "project.url")
        url = urlsplit(data["project"]["url"])
        if re.search(r"\s", data["project"]["url"]) or url.scheme not in ("https", "http") or not url.netloc or url.username or url.password or url.query or url.fragment:
            raise ValueError("project.url must be a plain http(s) URL without credentials or query/fragment material.")
    if data.get("stylesheet") is not None:
        stylesheet = safe_local_path(root, data["stylesheet"], {".css"}).read_text(encoding="utf-8")
        if SECRET_VALUE.search(stylesheet) or TOKEN_VALUE.search(stylesheet):
            raise ValueError("Possible credential material is forbidden in the stylesheet source.")
    _notes(data.get("notes", []), "notes")
    if not isinstance(data.get("sheets"), list) or not data["sheets"]:
        raise ValueError("sheets must contain at least one annotated capture.")
    sheet_ids = set()
    for index, sheet in enumerate(data["sheets"]):
        if not isinstance(sheet, dict):
            raise ValueError("Each sheet must be an object.")
        for key in ("id", "title", "status", "page", "state"):
            _required_text(sheet.get(key), f"sheets[{index}].{key}")
        if sheet["id"] in sheet_ids:
            raise ValueError("Duplicate sheet id.")
        sheet_ids.add(sheet["id"])
        _viewport(sheet.get("viewport"), "sheet.viewport")
        if sheet.get("coordinateUnits", "css-px") not in ("css-px", "pdf-pt"):
            raise ValueError("sheet.coordinateUnits must be css-px or pdf-pt.")
        if sheet.get("presentation", "annotated") not in ("annotated", "specimens-only"):
            raise ValueError("sheet.presentation must be annotated or specimens-only.")
        capture = _rect(capture_rect(sheet), "sheet.imageCssBounds")
        image = safe_local_path(root, sheet.get("image"), {".png", ".jpg", ".jpeg", ".webp"})
        with Image.open(image) as opened:
            opened.verify()
        _notes(sheet.get("notes", []), "sheet.notes")
        if not isinstance(sheet.get("callouts"), list) or not sheet["callouts"]:
            raise ValueError("Each sheet needs at least one verified callout.")
        ids = set()
        for callout in sheet["callouts"]:
            if not isinstance(callout, dict):
                raise ValueError("Each callout must be an object.")
            for key in ("id", "title", "ruleId", "selector"):
                _required_text(callout.get(key), "callout." + key)
            if callout["id"] in ids:
                raise ValueError("Duplicate callout id within a sheet.")
            ids.add(callout["id"])
            bounds = _rect(callout.get("bounds"), "callout.bounds")
            if not intersection(bounds, capture):
                raise ValueError("Callout target is outside the captured CSS area: " + callout["id"])
            styles = callout.get("styles")
            if not isinstance(styles, dict) or any(not isinstance(key, str) or not isinstance(value, (str, int, float, bool, type(None))) or isinstance(value, float) and not math.isfinite(value) for key, value in styles.items()):
                raise ValueError("callout.styles must contain flat scalar computed values.")
            for key in ("css", "useWhen"):
                if key in callout and not isinstance(callout[key], str):
                    raise ValueError("callout." + key + " must be text.")
            if "enlarge" in callout and not isinstance(callout["enlarge"], bool):
                raise ValueError("callout.enlarge must be a boolean.")
        reference = sheet.get("reference")
        if reference is not None:
            if not isinstance(reference, dict):
                raise ValueError("sheet.reference must be an object.")
            for key in ("label", "state"):
                _required_text(reference.get(key), "reference." + key)
            _viewport(reference.get("viewport"), "reference.viewport")
            if reference.get("coordinateUnits", "css-px") not in ("css-px", "pdf-pt"):
                raise ValueError("reference.coordinateUnits must be css-px or pdf-pt.")
            reference_image = safe_local_path(root, reference.get("image"), {".png", ".jpg", ".jpeg", ".webp"})
            with Image.open(reference_image) as opened:
                opened.verify()
            _notes(reference.get("notes", []), "reference.notes")
    def scan(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if FORBIDDEN_KEY.fullmatch(key):
                    raise ValueError("Credentials/session fields are forbidden in the manifest.")
                scan(item)
        elif isinstance(value, list):
            for item in value:
                scan(item)
        elif isinstance(value, str) and (SECRET_VALUE.search(value) or TOKEN_VALUE.search(value)):
            raise ValueError("Possible credential/session material is forbidden in the manifest.")
    scan(data)


def scalar(value):
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def register_fonts():
    windows = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    candidates = {
        "AtlasSans": [windows / "arial.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")],
        "AtlasBold": [windows / "arialbd.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")],
        "AtlasMono": [windows / "consola.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")],
    }
    fallback = {"AtlasSans": "Helvetica", "AtlasBold": "Helvetica-Bold", "AtlasMono": "Courier"}
    result = {}
    for name, files in candidates.items():
        for file in files:
            if file.is_file():
                if name not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(name, str(file)))
                result[name] = name
                break
        result.setdefault(name, fallback[name])
    return result


def wrap(value, font, size, width, preserve=False):
    """Wrap all characters without ellipses; code indentation remains visible."""
    output = []
    for source in str(value).split("\n"):
        if not source:
            output.append("")
            continue
        remainder = source.expandtabs(2)
        while pdfmetrics.stringWidth(remainder, font, size) > width:
            low, high = 1, len(remainder)
            while low < high:
                middle = (low + high + 1) // 2
                if pdfmetrics.stringWidth(remainder[:middle], font, size) <= width:
                    low = middle
                else:
                    high = middle - 1
            limit = low
            spaces = [match.start() + 1 for match in re.finditer(r"[ ,;]", remainder[:limit])]
            cut = spaces[-1] if spaces and spaces[-1] > limit * .45 else limit
            output.append(remainder[:cut].rstrip() if not preserve else remainder[:cut])
            remainder = remainder[cut:] if preserve else remainder[cut:].lstrip()
        output.append(remainder)
    return output


def css_to_pdf(bounds, capture, display):
    """Map CSS coordinates through actual screenshot proportions into PDF points."""
    visible = intersection(bounds, capture)
    if not visible:
        raise ValueError("A target has no visible intersection with its capture.")
    x, y, width, height = display
    left = x + (visible["x"] - capture["x"]) / capture["width"] * width
    top = y + height - (visible["y"] - capture["y"]) / capture["height"] * height
    return (left, top - visible["height"] / capture["height"] * height, visible["width"] / capture["width"] * width, visible["height"] / capture["height"] * height)


def css_to_raster(bounds, capture, image_size):
    visible = intersection(bounds, capture)
    if not visible:
        raise ValueError("A target has no visible intersection with its capture.")
    width, height = image_size
    left = max(0, math.floor((visible["x"] - capture["x"]) / capture["width"] * width))
    top = max(0, math.floor((visible["y"] - capture["y"]) / capture["height"] * height))
    right = min(width, math.ceil((visible["x"] + visible["width"] - capture["x"]) / capture["width"] * width))
    bottom = min(height, math.ceil((visible["y"] + visible["height"] - capture["y"]) / capture["height"] * height))
    return (left, top, right, bottom)


@dataclass
class Card:
    callout: dict
    number: int
    header: list
    left: list
    right: list
    height: float
    part: int = 1
    parts: int = 1


class Atlas:
    def __init__(self, data, root, page_size="a3", css_appendix=False):
        validate_manifest(data, root)
        if css_appendix and not data.get("stylesheet"):
            raise ValueError("--css-appendix requires a local stylesheet in the manifest.")
        self.data, self.root = data, root
        self.width, self.height = PAGE_SIZES[page_size]
        self.margin, self.footer_y = 30, 22
        self.fonts = register_fonts()
        self.body, self.bold, self.mono = self.fonts["AtlasSans"], self.fonts["AtlasBold"], self.fonts["AtlasMono"]
        self.buffer = BytesIO()
        self.canvas = canvas.Canvas(self.buffer, pagesize=(self.width, self.height), pageCompression=1)
        self.canvas.setTitle(data["title"])
        self.canvas.setAuthor("Web Style System")
        self.canvas.setSubject("Annotated rendered evidence and supplied computed values; approval status is explicit.")
        self.page_number = 0
        self.records = []
        self.appendix = css_appendix

    def line(self, value, x, y, font=None, size=12, color=INK):
        self.canvas.setFillColor(colors.HexColor(color))
        self.canvas.setFont(font or self.body, size)
        self.canvas.drawString(x, y, str(value))

    def footer(self):
        self.canvas.setStrokeColor(colors.HexColor(EDGE))
        self.canvas.line(self.margin, 32, self.width - self.margin, 32)
        label = f"{self.data['project']['name']} | {self.data['version']} | {self.data['status']}"
        for line in wrap(label, self.body, 9, self.width - 2 * self.margin - 60)[:1]:
            self.line(line, self.margin, 18, size=9, color=MUTED)
        self.canvas.setFont(self.body, 9)
        self.canvas.drawRightString(self.width - self.margin, 18, str(self.page_number))

    def begin(self, title, label, metadata=None):
        if self.page_number:
            self.footer()
            self.canvas.showPage()
        self.page_number += 1
        self.canvas.bookmarkPage(f"page-{self.page_number}")
        self.canvas.addOutlineEntry(title, f"page-{self.page_number}", level=0)
        self.canvas.setFillColor(colors.HexColor("#254d83"))
        self.canvas.rect(0, self.height - 7, self.width, 7, fill=1, stroke=0)
        y = self.height - 29
        self.line(label, self.margin, y, self.bold, 9, MUTED)
        y -= 24
        for item in wrap(title, self.bold, 19, self.width - 2 * self.margin):
            self.line(item, self.margin, y, self.bold, 19)
            y -= 23
        for entry in metadata or []:
            for item in wrap(entry, self.body, 10, self.width - 2 * self.margin):
                self.line(item, self.margin, y, size=10, color=MUTED)
                y -= 13
        return y - 13

    def body_page(self, title, paragraphs, label="VISUAL STYLE ATLAS"):
        y = self.begin(title, label)
        for paragraph in paragraphs:
            for item in wrap(paragraph, self.body, 12, self.width - 2 * self.margin):
                if y < 62:
                    y = self.begin(title + " - continued", label)
                self.line(item, self.margin, y, size=12)
                y -= 17
            y -= 10

    def image(self, file, box, image=None):
        source = image or Image.open(file)
        source.load()
        x, y, width, height = box
        scale = min(width / source.width, height / source.height)
        dw, dh = source.width * scale, source.height * scale
        display = (x + (width - dw) / 2, y + height - dh, dw, dh)
        self.canvas.drawImage(ImageReader(source), *display, mask="auto")
        self.canvas.setStrokeColor(colors.HexColor(EDGE))
        self.canvas.setLineWidth(.6)
        self.canvas.rect(*display, fill=0, stroke=1)
        if image is None:
            source.close()
        return display

    def card_parts(self, callout, number, width, max_height):
        inner = width - 24
        column = (inner - 20) / 2
        header = wrap(f"{number}. {callout['title']}", self.bold, 13, inner - 26)
        header += wrap(f"{callout['ruleId']} | {callout['selector']}", self.body, 10, inner - 26)
        header_height = 18 + len(header) * 15
        if header_height + 40 >= max_height:
            raise ValueError("A callout's title/selector is too long for this page size.")
        priority = ["font-family", "font-size", "line-height", "font-weight", "color", "background-color", "border", "border-radius", "padding", "gap"]
        styles = sorted(callout["styles"].items(), key=lambda pair: (priority.index(pair[0]) if pair[0] in priority else len(priority), pair[0]))
        left = []
        for key, value in styles:
            left.extend(wrap(f"{key}: {scalar(value)}", self.body, 12, column))
        if not left:
            left = ["No computed values supplied."]
        right = []
        if callout.get("useWhen"):
            right.append(("body", "Use when"))
            right.extend(("body", line) for line in wrap(callout["useWhen"], self.body, 11, column))
            right.append(("body", ""))
        if callout.get("css"):
            right.append(("body", "CSS excerpt (source syntax)"))
            right.extend(("code", line) for line in wrap(callout["css"], self.mono, 10.5, column, preserve=True))
        else:
            right.append(("body", "No CSS excerpt supplied."))
        left_limit = max(1, int((max_height - header_height - 24) / 15))
        right_limit = max(1, int((max_height - header_height - 24) / 14))
        total = max(1, math.ceil(len(left) / left_limit), math.ceil(len(right) / right_limit))
        result = []
        for part in range(total):
            lpart, rpart = left[part * left_limit:(part + 1) * left_limit], right[part * right_limit:(part + 1) * right_limit]
            height = header_height + max(len(lpart) * 15, len(rpart) * 14, 15) + 24
            result.append(Card(callout, number, header, lpart, rpart, height, part + 1, total))
        return result

    def draw_card(self, card, x, top, width, color):
        bottom = top - card.height
        self.canvas.setFillColor(colors.HexColor("#ffffff"))
        self.canvas.setStrokeColor(colors.HexColor(color))
        self.canvas.setLineWidth(1)
        self.canvas.roundRect(x, bottom, width, card.height, 7, fill=1, stroke=1)
        self.canvas.setFillColor(colors.HexColor(color))
        self.canvas.circle(x + 17, top - 20, 10, fill=1, stroke=0)
        self.canvas.setFillColor(colors.white)
        self.canvas.setFont(self.bold, 10)
        self.canvas.drawCentredString(x + 17, top - 23.5, str(card.number))
        y = top - 20
        title_count = len(wrap(f"{card.number}. {card.callout['title']}", self.bold, 13, width - 50))
        for index, line in enumerate(card.header):
            self.line(line, x + 34, y, self.bold if index < title_count else self.body, 13 if index < title_count else 10, color if index < title_count else MUTED)
            y -= 15
        if card.parts > 1:
            self.line(f"Callout continuation {card.part}/{card.parts}", x + 12, y, size=9, color=MUTED)
            y -= 14
        else:
            y -= 4
        inner = width - 24
        column = (inner - 20) / 2
        left_y, right_y = y, y
        for item in card.left:
            self.line(item, x + 12, left_y, size=12)
            left_y -= 15
        if card.right:
            self.canvas.setFillColor(colors.HexColor(PAPER))
            self.canvas.roundRect(x + 12 + column + 10, bottom + 9, column + 10, max(20, y - bottom - 2), 4, fill=1, stroke=0)
        for kind, item in card.right:
            self.line(item, x + 12 + column + 20, right_y, self.mono if kind == "code" else self.body, 10.5 if kind == "code" else 11, INK)
            right_y -= 14
        return (x, top - card.height / 2)

    def arrow(self, start, end, color):
        self.canvas.setStrokeColor(colors.HexColor(color))
        self.canvas.setFillColor(colors.HexColor(color))
        self.canvas.setLineWidth(1.3)
        self.canvas.line(start[0], start[1], end[0], end[1])
        angle = math.atan2(end[1] - start[1], end[0] - start[0])
        length, spread = 7, math.pi / 7
        path = self.canvas.beginPath()
        path.moveTo(*end)
        path.lineTo(end[0] - length * math.cos(angle - spread), end[1] - length * math.sin(angle - spread))
        path.lineTo(end[0] - length * math.cos(angle + spread), end[1] - length * math.sin(angle + spread))
        path.close()
        self.canvas.drawPath(path, fill=1, stroke=0)

    def sheet(self, sheet):
        if sheet.get("presentation", "annotated") == "specimens-only":
            for number, callout in enumerate(sheet["callouts"], 1):
                self.specimen(sheet, callout, number)
            return
        image_path = safe_local_path(self.root, sheet["image"])
        with Image.open(image_path) as source:
            raster = source.size
        capture = capture_rect(sheet)
        screenshot_col = min(310, (self.width - 2 * self.margin) * .3)
        card_x = self.margin + screenshot_col + 34
        card_width = self.width - self.margin - card_x
        native = sheet.get("coordinateUnits", "css-px") == "pdf-pt"
        viewport_label = "PDF page (pt)" if native else "CSS viewport"
        capture_label = "PDF capture (pt)" if native else "CSS capture"
        metadata = [f"{sheet['status']} | {sheet['page']} | state: {sheet['state']}", f"{viewport_label}: {sheet['viewport']['width']} x {sheet['viewport']['height']} | Actual raster: {raster[0]} x {raster[1]} px | {capture_label}: {capture['x']}, {capture['y']}, {capture['width']} x {capture['height']}"]
        metadata.extend("Note: " + note for note in sheet.get("notes", []))
        for item in sheet["callouts"]:
            if partially_captured(item["bounds"], capture):
                metadata.append(f"Note: {item['id']}: only the target's visible intersection is captured; offscreen content is not reconstructed.")
        # Header geometry is calculated once without creating a throwaway page.
        title_lines = len(wrap(sheet["title"], self.bold, 19, self.width - 2 * self.margin))
        meta_lines = sum(len(wrap(item, self.body, 10, self.width - 2 * self.margin)) for item in metadata)
        content_top = self.height - 29 - 24 - title_lines * 23 - meta_lines * 13 - 13
        available = content_top - 60
        if available < 140:
            raise ValueError("Sheet header notes leave too little annotation space; move global provenance to top-level notes or choose a larger page size.")
        parts = []
        for number, callout in enumerate(sheet["callouts"], 1):
            parts.extend(self.card_parts(callout, number, card_width, available))
        groups, group, used = [], [], 0
        for card in parts:
            gap = 10 if group else 0
            if group and (len(group) >= 5 or used + gap + card.height > available):
                groups.append(group)
                group, used, gap = [], 0, 0
            group.append(card)
            used += gap + card.height
        if group:
            groups.append(group)
        for page_index, cards in enumerate(groups, 1):
            top = self.begin(sheet["title"], f"ANNOTATED RENDERED EVIDENCE | sheet {page_index}/{len(groups)}", metadata)
            display = self.image(image_path, (self.margin, 60, screenshot_col, top - 60))
            cursor = top
            record = {"page": self.page_number, "sheet": sheet["id"], "callouts": []}
            for card in cards:
                color = PALETTE[(card.number - 1) % len(PALETTE)]
                start = (card_x - 5, cursor - card.height / 2)
                box = css_to_pdf(card.callout["bounds"], capture, display)
                self.canvas.setStrokeColor(colors.HexColor(color))
                self.canvas.setLineWidth(1.4)
                self.canvas.rect(*box, fill=0, stroke=1)
                target = (box[0] + box[2], box[1] + box[3] / 2)
                self.arrow(start, target, color)
                badge_x = min(display[0] + display[2] - 9, max(display[0] + 9, box[0] + 8))
                badge_y = min(display[1] + display[3] - 9, box[1] + box[3] + 8)
                self.canvas.setFillColor(colors.HexColor(color))
                self.canvas.circle(badge_x, badge_y, 9, fill=1, stroke=0)
                self.canvas.setFillColor(colors.white)
                self.canvas.setFont(self.bold, 9)
                self.canvas.drawCentredString(badge_x, badge_y - 3, str(card.number))
                self.draw_card(card, card_x, cursor, card_width, color)
                visible = intersection(card.callout["bounds"], capture)
                record["callouts"].append({"id": card.callout["id"], "number": card.number, "part": card.part, "parts": card.parts, "visibleBounds": visible, "targetPdf": box, "cardPdf": [card_x, cursor - card.height, card_width, card.height], "partial": partially_captured(card.callout["bounds"], capture)})
                cursor -= card.height + 10
            self.records.append(record)
        if sheet.get("reference"):
            self.comparison(sheet)
        for number, item in enumerate(sheet["callouts"], 1):
            if item.get("enlarge"):
                self.specimen(sheet, item, number)

    def comparison(self, sheet):
        reference = sheet["reference"]
        metadata = ["Status labels and capture conditions are retained. No visual match is inferred from this comparison."]
        metadata.extend("Reference note: " + note for note in reference.get("notes", []))
        top = self.begin(sheet["title"] + " - reference comparison", "SUPPLIED REFERENCE / RENDERED EXAMPLE", metadata)
        if top < 240:
            raise ValueError("Reference notes leave too little comparison space; move global provenance to top-level notes.")
        gap = 30
        box_width = (self.width - 2 * self.margin - gap) / 2
        for x, data, label in [(self.margin, reference, reference["label"]), (self.margin + box_width + gap, sheet, "Rendered example | " + sheet["status"])]:
            self.line(label, x, top, self.bold, 12)
            unit_label = "PDF page (pt)" if data.get("coordinateUnits", "css-px") == "pdf-pt" else "CSS px"
            info = f"{unit_label}: {data['viewport']['width']} x {data['viewport']['height']} | state: {data['state']}"
            self.line(info, x, top - 18, size=10, color=MUTED)
            self.image(safe_local_path(self.root, data["image"]), (x, 60, box_width, top - 92))

    def specimen(self, sheet, callout, number):
        image_path = safe_local_path(self.root, sheet["image"])
        with Image.open(image_path) as source:
            source.load()
            pixel_box = css_to_raster(callout["bounds"], capture_rect(sheet), source.size)
            crop = source.crop(pixel_box).convert("RGB")
        bounds_label = "PDF bounds (pt)" if sheet.get("coordinateUnits", "css-px") == "pdf-pt" else "CSS bounds"
        metadata = [f"{sheet['status']} | {sheet['page']} | {callout['ruleId']} | {callout['selector']}", f"{bounds_label}: {rect_label(callout['bounds'])} | actual raster crop: {crop.width} x {crop.height} px. No control was reconstructed."]
        if sheet.get("presentation", "annotated") == "specimens-only":
            metadata.extend("Note: " + note for note in sheet.get("notes", []))
            if partially_captured(callout["bounds"], capture_rect(sheet)):
                metadata.append("Note: only the target's visible intersection is captured; offscreen content is not reconstructed.")
        top = self.begin(callout["title"] + " - actual specimen", "ENLARGED SOURCE CROP", metadata)
        col_width = (self.width - 2 * self.margin - 30) * .5
        card_x, card_width = self.margin + col_width + 30, self.width - 2 * self.margin - col_width - 30
        cards = self.card_parts(callout, number, card_width, top - 60)
        for index, card in enumerate(cards):
            if index:
                top = self.begin(callout["title"] + " - specimen details continued", "ENLARGED SOURCE CROP", [f"{sheet['status']} | {callout['ruleId']} | Same actual raster crop."])
            max_width, max_height = min(col_width, crop.width * 3), min(top - 95, crop.height * 3)
            self.image(None, (self.margin + (col_width - max_width) / 2, top - 12 - max_height, max_width, max_height), image=crop)
            self.draw_card(card, card_x, top, card_width, PALETTE[(number - 1) % len(PALETTE)])
        crop.close()

    def stylesheet(self):
        source = safe_local_path(self.root, self.data["stylesheet"], {".css"})
        raw = source.read_text(encoding="utf-8")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        top = self.begin("Shared stylesheet - raw CSS", "SOURCE APPENDIX", [self.data["stylesheet"], "SHA-256: " + digest, "Visual wrapping may change extracted line breaks. Use the separate .css file for exact copying."])
        y = top
        for source_line in raw.split("\n"):
            for item in wrap(source_line, self.mono, 10.5, self.width - 2 * self.margin, preserve=True):
                if y < 60:
                    y = self.begin("Shared stylesheet - continued", "SOURCE APPENDIX", [self.data["stylesheet"], "SHA-256: " + digest])
                self.line(item, self.margin, y, self.mono, 10.5)
                y -= 14

    def build(self):
        cover = [f"Project: {self.data['project']['name']} | version: {self.data['version']} | status: {self.data['status']}", "On annotated pages, numbered arrows connect rendered objects to supplied measured style values, a CSS selector or native PDF role, and a rule identifier. Specimen-only sheets show actual object crops with the same details. This renderer does not compute or verify those values itself.", "Raster dimensions are read independently of declared coordinates. Each sheet labels CSS pixels or native PDF page points. All coordinate bounds use a top-left origin with y increasing downward; mapping preserves actual image proportions.", "Enlarged specimens are crops from the same supplied image. Proposed, observed and approved statuses are labels from the manifest; this PDF does not grant approval or certify application behavior.", "Images and reading fonts are embedded for offline review. CSS excerpts retain source syntax; a separate stylesheet, when supplied, remains the authoritative executable CSS. Native PDF roles do not imply CSS classes."]
        cover.extend(self.data.get("notes", []))
        self.body_page(self.data["title"], cover)
        for sheet in self.data["sheets"]:
            self.sheet(sheet)
        if self.appendix:
            self.stylesheet()
        self.footer()
        self.canvas.save()
        return self.buffer.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--page-size", choices=PAGE_SIZES, default="a3")
    parser.add_argument("--css-appendix", action="store_true")
    args = parser.parse_args(argv)
    if args.out.exists():
        raise ValueError("Output already exists; choose a new PDF path.")
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    atlas = Atlas(data, args.manifest.resolve().parent, args.page_size, args.css_appendix)
    result = atlas.build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("xb") as handle:
        handle.write(result)
    print(json.dumps({"output": str(args.out), "bytes": len(result), "pages": atlas.page_number, "pageSize": args.page_size, "annotatedPages": len(atlas.records), "calloutSegments": sum(len(item["callouts"]) for item in atlas.records)}))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError, KeyError) as exc:
        raise SystemExit("Visual atlas not generated: " + str(exc)) from exc
