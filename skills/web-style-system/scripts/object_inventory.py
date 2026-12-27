"""Project a Phase 1 worksheet into private, condition-specific object evidence. No grants."""
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
import json
import re

import object_capture
import verify_buttons
from worksheet_evidence import _source_receipt
from worksheet_io import scan_private
from worksheet_rules import IDENT, _normalized

FILE = 'OBJECT-WORKSHEET.json'
BASELINE_VERSION = 2
CONTEXT = ('system', 'role', 'viewport', 'theme', 'fixture', 'scroll')
BUTTON = re.compile(r'''(?:^|[\s>+~,])button(?=$|[.\[#:>+~\s,])|\[\s*role\s*=\s*['"]?button['"]?\s*\]'''
                    r'''|\[\s*type\s*=\s*['"]?(?:submit|button|reset|image)['"]?\s*\]''', re.I)


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _text(value):
    return isinstance(value, str) and value.strip() and value.isprintable()


def _key(prefix, *parts):
    raw = json.dumps(parts, ensure_ascii=True, separators=(',', ':'))
    return prefix + '-' + sha256(raw.encode()).hexdigest()[:24]


def _index(records, label, field='id'):
    _require(isinstance(records, list), 'Supply a list of ' + label + ' records.')
    result = {}
    for item in records:
        key = item.get(field) if isinstance(item, dict) else None
        _require(_text(key) and key.strip() == key and key not in result, 'Invalid or duplicate ' + label + ' ID.')
        result[key] = item
    return result


def saved_choice(record):
    """A plain rejection does not instruct the assistant to preserve the current measurement."""
    keep = record.get('keepCurrent', False)
    _require(type(keep) is bool and (not keep or record.get('choice') == 'rejected'),
             'Keep current requires an explicit non-edit decision.')
    return 'keep-current' if keep else record['choice']


def _bindings(ws, rules, conditions):
    decisions = {}
    history = ws.get('decisionHistory')
    for choice in history.get('items', []) if isinstance(history, dict) else []:
        decision = saved_choice(choice)
        for key in choice['members']:
            _require(key in rules and key not in decisions, 'Reconcile conflicting decisions for each rule.')
            decisions[key] = decision if decision in ('deferred', 'rejected', 'retained', 'keep-current') else 'draft'
    bindings = defaultdict(dict)
    for key, plan in ws.get('proposalReview', {}).items():
        _require(key in rules, 'Unknown proposal rule.')
        for cid, record in plan['occurrences'].items():
            _require(cid in conditions and isinstance(record, dict), 'Unknown or invalid proposal occurrence.')
            bindings[cid][key] = record
    return decisions, bindings


def _captures(data, coverage, legacy):
    """A proposed sample can identify a control. Only current captures can supply its baseline."""
    captures = {}
    for sid, sheet in _index(data.get('sheets', []), 'sheet').items():
        proposed = _index(sheet.get('callouts', []), 'callout')
        current = sheet.get('reference', {} if sheet.get('status') == 'Proposed' else sheet)
        actual = _index(current.get('callouts', []), 'current callout')
        captures[sid] = []
        for key in dict.fromkeys([*proposed, *actual]):
            proposal, observed = proposed.get(key, {}), actual.get(key, {})
            sample = dict(proposal, **observed)
            if not legacy:
                old, new = observed.get('objectId'), proposal.get('objectId')
                _require(old is None or new is None or old == new,
                         'The current and proposed examples identify different objects.')
                for prop in ('buttonFacts', 'rootFontSizePx'):
                    if prop not in observed:
                        sample.pop(prop, None)
            captures[sid].append((sample, observed.get('styles', {})))
    for sid, capture in _index(coverage.get('captures', []), 'capture').items():
        _require(sid not in captures, 'Duplicate capture ID.')
        captures[sid] = [(item, item.get('styles', {})) for item in
                         _index(capture.get('callouts', []), 'capture callout').values()]
    return captures


def _button(record):
    return ('buttonFacts' in record or record.get('tag') == 'button' or record.get('role') == 'button'
            or record.get('button') is True or bool(BUTTON.search(record.get('selector', ''))))


def _explicit(row, examples, bound, rules):
    objects = _index(row['objects'], 'object', 'objectId')
    counts = Counter()
    for key, obj in objects.items():
        ids = obj.get('styleIds')
        _require(object_capture.IDENT.fullmatch(key) and _text(obj.get('selector')) and isinstance(ids, list)
                 and all(_text(k) and k in rules for k in ids) and len(set(ids)) == len(ids),
                 'Each object needs a selector and distinct known style IDs.')
        styles = obj.get('styles', {})
        _require(type(obj.get('button', False)) is bool and isinstance(styles, dict)
                 and all(_text(k) and k != 'content' and re.fullmatch(r'[a-zA-Z_-][\w-]*', k)
                         and object_capture.safe_style(v)
                         for k, v in styles.items()), 'Invalid button flag or CSS measurements.')
        counts.update(ids)
    # Callout IDs label illustrations. A declared objectId binds an individual control.
    required = Counter(sample['ruleId'] for sample, _ in examples)
    _require(counts >= required and set(bound) <= counts.keys(), 'Object inventory lost a known occurrence or style.')
    for sample, _ in examples:
        if 'objectId' in sample:
            _require(_text(sample['objectId']), 'Invalid captured object ID.')
            target = objects.get(sample['objectId'])
            _require(target and sample['ruleId'] in target['styleIds'], 'Object inventory lost an identified control.')
    return objects


def _same(current, supplied, sample, properties):
    return all(prop in supplied and
               _normalized(prop, str(current[prop]), sample) == _normalized(prop, supplied[prop], sample)
               for prop in properties)


def _measurements(row, objects, examples, rules):
    """Check the current counterpart only. Never apply one example to all uses of its rule."""
    paths, occurrences, components = {}, defaultdict(list), []
    for oid, obj in objects.items():
        path = obj['selector']
        if object_capture.SELECTOR.fullmatch(path):
            _require(path not in paths, 'A structural path identifies multiple objects in the same view.')
            paths[path] = oid
        for style in obj['styleIds']:
            occurrences[style].append(oid)
        if path == row['component'] or any(rules[k].get('selector') == row['component'] for k in obj['styleIds']):
            components.append(obj)
    measured = row.get('measurements', {})
    if measured and len(components) == 1:
        obj = components[0]
        styles = obj.get('styles', {})
        _require(_same(measured, styles, obj, measured.keys() & styles.keys()),
                 'Conflicting current measurements for ' + obj['objectId'])
    for sample, current in examples:
        key = sample['ruleId']
        oid = sample.get('objectId')
        path = sample.get('selector')
        if isinstance(path, str) and object_capture.SELECTOR.fullmatch(path):
            _require(path in paths and (not oid or oid == paths[path]),
                     'The current structural path differs from the supplied object.')
            oid = paths[path]
        required = set(rules[key].get('styles', {})) & current.keys()
        if not oid:
            # Discovery can illustrate one of many occurrences without naming it.
            # At least one measured control must support the illustration.
            if measured and required:
                _require(any(_same(current, objects[k].get('styles', {}), sample, required)
                             for k in occurrences[key]), 'No object matches the current measurement for ' + key)
            continue
        _require(oid in objects and key in objects[oid]['styleIds'], 'Missing current object or style.')
        obj = objects[oid]
        styles = obj.get('styles', {})
        _require(_same(current, styles, sample, required | (current.keys() & styles.keys())),
                 'Missing or conflicting current measurements for ' + oid)
        if sample.get('buttonFacts') is not None and obj.get('buttonFacts') is not None:
            _require(sample['buttonFacts'] == obj['buttonFacts'], 'Conflicting current button geometry for ' + oid)


def _details(row, obj, rules, root, sources):
    """Keep private source references, never excerpt text. Property links require measured, mapped CSS."""
    if 'anchor' in obj:
        _require(obj['anchor'] == obj['objectId'] and object_capture.IDENT.fullmatch(obj['anchor']),
                 'The observed anchor must identify the mapped object.')
    if 'buttonFacts' in obj:
        facts = obj['buttonFacts']
        _require(obj.get('button') is True and (facts is None or
                 verify_buttons.grade(facts, {})['status'] != 'Unverified'), 'Invalid baseline button geometry.')
    evidence = row.get('sourceEvidence')
    locations = obj.get('propertySources', {})
    properties = {prop for rule in obj['styleIds'] for prop in rules[rule].get('styles', {})}
    _require(isinstance(locations, dict) and locations.keys() <= properties & obj.get('styles', {}).keys(),
             'Source locations need a measured property and a mapped style.')
    for site in locations.values():
        _require(root is not None and evidence and isinstance(site, dict)
                 and site.keys() == {'startLine', 'endLine', 'localOverride'}
                 and (site['localOverride'] is None or type(site['localOverride']) is bool)
                 and type(site['startLine']) is int and type(site['endLine']) is int
                 and evidence.get('startLine', 1) <= site['startLine'] <= site['endLine']
                 <= evidence.get('endLine', site['endLine']), 'Check the source excerpt and property line range.')
        _source_receipt(root, dict(evidence, **site), sources)
    source = row.get('source')
    if not source or not re.fullmatch(r'[\w.-][\w./-]*(?::\d+(?:-\d+)?)?', source) or '..' in source.split('/'):
        source = None
    receipt = {k:evidence[k] for k in ('path','sha256','startLine','endLine') if k in evidence} if evidence else None
    extra = {k:deepcopy(obj[k]) for k in ('buttonFacts', 'anchor') if k in obj}
    return dict(source=source, sourceEvidence=receipt, **extra)


def _inferred(row, examples, bound, rules):
    result = {}
    seen = set()
    for sample, baseline in examples:
        key = sample.get('objectId', sample['id'])
        style = sample['ruleId']
        _require(_text(key) and style in rules, 'Invalid callout binding.')
        obj = result.setdefault(key, dict(selector=sample['selector'], styles=baseline, styleIds=[], button=False))
        _require(style not in obj['styleIds'] and obj['selector'] == sample['selector']
                 and obj['styles'] == baseline, 'Conflicting object examples.')
        obj['button'] |= _button(sample)
        obj['styleIds'].append(style)
        seen.add(style)
    missing = [key for key in bound if key not in seen]
    if not result and not missing:
        missing = [key for key, rule in rules.items() if rule.get('selector') == row['component']]
    if missing or not result:
        key = _key('component', row['id'], row['component'])
        _require(key not in result, 'Conflicting component identity.')
        result[key] = dict(selector=row['component'], styles=row.get('measurements', {}), styleIds=missing)
    return result


def build(data, *, root=None, legacy=False):
    """Retain every condition, observed control and style binding, including unresolved controls."""
    scan_private(data)
    ws = data['worksheet']
    coverage = ws['coverage']
    rules = _index(ws['rules'], 'style')
    _require(all(IDENT.fullmatch(k) for k in rules), 'Invalid style ID.')
    conditions = _index(coverage['rows'], 'condition')
    captures = _captures(data, coverage, legacy)
    decisions, bindings = _bindings(ws, rules, conditions)
    uses = Counter(r.get('sheet') for r in conditions.values())
    rows, gaps, sources = [], [], {}
    for cid, row in conditions.items():
        sid = row.get('sheet')
        examples = [(sample, styles) for sample, styles in captures.get(sid, [])
                    if uses[sid] == 1 or sample.get('selector') == row['component']]
        bound = bindings[cid]
        enumerated = 'objects' in row
        if enumerated:
            objects = _explicit(row, examples, bound, rules)
            if not legacy:
                _measurements(row, objects, examples, rules)
        else:
            objects = _inferred(row, examples, bound, rules)
            gaps.append(f'{cid}: examples and component bindings cannot establish a complete object count.')
        if row['disposition'] != 'reviewed':
            gaps.append(f"{cid}: condition is {row['disposition']}.")
        context = {k:deepcopy(row[k]) for k in CONTEXT if k in row}
        if "standardVersion" in ws:
            context.update({k:deepcopy(row[k]) for k in ("viewId", "visualContext") if k in row})
        page_id = row.get('pageId', _key('page', row.get('system'), row['page']))
        _require(_text(page_id), 'Invalid page ID.')
        for oid, obj in objects.items():
            selector = obj['selector']
            baseline = obj.get('styles', {})
            ids = obj['styleIds']
            details = {} if legacy else _details(row, obj, rules, root, sources)
            button = (_button(obj) or any(verify_buttons.required(rules[k]) for k in ids)
                      or any(_button(item) and item['ruleId'] in ids for item, _ in examples))
            if not ids:
                gaps.append(f'{cid}/{oid}: no mapped style.')
            if not baseline:
                gaps.append(f'{cid}/{oid}: current CSS measurements unavailable.')
            for style in ids or [None]:
                decision = decisions.get(style, 'draft')
                if (row.get('assessment') == 'exception' or bound.get(style, {}).get('exception')
                        or rules.get(style, {}).get('exception')):
                    decision = 'exception'
                if not legacy:
                    fields = rules.get(style, {}).get('styles', {})
                    details['propertySources'] = {p:deepcopy(obj.get('propertySources', {}).get(p)) for p in fields}
                    if baseline and not fields.keys() <= baseline.keys():
                        gaps.append(f'{cid}/{oid}: missing current measurements for {style}.')
                rows.append(dict(id=_key('object', cid, oid, style), conditionId=cid,
                                 page=row['page'], pageId=page_id, objectId=oid, styleId=style,
                                 selector=selector, button=button, state=row['state'], enumerated=enumerated,
                                 disposition=row['disposition'], decision=decision, baseline=deepcopy(baseline),
                                 **context, **details))
    result = dict(schema='object-worksheet/1', version=data['version'], rows=rows, gaps=gaps)
    if not legacy:
        result['baselineVersion'] = BASELINE_VERSION
    return result
