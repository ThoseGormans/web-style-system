#!/usr/bin/env python3
"""Render a complete visual object catalog with optional sanitized local specimens.

Optional dependencies: reportlab, Pillow. No network or browser access is used.
"""
from __future__ import annotations

import argparse
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
import sys

try:
    from PIL import Image
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import ImageReader
except ImportError:
    raise SystemExit("PDF rendering needs optional Python packages reportlab and Pillow. HTML catalog rendering remains available without them.")

WIDTH, HEIGHT, MARGIN, BOTTOM = 390, 920, 24, 54
INK, MUTED, ACCENT, EDGE = "#17212f", "#516073", "#244e85", "#d5dce4"
FORBIDDEN = re.compile(r"^(?:password|passwd|secret|credentials?|authorization|cookies?|access[_-]?token|refresh[_-]?token|id[_-]?token|session[_-]?(?:cookie|token|storage)|storageState|auth0UserId)$", re.I)
SECRET = re.compile(r"\b(?:password|passwd|access_token|refresh_token|id_token)\s*[:=]\s*\S+|\bBearer\s+\S{8,}|https?://[^\s/]+:[^\s/@]+@|\bauth0\|[A-Za-z0-9]+|\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b", re.I)


def clean(value):
    """Preserve recorded strings, including exact font stacks; replace only controls."""
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(value if value is not None else ""))


def safe_scan(value, location="inventory"):
    if isinstance(value, dict):
        for key, entry in value.items():
            if FORBIDDEN.fullmatch(str(key)):
                raise ValueError("Credential/session structured fields are forbidden in PDF input.")
            safe_scan(entry, location + "." + str(key))
    elif isinstance(value, list):
        for entry in value:
            safe_scan(entry, location)
    elif isinstance(value, str) and SECRET.search(value):
        raise ValueError("Possible credential/session material is forbidden in PDF input.")


def evidence_path(root, value):
    if not isinstance(value, str) or not value or re.search(r"[:\\?#\x00-\x1f]", value):
        raise ValueError("Image paths must be relative local raster paths.")
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Image paths must stay inside the inventory directory.")
    result = (root / relative).resolve()
    if not result.is_relative_to(root.resolve()) or result.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise ValueError("Image paths must resolve to contained PNG, JPEG or WebP files.")
    if not result.is_file():
        raise ValueError("A recorded local image is missing.")
    with Image.open(result) as image:
        image.verify()
    return result


def validate(pack, visuals, root):
    if not isinstance(pack, dict) or not isinstance(pack.get("catalog"), dict):
        raise ValueError("Inventory must contain a catalog object; use validate-pack.mjs for full inventory validation.")
    catalog = pack["catalog"]
    if catalog.get("version") != "1.0" or not isinstance(catalog.get("scopeNote"), str):
        raise ValueError("Catalog version 1.0 and scopeNote are required.")
    if catalog.get("completeness") not in {"partial", "scope-complete"}:
        raise ValueError("Catalog completeness must be partial or scope-complete.")
    for field in ["coverage", "objects", "findings"]:
        if not isinstance(catalog.get(field), list):
            raise ValueError("Catalog coverage, objects and findings must be arrays.")
    ids = set()
    for item in catalog["objects"]:
        if not isinstance(item, dict) or not item.get("id") or item["id"] in ids:
            raise ValueError("Catalog objects require distinct IDs.")
        ids.add(item["id"])
        if not isinstance(item.get("variants"), list) or not isinstance(item.get("standard"), dict):
            raise ValueError("Catalog objects require variants and a standard.")
        if item["standard"].get("status") not in {"Proposed", "Approved", "Not-defined"}:
            raise ValueError("Invalid catalog standard status.")
        state_styles = item["standard"].get("stateStyles", {})
        if not isinstance(state_styles, dict) or any(not isinstance(v, dict) for v in item["variants"]):
            raise ValueError("State styles and variants must be objects.")
        for style in [item["standard"].get("styles", {}), *state_styles.values(), *[v.get("styles", {}) for v in item["variants"]]]:
            if not isinstance(style, dict) or any(not isinstance(v, (str, int, float)) or isinstance(v, bool) or (isinstance(v, (int, float)) and not math.isfinite(v)) for v in style.values()):
                raise ValueError("Style values must be strings or numbers.")
    for finding in catalog["findings"]:
        if not isinstance(finding, dict) or finding.get("objectId") not in ids:
            raise ValueError("Every consistency finding must reference a catalog object.")
        item = next(o for o in catalog["objects"] if o["id"] == finding["objectId"])
        variant_ids = {v.get("id") for v in item["variants"]}
        if not isinstance(finding.get("variantIds", []), list) or any(v not in variant_ids for v in finding.get("variantIds", [])):
            raise ValueError("A consistency finding references an unknown variant.")
    if not isinstance(visuals, dict) or not isinstance(visuals.get("examples", []), list) or not isinstance(visuals.get("specimens", []), list):
        raise ValueError("Visual manifest needs examples and specimens arrays.")
    for field in ["summary", "referenceNotes"]:
        if not isinstance(visuals.get(field, []), list) or any(not isinstance(v, str) for v in visuals.get(field, [])):
            raise ValueError("Visual summary and referenceNotes must be arrays of strings.")
    if "title" in visuals and not isinstance(visuals["title"], str):
        raise ValueError("Visual title must be a string.")
    for example in visuals.get("examples", []):
        if not isinstance(example, dict) or not example.get("title"):
            raise ValueError("Every comparison example needs a title.")
        if any(value not in ids for value in example.get("objectIds", [])):
            raise ValueError("A visual example references an unknown catalog object.")
        if not isinstance(example.get("caption", ""), str):
            raise ValueError("Comparison captions must be strings.")
        for side in ["current", "proposed"]:
            entry = example.get(side)
            if entry is not None and not isinstance(entry, dict):
                raise ValueError("Comparison sides must be image entries or absent.")
            if entry and any(not isinstance(entry.get(field, ""), str) for field in ["label", "notes"]):
                raise ValueError("Comparison labels and notes must be strings.")
            if entry and entry.get("path"):
                evidence_path(root, entry["path"])
    for specimen in visuals.get("specimens", []):
        if not isinstance(specimen, dict) or not specimen.get("title"):
            raise ValueError("Every visual specimen needs a title.")
        if not isinstance(specimen.get("notes", ""), str):
            raise ValueError("Specimen notes must be a string.")
        evidence_path(root, specimen.get("path"))
    safe_scan(pack)
    safe_scan(visuals)


def register_fonts():
    candidates = [
        (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/arial.ttf", Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/arialbd.ttf"),
        (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")),
    ]
    for regular, bold in candidates:
        if regular.is_file() and bold.is_file():
            pdfmetrics.registerFont(TTFont("CatalogReading", str(regular)))
            pdfmetrics.registerFont(TTFont("CatalogReadingBold", str(bold)))
            return "CatalogReading", "CatalogReadingBold"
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
            # Selectors and IDs must wrap even when they contain no spaces.
            for char in word:
                if current and pdfmetrics.stringWidth(current + char, font, size) > width:
                    lines.append(current)
                    current = ""
                current += char
        lines.append(current)
    return lines or [""]


class CatalogPDF:
    def __init__(self, pack, visuals, root, technical=False):
        self.pack, self.visuals, self.root = pack, visuals, root
        self.catalog = pack["catalog"]
        self.technical = technical
        self.reported_findings = 0
        self.buffer = BytesIO()
        self.canvas = canvas.Canvas(self.buffer, pagesize=(WIDTH, HEIGHT), pageCompression=1)
        self.body, self.bold = register_fonts()
        self.canvas.setTitle(clean(visuals.get("title") or str(pack.get("project", {}).get("name", "Website")) + " — visual object catalog"))
        self.canvas.setAuthor("Web Style System")
        self.canvas.setSubject("Recorded visual variants, role standards, consistency findings and coverage limitations.")
        self.number, self.y, self.section = 0, 0, "Visual object catalog"
        self.acceptance = str(pack.get("acceptance", {}).get("status", "pending"))

    def footer(self):
        self.canvas.setStrokeColor(HexColor(EDGE))
        self.canvas.line(MARGIN, 33, WIDTH - MARGIN, 33)
        self.canvas.setFillColor(HexColor(MUTED))
        self.canvas.setFont(self.body, 8.5)
        self.canvas.drawString(MARGIN, 19, "Web Style System | acceptance " + clean(self.acceptance))
        self.canvas.drawRightString(WIDTH - MARGIN, 19, str(self.number))

    def start(self, title, eyebrow="VISUAL OBJECT CATALOG"):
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
            title = self.section.removesuffix(" — continued") + " — continued"
            self.start(title)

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
        height = len(lines) * leading + gap
        if height < HEIGHT - 180:
            self.ensure(height)
        for line in lines:
            self.ensure(leading)
            self.draw_lines([line], font, size, leading, color)
        self.y -= gap

    def heading(self, title):
        self.ensure(55)
        self.paragraph(title, size=12.5, bold=True, gap=6)

    def style_rows(self, values, baseline=None):
        if not values:
            self.paragraph("No style properties recorded.", size=10.5, color=MUTED)
            return
        if not self.technical:
            # Pack short exact property/value pairs together; long font stacks get full width.
            # Changed values refer to the complete baseline printed for this object.
            pending = ""
            for key, value in values.items():
                entry = clean(key) + ": " + clean(value)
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
            self.y -= 3
            return
        for key, value in values.items():
            key_lines = wrap(key, self.bold, 9.5, 104)
            display = clean(value)
            if baseline is not None and key in baseline:
                display += "  [baseline: " + clean(baseline[key]) + "]"
            value_lines = wrap(display, self.body, 10.5, WIDTH - 2 * MARGIN - 114)
            total_lines = max(len(key_lines), len(value_lines))
            height = total_lines * 14 + 6
            if height < HEIGHT - 180:
                self.ensure(height)
            offset = 0
            while offset < total_lines:
                self.ensure(20)
                count = min(total_lines - offset, max(1, int((self.y - BOTTOM - 6) / 14)))
                top = self.y
                chunk = key_lines[offset:offset + count] or (["(continued)"] if offset else [])
                self.draw_lines(chunk, self.bold, 9.5, 14, MUTED)
                self.y = top
                self.draw_lines(value_lines[offset:offset + count], self.body, 10.5, 14, INK, x=MARGIN + 114)
                self.y = top - count * 14 - 6
                offset += count
        self.y -= 4

    def image_box(self, image_path, top, bottom):
        with Image.open(evidence_path(self.root, image_path)) as image:
            image.load()
            scale = min((WIDTH - 2 * MARGIN) / image.width, (top - bottom) / image.height)
            w, h = image.width * scale, image.height * scale
            left = (WIDTH - w) / 2
            self.canvas.drawImage(ImageReader(image), left, top - h, width=w, height=h, mask="auto")
            self.canvas.setStrokeColor(HexColor(EDGE))
            self.canvas.rect(left, top - h, w, h, stroke=1, fill=0)
            self.y = top - h - 14

    def example(self, example):
        labels = [(example.get(side) or {}).get("label", side.title()) for side in ["current", "proposed"]]
        label_lines = max(len(wrap(label, self.bold, 11, WIDTH - 2 * MARGIN)) for label in labels)
        for side, label in zip(["current", "proposed"], labels):
            self.start(example["title"], "CURRENT / REFERENCE" if side == "current" else "PROPOSED / REVIEW")
            entry = example.get(side) or {}
            top = self.y
            self.draw_lines(wrap(label, self.bold, 11, WIDTH - 2 * MARGIN), self.bold, 11, 15, ACCENT)
            self.y = top - label_lines * 15 - 12
            if entry.get("path"):
                self.image_box(entry["path"], self.y, 75)
            else:
                self.paragraph("View unavailable. No visual match can be established.", color=MUTED)
        notes = [example.get("caption", "")]
        if example.get("objectIds"):
            notes.append("Catalog objects: " + ", ".join(example["objectIds"]))
        for side in ["current", "proposed"]:
            value = (example.get(side) or {}).get("notes")
            if value:
                notes.append(side.title() + ": " + clean(value))
        if any(notes):
            self.start(example["title"] + " — notes", "COMPARISON LIMITS")
            for note in notes:
                if note:
                    self.paragraph(note)

    def inline_findings(self, item):
        findings = [f for f in self.catalog["findings"] if f["objectId"] == item["id"]]
        if not findings:
            return
        self.heading("Current differences and proposed consistency (" + str(len(findings)) + ")")
        variants = {v["id"]: v for v in item["variants"]}
        recommendations = set()
        for finding in findings:
            self.ensure(75)
            self.paragraph(str(finding.get("property", "Unrecorded property")) + " | " + str(finding.get("classification", "unverified")), size=11, bold=True, gap=3)
            self.paragraph("Finding: " + str(finding.get("id", "Unrecorded ID")), size=9, color=MUTED, gap=3)
            groups = {}
            for variant_id in finding.get("variantIds", []):
                variant = variants[variant_id]
                values = variant.get("styles", {})
                value = values.get(finding.get("property"), "[not recorded]")
                key = (clean(value), variant.get("visibility", "unverified"))
                group = groups.setdefault(key, {"pages": [], "ids": []})
                group["ids"].append(variant_id)
                for page in variant.get("pageIds", []):
                    if page not in group["pages"]: group["pages"].append(page)
            if not groups:
                self.paragraph("Current values: no variant values recorded for this finding.", size=10, color=MUTED, gap=3)
            for (value, visibility), group in groups.items():
                locations = ", ".join(group["pages"]) if group["pages"] else "no live-page reference"
                self.paragraph("Current: " + value + " — " + locations + " [" + visibility + "]", size=10, leading=13, gap=3)
                if self.technical:
                    self.paragraph("Variants: " + ", ".join(group["ids"]), size=9, color=MUTED, gap=3)
            self.paragraph("Expected standard: " + str(finding.get("expected", "Not defined.")), size=10, bold=True, leading=13, gap=5)
            recommendation = str(finding.get("recommendation", ""))
            if recommendation and recommendation not in recommendations:
                self.paragraph("Review: " + recommendation, size=10, leading=13, gap=5)
                recommendations.add(recommendation)
            if finding.get("decisionId") and finding["decisionId"] != item["standard"].get("decisionId"):
                self.paragraph("Decision: " + finding["decisionId"], size=9, color=MUTED, gap=4)
            self.reported_findings += 1

    def object_detail(self, item, index):
        self.ensure(150)
        self.canvas.bookmarkHorizontalAbsolute("object-" + item["id"], self.y + 10)
        self.canvas.addOutlineEntry(str(index) + ". " + clean(item.get("name", item["id"])), "object-" + item["id"], level=1)
        self.canvas.setStrokeColor(HexColor(EDGE))
        self.canvas.line(MARGIN, self.y + 6, WIDTH - MARGIN, self.y + 6)
        self.y -= 13
        self.paragraph(str(index) + ". " + str(item.get("name", item["id"])), size=17, bold=True, gap=7)
        self.paragraph("ID: " + item["id"] + " | category: " + str(item.get("category", "unspecified")) + " | role: " + str(item.get("semanticRole", "unverified")), size=9.5, color=MUTED)
        if not self.technical:
            self.paragraph("Inventory record: " + item["id"] + " (lookup path on first page).", size=9, color=MUTED, gap=4)
        usage = item.get("usage", {})
        self.paragraph("Use when: " + str(usage.get("useWhen", "Not recorded.")))
        self.paragraph("Avoid when: " + str(usage.get("avoidWhen", "Not recorded.")))
        consistency = item.get("consistency", {})
        self.paragraph("Consistency: " + str(consistency.get("disposition", "unverified")) + ". " + str(consistency.get("rationale", "Not recorded.")), size=10.5)
        standard = item["standard"]
        self.heading("Role standard — " + standard["status"])
        if standard["status"] == "Not-defined":
            self.paragraph("No role standard is defined. Do not infer an approved value.", size=10.5, color=MUTED)
        if standard.get("decisionId"):
            self.paragraph("Decision: " + standard["decisionId"], size=10, color=MUTED)
        if standard["status"] == "Approved":
            self.paragraph("Approval: " + str(standard.get("approvedBy", "provenance missing")) + " | " + str(standard.get("approvedAt", "date missing")), size=10, color=MUTED)
        if standard.get("useWhen") != usage.get("useWhen"):
            self.paragraph("Standard use: " + str(standard.get("useWhen", "Not recorded.")), size=10.5)
        if standard.get("avoidWhen") != usage.get("avoidWhen"):
            self.paragraph("Standard avoid: " + str(standard.get("avoidWhen", "Not recorded.")), size=10.5)
        self.style_rows(standard.get("styles", {}))
        for state, values in standard.get("stateStyles", {}).items():
            self.heading("Standard state: " + state)
            self.style_rows(values)
        self.inline_findings(item)
        variants = item["variants"]
        if not variants:
            self.paragraph("Recorded variants: none. This object remains unobserved or uninspected as its coverage entry explains.", color=MUTED)
        baseline = variants[0].get("styles", {}) if variants else {}
        for n, variant in enumerate(variants):
            self.ensure(80)
            self.heading("Variant " + variant["id"] + " — " + str(variant.get("label", "Recorded variant")))
            if n and not self.technical and variant.get("visibility") == variants[0].get("visibility") and variant.get("state") == variants[0].get("state"):
                self.paragraph("State and visibility: same as baseline " + variants[0]["id"] + ".", size=9.5, color=MUTED, gap=4)
            else:
                self.paragraph("Visibility: " + str(variant.get("visibility", "unverified")) + " | state: " + str(variant.get("state", "unverified")), size=10, gap=4)
            self.paragraph("Pages: " + (", ".join(variant.get("pageIds", [])) or "No live-page reference"), size=10)
            if variant.get("viewport"):
                self.paragraph("Viewport: " + str(variant["viewport"].get("width")) + " × " + str(variant["viewport"].get("height")) + " CSS px", size=10)
            selector = str(variant.get("selector", "Not recorded."))
            if self.technical or (len(selector) < 90 and ":nth-" not in selector):
                self.paragraph("Selector: " + selector, size=9.5, color=MUTED, gap=4)
            values = variant.get("styles", {})
            if n == 0:
                self.paragraph("Complete recorded baseline. Later variants inherit equal recorded properties; every changed, added or unrecorded key is listed.", size=10, color=MUTED, gap=5)
                self.style_rows(values)
            else:
                same = [key for key in baseline if key in values and values[key] == baseline[key]]
                missing = [key for key in baseline if key not in values]
                delta = {key: value for key, value in values.items() if key not in baseline or value != baseline[key]}
                if self.technical:
                    self.paragraph("Baseline " + variants[0]["id"] + ": recorded-equal properties inherit (" + (", ".join(same) or "none") + ").", size=9.5, color=MUTED, gap=4)
                else:
                    self.paragraph("Inherit " + variants[0]["id"] + ", except listed changes / unrecorded keys (" + str(len(same)) + " recorded-equal properties).", size=9.5, color=MUTED, gap=4)
                if missing:
                    self.paragraph("Not recorded here; do not inherit these baseline keys: " + ", ".join(missing) + ".", size=10, color=MUTED)
                if delta:
                    self.style_rows(delta, baseline)
                else:
                    self.paragraph("No changed or added recorded properties.", size=10, color=MUTED)
            for evidence in variant.get("evidence", []) if self.technical else []:
                parts = ["Evidence"]
                for key in ["pageId", "note", "screenshot"]:
                    if evidence.get(key): parts.append(key + ": " + clean(evidence[key]))
                if evidence.get("selector"):
                    parts.append("selector: " + ("same as variant selector" if evidence["selector"] == variant.get("selector") else clean(evidence["selector"])))
                self.paragraph(" | ".join(parts), size=9.5, color=MUTED)
        self.y -= 10

    def build(self):
        project = self.pack.get("project", {}).get("name", "Website")
        self.start(self.visuals.get("title") or str(project) + " — visual object catalog")
        self.paragraph(self.catalog["scopeNote"], size=12)
        self.paragraph("Catalog completeness: " + self.catalog["completeness"] + ". Owner acceptance: " + self.acceptance + ".", bold=True)
        self.paragraph(str(len(self.catalog["objects"])) + " catalog objects; " + str(sum(len(o["variants"]) for o in self.catalog["objects"])) + " recorded variants. Coverage and visibility labels distinguish observations, source-only records, synthetic examples and unknowns.")
        self.paragraph("This is a formatting and usage record. It does not change application workflow, grant approval, certify accessibility or prove a rendered match. Reading fonts are embedded; exact site font stacks are printed as values, not simulated.", color=MUTED)
        self.paragraph("All " + str(len(self.catalog["findings"])) + " consistency findings are placed beside their objects, with current values and page locations. Every style value and variant is retained; equal properties use explicit baseline inheritance.", size=10.5)
        if not self.technical:
            self.paragraph("Human guide: long DOM selectors and technical evidence notes remain in inventory.json → catalog.objects[id] → variants[id]. IDs printed here provide the lookup. Use --technical to include those details in the PDF.", size=10, color=MUTED)
        for note in self.visuals.get("summary", []): self.paragraph(note)
        for note in self.visuals.get("referenceNotes", []): self.paragraph("Reference: " + clean(note), size=10.5, color=MUTED)
        core_rows = {}
        by_object = {item["id"]: item for item in self.catalog["objects"]}
        for finding in self.catalog["findings"]:
            item = by_object[finding["objectId"]]
            role_text = (item.get("name", "") + " " + item.get("semanticRole", "")).lower()
            action_role = any(word in role_text for word in ["primary", "secondary", "cancel"])
            if finding["property"] != "font-size" and not (action_role and finding["property"] in ["color", "background-color", "border-color"]):
                continue
            groups = {}
            for variant in item["variants"]:
                if variant["id"] not in finding["variantIds"]:
                    continue
                value = clean(variant.get("styles", {}).get(finding["property"], "Not recorded"))
                groups.setdefault(value, set()).update(variant.get("pageIds", []))
            current = "; ".join(value + " on " + ", ".join(sorted(pages)) for value, pages in groups.items())
            core_rows[item["name"] + " / " + finding["property"]] = "Current: " + current + ". Proposed: " + clean(finding["expected"])
        if core_rows:
            self.start("Page-to-page consistency matrix")
            self.paragraph("Exact current type sizes and action treatments, with page locations and the proposed rule. These are review candidates, not automatic defects. All other properties and every finding remain beside the full object rules.", size=11)
            self.style_rows(core_rows)
        self.start("Full object index")
        self.paragraph("Tap an object name to jump to its rules and variants. PDF bookmarks also list every object.", size=10, color=MUTED)
        for index, item in enumerate(self.catalog["objects"], 1):
            self.ensure(65)
            index_top = self.y + 12
            self.paragraph(str(index) + ". " + item.get("name", item["id"]) + " | " + item["id"] + " | " + item["standard"]["status"], size=10.5, gap=6)
            self.canvas.linkRect("", "object-" + item["id"], (MARGIN, self.y, WIDTH - MARGIN, index_top), relative=0, thickness=0)
        self.start("Coverage checklist")
        for row in self.catalog["coverage"]:
            self.ensure(65)
            self.paragraph(str(row.get("label", row.get("id", "Coverage"))) + " — " + str(row.get("status", "not-inspected")), bold=True, gap=4)
            self.paragraph("Objects: " + (", ".join(row.get("objectIds", [])) or "none recorded"), size=10)
            if row.get("reason"): self.paragraph(row["reason"], size=10.5, color=MUTED)
        for example in self.visuals.get("examples", []): self.example(example)
        for specimen in self.visuals.get("specimens", []):
            self.start(specimen["title"], "VISUAL SPECIMEN — STATUS IN CAPTION")
            if specimen.get("notes"): self.paragraph(specimen["notes"], size=10.5)
            self.image_box(specimen["path"], self.y - 4, 70)
        self.start("Complete object rules and recorded variants")
        for index, item in enumerate(self.catalog["objects"], 1): self.object_detail(item, index)
        if self.reported_findings != len(self.catalog["findings"]):
            raise ValueError("Not all consistency findings were rendered.")
        self.footer()
        self.canvas.save()
        return self.buffer.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New PDF; existing files are preserved.")
    parser.add_argument("--visuals", type=Path, help="Optional visual manifest beside inventory.json; raster paths resolve from the inventory directory.")
    parser.add_argument("--technical", action="store_true", help="Include full selectors/evidence notes and inherited-property names; the default human guide keeps them in inventory.json.")
    args = parser.parse_args(argv)
    if args.out.exists() or args.out.is_symlink():
        raise ValueError("Output already exists; choose a fresh PDF path.")
    root = args.inventory.resolve().parent
    if args.visuals and args.visuals.resolve().parent != root:
        raise ValueError("Visual manifest must live beside inventory.json.")
    pack = json.loads(args.inventory.read_text(encoding="utf-8-sig"))
    visuals = json.loads(args.visuals.read_text(encoding="utf-8-sig")) if args.visuals else {}
    validate(pack, visuals, root)
    report = CatalogPDF(pack, visuals, root, technical=args.technical)
    data = report.build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("xb") as output:
        output.write(data)
    print(json.dumps({"output": str(args.out), "bytes": len(data), "pages": report.number, "objects": len(pack["catalog"]["objects"]), "variants": sum(len(o["variants"]) for o in pack["catalog"]["objects"]), "findings": report.reported_findings, "technical": args.technical, "acceptance": pack.get("acceptance", {}).get("status", "pending")}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError) as error:
        print("Catalog PDF not generated: " + str(error), file=sys.stderr)
        sys.exit(1)
