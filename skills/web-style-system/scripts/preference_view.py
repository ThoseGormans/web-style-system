"""Private offline reports. Only the separately reviewed decision writer can record consent."""
from base64 import b64decode, b64encode
from hashlib import sha256
from html import escape
from pathlib import Path
import re

from verify_metrics import safe


def text(value):
    return escape(safe(str(value)))


def _document(title, name, body, interactive=False):
    path=Path(__file__)
    css=path.with_name('portfolio_dashboard.css').read_text(encoding='utf8')
    css+=path.with_suffix('.css').read_text(encoding='utf8')
    js=path.with_suffix('.mjs').read_text(encoding='utf8') if interactive else ''
    signature=b64encode(sha256(js.encode()).digest()).decode()
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{signature}'; img-src data:; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<title>{title} | Web Style System</title><style>{css}</style>
<body><header><div>{title}<small>Local snapshot</small></div></header>
<main><p class="kicker">{text(name)}</p>{body}</main><script>{js}</script></body></html>"""


def _list(items):
    return '<ul>'+''.join(f'<li>{text(item)}</li>' for item in items)+'</ul>' if items else ''


def _png(value):
    if not isinstance(value,str) or not value.startswith('data:image/png;base64,'):
        return False
    try:
        from platform_evidence import validate_png
        if len(value)>16000000:
            return False
        raw=b64decode(value.partition(',')[2],validate=True)
        validate_png(raw,sha256(raw).hexdigest())
        return True
    except (ValueError,OSError,SyntaxError):
        return False


def _recommendations(changes, comparisons):
    """Pair only a ban and its required alternative with the same complete proof."""
    scopes={}
    for rule in changes:
        if rule['family']=='disclosure':
            scopes.setdefault((rule['task'],tuple(rule['pages'])),[]).append(rule)
    partners={}
    for group in scopes.values():
        if len(group)!=2 or {r['decision'] for r in group}!={'required','prohibited'}:
            continue
        first,second=group
        proof=comparisons.get(first['id'])
        if (first['pattern']==second['pattern'] or first['id']==second['id']
                or not proof or proof!=comparisons.get(second['id'])):
            continue
        if not all(_png(proof.get(side)) for side in ('current','proposed')):
            continue
        partners[first['id']]=second
    paired={partner['id'] for partner in partners.values()}
    return [(r,partners.get(r['id'])) for r in changes if r['id'] not in paired]


def _terms(rule):
    title=f"{text(rule['decision'].capitalize())} · {text(rule['pattern'])}"
    variants=_list(rule.get('variants',[]))
    tokens=_list([f"{key} · {value}" for key,value in rule.get('tokens',{}).items()])
    exceptions=_list([f"{r['page']} · {r['reason']} · expires {r['expires']}" for r in rule.get('exceptions',[])])
    return f"""<h3>{title}</h3>{'<p>'+text(rule['purpose'])+'</p>' if rule.get('purpose') else ''}<p>{text(rule['reason'])}</p>
{('<strong>Permitted variants</strong>'+variants) if variants else ''}
{('<strong>Proposed values</strong>'+tokens) if tokens else ''}
{('<strong>Exceptions</strong>'+exceptions) if exceptions else ''}
"""


def _choice(rule, proof, *, editable=True, visual=True, partner=None):
    pages=' · '.join(map(text,rule['pages']))
    visuals=''
    complete=True
    for key in ('current','proposed'):
        label=key.capitalize()
        image=proof.get(key)
        if _png(image):
            content=f'<img alt="{label} {text(rule["task"])}" src="{image}">'
        else:
            complete=False
            content='Comparison unavailable · Unverified'
        visuals+=f'<figure><figcaption>{label}</figcaption>{content}</figure>'
    controls = ''
    if editable:
        controls = f"""<div class="controls expanded"><button data-action="change">Change a choice</button>
<button data-action="defer">Defer</button><strong>{'Included' if complete else 'Review needed'}</strong></div>"""
    if not visual:
        visuals=''
    choice_id=text(rule['id'])
    obligations=_terms(rule)
    if partner:
        partner_id=text(partner['id'])
        choice_id+=' and '+partner_id
        obligations+=f'<small>{text(partner["family"])} · {partner_id}</small>'+_terms(partner)
        obligations+='<p>Change or defer both rules together.</p>'
    attribute=f' data-choice="{choice_id}"' if editable else ''
    return f"""<article{attribute}><small>{text(rule['family'])} · {text(rule['id'])}</small>
<h2>{text(rule['task'])}</h2><p>Applies to {pages}</p>
<div class="pair">{visuals}</div><small>{text(proof.get('description',''))}</small>
{obligations}{controls}</article>""",complete


def render_review(preview):
    evidence=preview.get('evidence') or {}
    if not isinstance(evidence,dict):
        evidence={}
    changes=preview['changes']
    reviewed=preview.get('reviewed','')
    body=f"""<h1>Design preferences</h1>
<p>{text(preview.get('action','Review')).capitalize()} · {text(preview['version'])} · Verify only</p>
<p class="notice">Source changes off. Changing navigation or behavior needs separate permission.</p>"""
    if evidence.get('contexts'):
        body+='<div><strong>Review contexts</strong>'+_list(evidence['contexts'])+'</div>'
    if evidence.get('unknowns'):
        body+='<div><strong>Unverified scope</strong>'+_list(evidence['unknowns'])+'</div>'
    action=preview.get('action','approve')
    editable=action=='approve'
    allowed=bool((changes or action=='disable') and re.fullmatch('[a-f0-9]{64}',reviewed))
    label='Approve shown choices'
    if action in ('rollback','disable'):
        if action=='disable':
            if changes:
                raise ValueError('Disable must not propose new choices.')
            label='Disable preferences'
            body+='<h2>Disable preferences</h2><p>Pause all preference checks. Existing verification and opt-outs remain intact.</p>'
        else:
            label='Restore '+text(preview['target'])
            if changes!=preview['rules']:
                raise ValueError('Show every restored preference.')
            body+=f'<h2>{label}</h2><p>Return to the recorded scope. Fresh verification is required.</p>'
        body+='<p>No new scope. History, earlier decisions and evidence remain available.</p>'
        removed=preview['rules'] if action=='disable' else preview.get('removed',[])
        if removed:
            body+='<h2>Checks leaving active scope</h2>'
            for rule in removed:
                body+=_choice(rule,{},editable=False,visual=False)[0]
        if changes:
            body+='<h2>Restored choices</h2>'
    elif not editable:
        raise ValueError('Unsupported review action.')
    elif not changes:
        body+='<p>No new choices. Existing decisions remain in effect.</p>'
    if editable and (preview.get('superseded') or preview.get('removed')):
        prior=preview.get('removed',[])
        if not changes or not prior or set(preview.get('superseded',[]))!={r['id'] for r in prior}:
            raise ValueError('Show every replaced choice before approval.')
        body+='<h2>Former rules leaving scope</h2><p>Approval replaces these rules. Only exceptions shown on the new choices will apply.</p>'
        for rule in prior:
            body+=_choice(rule,{},editable=False,visual=False)[0]
        body+='<h2>Replacement choices and scope</h2>'
    if preview.get('revised'):
        body+='<h2>Earlier versions of revised choices</h2>'
        for rule in preview['revised']:
            body+=_choice(rule,{},editable=False,visual=False)[0]
        body+='<h2>Proposed revisions</h2>'
    comparisons=evidence.get('comparisons',{})
    cards=_recommendations(changes,comparisons) if editable else [(rule,None) for rule in changes]
    for rule,partner in cards:
        card,complete=_choice(rule,comparisons.get(rule['id'],{}),editable=editable,partner=partner)
        body+=card
        allowed=allowed and complete
    changed={c['id'] for c in changes}
    retained=[r for r in preview.get('rules',[]) if r['id'] not in changed]
    if retained and editable:
        body+='<h2>Existing choices preserved</h2>'
        for rule in retained:
            body+=_choice(rule,{},editable=False,visual=False)[0]
    if changes or not editable:
        count=f'Proposed choices · {len(changes)}.' if editable else 'Separate management decision.'
        if len(cards)!=len(changes):
            count=f'Proposed choices · {len(cards)} covering {len(changes)} rules.'
        body+=f'<p id="count">{count} No consent is recorded by opening this sheet. A stale proposal must be reviewed again.</p>'
        if allowed:
            body+=f'<button id="approve" data-review="{reviewed}">{label}</button>'
        body+='<p role="status" tabindex="-1"></p>'
    body+='<details><summary>Review evidence and limits</summary>Only the displayed changes are proposed. Trust, implementation and release are separate.'
    body+=f'<p>Review ID · {text(reviewed)}</p></details>'
    return _document('Design review', evidence.get('name','Project'),body,True)


def render_result(result):
    checks=result['checks']
    pending=result.get('pending',[])
    unknown=result.get('unknowns',[])
    untested=sum(c['outcome'] not in ('Match','Adjust') for c in checks)
    mandatory=[c for c in checks if not c.get('advisory')]
    failures=[c for c in mandatory if c['outcome']=='Adjust']
    groups={('group',c['cause']) if c.get('cause') else ('individual',i) for i,c in enumerate(failures)}
    advice=[c for c in checks if c.get('advisory') and c['outcome']=='Adjust']
    total=len(checks)
    measured=total-untested
    status=result.get('status')
    if failures or status=='Needs adjustment':
        heading='Needs adjustment'
    elif (untested or unknown or not mandatory or not result.get('receipt')
          or status!='Verified for the recorded scope'):
        heading='Unverified'
    else:
        heading='Mandatory checks matched'
    coverage='Unknown · scope incomplete' if unknown else 'No applicable checks recorded'
    if total and not unknown:
        coverage=f'{measured}/{total} tested including advice · {untested} unverified<progress aria-label="Checks tested" max="{total}" value="{measured}"></progress>'
    summary=f'{len(groups)} shared cause · ' if len(groups)==1 and len(failures)>1 else ''
    issue=f'<p class="notice">{text(failures[0]["page"])} · {text(failures[0]["reason"])}</p>' if failures else ''
    body=f"""<h1>{heading}</h1>{issue}
<p class="note">Saved review only. Recheck current evidence before acting.</p>
<div class="stats"><article>Decisions needed<strong>{len(pending)}</strong></article>
<article>Defect groups<strong>{len(groups)}</strong></article></div>
<article><h2>Verification coverage</h2>{coverage}
<p>{summary}{len(failures)} mandatory failures · {len(checks)-len(mandatory)} advisory checks</p></article>"""
    if advice:
        body+=f'<h2>{len(advice)} advisory difference{"s" if len(advice)!=1 else ""}</h2>'
        body+=_list([f"{c['page']} · {c['reason']}" for c in advice])
    if unknown:
        body+='<h2>Unknown scope</h2>'+_list(unknown)
    if pending:
        body+='<h2>Decisions</h2>'+_list(pending)
    body+='<details><summary>Compare affected views and evidence</summary>'
    for c in checks:
        kind='Advice' if c.get('advisory') else 'Mandatory'
        body+=f"""<h3>{text(c['page'])} · {text(c['task'])}</h3>
<p>{kind} · {text(c['outcome'])} · {text(c['rule'])}</p><p>{text(c['reason'])}</p>"""
    body+=f'<small>Receipt · {text(result.get("receipt") or "Unavailable")}</small></details>'
    return _document('Design standards',result.get('name','Project'),body)
