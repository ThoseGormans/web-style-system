"""Read-only local view. Supply a scoped, redacted evaluation, never the registry."""
from pathlib import Path



def render(data: dict) -> str:
    import base64
    import hashlib
    import json

    path = Path(__file__)
    css = path.with_name('portfolio_dashboard.css').read_text(encoding='utf8')
    css += path.with_suffix('.css').read_text(encoding='utf8')
    js = path.with_suffix('.mjs').read_text(encoding='utf8')
    signature = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode()
    packed = json.dumps(data, allow_nan=False).replace('<', r'\u003c')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{signature}'; img-src data:; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<title>Enterprise governance | Web Style System</title><style>{css}</style>
<body><header><div>Web Style System<small>V10 · LOCAL</small></div><nav aria-label="Review"></nav></header>
<main tabindex="-1"></main>
<noscript>Enable local scripting to browse the review.</noscript>
<script type="application/json" id="snapshot">{packed}</script><script type="module">{js}</script></body></html>"""
