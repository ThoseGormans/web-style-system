"""Private, offline owner examples for measured Phase 2 audits."""
from functools import lru_cache
from html import escape
from io import BytesIO
import re

from design_guide import _crop, _image, _png
from design_html import AXES, asset, picture, table
from verify_state import require
from worksheet_io import scan_private


COUNTS = ("pages", "views", "states", "objects", "relationships", "measurements")
AUDIT = {"current": "Current", "reference": "Approved reference"}
IMPLEMENTATION = {"before": "Before", "reference": "Approved reference", "actual": "Implemented"}
INDEPENDENT = {"reference": "Approved reference", "actual": "Independent capture", "before": "Earlier capture"}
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
IMPLEMENTATION_STYLE = """
.detail .pair{grid-template-columns:repeat(3,minmax(0,1fr))}
.detail figure:last-child{border-color:var(--teal)}
.detail td svg{display:block;color:var(--teal);margin-bottom:5px}
.detail td:nth-child(4){font-weight:600;color:var(--teal)}
@media(max-width:935px){.detail .pair{grid-template-columns:1fr}}
"""
INDEPENDENT_STYLE = """
.detail figure:last-child{border-color:var(--line)}
.detail figure:nth-child(2){border-color:var(--teal)}
.detail td:nth-child(4){font-weight:400;color:var(--ink)}
.detail td:nth-child(3){font-weight:600;color:var(--teal)}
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


def _pictures(captures, description, styles, sides):
    """Use a single pixel scale so a change in size remains visible."""
    from PIL import Image
    widths = {}
    figures = []
    for i, (side, label) in enumerate(sides.items(), 1):
        if not captures.get(side):
            figures.append(f'<figure><figcaption><strong>{label}</strong></figcaption>'
                           '<p class="muted">No matching image is available.</p></figure>')
            continue
        with Image.open(BytesIO(captures[side]), formats=["PNG"]) as image:
            widths[i] = image.width
        figures.append(picture(captures, side, label, description))
    width = max(widths.values())
    anchor = f"pair-{len(styles)}"
    styles.append(f"#{anchor} .image{{max-width:{width}px}}" + "".join(
        f"#{anchor} figure:nth-child({i}) img{{width:{w / width:.5%}}}" for i, w in widths.items()))
    return f'<div class="pair" id="{anchor}">{"".join(figures)}</div>'


def _details(items, implementation, independent):
    if not items:
        return ""
    columns = {"label": "Detail", "actual": "Current", "expected": "Expected", "status": "Result"}
    if implementation:
        columns = {"label": "Detail", "before": "Before", "expected": "Approved",
                   "actual": "Implemented", "status": "Result"}
    elif independent:
        columns = {"label": "Detail", "expected": "Approved", "actual": "Independent",
                   "before": "Earlier check", "status": "Result"}
    rows = []
    for item in items:
        row = [text(item[k]) for k in columns]
        if (implementation or independent) and item.get("axis") in AXES:
            label, path = AXES[item["axis"]]
            row[0] = (f'<svg role="img" aria-label="{label}" viewBox="0 0 24 24" width="22" height="22" '
                      f'fill="none" stroke="currentColor" stroke-width="1.7"><path d="{path}"/></svg>') + row[0]
        rows.append(row)
    return table("Visual checks", list(columns.values()), rows)


def _example(item, pixels, pages, styles, implementation, independent):
    label, context = item["label"], item["context"]
    sides = INDEPENDENT if independent else IMPLEMENTATION if implementation else AUDIT
    partial = implementation or independent
    keys = tuple(item[side] for side in sides) + (context,)
    link = ""
    available = [s for s in sides if item[s]]
    pair = ('<p class="notice">No matching full pages are available.</p>' if partial else
            '<p class="notice">A matching pair of full pages is unavailable.</p>')
    if available and (partial or len(available) == len(sides)):
        sources = {side: pixels(item[side]) for side in available}
        if keys not in pages:
            full = _pictures({s: _png(image) for s, image in sources.items()}, f"Full page · {context}", styles, sides)
            pages[keys] = (len(pages) + 1, context, full)
        number = pages[keys][0]
        target = "pages" if number == 1 else f"page-{number}"
        link = f'<a href="#{target}">Compare full pages</a>'
        crops = {}
        for side, source in sources.items():
            box = item[side + "Box"]
            if box is not None:
                crops[side] = _crop(source, box, dict(x=0, y=0, width=source.width, height=source.height))
        show = any(crops.values()) if partial else all(crops.get(s) for s in sides)
        pair = (_pictures(crops, f"{label} · {context}", styles, sides) if show
                else '<p class="notice">A matching close-up is unavailable. See the full pages.</p>')
    details = _details(item["details"], implementation, independent)
    return (f'<article class="sheet detail"><h4>{text(label)}</h4>'
            f'<div class="row"><p class="muted">{text(context)}</p>{link}</div>{pair}{details}</article>')


def render(report, images, *, implementation=False, independent=False, metadata=None) -> str:
    """Consume only checked report data and local PNG bytes. Never resolve paths or URLs."""
    scan_private(report)

    @lru_cache(maxsize=2)
    def pixels(key):
        raw = images.get(key)
        require(isinstance(raw, bytes) and raw.startswith(b"\x89PNG\r\n\x1a\n") and len(raw) <= 64_000_000,
                "Restore the original PNG audit capture.")
        return _image(BytesIO(raw))  # static pixels only, with metadata removed

    styles, pages, findings = [STYLE], {}, []
    if implementation or independent:
        styles.append(IMPLEMENTATION_STYLE)
    if independent:
        styles.append(INDEPENDENT_STYLE)
    meters = "".join(_meter(key, report["coverage"][key]) for key in COUNTS)
    limits = "".join(f"<li>{text(item)}</li>" for item in report["limits"])
    caveats = f'<aside class="notice"><b>What remains open</b><ul>{limits}</ul></aside>' if limits else ""
    for group in report["groups"]:
        examples = "".join(_example(item, pixels, pages, styles, implementation, independent)
                           for item in group["examples"])
        heading = "Result" if implementation or independent else "Recommendation"
        findings.append(f'<div class="finding"><h3>{text(group["name"])}</h3><p>{text(group["impact"])}</p>'
                        f'<p><b>{heading}</b> · {text(group["recommendation"])}</p>{examples}</div>')
    if not findings:
        findings.append('<p>No examples recorded. Check the coverage above for limits.</p>')
    full = "".join(f'<article class="sheet detail" id="page-{n}" tabindex="-1"><h3>{text(context)}</h3>'
                   f'{pair}</article>' for n, context, pair in pages.values())
    page_nav = '<a href="#pages">Full pages</a>' if pages else ""
    page_section = f'<section id="pages"><h2>Full pages</h2>{full}</section>' if pages else ""
    css, css_hash = asset("design_guide.css", styles)
    js, js_hash = asset("design_guide.js")
    title = "Implementation review" if implementation else "Visual audit"
    intro = ("Compare the original, approved and implemented views." if implementation else
             "Compare the current application with its approved design.")
    scope = ("The changes are still private. You decide whether to accept them." if implementation else
             "Recommendations only. No edits are authorized here.")
    phase = 3 if implementation else 2
    if independent:
        phase, title = 4, "Independent visual check"
        intro = "Compare the approved design with the fresh check and earlier verification."
        scope = "Your earlier choices guide this check. Release requires a separate decision."
    candidate = ""
    if independent and metadata is not None:
        scan_private(metadata)
        banner = ('<p class="notice"><b>Fictional demonstration · Simulated - not deployed</b></p>'
                  if metadata["fictional"] else "")
        css, css_hash = asset("design_guide.css", styles + [
            ".candidate{padding:var(--pad);overflow-wrap:anywhere}.candidate p{margin:0 0 8px}"
        ])
        candidate = (f'<section class="sheet candidate" aria-labelledby="reviewed-version">'
                     f'<h2 id="reviewed-version">Reviewed version</h2>{banner}'
                     f'<p><b>Approved scope</b><br>{text(metadata["approvedScope"])}</p>'
                     f'<p><b>Candidate SHA-256</b><br>{text(metadata["candidate"])}</p>'
                     f'<p><b>Source SHA-256</b><br>{text(metadata["source"])}</p>'
                     f'<p>{text(metadata["disposition"])}</p></section>')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; script-src 'sha256-{js_hash}'; style-src 'sha256-{css_hash}'; form-action 'none'; base-uri 'none'">
<title>{title} | Web Style System</title><style>{css}</style></head>
<body><a class="skip" href="#examples">Skip to examples</a>
<header id="summary"><div class="wrap hero"><div><div class="eyebrow">Web Style System · Phase {phase}</div>
<h1>{title}</h1><p>{intro}</p></div>
<div class="scope"><strong>Private review</strong><p>{scope}</p></div></div></header>
<nav aria-label="Audit sections"><div class="wrap"><a href="#summary">Coverage</a>
<a href="#examples">Examples</a>{page_nav}</div></nav>
<main class="wrap">{candidate}<section><h2>Coverage</h2><div class="meters sheet">{meters}</div>
<p class="muted">Counts show what was checked. They include differences from the approved design.</p>{caveats}</section>
<section id="examples"><h2>Examples</h2>{"".join(findings)}</section>{page_section}</main>
<footer class="wrap"><a href="#summary">Back to coverage</a></footer>
<dialog aria-labelledby="caption"><div class="row"><h2 id="caption"></h2><div class="controls">
<label>Zoom <select id="zoom"><option value="0">Fit width</option><option value="1">100%</option>
<option value="2">200%</option><option value="3">300%</option></select></label>
<button id="close" autofocus>Close</button></div></div>
<div class="viewer" tabindex="0" role="region" aria-label="Enlarged image"><img alt=""></div></dialog>
<script>{js}</script></body></html>"""
