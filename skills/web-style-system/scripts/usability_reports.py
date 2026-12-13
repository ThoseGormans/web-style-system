"""Read-only V7 projections. Relative image links are local to the report folder."""
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re

from verify_metrics import safe
from verify_state import atomic, local, require
from worksheet_io import file_hash


def measurements(values):
    return ' · '.join(f'{key} = {json.dumps(value, ensure_ascii=False)}'
                      for key, value in values.items()) or 'Unknown'


def count(n, noun):
    return f'{n} {noun}' + ('' if n == 1 else 's')


def sections(report):
    yield 'title', 'Usability review'
    yield 'body', ('Fictional project' if report['fixture'] else 'Project evidence') + ' · ' + report['scope']
    yield 'body', 'Revision ' + report['revision']
    yield 'body', 'Advisory only. A design decision grants no implementation or release permission.'
    findings = report['findings']
    current = [f for f in findings if f['outcome'] != 'Resolved']
    views = {v['id'] for f in current for v in f['views']}
    pending = [f for f in current if f['decision'] == 'Pending'
               and not f.get('historical') and f['revision'] == report['revision']]
    blockers = sum(f['priority'] == 'blocker' for f in current)
    yield 'body', ' · '.join((count(len(current), 'recommendation'), count(len(views), 'affected view'),
                              count(len(pending), 'pending decision'), count(blockers, 'task blocker')))
    yield 'body', ' · '.join(f"{status} {sum(f['outcome'] == status for f in findings)}"
                             for status in ('New', 'Recurring', 'Unresolved', 'Resolved'))
    for gap in report['gaps']:
        yield 'body', 'Unverified · ' + gap
    if pending:
        yield 'heading', 'Most useful improvements'
        for f in pending[:3]:
            yield 'body', f"{f['id']} · {f['priority']} · {f['recommendation']}"
    for name, snapshot in [('Current', report), ('Prior', report.get('prior'))]:
        if not snapshot:
            yield 'body', 'No comparable prior period'
            continue
        period = snapshot['period']
        yield 'heading', f"{name} · {period['start']} to {period['end']} · {count(period['samples'], 'sample')}"
        for key, m in sorted(snapshot['metrics'].items()):
            value = 'Unknown' if m['value'] is None else m['value']
            yield 'label', f"{key} {m['name']} · {value} {m['unit']}"
            yield 'body', f"{m['detail']} Source · {m['source']}"
    for f in findings:
        yield 'heading', f"{f['id']} · {f['priority']} · {f['outcome']} · Style {f['style']}"
        yield 'label', f"{f['task']} · {f['component']} · Revision {f['revision']}"
        for key in ('rule', 'observation', 'impact', 'recommendation', 'confidence', 'assessment',
                    'protect', 'tradeoff', 'verify', 'decision', 'scope', 'ownerResponse', 'expiry', 'nextAction'):
            value = f.get(key)
            if value:
                label = re.sub(r'([A-Z])', r' \1', key).capitalize()
                yield 'body', label + ' · ' + (' · '.join(value) if isinstance(value, list) else str(value))
        for v in f['views']:
            yield 'label', ' · '.join(v[k] for k in ('page', 'task', 'component', 'role', 'state', 'viewport', 'style'))
            yield 'body', measurements(v['measurement'])
            if v.get('comparison'):
                yield 'body', 'Before and proposed · ' + measurements(v['comparison'])
            render = 'Historical render' if f.get('historical') or f['revision'] != report['revision'] else 'Current render'
            for key, label in [('reference', 'Approved reference'), ('evidence', render), ('proposed', 'Proposed')]:
                if v.get(key):
                    yield 'link', (label, Path(v[key]).name)
                elif key != 'proposed':
                    yield 'body', label + ' · Unverified'


def markdown(lines):
    prefixes = {'title': '# ', 'heading': '## ', 'label': '### ', 'body': ''}
    for kind, text in lines:
        if kind == 'link':
            yield f'[{text[0]}]({text[1]})'
        else:
            # Escape Markdown punctuation as well as raw HTML in owner or observer text.
            yield prefixes[kind] + re.sub(r'([\\`*_{}\[\]()#+.!|~>-])', r'\\\1', escape(' '.join(text.split())))


def pdf(lines):
    from pypdf import PdfReader
    import reportlab
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate

    fonts = Path(reportlab.__file__).parent / 'fonts'
    pdfmetrics.registerFont(TTFont('ReviewRegular', str(fonts / 'Vera.ttf')))
    pdfmetrics.registerFont(TTFont('ReviewBold', str(fonts / 'VeraBd.ttf')))
    styles = {kind: ParagraphStyle(kind, fontName='ReviewRegular' if kind == 'body' else 'ReviewBold',
                                   fontSize=size, leading=size+4, spaceAfter=6,
                                   textColor='#005e54' if kind in ('link', 'heading') else '#112e40',
                                   keepWithNext=kind in ('title', 'heading', 'label'))
              for kind, size in [('title', 19), ('heading', 13), ('label', 10), ('body', 10), ('link', 10)]}
    out = BytesIO()
    story = []
    for kind, text in lines:
        if kind == 'link':
            label, filename = text
            content = f'<link href="{filename}"><u>{label}</u></link>'
        else:
            content = escape(text)
        story.append(Paragraph(content, styles[kind]))
    SimpleDocTemplate(out, title='Usability review', leftMargin=42, rightMargin=42,
                      topMargin=40, bottomMargin=40, invariant=1).build(story)
    reader = PdfReader(out)
    rendered = ''.join(''.join(page.extract_text().split()) for page in reader.pages)
    links = [str(annotation.get_object()['/A']['/URI']) for page in reader.pages for annotation in page.get('/Annots', [])]
    require(links == [text[1] for kind, text in lines if kind == 'link'], 'Invalid PDF evidence links.')
    for kind, text in lines:
        if kind == 'label' and re.match(r'K\d\d ', text):
            require(''.join(text.split()) in rendered, 'Missing PDF metric.')
    return out.getvalue()


def export(home, report):
    safe(report)
    folder = local(home, 'usability')
    folder.mkdir(mode=0o700, exist_ok=True)
    paths = {ext: local(folder, 'report.' + ext) for ext in ('json', 'md', 'pdf')}
    images = {v[key] for f in report['findings'] for v in f['views']
              for key in ('evidence', 'reference', 'proposed') if v.get(key)}
    for path in images:
        require(re.fullmatch(r'usability/[0-9a-f]{64}\.png', path)
                and file_hash(local(home, path, must_exist=True)) == Path(path).stem, 'Invalid evidence image.')
    lines = list(sections(report))
    try:
        document = pdf(lines)
    except ImportError:
        require(not paths['pdf'].exists(), 'Cannot refresh the previous PDF. Check local PDF packages.')
        report['pdf'] = False
    else:
        atomic(paths['pdf'], document)
        report['pdf'] = True
    atomic(paths['md'], ('\n\n'.join(markdown(lines))+'\n').encode())
    atomic(paths['json'], json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2).encode())
    return report
