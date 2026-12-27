"""Offline visual design guide from the checked style records and image bytes."""
from html import escape
from io import BytesIO
from math import ceil
from pathlib import Path

from PIL import Image as Pixels, ImageChops
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak, Flowable, Image, KeepTogether, LongTable, PageBreak, Paragraph, SimpleDocTemplate, Table,
)

from results_pdf import (
    AMBER, BOLD, INK, LEFT, MINT, MUTED, REGULAR, RIGHT, RULE, TEAL, WIDTH,
    copy, line, short_label, table, text,
)

TITLE = "Visual Design Standards Guide"
WHITE = "#ffffff"
SHEET_HEIGHT = 420
BASE = [
    ("FONTNAME", (0, 0), (-1, -1), REGULAR),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
]


def _frame(canvas, doc, guide):
    canvas.setFillColor(HexColor(TEAL))
    canvas.roundRect(LEFT, 741, 24, 24, 5, stroke=0, fill=1)
    canvas.setFillColor(HexColor(WHITE))
    for x, y, w, h in ((48, 755, 12, 4), (48, 747, 4, 8), (56, 747, 4, 4)):
        canvas.rect(x, y, w, h, stroke=0, fill=1)
    line(canvas, 76, 749, "Web Style System", 13, TEAL, bold=True)
    line(canvas, RIGHT, 749, short_label(guide["app"], 318, 10), 10, MUTED, bold=True, right=True)
    canvas.setStrokeColor(HexColor(RULE))
    for y in (729, 48):
        canvas.line(LEFT, y, RIGHT, y)
    note = "Fictional demonstration" if guide.get("fictional") else TITLE
    label = f"{note}   /   {guide['status']}   /   {guide['version']}"
    line(canvas, LEFT, 29, short_label(label, 414, 9), 9, MUTED)
    line(canvas, RIGHT, 29, f"Page {doc.page}", 9, MUTED, right=True)


def _heading(label, anchor=None, *, size=17, color=TEAL, before=0):
    # Anchor and link destinations are generated locally, never taken from a record.
    prefix = f'<a name="{anchor}"/>' if anchor else ""
    style = ParagraphStyle("heading", fontName=BOLD, fontSize=size, leading=1.3 * size,
                           textColor=HexColor(color), spaceBefore=before, spaceAfter=7, keepWithNext=True)
    return Paragraph(prefix + escape(text(label)), style)


def _links(items, *, prefix="", stacked=False, before=0):
    fragments = [f'<link href="#{code}" color="{TEAL}"><u>{escape(text(label))}</u></link>'
                 for code, label in items]
    if not fragments:
        return copy(prefix + "None recorded.", color=MUTED, spaceBefore=before)
    style = ParagraphStyle("links", fontName=REGULAR, fontSize=10, leading=15,
                           textColor=HexColor(MUTED), spaceBefore=before)
    return Paragraph(escape(prefix) + ("<br/>" if stacked else "  ·  ").join(fragments), style)


def _rows(labels, rows, widths, *, repeat=1):
    header = [copy(label, bold=True, color=TEAL) if label is not None else "" for label in labels]
    return LongTable([header, *rows], colWidths=widths, repeatRows=repeat, splitInRow=1, style=[
        *BASE,
        ("BACKGROUND", (0, 0), (-1, 0), HexColor(MINT)),
        ("LINEBELOW", (0, 1), (-1, -1), 0.5, HexColor(RULE)),
    ])


def _summary(guide, comparisons):
    status = guide["status"]
    if status == "Proposed":
        status += " — awaiting approval"
    identity = [guide["app"], f"Version {guide['version']}", guide.get("date")]
    counts = [(len(guide["styles"]), "Styles"), (len(guide["pages"]), "Sample pages"),
              (len(comparisons), "Comparisons")]
    yield _heading(TITLE, "summary", size=27, color=INK)
    yield copy("  ·  ".join(filter(None, identity)), bold=True, size=13, color=TEAL, spaceAfter=5)
    yield copy(status, bold=True, color=AMBER if guide["status"] == "Proposed" else TEAL, spaceAfter=16)
    yield Table([
        [copy(count, size=21, color=WHITE, bold=True) for count, _ in counts],
        [copy(label, size=10, color="#a1eddb") for _, label in counts],
    ], colWidths=[176] * 3, style=[
        *BASE,
        ("BACKGROUND", (0, 0), (-1, -1), HexColor(INK)),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (-1, 0), 12),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 0),
        ("TOPPADDING", (0, 1), (-1, 1), 1),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 13),
    ])
    yield _heading("Summary", size=15, color=INK, before=18)
    yield copy(guide["summary"], size=11, spaceAfter=12)
    contents = [("styles", "Styles"), ("samples", "Sample pages"), ("comparisons", "Comparisons"),
                ("register", "Coverage register"), ("decisions", "Decisions and gaps")]
    if guide.get("visualStandards"):
        contents.insert(1, ("standards", "Visual details"))
    if guide.get("inventory"):
        contents.append(("inventory", "Inventory"))
    yield _heading("In this guide", size=15, color=INK, before=5)
    yield _links(contents)
    yield _heading("Brand colors", size=15, color=INK, before=18)
    if guide["palette"]:
        rows = []
        for entry in guide["palette"]:
            value = entry["value"]
            swatch = Table([[""]], colWidths=[64], rowHeights=[14], style=[
                ("FONTNAME", (0, 0), (0, 0), REGULAR),
                ("BACKGROUND", (0, 0), (0, 0), HexColor(value)),
                ("BOX", (0, 0), (0, 0), 0.5, HexColor(RULE)),
            ])
            rows.append([swatch, copy(entry["name"]), copy(value, bold=True)])
        yield _rows(["Color", "Name", "Value"], rows, [86, 332, 110])
    else:
        yield copy("No brand colors were supplied.", color=MUTED)
    yield copy(f"Stylesheet SHA-256   {guide['cssSha256']}", size=9, color=MUTED, spaceBefore=16)


def _picture(source, width, top=0, bottom=None):
    """Embed only pixels. Omit file metadata, paths and any underlying document."""
    image = source.crop((0, top, source.width, bottom or source.height))
    output = BytesIO()
    if image.mode not in ("RGB", "RGBA") or "transparency" in image.info:
        image = image.convert("RGBA" if "A" in image.getbands() or "transparency" in image.info else "RGB")
    image.info.clear()
    image.save(output, "PNG")
    return Image(output, width=width, height=width * image.height / image.width)


def _specimen(data):
    with Pixels.open(BytesIO(data), formats=("PNG", "JPEG")) as source:
        max_width, max_height = (512, 252) if source.width > 420 else (194, 175)
        width = min(source.width * 0.75, max_width, max_height * source.width / source.height)
        return _picture(source, width)


def _catalog(styles, page_codes, images):
    yield PageBreak()
    yield _heading("Style examples", "styles")
    if not styles:
        yield copy("No styles were supplied.", color=AMBER)
        return
    yield copy("Each example shows the captured appearance. Select a page number to see the style in use.",
               color=MUTED, spaceAfter=14)
    for code, style in styles:
        title = _heading(f"{code}   /   {style['name']}", code, size=14, color=INK, before=14)
        detail = [copy(style["use"], spaceAfter=6)]
        for key, value in style["values"].items():
            detail.append(copy(f"{key}   ·   {value}", spaceAfter=2))
        if style.get("exception"):
            detail.append(copy(f"Exception   ·   {style['exception']}", color=AMBER, spaceBefore=5))
        example = (_specimen(images[style["example"]]) if style.get("example") else
                   copy("No visual example available.", color=AMBER))
        if isinstance(example, Image) and example.drawWidth > 194:
            card = _rows([f"{style['group']}   /   {style['status']}"], [[example], [detail]], [WIDTH], repeat=0)
        else:
            card = _rows([style["group"], style["status"]], [[example, detail]], [210, 318], repeat=0)
        references = _links([(page_codes[p], page_codes[p]) for p in style["pages"]],
                            prefix=f"Style ID   {text(style['id'])}   /   Sample pages   ", before=6)
        yield KeepTogether([title, card, references])


class _Direction(Flowable):
    """Draw the dimension symbol directly. Embedded guide fonts lack arrow glyphs."""
    def __init__(self, axis):
        super().__init__()
        self.axis = axis
        self.width = self.height = 14

    def draw(self):
        c = self.canv
        c.setStrokeColor(HexColor(TEAL))
        if self.axis == "alignment":
            c.line(1, 0, 1, 14)
            c.rect(4, 8, 9, 4)
            c.rect(4, 2, 6, 4)
        else:
            if self.axis == "vertical":
                c.translate(14, 0)
                c.rotate(90)
            c.lines([(1, 2, 1, 12), (13, 2, 13, 12), (3, 7, 11, 7),
                     (3, 7, 5, 9), (3, 7, 5, 5), (11, 7, 9, 9), (11, 7, 9, 5)])


def _sheet(labels, pictures, *, align="TOP"):
    return Table([[copy(label, color=WHITE, bold=True) for label in labels], pictures],
                 colWidths=[WIDTH / len(labels)] * len(labels), style=[
        *BASE,
        ("BACKGROUND", (0, 0), (-1, 0), HexColor(TEAL)),
        ("BACKGROUND", (0, 0), (0, 0), HexColor(INK if len(labels) == 2 else TEAL)),
        ("ALIGN", (0, 1), (-1, 1), "CENTER"),
        ("VALIGN", (0, 1), (-1, 1), align),
        ("GRID", (0, 1), (-1, 1), 0.5, HexColor(RULE)),
    ])


def _detail_pair(example, images):
    if not (example.get("current") and example.get("proposed")):
        return copy("No matching pair of images is available.", color=MUTED)
    with (Pixels.open(BytesIO(images[example["current"]]), formats=("PNG", "JPEG")) as current,
          Pixels.open(BytesIO(images[example["proposed"]]), formats=("PNG", "JPEG")) as proposed):
        scale = min(0.75, 248 / max(current.width, proposed.width), 200 / max(current.height, proposed.height))
        pictures = [_picture(source, source.width * scale) for source in (current, proposed)]
    return _sheet(["Current", "Proposed"], pictures, align="MIDDLE")


def _standards(groups, images):
    if not groups:
        return
    yield PageBreak()
    yield _heading("Visual details", "standards")
    for group in groups:
        heading = [_heading(group["name"], size=15, color=INK, before=14),
                   copy(group["use"], keepWithNext=True)]
        for example in group["examples"]:
            parts = [*heading, _heading(example["label"], size=12, before=14),
                     copy(example["context"], color=MUTED, spaceAfter=7, keepWithNext=True),
                     _detail_pair(example, images)]
            heading = []
            rows = []
            for item in example["measures"]:
                icon = _Direction(item["axis"]) if item.get("axis") else ""
                proposal = [copy(item["proposed"], bold=True, color=TEAL)]
                if item["tolerance"]:
                    proposal.append(copy(item["tolerance"], size=9, color=MUTED))
                rows.append([icon, copy(item["name"], bold=True), copy(item["current"]), proposal])
            if rows:
                parts.append(_rows([None, "Detail", "Current", "Proposed"], rows, [26, 168, 146, 188]))
            parts.extend(copy(note, color=AMBER, spaceBefore=6) for note in example["notes"])
            yield KeepTogether(parts)


def _breaks(sources, total, parts):
    """Prefer a quiet horizontal band on both pages over a cut through a line of text."""
    radius = min(48, total // (parts * 6))
    cuts = [0]
    for index in range(1, parts):
        start = round(total * index / parts) - radius
        costs = [abs(i - radius) / 20 for i in range(2 * radius + 1)]
        for image in sources:
            band = image.crop((0, start - 3, image.width, start + len(costs) + 2)).convert("L")
            edges = ImageChops.difference(band.crop((0, 1, band.width, band.height)),
                                          band.crop((0, 0, band.width, band.height - 1)))
            changes = edges.resize((1, edges.height), Pixels.Resampling.BOX).tobytes()
            for i in range(len(costs)):
                costs[i] += sum(changes[i:i + 5])
        cuts.append(start + costs.index(min(costs)))
    return cuts + [total]


def _sheets(sources, width, height):
    """Split both sides at the same scroll positions, retaining every captured row."""
    frame = WIDTH / len(sources)
    scale = min(0.75, (frame - 16) / width, SHEET_HEIGHT / height)
    total = max(source.height for source in sources)
    # Allow a small reduction to avoid adding a sheet for a few trailing rows.
    parts = max(1, ceil(scale * total / (SHEET_HEIGHT * 1.15)))
    cuts = _breaks(sources, total, parts)
    spans = list(zip(cuts, cuts[1:]))
    draw_width = width * min(scale, SHEET_HEIGHT / max(end - start for start, end in spans))
    for index, (top, end) in enumerate(spans):
        pictures = []
        for source in sources:
            bottom = min(source.height, end)
            if top < bottom:
                pictures.append(_picture(source, draw_width, top, bottom))
            else:
                pictures.append(copy("This page has ended.", color=MUTED))
        labels = ["Current", "Proposed"] if len(sources) == 2 else ["Proposed"]
        if parts > 1:
            labels = [f"{label}   ·   Part {index + 1} of {parts}" for label in labels]
        yield _sheet(labels, pictures)


def _pages(records, styles, images, *, compare):
    section, label = ("comparisons", "Current and proposed") if compare else ("samples", "Sample pages")
    if not records:
        yield _heading(label, section, before=18)
        yield copy("No matched pairs were available." if compare else "No sample pages were supplied.", color=AMBER)
    for number, (code, page) in enumerate(records):
        keys = ["current", "proposed"] if compare else ["proposed"]
        sources = [Pixels.open(BytesIO(images[page[key]]), formats=("PNG", "JPEG")) for key in keys]
        context = f"{page['device']}   ·   {page['width']} × {page['height']} px   ·   {page['state']}"
        for index, sheet in enumerate(_sheets(sources, page["width"], page["height"])):
            yield PageBreak()
            yield _heading(label, section if not number and not index else None, size=12)
            yield _heading(f"{code}   /   {page['title']}", code if not index else None, size=18, color=INK)
            yield copy(context, color=MUTED, spaceAfter=11, keepWithNext=True)
            yield sheet
            if index == 0:
                if compare or not page.get("current"):
                    if not compare:
                        yield copy("No matching current view was supplied.", color=AMBER, spaceBefore=8)
                    if page["notes"]:
                        yield _heading("What to look for", size=12, before=10)
                        for i, note in enumerate(page["notes"], 1):
                            yield copy(f"{i}.  {note}", spaceAfter=4)
                yield _links([styles[s] for s in page["styleIds"]], prefix="Styles shown   ", before=6)
                if page.get("current"):
                    target, name = ("P", "Full sample") if compare else ("C", "Comparison")
                    yield _links([(target + code[1:], name + " " + target + code[1:])], before=3)
        for source in sources:
            source.close()


def _register(styles, pages, comparisons):
    if comparisons:
        yield PageBreak()
    yield _heading("Coverage register", "register", before=18)
    if not styles:
        yield copy("No styles were supplied.", color=AMBER)
        return
    yield copy("Select a style, a sample page or a comparison to open it in this guide.", color=MUTED, spaceAfter=12)
    rows = []
    for code, style in styles:
        examples = [pages[p] for p in style["pages"]]
        pairs = [comparisons[p] for p in style["pages"] if p in comparisons]
        rows.append([_links([(code, f"{code}  {style['name']}")]),
                     copy("Shown" if style.get("example") else "Missing"),
                     _links(examples, stacked=True), _links(pairs, stacked=True)])
    yield _rows(["Style", "Example", "Sample pages", "Comparisons"], rows, [147, 68, 196, 117])


def render(guide, images) -> bytes:
    """Return an offline PDF. The caller validates records and supplies local image bytes."""
    fonts = Path(reportlab.__file__).parent / "fonts"
    pdfmetrics.registerFont(TTFont(REGULAR, str(fonts / "Vera.ttf")))
    pdfmetrics.registerFont(TTFont(BOLD, str(fonts / "VeraBd.ttf")))
    styles = [(f"S{i:02d}", style) for i, style in enumerate(guide["styles"], 1)]
    pages = [(f"P{i:02d}", page) for i, page in enumerate(guide["pages"], 1)]
    pairs = [("C" + code[1:], page) for code, page in pages if page.get("current")]
    style_links = {s["id"]: (code, f"{code}  {s['name']}") for code, s in styles}
    page_links = {p["id"]: (code, f"{code}  {p['title']} · {p['device']}") for code, p in pages}
    pair_links = {p["id"]: (code, f"{code}  {p['device']}") for code, p in pairs}
    story = [
        *_summary(guide, pairs),
        *_catalog(styles, {key: item[0] for key, item in page_links.items()}, images),
        *_standards(guide.get("visualStandards"), images),
        *_pages(pages, style_links, images, compare=False),
        *_pages(pairs, style_links, images, compare=True),
        *_register(styles, page_links, pair_links),
        CondPageBreak(330 if guide.get("inventory") else 210),
    ]
    for label, key in (("Exceptions", "exceptions"), ("Outstanding decisions", "decisions"),
                       ("Coverage gaps", "gaps")):
        story.append(_heading(label, "decisions" if key == "exceptions" else None, size=15, before=18))
        story.extend(copy(value, spaceAfter=6) for value in guide[key] or ["None recorded."])
    if guide.get("inventory"):
        story += [_heading("Page and view inventory", "inventory", before=18),
                  table(["Page", "View", "System", "Status"],
                        [[row[k] for k in ("page", "view", "system", "status")] for row in guide["inventory"]],
                        [158, 151, 105, 114])]
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter, leftMargin=36, rightMargin=36,
                            topMargin=75, bottomMargin=55, title=TITLE, author="Web Style System",
                            initialFontName=REGULAR, invariant=True, lang="en")

    def draw(canvas, doc):
        _frame(canvas, doc, guide)

    doc.build(story, onFirstPage=draw, onLaterPages=draw)
    return output.getvalue()
