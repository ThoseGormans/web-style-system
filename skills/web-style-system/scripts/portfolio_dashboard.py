"""Build a local portfolio without project scripts or external resources."""
import base64
import hashlib
import json
from pathlib import Path


def render(summary: dict) -> str:
    path = Path(__file__)
    css = path.with_suffix('.css').read_text(encoding='utf8')
    js = path.with_suffix('.mjs').read_text(encoding='utf8')
    signature = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
    packed = json.dumps(summary, allow_nan=False).replace('<', r'\u003c')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{signature}'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<title>Applications | Web Style System</title><style>{css}</style>
<body><header><div>Web Style System<small>V9 · LOCAL</small></div></header>
<main><section id="portfolio"></section><section id="detail" hidden></section></main>
<noscript>Enable local scripting to browse the portfolio.</noscript>
<script type="application/json" id="snapshot">{packed}</script><script type="module">{js}</script></body></html>"""
