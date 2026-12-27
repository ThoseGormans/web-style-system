"""Private, offline owner examples for measured Phase 2 audits."""
from functools import lru_cache
from html import escape
from io import BytesIO
import re

from design_guide import _crop, _image, _png
from design_html import asset, picture, table
from verify_state import require
from worksheet_io import scan_private


COUNTS = ("pages", "views", "states", "objects", "relationships", "measurements")
SIDES = ("current", "reference")
STYLE = """
.meters{padding:var(--pad);display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px 32px}
.meters b{color:var(--teal)}
.meters span{font-size:15px;font-variant-numeric:tabular-nums}
.meters+p{margin-top:8px}
progress{accent-color:var(--teal);display:block;width:100%;height:16px;margin-top:6px}
.finding h3{margin:26px 0 6px}
.finding p+p{margin-top:6px}
.detail table,.detail .row{margin-top:16px}
.detail td:last-child{font-weight:600}
.detail h3{margin-bottom:4px}
@media(max-width:900px){.meters{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){.meters{grid-template-columns:1fr;gap:14px}.detail tr{padding-inline:0}}
"""


def text(value):
    require(isinstance(value, str) and not re.search(r"\w@[\w.-]+\.[a-z]{2,}", value, re.I),
            "Use plain owner text without personal addresses in the audit examples.")
    return escape(value)


def _meter(name, counts):
    checked, total, known = (counts[k] for k in ("checked", "total", "known"))
    require(type(checked) is int and type(known) is int and 0 <= checked <= known
            and (total is None or type(total) is int and known <= total), "Check the audit counts.")
    label = name.capitalize()
    bar = ""
    if total is None:
        value = f"{checked:,} of {known:,} known · total unknown"
    elif total == 0:
        value = "None in scope"
    else:
        # Avoid rounding incomplete work up to 100%.
        percent = round(100 * checked / total, 1)
        shown = f"{percent:g}%"
        if checked and percent == 0:
            shown = "&lt;0.1%"
        elif checked < total and percent == 100:
            shown = "&gt;99.9%"
        value = f"{checked:,}/{total:,} · {shown}"
        bar = f'<progress aria-label="{label} checked" value="{checked}" max="{total}"></progress>'
    return f'<div><div class="row"><b>{label}</b><span>{value}</span></div>{bar}</div>'


def _pair(captures, description, styles):
    """Use a single pixel scale so a change in size remains visible."""
    from PIL import Image
    widths = []
    figures = []
    for side, label in zip(SIDES, ("Current", "Approved reference")):
        with Image.open(BytesIO(captures[side]), formats=["PNG"]) as image:
            widths.append(image.width)
        figures.append(picture(captures, side, label, description))
    width = max(widths)
    anchor = f"pair-{len(styles)}"
    styles.append(f"#{anchor} .image{{max-width:{width}px}}" + "".join(
        f"#{anchor} figure:nth-child({i}) img{{width:{w / width:.5%}}}" for i, w in enumerate(widths, 1)))
    return f'<div class="pair" id="{anchor}">{"".join(figures)}</div>'


def _example(item, pixels, pages, styles):
    label, context = item["label"], item["context"]
    keys = (item["current"], item["reference"], context)
    link = ""
    pair = '<p class="notice">A matching pair of full pages is unavailable.</p>'
    if item["current"] and item["reference"]:
        sources = {side: pixels(item[side]) for side in SIDES}
        if keys not in pages:
            full = _pair({s: _png(image) for s, image in sources.items()}, f"Full page · {context}", styles)
            pages[keys] = (len(pages) + 1, context, full)
        number = pages[keys][0]
        target = "pages" if number == 1 else f"page-{number}"
        link = f'<a href="#{target}">Compare full pages</a>'
        crops = {}
        for side, source in sources.items():
            box = item[side + "Box"]
            if box is not None:
                crops[side] = _crop(source, box, dict(x=0, y=0, width=source.width, height=source.height))
        pair = (_pair(crops, f"{label} · {context}", styles) if all(crops.get(s) for s in SIDES)
                else '<p class="notice">A matching close-up is unavailable. See the full pages.</p>')
    rows = [[text(row[k]) for k in ("label", "actual", "expected", "status")] for row in item["details"]]
    details = table("Visual checks", ["Detail", "Current", "Expected", "Result"], rows) if rows else ""
    return (f'<article class="sheet detail"><h4>{text(label)}</h4>'
            f'<div class="row"><p class="muted">{text(context)}</p>{link}</div>{pair}{details}</article>')


def render(report, images) -> str:
    """Consume only checked report data and local PNG bytes. Never resolve paths or URLs."""
    scan_private(report)

    @lru_cache(maxsize=2)
    def pixels(key):
        raw = images.get(key)
        require(isinstance(raw, bytes) and raw.startswith(b"\x89PNG\r\n\x1a\n") and len(raw) <= 64_000_000,
                "Restore the original PNG audit capture.")
        return _image(BytesIO(raw))  # static pixels only, with metadata removed

    styles, pages, findings = [STYLE], {}, []
    meters = "".join(_meter(key, report["coverage"][key]) for key in COUNTS)
    limits = "".join(f"<li>{text(item)}</li>" for item in report["limits"])
    caveats = f'<aside class="notice"><b>What remains open</b><ul>{limits}</ul></aside>' if limits else ""
    for group in report["groups"]:
        examples = "".join(_example(item, pixels, pages, styles) for item in group["examples"])
        findings.append(f'<div class="finding"><h3>{text(group["name"])}</h3><p>{text(group["impact"])}</p>'
                        f'<p><b>Recommendation</b> · {text(group["recommendation"])}</p>{examples}</div>')
    if not findings:
        findings.append('<p>No examples recorded. Check the coverage above for limits.</p>')
    full = "".join(f'<article class="sheet detail" id="page-{n}" tabindex="-1"><h3>{text(context)}</h3>'
                   f'{pair}</article>' for n, context, pair in pages.values())
    page_nav = '<a href="#pages">Full pages</a>' if pages else ""
    page_section = f'<section id="pages"><h2>Full pages</h2>{full}</section>' if pages else ""
    css, css_hash = asset("design_guide.css", styles)
    js, js_hash = asset("design_guide.js")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; script-src 'sha256-{js_hash}'; style-src 'sha256-{css_hash}'; form-action 'none'; base-uri 'none'">
<title>Visual audit | Web Style System</title><style>{css}</style></head>
<body><a class="skip" href="#examples">Skip to examples</a>
<header id="summary"><div class="wrap hero"><div><div class="eyebrow">Web Style System · Phase 2</div>
<h1>Visual audit</h1><p>Compare the current application with its approved design.</p></div>
<div class="scope"><strong>Private review</strong><p>Recommendations only. No edits are authorized here.</p></div></div></header>
<nav aria-label="Audit sections"><div class="wrap"><a href="#summary">Coverage</a>
<a href="#examples">Examples</a>{page_nav}</div></nav>
<main class="wrap"><section><h2>Coverage</h2><div class="meters sheet">{meters}</div>
<p class="muted">Counts show what was checked. They include differences from the approved design.</p>{caveats}</section>
<section id="examples"><h2>Examples</h2>{"".join(findings)}</section>{page_section}</main>
<footer class="wrap"><a href="#summary">Back to coverage</a></footer>
<dialog aria-labelledby="caption"><div class="row"><h2 id="caption"></h2><div class="controls">
<label>Zoom <select id="zoom"><option value="0">Fit width</option><option value="1">100%</option>
<option value="2">200%</option><option value="3">300%</option></select></label>
<button id="close" autofocus>Close</button></div></div>
<div class="viewer" tabindex="0" role="region" aria-label="Enlarged image"><img alt=""></div></dialog>
<script>{js}</script></body></html>"""
