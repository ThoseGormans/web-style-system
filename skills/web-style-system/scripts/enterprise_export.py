"""Explicit snapshot export. No live references, user labels, images or arbitrary metadata."""
from hashlib import sha256
from html import escape
from io import BytesIO
import json
from zipfile import ZipFile
from datetime import datetime

from enterprise_authority import require_role
from verify_state import digest, require, local, atomic
from verify_metrics import safe

FILES = ['summary.html','manifest.json','checksums.json']
OUTCOMES = ('Blocked','Incomplete','Decision pending','Meets policy with exceptions',
            'Meets policy','Outside scope')


def _when(text):
    if text is None:
        return None
    stamp = datetime.fromisoformat(text)
    require(stamp.utcoffset() is not None and stamp.utcoffset().total_seconds()==0,'UTC required.')
    return stamp.isoformat()


def _alias(value):
    return digest(value) if value else None


def project(report, actor):
    """Only publish pseudonymous references, fixed vocabulary and calculated totals."""
    apps = report['apps']
    require(apps,'Select at least one application.')
    require_role(actor, 'export', report['simulated'], apps=[a['id'] for a in apps])
    rows = []
    for app in apps:
        require(app['outcome'] in OUTCOMES, 'Unknown outcome.')
        facts = []
        for item in app['obligations']:
            proof = item.get('evidence') or {}
            require(item['platform'] in ('web','ios','android') and
                    item['raw'] in ('Match','Adjust','Unverified'), 'Unexpected result.')
            facts.append(dict(platform=item['platform'],status=item['raw'],
                              mandatory=item['mandatory'],blocked=item['blocked'],
                              exception=_alias((item.get('exception') or {}).get('decision')),
                              evidence=_alias(proof.get('id')),observed=_when(proof.get('at')),
                              **{k:_alias(item[k]) for k in ('policy','version','component','rule','decision')}))
        rows.append(dict(application=_alias(app['id']),checkout=_alias(app['checkout']),
                         revision=_alias(app['revision']),outcome=app['outcome'],counts=app['counts'],
                         decisions=[_alias(d) for d in app['decisions']],checks=facts))
    return safe(dict(schema='enterprise-export/1',snapshot=True,simulated=report['simulated'],
                     evaluated=_when(report['generated']),applications=rows,kpis=report['kpis']))


def _html(data):
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8">',
             '<meta http-equiv="Content-Security-Policy" content="default-src &#39;none&#39;">',
             '<title>Executive review</title><h1>Executive review</h1>',
             '<p>Offline snapshot · fictional decisions · '+escape(data['evaluated'])+'</p>']
    for i,app in enumerate(data['applications'],1):
        parts.append(f'<h2>Application {i} · {app["application"][:12]} · {escape(app["outcome"])}</h2>')
        parts.append('<p>'+escape(' · '.join(f'{k} {v}' for k,v in app['counts'].items()))+'</p>')
        for fact in app['checks']:
            parts.append('<p>'+escape(' · '.join((fact['platform'],fact['status'],
                'Rule '+fact['rule'][:12], 'Evidence '+(fact['evidence'] or 'unknown')[:12])))+'</p>')
    parts.append('<p>Full identifiers and measures are in manifest.json. No release authority.</p></html>')
    return ''.join(parts).encode()


def _files(data):
    payload = {'summary.html':_html(data),
               'manifest.json':json.dumps(data,ensure_ascii=True,allow_nan=False,indent=2).encode()}
    payload['checksums.json'] = json.dumps({k:sha256(v).hexdigest() for k,v in payload.items()}).encode()
    return payload


def preview(report, actor):
    data = project(report,actor)
    return dict(included=data,files=FILES,reviewed=digest(data))


def validate(blob, expected):
    with ZipFile(BytesIO(blob)) as z:
        require(z.namelist()==FILES,'Wrong export scope.')
        for name,content in _files(expected).items():
            require(z.getinfo(name).file_size==len(content) and z.read(name)==content,
                    'Changed or inconsistent export.')


def publish(store, report, actor, reviewed, confirm):
    data = project(report,actor)
    require(digest(data)==reviewed,'Scope or evidence changed. Review again.')
    buf = BytesIO()
    with ZipFile(buf,'w') as archive:
        for name,value in _files(data).items():
            archive.writestr(name,value)
    blob = buf.getvalue()
    validate(blob,data)
    target = local(store,'review-'+reviewed+'.zip')
    require(not target.exists(),'Export already exists.')
    confirm()
    atomic(target,blob)
    validate(target.read_bytes(),data)
    return target.name
