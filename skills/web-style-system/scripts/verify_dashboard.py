
"""Publish the HTML and JSON from one immutable local snapshot."""
import json
from time import perf_counter
from html import escape
import hashlib
import quick_design
from base64 import b64encode
from verify_state import HERE, atomic, local, save
from verify_metrics import collect

SUMMARY='dashboard-summary.v3.json'


def publish(home, data, html):
    documents = quick_design.documents(data["quickDesign"]) if "quickDesign" in data else {}
    payloads = {**documents, SUMMARY: json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode(),
                "dashboard.html": html}
    previous = {}
    for name in payloads:
        target = local(home, name)
        previous[name] = target.read_bytes() if target.is_file() else None
        if name in documents and previous[name] is not None and not previous[name].startswith(quick_design.MARKER):
            raise ValueError("Move the unrelated file occupying the private check or session note first.")
    written = []
    try:
        for name, payload in payloads.items():
            if previous[name] != payload:
                atomic(local(home, name), payload)
                written.append(name)
    except (OSError, ValueError) as error:
        for name in reversed(written):
            target = local(home, name)
            if target.is_file() and target.read_bytes() == payloads[name]:
                if previous[name] is None:
                    target.unlink()
                else:
                    atomic(target, previous[name])
        raise ValueError('Cannot publish dashboard. Check free space and permissions, then rerun dashboard.') from error
    totals=data['all']
    return dict(path='dashboard.html',summary=SUMMARY,eligible=totals['eligible'],
                missed=totals['eligible']-totals['recorded'],automatic=totals['automatic'])


def text(value):
    return escape(str(value),quote=True)


def properties(values):
    return ', '.join(f'{text(k)} {text(v)}' for k,v in (values or {}).items()) or 'Unknown'


def findings(rows):
    fields={'page':set(),'component':set(),'status':set(),'run':set()}
    cards=[]
    for row in reversed(rows):
        if row.get('reused'):
            continue
        prefix=''.join(f'<a class="link" href="{text(v)}">{text(k)}</a>' for k,v in row['links'].items())
        for c in row['checks']:
            values=dict(page=c['page'],component=c.get('rule') or 'Unresolved',
                        status=c['status'],run=row.get('run') or row['id'])
            for key,v in values.items():
                fields[key].add(v)
            attrs=' '.join(f'data-{k}="{text(v)}"' for k,v in values.items())
            cards.append(f'<article class="sheet pad" data-id="{text(row["id"])}" {attrs}>'
                         f'<h3>{text(c["page"])} · {text(values["component"])} · {text(c["status"])}</h3>'
                         f'<p>{text(row["at"])} · {text(row["origin"] or "No result")} · '
                         f'{text(row["version"] or "Approval unknown")}</p>')
            if c.get('context'):
                ctx=c['context']
                view=ctx['viewport']
                cards.append(f'<p>{text(ctx["page"])} · {text(ctx["role"])} · {text(ctx["theme"])} · '
                             f'{text(ctx["state"])} · {int(view["width"])} × {int(view["height"])}</p>')
            cards.append(f'<p>Approved · {properties(c.get("expected"))}<br>Rendered · {properties(c.get("observed"))}'
                         f'<br>Tolerance · {properties(c["tolerance"]) if c.get("tolerance") else "Exact if approved"}'
                         f'<br>Fit · {text(c.get("fit","Unknown"))}</p>'
                         f'<p>{text(c.get("reason","No valid measurement."))} {text(row["action"])}</p>')
            if c.get('current'):
                cards.append('<div class="pair">')
                for name,title in (('reference','Approved reference'),('current','After this edit')):
                    url=text(c[name])
                    ratio=f'{int(view["width"])} / {int(view["height"])}'
                    cards.append(f'<div>{title}')
                    if c[name]:
                        cards.append(f'<a href="{url}"><img width="280" loading="lazy" style="aspect-ratio:auto {ratio}" '
                                     f'src="{url}" alt="{title}"></a>')
                    else:
                        cards.append('<p>Unavailable</p>')
                    cards.append('</div>')
                cards.append('</div>')
            else:
                cards.append('<p>Current browser comparison unavailable.</p>')
            cards.append('<div class="row">'+prefix)
            for i,img in enumerate(c.get('images',[])[1:],2):
                cards.append(f'<a class="link" href="{text(img)}">Capture {i}</a>')
            if c.get('before'):
                cards.append(f'<a class="link" href="{text(c["before"])}">Before this edit</a>')
            cards.append('</div></article>')
    fields_html=['<form class="controls" aria-label="Filter findings">']
    for key,options in fields.items():
        fields_html.append(f'<label>{key.title()}<select name="{key}"><option value="">All</option>')
        for opt in sorted(options):
            fields_html.append(f'<option value="{text(opt)}">{text(opt[:10] if key=="run" else opt)}</option>')
        fields_html.append('</select></label>')
    return ''.join(fields_html)+('<button type="reset">Clear filters</button></form>'
            '<p role="status" id="count"></p><div class="stack">')+''.join(cards)+'</div>'


def render(home, data=None, attempt=None, *, quick_scope=None):
    from verify_reports import FILTER
    live = data is None
    started=perf_counter()
    phase4 = local(home, 'phase4.json').exists()
    if phase4:
        import verify_phase4
    if data is None and phase4 and not local(home, 'config.json').exists():
        data=verify_phase4.empty(home)
    if data is None:
        data=collect(home)
        import correction_metrics
        from verify_state import load
        if correction_metrics.configured(home):
            data['corrections']=correction_metrics.project(
                home,load(local(home,'config.json')),data['rows'],load(local(home,'state.json')),data.get('governance'))
    if any(row.get('listControls') for row in data['rows']):
        import list_metrics
        projected=list_metrics.project(data)
        if projected:
            data['listControls']=projected
    import verify_buttons
    data.pop('buttons',None)
    buttons=verify_buttons.summarize(data)
    if buttons:
        data['buttons']=buttons
    data.pop('styleHealth',None)
    if any((home/name).exists() or (home/name).is_symlink()
           for name in ('style-health.json','style-health-head.json')):
        import style_health
        data['styleHealth']=style_health.snapshot(home,data.get('revision') or 'unknown')
    data.pop('requiredFields', None)
    if (home / 'required-fields').exists() or (home / 'required-fields').is_symlink():
        from required_fields import snapshot
        data['requiredFields'] = snapshot(home)
    data.pop('ownerReview',None)
    if phase4:
        data['phase4']=verify_phase4.snapshot(home, data)
        owner = data['phase4'].pop('ownerReview',None)
        if owner:
            data['ownerReview'] = owner
    data.pop("quickDesign", None)
    if live:
        quick = quick_design.project(home, data, "verify" if attempt else quick_scope)
        if quick:
            data["quickDesign"] = quick
    def resource(name):
        return (HERE/name).read_text(encoding='utf8')
    css=resource('verify_dashboard.css')
    js=resource('verify_metrics.mjs')+'\n'+resource('verify_dashboard.mjs')+'\n'+FILTER
    signature=b64encode(hashlib.sha256(js.encode()).digest()).decode()
    cards=findings(data['rows'])
    notes=next((r.get('notes') or {} for r in reversed(data['rows']) if not r.get('reused')), {})
    data['generationMs']=round((perf_counter()-started)*1000,2)
    packed=json.dumps(data,ensure_ascii=True,allow_nan=False,separators=(',',':')).replace('<',r'\u003c')
    html=f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{signature}'; style-src 'unsafe-inline'; img-src 'self' file:; form-action 'none'; base-uri 'none'">
<title>Page verification | Web Style System</title><style>{css}</style>
<body><header id="header"></header><main id="view" tabindex="-1"></main>
<section class="wrap content" id="findings" hidden><h2>Findings</h2>
<div id="findingsScope"></div>{cards}
<div class="compact-grid sheet pad"><div>PDF pages inspected<b>{text(notes.get('inspection','Unknown'))}</b></div>
<div>Tests passed<b>{text(notes.get('tests','Unknown'))}</b></div></div></section>
<noscript>Enable local scripting to browse edits or open dashboard-summary.v3.json.</noscript>
<script type="application/json" id="snapshot">{packed}</script><script type="module">{js}</script></body></html>"""
    result=publish(home,data,html.encode())
    if phase4:
        verify_phase4.published(home, data)
    if attempt:
        # Retain the first publication time separately. Reopening never creates a sample.
        row=next((r for r in data['rows'] if r['id']==attempt),None)
        if row and row.get('run'):
            local(home,'timings').mkdir(mode=0o700,exist_ok=True)
            path=local(home,'timings/'+attempt+'.json')
            if not path.exists():
                save(path,dict(schema='timing/3',id=attempt,run=row['run'],generation=data['generationMs']))
    return result
