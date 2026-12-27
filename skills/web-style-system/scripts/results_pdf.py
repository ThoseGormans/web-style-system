"""Offline owner PDFs. Accept only the reporting projection and checked PNG pairs."""
from datetime import datetime, timezone
from html import escape
from io import BytesIO
from pathlib import Path
from functools import lru_cache

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, KeepTogether, LongTable, PageBreak, Paragraph, SimpleDocTemplate, Table,
)

# The verification dashboard's palette and the same offline fonts as Verify.
INK, TEAL, MUTED = "#112e40", "#005e54", "#4b6671"
MINT, RULE, AMBER = "#e9f6f2", "#ccdbdd", "#8b3908"
REGULAR, BOLD = "ResultsVera", "ResultsVeraBold"
LEFT, RIGHT, WIDTH = 42, 570, 528
UNKNOWN = "Unknown"
TITLE = "Final Results Report"


def text(value):
    if value is None:
        return UNKNOWN
    return " ".join("".join(c if c.isprintable() else " " for c in str(value)).split()) or UNKNOWN


def number(value):
    return f"{value:,}" if type(value) is int and value >= 0 else UNKNOWN


def percent(value):
    return f"{value}%" if type(value) in (int, float) and 0 <= value <= 100 else UNKNOWN


def elapsed(seconds):
    if type(seconds) not in (int, float) or not 0 <= seconds < float("inf"):
        return UNKNOWN
    minutes, seconds = divmod(round(seconds, 3), 60)
    hours, minutes = divmod(int(minutes), 60)
    return " ".join(f"{amount:g} {unit}" for amount, unit in
                    [(hours, "hr"), (minutes, "min"), (seconds, "sec")] if amount) or "0 sec"


def date_label(value):
    try:
        stamp = datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return UNKNOWN
    if stamp.tzinfo:
        return stamp.astimezone(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    return stamp.strftime("%d %b %Y")


def line(c, x, y, value, size=10, color=INK, *, bold=False, right=False):
    c.setFillColor(HexColor(color))
    c.setFont(BOLD if bold else REGULAR, size)
    (c.drawRightString if right else c.drawString)(x, y, value)


def short_label(value, width, size):
    value = text(value)
    if pdfmetrics.stringWidth(value, BOLD, size) <= width:
        return value
    value = value[:100]
    while pdfmetrics.stringWidth(value + "…", BOLD, size) > width:
        value = value[:-1]
    return value + "…"


def frame(c, page, report, *, document=TITLE, heading=None):
    c.setFillColor(HexColor(TEAL))
    c.roundRect(LEFT, 741, 24, 24, 5, stroke=0, fill=1)
    c.setFillColor(HexColor("#ffffff"))
    for x, y, w, h in ((48, 755, 12, 4), (48, 747, 4, 8), (56, 747, 4, 4)):
        c.rect(x, y, w, h, stroke=0, fill=1)
    line(c, 76, 749, "Web Style System", 13, TEAL, bold=True)
    if heading:
        line(c, RIGHT, 749, heading, 10, MUTED, bold=True, right=True)
    elif page == 1:
        line(c, RIGHT, 749, "01    /    Executive overview", 10, MUTED, bold=True, right=True)
    else:
        line(c, RIGHT, 749, short_label(report.get("app"), 310, 10), 10, MUTED, bold=True, right=True)
    c.setStrokeColor(HexColor(RULE))
    c.line(LEFT, 729, RIGHT, 729)
    c.line(LEFT, 48, RIGHT, 48)
    note = "Fictional demonstration - Simulated - not deployed" if report.get("fictional") else document
    line(c, LEFT, 29, note, 9, MUTED)
    line(c, RIGHT, 29, f"Page {page}", 9, MUTED, right=True)


def overview(c, report):
    """Fixed geometry keeps the standalone page identical to page 1 of the full PDF."""
    m = report.get("metrics", {})
    line(c, LEFT, 687, TITLE, 27, bold=True)
    line(c, LEFT, 660, short_label(report.get("app"), 308, 14), 14, TEAL, bold=True)
    line(c, RIGHT, 660, "Completed   " + date_label(report.get("completed")), 10, MUTED, right=True)
    c.setFillColor(HexColor(INK))
    c.rect(LEFT, 494, WIDTH, 144, stroke=0, fill=1)
    highlights = (
        ("pages", "Pages"), ("discovered", "Objects discovered"), ("inspected", "Objects inspected"),
        ("updated", "Objects updated"), ("resolved", "Findings resolved"), ("remaining", "Findings remaining"),
    )
    for index, (key, label) in enumerate(highlights):
        x, y = LEFT + 16 + (index % 3) * 176, 603 - (index // 3) * 65
        value = number(m.get(key))
        size = min(22, 144 / pdfmetrics.stringWidth(value, BOLD, 1))
        line(c, x, y, value, size, "#ffffff", bold=True)
        line(c, x, y - 18, label, 10, "#a1eddb")

    line(c, LEFT, 461, "How closely did the design follow the standard?", 15, bold=True)
    line(c, LEFT, 441, "Objects assessed both times · " + number(m.get("comparable")), 10, MUTED)
    bars = (("complianceBefore", "Before", MUTED), ("complianceAfter", "After", TEAL),
            ("verificationCoverage", "Verification coverage", INK))
    for index, (key, label, color) in enumerate(bars):
        y = 409 - index * 29
        value = m.get(key)
        line(c, LEFT, y, label, bold=True)
        if percent(value) != UNKNOWN:
            c.setFillColor(HexColor(MINT))
            c.rect(181, y - 1, 308, 10, stroke=0, fill=1)
            c.setFillColor(HexColor(color))
            c.rect(181, y - 1, 308 * value / 100, 10, stroke=0, fill=1)
        line(c, RIGHT, y, percent(value), 10, color, bold=True, right=True)
    line(c, LEFT, 322, "Coverage is the share of discovered objects that passed verification, including unchanged items.", 10, MUTED)
    c.line(LEFT, 302, RIGHT, 302)
    line(c, LEFT, 273, "What happens next", 15, bold=True)
    steps = report.get("nextSteps") or []
    limits = report.get("limitations") or []
    partial = report.get("limited") is not False or bool(limits)
    rows = [
        ("Delivery", report.get("delivery")),
        ("Protection", report.get("protection")),
        (f"Limit 1 of {len(limits)}" if len(limits) > 1 else "Review limits",
         limits[0] if limits else ("Coverage is uncertain." if partial else "None recorded.")),
        (f"Step 1 of {len(steps)}" if len(steps) > 1 else "Next step", steps[0] if steps else "No next step recorded."),
    ]
    for index, (label, value) in enumerate(rows):
        y = 244 - index * 46
        line(c, LEFT, y, label, 10, AMBER if index == 2 and partial else TEAL, bold=True)
        lines = simpleSplit(text(value), REGULAR, 10, 409)
        # Avoid turning a long, qualified statement into a misleading partial sentence.
        if len(lines) > 3 or any(pdfmetrics.stringWidth(s, REGULAR, 10) > 409 for s in lines):
            lines = ["See the full statement in the detailed report."]
        for offset, sentence in enumerate(lines):
            line(c, 161, y - offset * 13, sentence)


def copy(value, *, bold=False, color=INK, size=10, **options):
    style = ParagraphStyle("results", fontName=BOLD if bold else REGULAR,
                           fontSize=size, leading=size * 1.35, textColor=HexColor(color),
                           splitLongWords=True, **options)
    return Paragraph(escape(text(value)), style)


def section(index, title, intro, *, with_table=False):
    return [
        copy(f"{index:02d}    /    {title}", bold=True, size=16, color=TEAL,
             spaceBefore=17, spaceAfter=6, keepWithNext=True),
        copy(intro, spaceAfter=9, keepWithNext=with_table),
    ]


def table(labels, rows, widths):
    if not rows:
        return copy("No breakdown was recorded.", color=MUTED)
    cells = [[copy(v, bold=True, color=TEAL) for v in labels]]
    cells.extend([copy(v) for v in row] for row in rows)
    return LongTable(cells, colWidths=widths, repeatRows=1, splitInRow=1, style=[
        ("FONTNAME", (0, 0), (-1, -1), REGULAR),
        ("BACKGROUND", (0, 0), (-1, 0), HexColor(MINT)),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, HexColor(RULE)),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ])


def pair(example, index, heading):
    pictures = [Image(BytesIO(example[key])) for key in ("before", "after")]
    max_height = 385 if heading else 290
    scale = min(248 / max(p.imageWidth for p in pictures), max_height / max(p.imageHeight for p in pictures))
    for picture in pictures:
        picture.drawWidth = picture.imageWidth * scale
        picture.drawHeight = picture.imageHeight * scale
    left, right = ("Approved", "Implemented") if example.get("approved") else ("Before", "After")
    labels = [copy(left, bold=True), copy(right, bold=True, color=TEAL)]
    return KeepTogether([
        *heading,
        copy(f"{index}. {example['title']}", bold=True, spaceBefore=8, spaceAfter=6),
        *([copy(example["differences"], size=9)] if example.get("differences") else []),
        Table([labels, pictures], colWidths=[264, 264], style=[
            ("FONTNAME", (0, 0), (-1, -1), REGULAR),
            ("BACKGROUND", (0, 0), (-1, 0), HexColor(MINT)),
            ("ALIGN", (0, 1), (-1, 1), "CENTER"),
            ("VALIGN", (0, 1), (-1, 1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]),
    ])


def details(report, examples):
    m = report.get("metrics", {})
    timing = report.get("timing", {})
    styles = report.get("styles", {})

    def count(key):
        return number(m.get(key))

    parts = section(2, "Application inventory",
                    f"{text(report.get('app'))} · Objects are individual items such as buttons, fields and headings. "
                    "An unknown value means the evidence was insufficient to report a number.")
    parts.append(table(
        ["Scope", "Count", "Object review", "Count"],
        [["Pages", count("pages"), "Discovered", count("discovered")],
         ["Other views", count("views"), "Inspected", count("inspected")],
         ["Shared components", count("sharedComponents"), "Inaccessible", count("inaccessible")]],
        [185, 79, 185, 79]))
    if report.get("surfaces"):
        parts.append(table(["Screen or output", "Discovered", "Updated"],
                           [[r["name"], number(r["discovered"]), number(r["updated"])]
                            for r in report["surfaces"]], [246, 141, 141]))
    parts += section(3, "Original inconsistencies",
                     "An object can have several findings. The counts below separate objects from individual findings.")
    parts.append(table(
        ["Met the standard", "Needed correction", "Unverified", "Findings"],
        [[count(key) for key in ("compliant", "requiresCorrection", "unverified", "findings")]],
        [142, 148, 120, 118]))
    parts += section(4, "Results by phase",
                     "Elapsed times include time spent waiting. They do not measure hours of active work.")
    labels = ["Define", "Audit", "Implement", "Protect and deliver"]
    outcomes = [f"Objects discovered · {count('discovered')}", f"Objects inspected · {count('inspected')}",
                f"Updates verified · {count('verifiedUpdates')}"]
    if report.get("workflowVersion") == 12:
        labels = report["phaseLabels"]
        review = report.get("ownerReview") or {}
        independent = review.get("independent") or {}
        outcomes.append(independent.get("status") or UNKNOWN)
    outcomes.append(report.get("delivery"))
    parts.append(table(
        ["Phase", "Recorded result", "Elapsed time"],
        [[f"{n}. {label}", outcome, elapsed(timing.get(f"phase{n}"))]
         for n, (label, outcome) in enumerate(zip(labels, outcomes, strict=True), 1)],
        [146, 231, 151]))
    parts.extend([
        copy(f"Review and implementation · {elapsed(timing.get('reviewAndImplementation'))}", spaceBefore=10),
        copy(f"Total elapsed time · {elapsed(timing.get('total'))}", bold=True, spaceBefore=4),
        PageBreak(),
    ])

    parts += section(5, "Before and after",
                     f"Objects measured both times · {count('comparable')}. "
                     "The compliance rates use only the objects assessed against the same standard both times.")
    parts.append(table(
        ["Measure", "Before", "After"],
        [["Objects meeting the standard", percent(m.get("complianceBefore")), percent(m.get("complianceAfter"))],
         ["Open findings", count("findings"), count("remaining")]],
        [266, 131, 131]))
    parts += section(6, "Changes by category",
                     "The same finding can affect several categories. Verified objects include unchanged items.")
    parts.append(table(
        ["Category", "Discovered", "Inspected", "Updated", "Verified", "Findings"],
        [[row.get("name"), *(number(row.get(k)) for k in
                            ("discovered", "inspected", "updated", "verified", "findings"))]
         for row in report.get("categories", [])],
        [155, 80, 78, 73, 70, 72]))
    parts.extend([
        copy(f"Pages affected · {count('pagesAffected')} / Shared components updated · {count('componentsUpdated')}"
             f" / Other outputs updated · {count('outputsUpdated')}", spaceBefore=10),
        copy(f"Objects with verified accessibility improvements · {count('accessibility')}", spaceBefore=4),
        copy(f"Objects with verified improvements across screen sizes · {count('responsive')}", spaceBefore=4),
    ])
    style_section = section(
        7, "Style consolidation",
        f"Verified objects affected by shared style changes · {count('sharedStyleUpdates')}. "
        "Duplicates and competing declarations refer to the original stylesheet files. Inline and runtime styles "
        "are outside these file counts.")
    style_section.append(table(
        ["Style inventory", "Before", "After"],
        [[label, number(styles.get(key + "Before")), number(styles.get(key + "After"))]
         for key, label in (("sheets", "Stylesheets"), ("rules", "Style rules"))],
        [266, 131, 131]))
    style_section.append(table(
        ["Added", "Modified", "Consolidated", "Removed", "Duplicates", "Conflicts"],
        [[number(styles.get(key)) for key in ("added", "modified", "consolidated", "removed", "duplicates", "conflicts")]],
        [72, 85, 108, 83, 95, 85]))

    parts.append(KeepTogether(style_section))
    visuals = section(
        8, "Visual comparisons",
        f"Image pairs · {len(examples)}. Each pair uses the same scale. Zoom in to inspect the details."
        if examples else "No comparable before and after images were available. Visual differences remain unconfirmed.")
    if examples:
        parts.extend(pair(example, i, visuals if i == 1 else []) for i, example in enumerate(examples, 1))
    else:
        parts.extend(visuals)
    parts += section(9, "Testing and verification",
                     f"Verified objects · {count('verified')}    /    Coverage · {percent(m.get('verificationCoverage'))}"
                     f"    /    Verified updates · {count('verifiedUpdates')}", with_table=True)
    parts.append(table(["Test result", "Count"],
                       [[r.get("name"), number(r.get("count"))] for r in report.get("tests", [])],
                       [397, 131]))
    parts += section(10, "Remaining findings",
                     f"Resolved · {count('resolved')}   /   Remaining · {count('remaining')}   /   "
                     f"Objects with approved exceptions · {count('exceptions')}", with_table=True)
    parts.append(table(["Severity", "Original findings", "Remaining"],
                       [[r.get("name"), number(r.get("findings")), number(r.get("remaining"))]
                        for r in report.get("severity", [])],
                       [238, 159, 131]))
    limits = report.get("limitations") or []
    if report.get("limited") or limits:
        parts.append(copy("Review limits", color=AMBER, bold=True, spaceBefore=12, keepWithNext=True))
        for item in limits or ["Some evidence is missing."]:
            parts.append(copy(item, spaceBefore=5))
    parts += section(11, "Delivery", report.get("delivery"))
    parts += section(12, "Ongoing protection and dashboard", report.get("protection"))
    parts.append(copy(report.get("dashboard")))
    steps = report.get("nextSteps") or ["No next step recorded."]
    parts += section(13, "Next steps", steps[0])
    parts.extend(copy(item, spaceAfter=6) for item in steps[1:])
    if report.get("workflowVersion") == 12 and review.get("candidate"):
        parts += section(14, "Reviewed candidate", "The private visual review contains the exact rendering conditions.")
        parts.extend([copy("Candidate SHA-256 · " + review["candidate"]),
                      copy("Source SHA-256 · " + text(review.get("source")))])
    return parts


def render(report, examples) -> tuple[bytes, bytes]:
    """Return a standalone executive overview and the full report, both in memory."""
    register_fonts()

    def draw_page(canvas, doc):
        frame(canvas, doc.page, report)
        if doc.page == 1:
            overview(canvas, report)

    def build(parts):
        output = BytesIO()
        doc = SimpleDocTemplate(output, pagesize=letter, leftMargin=36, rightMargin=36,
                                topMargin=75, bottomMargin=55, title=TITLE, author="Web Style System",
                                initialFontName=REGULAR, invariant=True, lang="en")
        doc.build([PageBreak(), *parts], onFirstPage=draw_page, onLaterPages=draw_page)
        return output.getvalue()

    return build([]), build(details(report, examples))


def register_fonts():
    fonts = Path(reportlab.__file__).parent / "fonts"
    pdfmetrics.registerFont(TTFont(REGULAR, str(fonts / "Vera.ttf")))
    pdfmetrics.registerFont(TTFont(BOLD, str(fonts / "VeraBd.ttf")))


VISUAL_TITLE = "Independent Visual Review"
VISUAL_SIDES = {"reference": "Approved reference", "before": "Implemented capture", "actual": "Independent capture"}
FINDING_NAMES = {
    "incorrect-original-pass": "Difference missed earlier",
    "confirmed-difference": "Confirmed difference",
    "conflicting-measurements": "Measurements disagree",
    "coverage-gap": "Measurement coverage gap",
    "missing-standard": "Approved standard unavailable",
    "newly-checked": "Newly checked",
    "approved-variation": "Within approved variation",
    "inventory-disagreement": "Object inventory disagrees",
    "independent-observation": "Independent observation",
}


def visual_pair(data, *, max_height, heading):
    """Keep the available panels at one scale, with explicit labels for missing evidence."""
    pictures = [Image(BytesIO(data[side])) if data.get(side) else None for side in VISUAL_SIDES]
    visible = [picture for picture in pictures if picture is not None]
    if not visible:
        return KeepTogether([*heading, copy("Matching images unavailable.", color=MUTED)])
    scale = min(164 / max(p.imageWidth for p in visible), max_height / max(p.imageHeight for p in visible))
    for picture in visible:
        picture.drawWidth = picture.imageWidth * scale
        picture.drawHeight = picture.imageHeight * scale
    return KeepTogether([*heading, Table(
        [[copy(label, bold=True, color=TEAL) for label in VISUAL_SIDES.values()],
         [p if p is not None else copy("Matching image unavailable.", color=MUTED) for p in pictures]],
        colWidths=[176] * 3, style=[
            ("BACKGROUND", (0, 0), (-1, 0), HexColor(MINT)),
            ("ALIGN", (0, 1), (-1, 1), "CENTER"),
            ("VALIGN", (0, 1), (-1, 1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])])


def representative_images(comparison, images):
    """Select distinct full views and prioritize close-ups with open findings."""
    from design_guide import _crop, _image

    @lru_cache(maxsize=3)
    def pixels(key):
        return _image(BytesIO(images[key]))

    examples = [item for group in comparison["groups"] for item in group["examples"]]
    preferred = {"Difference missed earlier", "Newly measured difference", "Checks disagree", "Different"}
    examples.sort(key=lambda ex: not any(detail["status"] in preferred for detail in ex["details"]))
    shown, keep = set(), []
    for item in examples:
        key = tuple(item[side] for side in VISUAL_SIDES)
        if not any(key) or key in shown:
            continue
        shown.add(key)
        keep.append(item)
        if len(keep) == 6:
            break
    for item in keep:
        full = {side: images[item[side]] for side in VISUAL_SIDES if item[side]}
        closeups = {}
        for side in full:
            if item[side + "Box"] is not None:
                source = pixels(item[side])
                frame = dict(x=0, y=0, width=source.width, height=source.height)
                crop = _crop(source, item[side + "Box"], frame)
                if crop:
                    closeups[side] = crop
        yield item, full, closeups


def render_independent(root, style_seed, original, report, *, folder=None, candidate, source_sha256,
                       approved_scope, disposition="local", fictional=False):
    """Generate the owner PDF from live, reconciled observations and the frozen implementation."""
    from independent_review import comparisons, identity
    from verify_metrics import safe
    from verify_state import require

    metadata = identity(original, report, candidate, source_sha256, approved_scope, disposition, fictional)
    comparison, images = comparisons(root, style_seed, original, report, folder=folder)
    safe(dict(coverage=comparison["coverage"], limits=comparison["limits"],
              groups=[dict(name=g["name"], impact=g["impact"], examples=[
                  {k:v for k,v in ex.items() if k not in VISUAL_SIDES} for ex in g["examples"]])
                      for g in comparison["groups"]], findings=report.get("discrepancies", [])))
    register_fonts()
    parts = [
        copy(VISUAL_TITLE, size=24, bold=True, spaceAfter=10),
        copy("Approved design, implemented appearance and independent observations", size=13, color=TEAL),
        copy("Fictional demonstration · Simulated - not deployed" if metadata["fictional"]
             else "Private review", color=AMBER if metadata["fictional"] else MUTED, spaceBefore=7),
        copy(metadata["disposition"], bold=True, spaceBefore=9),
        copy("Approved scope · " + metadata["approvedScope"], spaceBefore=7),
        copy("Candidate SHA-256 · " + metadata["candidate"], spaceBefore=7),
        copy("Source SHA-256 · " + metadata["source"], spaceBefore=5),
    ]
    parts += section(1, "Coverage", "Checked counts include differences from the approved design.", with_table=True)
    counts = []
    for name, coverage in comparison["coverage"].items():
        checked, known, total = (coverage[k] for k in ("checked", "known", "total"))
        require(type(checked) is int and type(known) is int and 0 <= checked <= known
                and (total is None or type(total) is int and known <= total), "Check the independent coverage counts.")
        counts.append([name.capitalize(), number(checked), number(known), number(total)])
    parts.append(table(["Coverage", "Checked", "Known", "Total"], counts, [210, 106, 106, 106]))
    parts += section(2, "Review limits", "Outstanding work remains visible in the current review.")
    parts.extend(copy(limit, spaceAfter=5) for limit in comparison["limits"] or ["No limits recorded."])
    findings = report.get("discrepancies", [])
    parts += section(3, "Independent findings", "Open findings and recorded differences are listed separately.",
                     with_table=True)
    labels = {row["rowId"]: row["label"] for row in report["results"]}
    parts.append(table(["Finding", "Observation", "Review status"], [
        [FINDING_NAMES.get(item["kind"], "Independent finding"),
         item.get("summary") or labels.get(item.get("rowId"), "Reviewed view"),
         "Open" if item.get("status") == "open" else "Recorded"]
        for item in findings], [178, 250, 100]))
    visuals = section(4, "Visual comparisons",
                      "Representative views and object close-ups use the same scale in each comparison.")
    for index, (item, full, closeups) in enumerate(representative_images(comparison, images)):
        heading = [
            *(visuals if index == 0 else []),
            copy(item["label"], bold=True, size=13, spaceBefore=11, spaceAfter=4, keepWithNext=True),
            copy(item["context"], color=MUTED, spaceAfter=3, keepWithNext=True),
        ]
        if item.get("renderConditions"):
            heading.append(copy(item["renderConditions"], color=MUTED, spaceAfter=6, keepWithNext=True))
        parts.append(visual_pair(full, max_height=270, heading=heading))
        if closeups:
            parts.append(visual_pair(closeups, max_height=145, heading=[
                copy("Object close-up", bold=True, spaceBefore=7, spaceAfter=4, keepWithNext=True)]))
    if not images:
        parts.extend([*visuals, copy("Matching images unavailable.", color=MUTED)])
    parts += section(5, "Measurements and decisions",
                     "Earlier verification remains separate from independent observations.")
    for group in comparison["groups"]:
        parts.extend([copy(group["name"], bold=True, size=13, color=TEAL, spaceBefore=10, keepWithNext=True),
                      copy(group["impact"], spaceAfter=6, keepWithNext=True)])
        for item in group["examples"]:
            parts.append(copy(f"{item['label']} · {item['context']}", bold=True, spaceBefore=6,
                              spaceAfter=4, keepWithNext=True))
            parts.append(table(["Detail", "Approved", "Earlier check", "Independent", "Result"],
                               [[d["label"], d["expected"], d["before"], d["actual"], d["status"]]
                                for d in item["details"]], [130, 99, 95, 99, 105]))
    def draw_page(canvas, doc):
        frame(canvas, doc.page, metadata, document=VISUAL_TITLE, heading="Owner Phase 4")

    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter, leftMargin=36, rightMargin=36,
                            topMargin=75, bottomMargin=55, title=VISUAL_TITLE, author="Web Style System",
                            initialFontName=REGULAR, invariant=True, lang="en")
    doc.build(parts, onFirstPage=draw_page, onLaterPages=draw_page)
    return output.getvalue()
