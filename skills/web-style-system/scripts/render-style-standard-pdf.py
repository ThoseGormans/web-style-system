#!/usr/bin/env python3
"""Render a positive style standard and local examples as an offline PDF.

Optional runtime dependencies: reportlab, Pillow. No network/browser access.
Input is style-standard-1.0; this is not a page audit or implementation plan.
"""
from __future__ import annotations

import argparse
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re

try:
    from PIL import Image
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import ImageReader
except ImportError:
    raise SystemExit("Style PDF rendering needs optional Python packages reportlab and Pillow.")

WIDTH, HEIGHT, MARGIN, BOTTOM = 390, 920, 24, 54
INK, MUTED, ACCENT, EDGE = "#17212f", "#516073", "#244e85", "#d5dce4"
FORBIDDEN = re.compile(r"^(?:password|passwd|secret|credentials?|authorization|cookies?|access[_-]?token|refresh[_-]?token|id[_-]?token|session[_-]?(?:cookie|token|storage)|storageState|auth0UserId)$", re.I)
SECRET = re.compile(r"\b(?:password|passwd|access_token|refresh_token|id_token)\s*[:=]\s*\S+|\bBearer\s+\S{8,}|https?://[^\s/]+:[^\s/@]+@|\bauth0\|[A-Za-z0-9]+|\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b", re.I)


def clean(value):
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(value if value is not None else ""))


def safe_scan(value):
    if isinstance(value, dict):
        for key, entry in value.items():
            if FORBIDDEN.fullmatch(str(key)):
                raise ValueError("Credential/session structured fields are forbidden.")
            safe_scan(entry)
    elif isinstance(value, list):
        for entry in value:
            safe_scan(entry)
    elif isinstance(value, str) and SECRET.search(value):
        raise ValueError("Possible credential/session material is forbidden.")


def local_file(root, value, suffixes):
    if not isinstance(value, str) or not value or re.search(r"[:\\?#\x00-\x1f]", value):
        raise ValueError("Artifact paths must be relative local paths without query or fragment.")
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Artifact paths must stay inside the style-standard directory.")
    result = (root / relative).resolve()
    if not result.is_relative_to(root.resolve()) or result.suffix.lower() not in suffixes or not result.is_file():
        raise ValueError("A contained local artifact is missing or has the wrong file type.")
    return result


def image_file(root, value):
    result = local_file(root, value, {".png", ".jpg", ".jpeg", ".webp"})
    with Image.open(result) as image:
        image.verify()
    return result


def require_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(label + " must be a non-empty string.")


def style_values(value, label):
    if not isinstance(value, dict):
        raise ValueError(label + " must be an object.")
    for key, item in value.items():
        require_text(key, label + " property")
        if not isinstance(item, (str, int, float)) or isinstance(item, bool) or (isinstance(item, (int, float)) and not math.isfinite(item)):
            raise ValueError(label + " values must be finite numbers or strings.")


def validate(data, root):
    if not isinstance(data, dict) or data.get("schemaVersion") != "style-standard-1.0":
        raise ValueError("Input must be a style-standard-1.0 object.")
    for key in ["id", "version", "createdAt", "stylesheet"]:
        require_text(data.get(key), key)
    if data.get("status") not in {"Proposed", "Approved"}:
        raise ValueError("Standard status must be Proposed or Approved.")
    if not isinstance(data.get("project"), dict):
        raise ValueError("Project metadata is required.")
    require_text(data["project"].get("name"), "project.name")
    require_text(data["project"].get("url"), "project.url")
    if not re.fullmatch(r"https?://[^\s?#]+", data["project"]["url"]) or "@" in data["project"]["url"]:
        raise ValueError("Project URL must be plain http(s) without credentials, query or fragment.")
    if not isinstance(data.get("scope"), dict) or data["scope"].get("stage") != "define":
        raise ValueError("This renderer accepts the define stage only.")
    require_text(data["scope"].get("note"), "scope.note")
    local_file(root, data["stylesheet"], {".css"})
    for key in ["basis", "tokens", "typography", "rules", "exceptions", "recipes"]:
        if not isinstance(data.get(key), list):
            raise ValueError(key + " must be an array.")
    rule_ids = set()
    for rule in data["rules"]:
        if not isinstance(rule, dict):
            raise ValueError("Rules must be objects.")
        for key in ["id", "name", "family", "useWhen", "avoidWhen"]:
            require_text(rule.get(key), "rule." + key)
        if rule["id"] in rule_ids:
            raise ValueError("Rule IDs must be unique.")
        rule_ids.add(rule["id"])
        if rule.get("status") not in {"Proposed", "Approved", "Not-defined"}:
            raise ValueError("Invalid rule status.")
        if not isinstance(rule.get("selectors"), list) or any(not isinstance(v, str) for v in rule["selectors"]):
            raise ValueError("Rule selectors must be an array of strings.")
        style_values(rule.get("styles"), "rule.styles")
        if not isinstance(rule.get("states", {}), dict):
            raise ValueError("Rule states must be an object.")
        for name, values in rule.get("states", {}).items():
            require_text(name, "state name")
            style_values(values, "state styles")
    for token in data["tokens"]:
        if not isinstance(token, dict):
            raise ValueError("Tokens must be objects.")
        for key in ["name", "role", "status"]:
            require_text(token.get(key), "token." + key)
        style_values({"value": token.get("value")}, "token")
    for role in data["typography"]:
        if not isinstance(role, dict):
            raise ValueError("Typography roles must be objects.")
        for key in ["id", "name", "selector", "fontFamily", "useWhen"]:
            require_text(role.get(key), "typography." + key)
        for key in ["fontSize", "lineHeight", "fontWeight"]:
            value = role.get(key)
            if value is None or isinstance(value, bool) or not isinstance(value, (str, int, float)):
                raise ValueError("Typography sizes, leading and weights must be explicit strings or numbers.")
            require_text(str(value), "typography." + key)
    for row in data["basis"]:
        if not isinstance(row, dict) or any(not isinstance(row.get(k, ""), str) for k in ["title", "source", "note"]):
            raise ValueError("Basis entries must contain text fields.")
    for row in data["exceptions"]:
        if not isinstance(row, dict) or any(not isinstance(row.get(k, ""), str) for k in ["id", "title", "detail", "status"]):
            raise ValueError("Exceptions must contain text fields.")
    for recipe in data["recipes"]:
        if not isinstance(recipe, dict):
            raise ValueError("Recipes must be objects.")
        for key in ["id", "title", "path"]:
            require_text(recipe.get(key), "recipe." + key)
        local_file(root, recipe["path"], {".html", ".htm"})
        if not isinstance(recipe.get("ruleIds"), list) or any(v not in rule_ids for v in recipe["ruleIds"]):
            raise ValueError("Recipe rules must reference known rule IDs.")
        if not isinstance(recipe.get("notes"), list) or any(not isinstance(v, str) for v in recipe["notes"]):
            raise ValueError("Recipe notes must be an array of strings.")
    visuals = data.get("visuals", {})
    if not isinstance(visuals, dict) or not isinstance(visuals.get("examples", []), list) or not isinstance(visuals.get("referencePairs", []), list):
        raise ValueError("Visuals must contain example and reference-pair arrays.")
    for entry in visuals.get("examples", []):
        if not isinstance(entry, dict):
            raise ValueError("Visual examples must be objects.")
        require_text(entry.get("title"), "visual example title")
        image_file(root, entry.get("path"))
        if not isinstance(entry.get("notes", ""), (str, list)):
            raise ValueError("Visual notes must be text or an array of text.")
    for pair in visuals.get("referencePairs", []):
        if not isinstance(pair, dict):
            raise ValueError("Reference pairs must be objects.")
        require_text(pair.get("title"), "reference pair title")
        for side in ["current", "proposed"]:
            if not isinstance(pair.get(side), dict):
                raise ValueError("Reference pairs need current and proposed image entries.")
            image_file(root, pair[side].get("path"))
            require_text(pair[side].get("label"), "reference pair label")
    safe_scan(data)


def register_fonts():
    candidates = [
        (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/arial.ttf", Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/arialbd.ttf"),
        (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")),
        (Path("/System/Library/Fonts/Supplemental/Arial.ttf"), Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")),
    ]
    for regular, bold in candidates:
        if regular.is_file() and bold.is_file():
            pdfmetrics.registerFont(TTFont("StyleReading", str(regular)))
            pdfmetrics.registerFont(TTFont("StyleReadingBold", str(bold)))
            return "StyleReading", "StyleReadingBold"
    raise ValueError("An embeddable Arial or DejaVu Sans regular/bold reading font is required.")


def wrap(value, font, size, width):
    lines = []
    for paragraph in clean(value).split("\n"):
        current = ""
        for word in paragraph.split():
            candidate = (current + " " + word).strip()
            if pdfmetrics.stringWidth(candidate, font, size) <= width:
                current = candidate
                continue
            if current:
                lines.append(current)
                current = ""
            for char in word:
                if current and pdfmetrics.stringWidth(current + char, font, size) > width:
                    lines.append(current)
                    current = ""
                current += char
        lines.append(current)
    return lines or [""]


class StylePDF:
    def __init__(self, data, root):
        self.data, self.root = data, root
        self.buffer = BytesIO()
        self.canvas = canvas.Canvas(self.buffer, pagesize=(WIDTH, HEIGHT), pageCompression=1)
        self.body, self.bold = register_fonts()
        self.number, self.y, self.section = 0, 0, "Style standard"
        self.canvas.setTitle(clean(data["project"]["name"]) + " — style standard " + clean(data["version"]))
        self.canvas.setAuthor("Web Style System")
        self.canvas.setSubject("Part 1 positive visual rules, shared stylesheet and example recipes; approval status is explicit.")
        self.tokens = {item["name"]: item["value"] for item in data["tokens"]}

    def footer(self):
        self.canvas.setStrokeColor(HexColor(EDGE))
        self.canvas.line(MARGIN, 33, WIDTH - MARGIN, 33)
        self.canvas.setFillColor(HexColor(MUTED))
        self.canvas.setFont(self.body, 8.5)
        self.canvas.drawString(MARGIN, 19, "Style " + clean(self.data["version"]) + " | " + clean(self.data["status"]))
        self.canvas.drawRightString(WIDTH - MARGIN, 19, str(self.number))

    def start(self, title, eyebrow="PART 1 — STYLE DEFINITION"):
        if self.number:
            self.footer()
            self.canvas.showPage()
        self.number += 1
        self.section = clean(title)
        self.canvas.bookmarkPage("page-" + str(self.number))
        self.canvas.addOutlineEntry(clean(title)[:100], "page-" + str(self.number), level=0)
        self.canvas.setFillColor(HexColor(ACCENT))
        self.canvas.rect(0, HEIGHT - 7, WIDTH, 7, stroke=0, fill=1)
        self.y = HEIGHT - 34
        self.draw_lines(wrap(eyebrow, self.bold, 9, WIDTH - 2 * MARGIN), self.bold, 9, 12, MUTED)
        self.y -= 7
        self.draw_lines(wrap(title, self.bold, 19, WIDTH - 2 * MARGIN), self.bold, 19, 24, INK)
        self.y -= 16

    def ensure(self, height):
        if self.y - height < BOTTOM:
            self.start(self.section.removesuffix(" — continued") + " — continued")

    def draw_lines(self, lines, font, size, leading, color, x=MARGIN):
        self.canvas.setFillColor(HexColor(color))
        self.canvas.setFont(font, size)
        for line in lines:
            self.canvas.drawString(x, self.y, line)
            self.y -= leading

    def paragraph(self, value, size=11, bold=False, color=INK, gap=6, leading=None):
        font = self.bold if bold else self.body
        leading = leading or size * 1.4
        lines = wrap(value, font, size, WIDTH - 2 * MARGIN)
        if len(lines) * leading + gap < HEIGHT - 180:
            self.ensure(len(lines) * leading + gap)
        for line in lines:
            self.ensure(leading)
            self.draw_lines([line], font, size, leading, color)
        self.y -= gap

    def heading(self, title):
        self.ensure(55)
        self.paragraph(title, size=12.5, bold=True, gap=6)

    def style_rows(self, values):
        if not values:
            self.paragraph("No style defined for this role; its status remains explicit.", size=10.5, color=MUTED)
            return
        pending = ""
        for key, value in values.items():
            display = clean(value)
            match = re.fullmatch(r"var\((--[A-Za-z0-9_-]+)\)", display)
            if match and match[1] in self.tokens:
                display += " → " + clean(self.tokens[match[1]])
            entry = clean(key) + ": " + display
            candidate = pending + ("  |  " if pending else "") + entry
            if pending and pdfmetrics.stringWidth(candidate, self.body, 10.5) > WIDTH - 2 * MARGIN:
                self.paragraph(pending, size=10.5, leading=14, gap=3)
                pending = ""
            if pdfmetrics.stringWidth(entry, self.body, 10.5) > WIDTH - 2 * MARGIN:
                self.paragraph(entry, size=10.5, leading=14, gap=3)
            else:
                pending += ("  |  " if pending else "") + entry
        if pending:
            self.paragraph(pending, size=10.5, leading=14, gap=3)
        self.y -= 4

    def notes(self, value):
        for note in value if isinstance(value, list) else [value]:
            if note:
                self.paragraph(note, size=10.5, color=MUTED)

    def picture(self, value, top, bottom):
        with Image.open(image_file(self.root, value)) as image:
            image.load()
            scale = min((WIDTH - 2 * MARGIN) / image.width, (top - bottom) / image.height)
            width, height = image.width * scale, image.height * scale
            left = (WIDTH - width) / 2
            self.canvas.drawImage(ImageReader(image), left, top - height, width=width, height=height, mask="auto")
            self.canvas.setStrokeColor(HexColor(EDGE))
            self.canvas.rect(left, top - height, width, height, stroke=1, fill=0)
            self.y = top - height - 14

    def rule(self, rule, index):
        self.ensure(150)
        self.canvas.bookmarkHorizontalAbsolute("rule-" + rule["id"], self.y + 10)
        self.canvas.addOutlineEntry(str(index) + ". " + clean(rule["name"]), "rule-" + rule["id"], level=1)
        self.canvas.setStrokeColor(HexColor(EDGE))
        self.canvas.line(MARGIN, self.y + 6, WIDTH - MARGIN, self.y + 6)
        self.y -= 13
        self.paragraph(str(index) + ". " + rule["name"], size=16, bold=True, gap=6)
        self.paragraph("Rule: " + rule["id"] + " | " + rule["family"] + " | " + rule["status"], size=9.5, color=MUTED)
        self.paragraph("Use: " + rule["useWhen"])
        self.paragraph("Avoid: " + rule["avoidWhen"], size=10.5)
        self.paragraph("Selectors: " + (", ".join(rule["selectors"]) or "No implemented selector; definition pending."), size=9.5, color=MUTED)
        self.style_rows(rule["styles"])
        for state, styles in rule.get("states", {}).items():
            self.heading(clean(state) + " state")
            self.style_rows(styles)
        if rule.get("basis"):
            self.paragraph("Basis: " + clean(rule["basis"]), size=9.5, color=MUTED)
        if rule.get("exception"):
            self.paragraph("Exception: " + clean(rule["exception"]), size=10, color=MUTED)
        self.y -= 10

    def build(self):
        data = self.data
        self.start(data["project"]["name"] + " style standard")
        self.paragraph("Pack: " + data["id"] + " | version " + data["version"] + " | " + data["status"], bold=True)
        self.paragraph("Recorded: " + data["createdAt"] + " | " + data["project"]["url"], size=10.5, color=MUTED)
        self.paragraph(data["scope"]["note"])
        self.heading("One stylesheet, shared by the examples")
        self.paragraph(data["stylesheet"], size=12, bold=True)
        self.paragraph("The stylesheet owns site tokens and presentation classes. Example pages import that same file. This PDF prints the role rules and token references; it does not execute CSS or establish application behavior.")
        self.paragraph("This is Part 1: the positive visual standard. Affected pages and the implementation/impact plan are separate later documents. All status labels remain subject to owner acceptance.", color=MUTED)
        self.paragraph("Reading fonts and images are embedded for offline use. The report font is not proof of the application's loaded font; the rendered examples demonstrate the actual stylesheet.", size=10.5, color=MUTED)
        self.start("Brand and reference basis")
        for row in data["basis"]:
            self.ensure(70)
            self.paragraph(row.get("title", "Reference"), bold=True, gap=4)
            self.paragraph(row.get("source", ""), size=9.5, color=MUTED)
            self.notes(row.get("note", ""))
        self.start("Semantic tokens and colors")
        for token in data["tokens"]:
            value = clean(token["value"])
            swatch = re.fullmatch(r"#(?:[a-fA-F0-9]{3}|[a-fA-F0-9]{6})", value)
            self.ensure(100 if swatch else 70)
            if swatch:
                expanded = "#" + "".join(c * 2 for c in value[1:]) if len(value) == 4 else value
                self.canvas.setFillColor(HexColor(expanded))
                self.canvas.setStrokeColor(HexColor(EDGE))
                self.canvas.rect(MARGIN, self.y - 25, 56, 25, fill=1, stroke=1)
                self.y -= 34
            self.paragraph(token["name"] + ": " + value, size=10.5, bold=True, gap=3)
            self.paragraph(token["role"] + " | " + token["status"], size=10.5, color=MUTED)
        self.start("Typography by role")
        self.paragraph("Sizes, line heights, weights and family stacks are explicit role definitions. Equal roles reuse the same stylesheet class; different semantic roles remain distinct.", size=10.5)
        for role in data["typography"]:
            self.ensure(110)
            self.paragraph(role["name"] + " | " + role["id"], size=12, bold=True, gap=4)
            self.style_rows({"selector": role["selector"], "font-family": role["fontFamily"], "font-size": role["fontSize"], "line-height": role["lineHeight"], "font-weight": role["fontWeight"]})
            self.paragraph(role["useWhen"], size=10.5, color=MUTED)
        self.start("Rule index")
        self.paragraph("Tap a rule to open its definition. PDF bookmarks list every rule.", size=10, color=MUTED)
        for index, rule in enumerate(data["rules"], 1):
            label = str(index) + ". " + rule["name"] + " | " + rule["id"] + " | " + rule["status"]
            height = len(wrap(label, self.body, 10.5, WIDTH - 2 * MARGIN)) * 14.7 + 6
            self.ensure(min(height, HEIGHT - 190))
            top, page = self.y + 11, self.number
            self.paragraph(label, size=10.5, gap=6)
            if page == self.number:
                self.canvas.linkRect("", "rule-" + rule["id"], (MARGIN, self.y, WIDTH - MARGIN, top), relative=0, thickness=0)
        self.start("Positive role rules")
        for index, rule in enumerate(data["rules"], 1):
            self.rule(rule, index)
        self.start("Exceptions and pending definitions")
        if not data["exceptions"]:
            self.paragraph("No separate exceptions were recorded. This does not prove coverage of uninspected component types.", color=MUTED)
        for row in data["exceptions"]:
            self.ensure(85)
            self.paragraph(row.get("id", "") + " | " + row.get("title", "Exception") + " | " + row.get("status", "Unverified"), bold=True)
            self.paragraph(row.get("detail", ""))
        self.start("Example page recipes")
        for recipe in data["recipes"]:
            self.ensure(90)
            self.paragraph(recipe["title"] + " | " + recipe["id"], size=12, bold=True)
            self.paragraph("Page: " + recipe["path"] + " | shared CSS: " + data["stylesheet"], size=10, color=MUTED)
            self.paragraph("Rules: " + ", ".join(recipe["ruleIds"]), size=10)
            self.notes(recipe["notes"])
        for example in data.get("visuals", {}).get("examples", []):
            self.start(example["title"], "RENDERED LOCAL EXAMPLE — STATUS IN CAPTION")
            self.notes(example.get("notes", ""))
            self.picture(example["path"], self.y - 4, 70)
        for pair in data.get("visuals", {}).get("referencePairs", []):
            labels = [pair[side]["label"] for side in ["current", "proposed"]]
            label_lines = max(len(wrap(label, self.bold, 11, WIDTH - 2 * MARGIN)) for label in labels)
            for side, label in zip(["current", "proposed"], labels):
                self.start(pair["title"], "CURRENT / REFERENCE" if side == "current" else "PROPOSED / REVIEW")
                top = self.y
                self.draw_lines(wrap(label, self.bold, 11, WIDTH - 2 * MARGIN), self.bold, 11, 15, ACCENT)
                self.y = top - label_lines * 15 - 12
                self.picture(pair[side]["path"], self.y, 75)
            if pair.get("notes"):
                self.start(pair["title"] + " — comparison notes", "REFERENCE LIMITS")
                self.notes(pair["notes"])
        self.footer()
        self.canvas.save()
        return self.buffer.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("standard", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New PDF; existing files are preserved.")
    args = parser.parse_args(argv)
    if args.out.exists() or args.out.is_symlink():
        raise ValueError("Output already exists; choose a fresh PDF path.")
    data = json.loads(args.standard.read_text(encoding="utf-8"))
    root = args.standard.resolve().parent
    validate(data, root)
    result = StylePDF(data, root).build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("xb") as output:
        output.write(result)
    print(json.dumps({"output": str(args.out), "bytes": len(result), "rules": len(data["rules"]), "tokens": len(data["tokens"]), "status": data["status"]}))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError) as exc:
        raise SystemExit("Style standard PDF not generated: " + str(exc)) from exc
