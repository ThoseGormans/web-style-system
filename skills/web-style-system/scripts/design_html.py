"""Render the checked design guide as a portable offline document."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from io import BytesIO
from pathlib import Path
import re


def text(value):
    return escape(str(value))


def asset(name, dimensions=None):
    source = Path(__file__).with_name(name).read_text(encoding="utf-8")
    if name == "design_guide.css":
        if dimensions is None:
            source = source.partition("/* Visual standards */")[0]
        else:
            source += "".join(dimensions)
    return source, b64encode(sha256(source.encode()).digest()).decode("ascii")


def picture(images, key, label, description):
    # Only checked raster captures may be embedded. Never interpolate a source path or URL.
    raw = images.get(key)
    if not isinstance(raw, bytes):
        raise ValueError("Missing design guide image.")
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif raw.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    else:
        raise ValueError("Expected a PNG or JPEG design guide image.")
    alt = text(f"{label} · {description}")
    return (f'<figure><figcaption><strong>{label}</strong>'
            f'<button class="inspect" aria-label="Inspect {alt}" hidden>Inspect</button></figcaption>'
            f'<div class="image"><img alt="{alt}" src="data:{mime};base64,{b64encode(raw).decode("ascii")}">'
            '</div></figure>')


def palette(colors):
    if not colors:
        return '<p class="muted">No brand colors recorded.</p>'
    items = []
    for color in colors:
        value = color["value"]
        if not re.fullmatch(r"#[a-fA-F0-9]{3,4}|#[a-fA-F0-9]{6}(?:[a-fA-F0-9]{2})?", value):
            raise ValueError("Expected a hexadecimal brand color.")
        items.append(f'<li><svg width="100%" height="60" aria-hidden="true">'
                     f'<rect width="100%" height="100%" fill="{value}"/></svg>'
                     f'<b>{text(color["name"])}</b><code>{value}</code></li>')
    return '<ul class="palette">' + "".join(items) + '</ul>'


def links(keys, targets):
    return " ".join(f'<a href="#{targets[key][0]}">{text(targets[key][1])}</a>' for key in keys)


def page_links(keys, pages):
    groups = {}
    for key in keys:
        anchor, page = pages[key]
        label = text(f'{page["title"]} · {page["state"]}')
        device = text(page["device"])
        groups.setdefault(label, []).append(
            f'<a href="#{anchor}" aria-label="{device} · {label}">{device}</a>')
    return "".join(f'<span class="example-links">{label} {" ".join(items)}</span>'
                   for label, items in groups.items()) or "No linked examples"


def specimen(style, anchor, images, pages):
    label = f'{style["name"]} · {style["id"]}'
    example = (picture(images, style["example"], "Example", label) if style["example"] else
               '<p class="notice missing">No example image available.</p>')
    values = "".join(f'<div><dt>{text(k)}</dt><dd>{text(v)}</dd></div>' for k, v in style["values"].items())
    exception = (f'<p class="notice"><b>Exception</b> · {text(style["exception"])}</p>'
                 if style["exception"] else "")
    uses = page_links(style["pages"], pages)
    return f"""<article class="sheet specimen" id="{anchor}" tabindex="-1">
<div class="row"><span class="muted">{text(style["id"])}</span><span class="status">{text(style["status"])}</span></div>
<h4>{text(style["name"])}</h4><p>{text(style["use"])}</p>
{example}<dl>{values}</dl>{exception}<p class="uses"><b>Page examples</b> {uses}</p></article>"""


def style_groups(guide, images, styles, pages):
    groups = {}
    for style in guide["styles"]:
        groups.setdefault(style["group"], []).append(style)
    if not groups:
        return '<p class="muted">No styles recorded.</p>'
    output = []
    if len(groups) > 1:
        output.append('<div class="groups">' + " · ".join(
            f'<a href="#group-{i}">{text(name)}</a>' for i, name in enumerate(groups)) + '</div>')
    for i, (name, group) in enumerate(groups.items()):
        output.append(f'<h3 id="group-{i}">{text(name)}</h3><div class="grid">')
        for style in group:
            output.append(specimen(style, styles[style["id"]][0], images, pages))
        output.append('</div>')
    return "".join(output)


AXES = {
    "horizontal": ("Horizontal spacing", "M3 4v16M21 4v16M6 12h12M9 9l-3 3 3 3M15 9l3 3-3 3"),
    "vertical": ("Vertical spacing", "M4 3h16M4 21h16M12 6v12M9 9l3-3 3 3M9 15l3 3 3-3"),
    "alignment": ("Alignment", "M4 3v18M8 6h12v4H8zM8 14h8v4H8z"),
}


def measurements(items):
    rows = []
    for item in items:
        icon = ""
        if item.get("axis"):
            label, path = AXES[item["axis"]]
            icon = (f'<svg role="img" aria-label="{label}" viewBox="0 0 24 24" width="24" height="24" '
                    f'fill="none" stroke="currentColor" stroke-width="1.7"><path d="{path}"/></svg>')
        tolerance = (f'<span class="muted">{text(item["tolerance"])}</span>'
                     if item["tolerance"] else "")
        rows.append(f'<tr><th scope="row"><div>{icon}{text(item["name"])}</div></th>'
                    f'<td>{text(item["current"])}</td><td><strong>{text(item["proposed"])}</strong>{tolerance}</td></tr>')
    if not rows:
        return ""
    return ('<table class="measures"><thead><tr><th scope="col">Detail</th><th scope="col">Current</th>'
            '<th scope="col">Proposed</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table>')


def detail_pair(example, images, dimensions):
    """Keep the two captures at the same responsive scale, including when an object changes size."""
    if not (example.get("current") and example.get("proposed")):
        return '<p class="muted">No matching pair of images is available.</p>'
    from PIL import Image
    description = f'{example["label"]} · {example["context"]}'
    figures, sizes = [], []
    for key, label in (("current", "Current"), ("proposed", "Proposed")):
        image = example[key]
        figures.append(picture(images, image, label, description))
        with Image.open(BytesIO(images[image]), formats=("PNG", "JPEG")) as source:
            sizes.append(source.size)
    width, height = map(max, zip(*sizes))
    anchor = f"pair-{len(dimensions)}"
    # Only generated IDs and raster dimensions enter the hashed stylesheet.
    dimensions.append(f"#{anchor} .image{{max-width:{min(width, 360 * width / height):g}px;"
                      f"aspect-ratio:{width}/{height}}}"
                      + "".join(f"#{anchor} figure:nth-child({n}) img{{width:{w / width:.5%}}}"
                                for n, (w, _) in enumerate(sizes, 1)))
    return f'<div class="pair" id="{anchor}">{"".join(figures)}</div>'


def standards(groups, images, dimensions):
    if not groups:
        return ""
    parts = ['<section id="standards"><h2><span>02</span>Visual details</h2>']
    if len(groups) > 1:
        parts.append('<div class="groups">' + " · ".join(
            f'<a href="#detail-{i}">{text(g["name"])}</a>' for i, g in enumerate(groups)) + "</div>")
    for i, group in enumerate(groups):
        parts.append(f'<h3 id="detail-{i}">{text(group["name"])}</h3><p>{text(group["use"])}</p>')
        for example in group["examples"]:
            notes = "".join(f'<li>{text(note)}</li>' for note in example["notes"])
            parts.append(f'<article class="sheet detail"><h4>{text(example["label"])}</h4>'
                         f'<p class="muted">{text(example["context"])}</p>'
                         + detail_pair(example, images, dimensions) + measurements(example["measures"])
                         + (f'<ul class="notice">{notes}</ul>' if notes else "") + "</article>")
    return "".join(parts) + "</section>"


def comparisons(images, styles, pages):
    if not pages:
        return '<p class="muted">No page examples available.</p>'
    devices = dict.fromkeys(page["device"] for _, page in pages.values())
    options = "".join(f'<option>{text(device)}</option>' for device in devices)
    output = [f"""<div class="controls" hidden><label>Device <select id="device">
<option value="">All devices</option>{options}</select></label><span id="page-count" role="status"></span></div>"""]
    for anchor, page in pages.values():
        description = f'{page["title"]} · {page["device"]} · {page["state"]}'
        current = (picture(images, page["current"], "Current", description) if page["current"] else
                   '<p class="notice">No current image available for comparison.</p>')
        proposed = picture(images, page["proposed"], "Proposed", description)
        pair = "pair" if page["current"] else "single"
        notes = "".join(f'<li>{text(note)}</li>' for note in page["notes"])
        uses = links(page["styleIds"], styles) or "No styles linked."
        output.append(f"""<article class="sheet page" id="{anchor}" data-device="{text(page["device"])}" tabindex="-1">
<h3>{text(page["title"])}</h3>
<p class="muted">{text(page["device"])} · {int(page["width"])} × {int(page["height"])} · {text(page["state"])}</p>
<div class="{pair}">{current}{proposed}</div><ol>{notes}</ol>
<p class="uses"><b>Styles shown</b> {uses}</p></article>""")
    return "".join(output)


def table(title, columns, rows):
    headers = "".join(f'<th scope="col">{label}</th>' for label in columns)
    body = []
    for row in rows:
        cells = "".join(f'<td data-label="{label}"><div>{value}</div></td>' for label, value in zip(columns, row))
        body.append(f'<tr>{cells}</tr>')
    return (f'<table aria-label="{title}"><thead><tr>{headers}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table>')


def coverage(guide, styles, pages):
    if not styles:
        return '<p class="muted">No styles to look up.</p>'
    rows = []
    for style in guide["styles"]:
        name = links([style["id"]], styles)
        examples = page_links(style["pages"], pages)
        example = "Image available" if style["example"] else "Image unavailable"
        rows.append([f'{name}<span class="muted">{text(style["id"])} · {example}</span>',
                     text(style["group"]), text(style["use"]), examples])
    return f"""<p>Look up a style and follow its links to the example pages.</p>
<div class="controls" hidden><label>Search coverage <input id="search" type="search" placeholder="Style, group, use or page"></label>
<span id="matches" role="status"></span></div>
<div class="sheet">{table("Style coverage", ["Style", "Group", "Intended use", "Page examples"], rows)}</div>"""


def review(guide):
    sections = []
    for key, label in (("exceptions", "Exceptions"), ("decisions", "Outstanding decisions"), ("gaps", "Coverage gaps")):
        notes = "".join(f'<li>{text(note)}</li>' for note in guide[key])
        body = f'<ul>{notes}</ul>' if notes else '<p class="muted">None recorded.</p>'
        sections.append(f'<div><h3>{label}</h3>{body}</div>')
    return '<div class="sheet review">' + "".join(sections) + '</div>'


def inventory(rows):
    if not rows:
        return ""
    columns = ["Page", "View", "System", "Status"]
    items = [[text(row[label.lower()]) for label in columns] for row in rows]
    return f"""<details class="sheet"><summary>Appendix · Page inventory ({len(rows):,})</summary>
{table("Page inventory", columns, items)}</details>"""


def render(guide, images) -> str:
    groups = guide.get("visualStandards")
    dimensions = []
    details = standards(groups, images, dimensions)
    extra_link = '<a href="#standards">Details</a>' if groups else ""
    offset = int(bool(groups))
    css, css_hash = asset("design_guide.css", dimensions if groups else None)
    js, js_hash = asset("design_guide.js")
    styles = {s["id"]: (f"style-{i}", s["name"]) for i, s in enumerate(guide["styles"])}
    pages = {p["id"]: (f"page-{i}", p) for i, p in enumerate(guide["pages"])}
    app = text(guide["app"])
    approval = "Approved" if guide["status"] == "Approved" else "Proposed · Awaiting approval"
    version = f'Version {text(guide["version"])}'
    if guide.get("date"):
        version += " · " + text(guide["date"])
    if guide.get("fictional"):
        version += " · Fictional demonstration"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; script-src 'sha256-{js_hash}'; style-src 'sha256-{css_hash}'; form-action 'none'; base-uri 'none'">
<title>{app} | Visual Design Standards Guide</title><style>{css}</style></head>
<body><a class="skip" href="#styles">Skip to styles</a>
<header id="summary"><div class="bar"><div class="wrap row">
<div class="logo"><svg width="28" height="28" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round">
<path d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5"/></svg>Web Style System</div>
<a class="pdf" href="VISUAL-DESIGN-GUIDE.pdf">Open PDF</a></div></div>
<div class="wrap hero"><div><div class="eyebrow">Visual Design Standards Guide</div>
<h1>{app}</h1><p>{text(guide["summary"])}</p><p class="version">{version}</p></div>
<div class="scope"><strong>{approval}</strong><div class="counts">
<a href="#styles"><b>{len(styles):,}</b>Styles</a><a href="#pages"><b>{len(pages):,}</b>Page examples</a>
<a href="#review"><b>{len(guide["gaps"]):,}</b>Gaps</a></div></div></div></header>
<nav aria-label="Guide sections"><div class="wrap"><a href="#summary">Summary</a>
<a href="#styles">Styles</a>{extra_link}<a href="#pages">Pages</a><a href="#coverage">Coverage</a><a href="#review">Notes</a></div></nav>
<main class="wrap">
<section id="styles"><h2><span>01</span>Brand and styles</h2>
<h3>Brand colors</h3>{palette(guide["palette"])}{style_groups(guide, images, styles, pages)}</section>
{details}<section id="pages"><h2><span>0{2+offset}</span>Representative pages</h2>{comparisons(images, styles, pages)}</section>
<section id="coverage"><h2><span>0{3+offset}</span>Style coverage</h2>{coverage(guide, styles, pages)}</section>
<section id="review"><h2><span>0{4+offset}</span>Review notes</h2>{review(guide)}{inventory(guide.get("inventory"))}</section>
</main><footer class="wrap row"><span>Stylesheet SHA-256 · <code>{text(guide["cssSha256"])}</code></span>
<a href="#summary">Back to summary</a></footer>
<dialog aria-labelledby="caption"><div class="row"><h2 id="caption"></h2><div class="controls">
<label>Zoom <select id="zoom"><option value="0">Fit width</option><option value="1">100%</option>
<option value="2">200%</option><option value="3">300%</option></select></label>
<button id="close" autofocus>Close</button></div></div>
<div class="viewer" tabindex="0" role="region" aria-label="Enlarged image"><img alt=""></div></dialog>
<script>{js}</script></body></html>"""
