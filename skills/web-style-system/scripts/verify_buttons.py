"""Button geometry. Share discovery's read-only browser code with Verify."""
from pathlib import Path
from verify_layout import number


def measurement():
    source = Path(__file__).with_name('collect-dom.js').read_text(encoding='utf-8')
    start = source.index('  function buttonFacts(')
    return source[start:source.index('  // END button geometry', start)]


DEFAULTS = dict(x=16, y=10, minHeight=44, gap=8)
AXES = ('width', 'height', 'maxClearX', 'maxClearY')
EPS = 0.5  # CSS pixel rounding, never a waiver of a declared padding minimum.


def policy(spec, expected):
    """Use resolved project CSS, then explicit scoped geometry overrides."""
    import re
    result = {}
    for prop, key in [('min-height','minHeight'),('gap','gap'),('column-gap','gap'),
                      ('padding-inline','x'),('padding-block','y')]:
        value = expected.get(prop,'')
        if isinstance(value,str) and re.fullmatch(r'[0-9]+(?:[.][0-9]+)?px',value):
            result[key] = float(value[:-2])
    shorthand = str(expected.get('padding','')).split()
    if len(shorthand) in (1,2):
        for key,value in zip(('y','x'),shorthand*2):
            if re.fullmatch(r'[0-9]+(?:[.][0-9]+)?px',value):
                result[key] = float(value[:-2])
    for key,a,b in [('x','left','right'),('y','top','bottom')]:
        value = expected.get('padding-'+a,'')
        if (isinstance(value,str) and value == expected.get('padding-'+b)
                and re.fullmatch(r'[0-9]+(?:[.][0-9]+)?px',value)):
            result[key] = float(value[:-2])
    override = spec.get('buttonGeometry',{})
    return {**result,**override} if isinstance(override,dict) else None


def grade(facts, policy):
    unknown = dict(status='Unverified', problems=['missing or unsupported button geometry'])
    if not isinstance(policy, dict) or not isinstance(facts, dict):
        return unknown
    if any(k not in DEFAULTS and k not in AXES or not number(v) or v < 0
           for k, v in policy.items()):
        return unknown
    limits = {**DEFAULTS, **policy}
    if (set(facts) != {'width','height','padding','clear','gap','iconOffset','lines','avoidable','clipped','overflow'}
            or any(not number(facts[k]) or facts[k] <= 0 for k in ('width','height'))
            or any(type(facts[k]) is not bool for k in ('clipped','overflow','avoidable'))
            or type(facts['lines']) is not int or facts['lines'] < 1
            or any(not isinstance(facts[k],list) or len(facts[k]) != 4 or
                   not all(number(v) for v in facts[k]) for k in ('padding','clear'))
            or min(facts['padding']) < 0
            or any(sum(facts['clear'][i:i+2]) >= facts[k] for i,k in [(0,'width'),(2,'height')])
            or (facts['gap'],facts['iconOffset']) != (None,None)
            and not all(number(facts[k]) for k in ('gap','iconOffset'))):
        return unknown
    problems = []
    for i,axis in [(0,'x'),(2,'y')]:
        a,b = facts['padding'][i:i+2]
        lo,hi = facts['clear'][i:i+2]
        if abs(lo-hi) > 2*EPS:
            problems.append('vertical center' if i else 'horizontal center')
        if a != b:
            problems.append('unequal padding')
        if min(a,b) < limits[axis]:
            problems.append('minimum padding')
        if min(lo,hi) < limits[axis]-EPS:
            problems.append('border clearance')
        cap = limits.get('maxClear'+axis.upper())
        if (cap is not None and max(lo,hi) > cap+EPS or
                cap is None and axis not in policy and max(a,b) > 2*limits[axis]):
            problems.append('excess whitespace')
    if facts['height'] < limits['minHeight']:
        problems.append('button height')
    if any(k in limits and abs(facts[k]-limits[k]) > EPS for k in ('width','height')):
        problems.append('dimensions')
    if facts['gap'] is not None:
        if abs(facts['gap']-limits['gap']) > EPS:
            problems.append('icon spacing')
        if abs(facts['iconOffset']) > EPS:
            problems.append('icon alignment')
    if facts['clipped']:
        problems.append('clipping')
    if facts['overflow'] or min(facts['clear']) < -EPS:
        problems.append('overflow')
    if facts['lines'] > 1 and facts['avoidable']:
        problems.append('unnecessary wrapping')
    return dict(status='Adjust' if problems else 'Match', facts=facts,
                problems=list(dict.fromkeys(problems)))


def apply(item, policy, facts):
    result = grade(facts,policy)
    item['button'] = result
    if result['status'] != 'Match':
        if item['outcome'] != 'Adjust':
            item['outcome'] = result['status']
        item['reason'] = 'Button: '+', '.join(result['problems'])+'. '+item['reason']


def proposals(data):
    """Only new builds. Archived manifest and approval verification stays unchanged."""
    rules = {r['id']:r for r in data['worksheet']['rules']}
    for sheet in data['sheets']:
        if sheet['status'] != 'Proposed':
            continue
        for obj in sheet['callouts']:
            rule = rules[obj['ruleId']]
            if not (required(rule) or 'buttonFacts' in obj
                    or obj.get('tag') == 'button' or obj.get('role') == 'button'):
                continue
            facts = obj.get('buttonFacts')
            approved = rule.get('status') == 'Approved'
            if rule.get('buttonGeometry') and not approved and not str(rule.get('buttonApproval') or '').strip():
                raise ValueError('Hold button proposal until project geometry approval is documented.')
            result = grade(facts,policy(rule,rule.get('styles',{}) if approved else {}))
            if result['status'] != 'Match' or any(
                    abs(facts[k]-obj['bounds'][k]) > EPS for k in ('width','height')):
                raise ValueError('Hold button proposal '+rule['id']+': '+
                                 (', '.join(result['problems']) or 'capture bounds differ'))


def required(spec):
    return ('buttonGeometry' in spec or spec.get('role') == 'button'
            or any(t.startswith('button-') for t in spec.get('topics',[])))


def summarize(data):
    """Count fresh rule observations and independently corroborated V6 repair events."""
    checks = [c['button'] for row in data['rows'] if not row.get('reused')
              for c in row.get('checks',[]) if c.get('button')]
    if not checks:
        return None
    known = [set(c['problems']) for c in checks if c['status'] != 'Unverified']
    alignment = {'vertical center','horizontal center','icon alignment','icon spacing'}
    padding = {'border clearance','minimum padding','unequal padding','excess whitespace'}
    events = [e for e in (data.get('corrections') or {}).get('events',[])
              if e['mode']=='automatic' and e['attempted'] and any(v.get('buttonFailure') for v in e['views'])]
    return dict(measured=len(known), unknown=len(checks)-len(known),
                aligned=sum(not (p & alignment) for p in known),
                padded=sum(not (p & padding) for p in known),
                clipped=sum('clipping' in p for p in known),
                wrapped=sum('unnecessary wrapping' in p for p in known),
                attempts=len(events), verified=sum(bool(e['credited']) for e in events))


def consistent_facts(facts, *records):
    """Compare rendered border boxes, never the CSS content width. Reject conflicting measurements."""
    if not isinstance(facts,dict):
        return None
    boxes=[facts]+[r['bounds'] for r in records if 'bounds' in r]
    for axis in ('width','height'):
        if not all(isinstance(box,dict) and number(box.get(axis)) and box[axis]>0 for box in boxes):
            return None
        sizes=[box[axis] for box in boxes]
        if max(sizes)-min(sizes)>EPS:
            return None
    return facts


def audit(sample, policies=None):
    """Inspect a saved DOM sample. Never copy page text or selectors to the output."""
    if sample.get('schemaVersion') != 'dom-sample-1.0':
        raise ValueError('Use a current DOM sample.')
    results = []
    if 'buttonInventory' in sample:
        # Inspect every control. Preserve the public sample ID where available.
        from object_capture import buttons
        examples = {c['selector']: c for c in sample['components']}
        for index, row in enumerate(buttons(sample), 1):
            example = examples.get(row['selector'], {})
            key = example.get('id', 'inventory-' + str(index))
            facts = row.get('buttonFacts', example.get('buttonFacts'))
            if not row['visible'] or example.get('buttonFacts',facts) != facts:
                facts = None
            facts = consistent_facts(facts,row,example)
            results.append(dict(id=key, **grade(facts,(policies or {}).get(key,{}))))
    else:
        for c in sample['components']:
            if (c.get('tag')=='button' or c.get('role')=='button' or 'buttonFacts' in c
                    or c.get('inputType') in ('submit','button','reset','image')):
                limits = (policies or {}).get(c['id'],{})
                facts = consistent_facts(c.get('buttonFacts'),c)
                results.append(dict(id=c['id'],**grade(facts,limits)))
    ready = bool(results and sample.get('truncated') is False
                 and all(row['status']=='Match' for row in results))
    return dict(ready=ready,results=results)


if __name__ == '__main__':
    import argparse
    import json
    parser=argparse.ArgumentParser(description='Check rendered buttons in a reviewed local DOM sample.')
    parser.add_argument('sample',type=Path)
    parser.add_argument('--policies',type=Path)
    args=parser.parse_args()
    report=audit(json.loads(args.sample.read_text(encoding='utf8')),
                 json.loads(args.policies.read_text(encoding='utf8')) if args.policies else {})
    print(json.dumps(report,allow_nan=False))
    raise SystemExit(0 if report['ready'] else 1)
