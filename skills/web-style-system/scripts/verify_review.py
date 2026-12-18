"""Describe measured style differences and compare private report or email renders."""
from datetime import datetime, timezone
import json
from math import isfinite
from pathlib import Path
import re
import subprocess

import verify_state as vs
from verify_metrics import safe
from verify_state import digest, file_hash, local, require
from worksheet_io import read_json


def label(value, fallback):
    """Use bounded display text, never instructions, paths, links or raw message data."""
    if (not isinstance(value, str) or not re.fullmatch(r"[\w .,:#%+()·/-]{1,100}", value)
            or re.search(r'://|\bwww\.|\.\./|^/', value, re.I)):
        return fallback
    try:
        safe(value)
    except ValueError:
        return fallback
    return value.strip() or fallback


def pair(reference, current, name):
    def picture(item, caption, unavailable):
        if not item:
            return unavailable
        require(re.fullmatch(r'[\w-]+\.(?:png|jpe?g|webp)', item['path'], re.I),
                'Expected a local comparison image.')
        return f"![{caption}]({item['path']})"
    left = picture(reference, 'Approved design', 'Approved image unavailable')
    right = picture(current, 'Current '+name, 'Current image unavailable')
    return f'Approved design | Current {name}\n--- | ---\n{left} | {right}'


def difference(prop, expected, actual):
    before, after = label(expected, 'unavailable'), label(actual, 'unavailable')
    if prop == "buttonGeometry":
        return f"Check the button layout against the worksheet. Observed problems · {after}."
    noun = label(prop, 'style').replace('-', ' ')
    facts = f'The approved {noun} is {before}. This version uses {after}.'
    if 'unavailable' in (before, after):
        return f'Approved {noun} {before}. Current {noun} {after}. Check this measurement again.'
    if prop == 'font-size' and all(re.fullmatch(r'\d+(?:\.\d+)?px', v) for v in (before, after)):
        if float(after[:-2]) < float(before[:-2]):
            return facts + ' The smaller text can be harder to read.'
        if float(after[:-2]) > float(before[:-2]):
            return facts + ' The larger text can wrap onto another line.'
    if 'color' in noun:
        return facts + ' Check the contrast and the meaning of this color.'
    if any(word in noun for word in ('padding', 'margin', 'gap', 'width', 'height')):
        return facts + ' This can change spacing or alignment.'
    return facts


def explain(data, page, check):
    """Use only recorded differences. Tolerated values and source hints are not findings."""
    rule = next((r for r in (data.get('standard') or {}).get('rules', [])
                 if r['id'] == check['ruleId']), {})
    component = rule.get('component') or rule.get('description') or check.get('selector')
    title = label(page['page'].replace('-', ' ').replace('_', ' ').title(), 'Page') + ' · ' + label(
        component, label(check.get('ruleId'), 'Affected control'))
    expected = check.get('expected') if isinstance(check.get('expected'), dict) else {}
    observed = check.get('observed') if isinstance(check.get('observed'), dict) else {}
    keys = check.get('differences')
    notes = [difference(k, expected.get(k), observed.get(k)) for k in keys
             if isinstance(k, str)] if isinstance(keys, list) else []
    if type(check.get('instances')) is int:
        notes.append(f"Expected 1 visible control. Found {check['instances']}.")
    button = check.get('button', {})
    if button.get('status') == 'Adjust':
        problems = button['problems']
        if any(x in problems for x in ('horizontal center','vertical center')):
            notes.append('The button content is off center.')
        other = [label(x, 'fit') for x in problems if x not in ('horizontal center', 'vertical center')]
        if other:
            notes.append('Check the button for ' + ', '.join(other) + '.')
    layout = check.get('layout') or {}
    if layout.get('problems'):
        notes.append('Check the actions for ' + ', '.join(label(x, 'fit') for x in layout['problems']) + '.')
    for result in check.get('access', []):
        if result['status'] == 'Adjust':
            notes.append(label(result.get('action'), 'Check the accessibility finding.'))
    visual = check.get('visual', {})
    if visual.get('status') == 'Adjust' and visual.get('tiles') and type(visual.get('changed')) is int:
        if visual['changed']:
            notes.append(f"The visual check found {visual['changed']} changed pixels.")
        tolerance = visual.get('policy', {}).get('geometry')
        directions = [('left','right'),('up','down'),('narrower','wider'),('shorter','taller')]
        for i, (delta, labels) in enumerate(zip(visual.get('delta', []), directions)):
            if (type(tolerance) in (int,float) and type(delta) in (int,float)
                    and isfinite(delta) and abs(delta) > tolerance):
                word = labels[delta>0]
                verb = 'moved' if i < 2 else 'is'
                notes.append(f'The control {verb} {abs(delta):g}px {word}.')
        if visual.get('shortened'):
            notes.append('The current page has less scroll coverage.')
    if not notes:
        notes.append('The rendered control differs from the approved design.')
    exceptions = data.get('governance', {}).get('exceptions', [])
    if any(page['page'] in e['pages'] and e['rule'] == check['ruleId']
           and e['status'] in ('Active', 'Expiring') for e in exceptions):
        notes.append('Review the approved exception before proposing a change. Keep accessibility checks open.')
    else:
        notes.append('Use the approved component and shared stylesheet for the correction. Recheck affected pages.')
    return title, ' '.join(notes)


def worksheet_review(page, pairs):
    """Display every open row. Keep measurements in this private report."""
    rows = page.get("objectResults", [])
    if not rows:
        return []
    name = label(page["page"], "Page")
    state = label(page.get("context", {}).get("state"), "Unknown")
    lines = [f"**{name}** · State {state} · {len(rows)} open worksheet " + ("row" if len(rows)==1 else "rows"),
             "Check the recorded decision. Preserve kept styles and approved exceptions."]
    if len(rows) > 3:
        lines.append("<details><summary>Review all open worksheet rows</summary>")
    decisions = {"approved":"Approved", "keep-current":"Keep current", "exception":"Approved exception",
                 "unapproved":"Pending review", "unmapped":"Unmapped"}
    by_rule = {}
    for check in page["checks"]:
        by_rule.setdefault(check["ruleId"], []).append(check)
    for row in rows:
        oid = label(row.get("objectId"), "Control")
        status = label(row.get("status"), "unverified")
        style = label(row.get("styleId"), "Unmapped")
        decision = decisions.get(row.get("decision"), "Check the original worksheet")
        lines.extend([f"### {oid} · {status}", f"Style ID · {style} · {decision}"])
        for prop, values in row["differences"].items():
            lines.append(difference(prop, values["expected"], values["actual"]))
        # A style with ambiguous comparisons cannot establish the reference image.
        checks = by_rule.get(row["styleId"], [])
        comparison = pairs.get(checks[0]["id"], {}) if len(checks)==1 else {}
        image = (page.get("images") or [None])[0]
        lines.append(pair(comparison.get("reference"), comparison.get("current", image), "page"))
    if len(rows) > 3:
        lines.append("</details>")
    return lines


def owner_review(data):
    """Place each discrepancy beside its own evidence, including changed scroll views."""
    lines = []
    measured = adjustment = False
    for page in data['pages']:
        pairs = {row['check']: row for row in page['comparisons']}
        lines.extend(worksheet_review(page, pairs))
        measured |= any(row["differences"] for row in page.get("objectResults", []))
        for check in page['checks']:
            if check['outcome'] != 'Adjust':
                continue
            adjustment = True
            title, description = explain(data, page, check)
            lines.extend(['### '+title, description])
            comparison = pairs.get(check['id'], {})
            current = comparison.get('current')
            lines.append(pair(comparison.get('reference'), current, 'page'))
            for tile in check.get('visual', {}).get('tiles', []):
                if tile['exceeds'] and tile['current'] != current:
                    lines.extend([f"Scroll position {tile['offset']} px",
                                  pair(tile['reference'], tile['current'], 'page')])
    if not lines:
        return []
    heading = ('## Web Style System found a design difference' if adjustment or measured else
               '## Web Style System needs more worksheet evidence')
    action = ('Review these differences before approving a correction.' if adjustment else
              'Recheck each open object against its recorded decision.')
    return [heading, *lines, action, '## Verification details']


OUTPUTS = 'output-reviews'
SYSTEM = {'email': 'email', 'print': 'report', 'generated-pdf': 'report'}
INVALID = (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, OverflowError,
           ImportError, RuntimeError, subprocess.SubprocessError)


def _source(root, item):
    require(isinstance(item, dict) and set(item)=={'path','sha256'}, 'Supply the original file and digest.')
    path = local(root, item['path'], must_exist=True)
    require(path.is_file() and path.stat().st_nlink == 1 and file_hash(path) == item['sha256'],
            'Source changed. Capture the current render again.')
    return path


def _binding(root, request):
    """Resolve the same frozen approval as Verify. Never infer approval from two PNGs."""
    safe(request)
    require(set(request)=={'standard','fictional','label','rule','context','sources','current'}
            and type(request['fictional']) is bool, 'Supply the output review fields.')
    for k in ('label', 'rule'):
        require(label(request[k], None) is not None and label(request[k], None)==request[k],
                'Use short, non-sensitive names.')
    ctx = request['context']
    require(ctx['system'] in SYSTEM and all(isinstance(ctx[k],str) and ctx[k].strip()
            for k in ('page','role','theme','state','fixture','renderer','engine')),
            'Identify the exact report page or email and renderer.')
    origin = 'fictional-render' if request['fictional'] else 'application-render'
    require(ctx.get('origin', origin)==origin, 'Check the origin of the render.')
    require(all(type(ctx['viewport'][key]) in (float,int) and 0 < ctx['viewport'][key] <= 8192
                for key in ('width','height')) and all(type(ctx['scroll'][key]) in (float,int)
                and ctx['scroll'][key] >= 0 for key in ('x','y')), 'Specify the rendered size and position.')
    sources = request['sources']
    require(isinstance(sources,list) and sources and len({item['path'] for item in sources}) == len(sources),
            'Bind the template and all changed inputs.')
    for item in sources:
        _source(root, item)
    require(request['standard']['kind'] in ('standalone','checkpoint','approval'), 'Unknown approval type.')
    model = vs.standard(root, request)
    rule = next((r for r in model['style']['rules'] if r['id'] == request['rule']), None)
    require(rule and (not rule.get('pages') or ctx['page'] in rule['pages']),
            'Use an approved rule in its approved scope.')
    matches = [r['image'] for r in model['references'].get(rule['id'], [])
               if r['context'] == ctx and not r.get('unavailable')]
    expected = [label(k,'style').replace('-', ' ')+' '+label(v, 'unavailable')
                for k, v in rule.get('expected', {}).items()][:2]
    return digest(model), matches[0] if len(matches)==1 else None, ', '.join(expected)


def _size(root, ctx, item):
    """PDF points and cropped CSS bounds can differ from the actual pixel dimensions."""
    if not item:
        return None
    from worksheet_evidence import _png_capture_size
    path = local(root, item['path'], must_exist=True)
    require(path.is_file() and path.stat().st_size <= 32*1024*1024, 'Use a local PNG.')
    w, h = _png_capture_size(path)
    require(w > 0 and h > 0 and w*h <= 16_777_216, 'Use smaller output views.')
    bounds = ctx.get('imageCssBounds', ctx['viewport'])
    width, height = bounds['width'], bounds['height']
    require(all(type(n) in (int,float) and isfinite(n) and n > 0 for n in (width,height))
            and abs(w*height-h*width) <= width+height, 'Check capture bounds.')
    scale = ctx.get('rasterScale', ctx.get('scale'))
    if scale is not None:
        require(type(scale) in (int,float) and scale > 0 and abs(w-width*scale) <= 1
                and abs(h-height*scale) <= 1, 'Check raster scale.')
    return w, h


def _copy(root, folder, item, name, size):
    if item is None:
        return None
    from verify_visual import copy_reference
    from worksheet_evidence import _png_capture_size
    image = copy_reference(root, folder, name, item, size)
    require(_png_capture_size(folder/name) == size, 'Use a rendered output, not a report inspection page.')
    return image


def _description(kind, changed, region, expected, size):
    if changed is None:
        return 'No matched pair. Supply approved and current images with the same capture conditions.'
    if not changed:
        return 'The images match for this view only. Content, behavior and accessibility still need separate checks.'
    x, y, w, h = region
    require(all(type(n) is int and n >= 0 for n in region) and changed <= w*h
            and x+w <= size[0] and y+h <= size[1], 'Unexpected pixel bounds.')
    location = ''
    if h <= size[1]/2:
        band = ('top','middle','bottom')[int(3*(y+h/2)/size[1])]
        location = f' near the {band}'
    hint = f'Approved {expected}. ' if expected else ''
    return (f'{hint}The {kind} has {changed} changed pixels{location}. '
            f'The change spans {w} × {h} pixels at ({x}, {y}). '
            'Check this area against the shared style before proposing a correction.')


def _identity(model, request):
    # Moving a current capture does not constitute another style change.
    current = request['current']
    return digest([model, dict(request, current=current['sha256'] if current else None)])


def _read(home, folder):
    """Project only known fields and fixed local member names from a checked receipt."""
    record = vs.load(local(folder, 'review.json', must_exist=True))
    request = record['request']
    stamp = datetime.fromisoformat(record['at'])
    require(stamp.tzinfo == timezone.utc and _identity(record['model'], request) == folder.name
            and record['project'] == digest(str(home.parents[2])), 'Unrecognized output review.')
    changed = record['changed']
    require(changed is None or (type(changed) is int and changed >= 0), 'Invalid output measurement.')
    kind = SYSTEM[request['context']['system']]
    result = dict(id=folder.name, at=stamp.isoformat(), kind=kind, fictional=request['fictional'] is True,
                  label=label(request['label'], 'Output'), component=label(request['rule'], 'Style'),
                  outcome='Unverified', changed=None, path=None, reference=None, current=None,
                  description='Output or design evidence changed. Repeat the comparison before using this result.')
    try:
        model, ref, hint = _binding(home.parents[2], request)
        require(model == record['model'], 'Approval changed.')
        files = record['files']
        expected = {'PAGE-VERIFICATION.md'}
        if ref:
            expected.add('approved.png')
        if request['current']:
            expected.add('current.png')
        if ref and request['current']:
            expected.add('difference.png')
        require(set(files) == expected and (changed is not None) == ('difference.png' in expected),
                'Incomplete output record.')
        for name in expected:
            require(file_hash(local(folder, name, must_exist=True)) == files[name], 'Output evidence changed.')
        require((not ref or files['approved.png'] == ref['sha256']) and
                (not request['current'] or files['current.png'] == request['current']['sha256']),
                'Review images changed.')
        size = _size(home.parents[2], request['context'], ref)
        prefix = OUTPUTS+'/'+folder.name+'/'
        result.update(outcome='Unverified' if changed is None else 'Adjust' if changed else 'Match',
                      changed=changed, path=prefix+'PAGE-VERIFICATION.md',
                      reference=prefix+'approved.png' if ref else None,
                      current=prefix+'current.png' if request['current'] else None,
                      description=_description(kind, changed, record['region'], hint, size))
    except INVALID:
        pass
    return result


def surface_summary(home):
    directory = local(home, OUTPUTS)
    if not directory.exists():
        return []
    rows = []
    for p in directory.iterdir():
        if not re.fullmatch('[a-f0-9]{64}', p.name):
            continue
        try:
            rows.append(_read(home, local(directory, p.name, must_exist=True)))
        except INVALID:
            rows.append(dict(id=p.name, at=None, kind="output", fictional=None,
                             label="Missing review", component="Evidence", outcome="Unverified",
                             changed=None, path=None, reference=None, current=None,
                             description="Cannot read this review. Check the original evidence before using it."))
    return sorted(rows, key=lambda r:r['at'] or '', reverse=True)


def review(root, request):
    """Compare a local rendered output. No capture, delivery, approval or source edit."""
    import tempfile
    from verify_visual import compare_tile
    model, ref, hint = _binding(root, request)
    ctx = request['context']
    kind = SYSTEM[ctx['system']]
    current = request['current']
    if current is not None:
        actual = _source(root, current)
        require(not ref or actual != local(root,ref['path']), 'Supply an independent current render.')
    size = _size(root, ctx, ref or current)
    if ref and current:
        require(size == _size(root, ctx, current), 'Match the approved image dimensions.')
    home = vs.storage(root)
    with vs.lock(home):
        directory = local(home, OUTPUTS)
        directory.mkdir(mode=0o700,exist_ok=True)
        folder = local(directory, _identity(model, request))
        if not folder.exists():
            with tempfile.TemporaryDirectory(dir=directory) as temp:
                stage = Path(temp)
                approved = _copy(root,stage,ref,'approved.png',size)
                observed = _copy(root,stage,current,'current.png',size)
                changed = region = None
                if approved and observed:
                    tile = compare_tile(stage,'difference.png',approved,observed,{'pixels':0},[],[])
                    changed,region = tile['changed'],tile['region']
                body = ['# Web Style System · '+request['label'], request['rule']+' · '+kind,
                        _description(kind, changed, region, hint, size), pair(approved,observed,kind)]
                if changed:
                    body.append('![Changed pixels](difference.png)')
                if request['fictional']:
                    body.insert(1, 'Fictional test data')
                vs.atomic(stage/'PAGE-VERIFICATION.md', ('\n\n'.join(body)+'\n').encode())
                require(_binding(root,request) == (model,ref,hint), 'Design or sources changed during review.')
                vs.save(stage/'review.json',dict(project=digest(str(root)),request=request,model=model,
                    at=datetime.now(timezone.utc).isoformat(), changed=changed,region=region,
                    files={f.name:file_hash(f) for f in stage.iterdir()}))
                stage.rename(folder)
        result = _read(home, folder)
        require(result['path'], 'Damaged review. Recover the original evidence.')
        if local(home,'config.json').exists() or local(home,'phase4.json').exists():
            from verify_reports import dashboard
            dashboard(home)
        return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--input', required=True)
    args = parser.parse_args()
    try:
        project = args.project.resolve(strict=True)
        receipt = local(project, args.input, must_exist=True)
        require(receipt.is_file() and receipt.suffix == '.json', 'Use a local JSON receipt.')
        print(json.dumps(review(project, read_json(receipt)), allow_nan=False))
    except INVALID:
        parser.error('Output unverified. Check the approved version, images, capture conditions and local source digests.')
