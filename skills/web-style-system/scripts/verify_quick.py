"""Quick, read-only observations for the latest scoped Verify receipt."""
from datetime import datetime, timezone
import re
from subprocess import SubprocessError

from verify_metrics import INVALID, check_rows, public_label
from verify_state import PRIVATE, context, digest, load, local, require


def category(property_name, component=''):
    """Classify explicit measured properties first, then the component role."""
    def label(value):
        return re.sub(r'[\W_]+', '-', re.sub(r'([a-z])([A-Z])', r'\1-\2', str(value))).lower().strip('-')

    prop = label(property_name)
    if prop.startswith(('font', 'line-height', 'letter-spacing', 'text-', 'typography', 'word-spacing')):
        return 'type'
    if prop in ('column-gap', 'grid-column-gap', 'horizontal', 'center-x') or re.search(
            r'^(padding|margin|gap|inset|align|spacing)-(left|right|inline|horizontal|center-x|x)\b', prop):
        return 'horizontal'
    if prop in ('row-gap', 'grid-row-gap', 'vertical', 'center-y') or re.search(
            r'^(padding|margin|gap|inset|align|spacing)-(top|bottom|above|below|block|vertical|center-y|baseline|y)\b', prop):
        return 'vertical'
    for key in (prop, label(component)):
        if re.search(r'\b(buttons?|btn|cta|action-group)\b', key):
            return 'buttons'
        if re.search(r'\b(cards?|tiles?)\b', key):
            return 'cards'
        if re.search(r'\b(headings?|typography|title|font|text)\b', key):
            return 'type'
    if re.search(r'\b(width|height|layout|responsive|grid|flex|gap|padding|margin|align|overflow|display|wrap)\b', prop):
        return 'layout'
    return 'other'


def identifier(value, fallback='Rule'):
    if isinstance(value, str) and re.fullmatch(r'[\w-]{1,80}', value) and public_label(value):
        return value
    return fallback


def value(value):
    # Keep page copy, URLs, selectors and arbitrary CSS text in the evidence.
    if isinstance(value, str) and len(value) <= 60 and re.fullmatch(
            r'-?\d+(?:\.\d+)?(?:px|em|rem|%)?|#[0-9A-Fa-f]{3,8}|rgba?\([0-9.,% ]+\)', value):
        return value
    return ''


def _measurements(check, spec):
    """Split measured axes without assigning a difference to unrelated properties."""
    from verify_capture import matches

    rule = identifier(check['rule'])
    page = identifier(check['page'], 'Page')
    component = check.get('component', '')
    status = check['status']
    reported = False
    for name, expected in (check.get('expected') or {}).items():
        actual = (check.get('observed') or {}).get(name)
        # Keep the same tolerances as the verifier. Never infer a pass from an
        # equal value if the reference, fit or any required measurement is missing.
        if not check['measured'] or not actual:
            continue
        if matches(actual, expected, check.get('tolerance', {}).get(name)):
            if status != 'Match':
                continue
        else:
            require(status != 'Match', 'Inconsistent measurement.')
        result = dict(category=category(name, component), status=status, page=page,
                      rule=rule+' '+identifier(name))
        if status == 'Adjust' and value(expected) and value(actual):
            result.update(expected=expected, actual=actual)
        reported = True
        yield result

    geometry = check.get('button')
    if geometry:
        reported |= geometry['status'] == status
        yield dict(category='buttons', status=geometry['status'] if check.get('reference') else 'Unverified',
                   page=page, rule=rule+' geometry')
    layout = check.get('layout')
    if layout and 'actionGroup' in spec:
        gap = 'gap or focus clearance' in layout['problems']
        if gap or status == 'Match':
            axis = 'vertical' if layout['arrangement'] == 'stack' else 'horizontal'
            yield dict(category=axis, status=status, page=page, rule=rule+' gap',
                       expected=f"{spec['actionGroup']['gap']:g}px", actual=f"{layout['gap']:g}px")
            reported = True
    if not reported:
        yield dict(category=category('', component), status=status, page=page, rule=rule)


def _observations(run, checks, model, data):
    from verify_governance import exceptions, exempt

    registry = model.get('governance')
    active = set()
    if registry:
        if data.get('governance', {}).get('status') != 'Current':
            yield dict(category='exceptions', status='Unverified')
        else:
            active = {(e['pages'][0], e['rule']) for e in exceptions(registry, datetime.now(timezone.utc))
                      if e['status'] in ('Active', 'Expiring')}
    rules = {r['id']: r.get('rule', {}) for r in model['style']['rules']}
    for check in checks:
        if exempt(check, active):
            yield dict(category='exceptions', status='Match', page=identifier(check['page']),
                       rule=identifier(check['rule']))
            # The full receipt retains the original difference. Do not request a fix for it.
            continue
        width = check.get('context', {}).get('viewport', {}).get('width')
        for row in _measurements(check, rules.get(check['rule'], {})):
            if width:
                row['width'] = width
            yield row
    if run['summary']['coverageGaps'] or not checks:
        yield dict(category='other', status='Unverified')


def build(home, data):
    """Read the most recent measured edit only. Never promote a cached or partial summary."""
    import verify

    try:
        row = next((r for r in reversed(data.get('rows', [])) if not r.get('reused')), None)
        if not row and not local(home, 'config.json').exists():
            return []
        root = home.parents[2]
        require(local(root, PRIVATE) == home, 'Wrong project.')
        config = load(local(home, 'config.json'))
        saved = load(local(home, 'state.json'))
        if not row and not saved.get('last') and not saved.get('pending') and not saved.get('sequence'):
            return []
        require(not saved.get('pending') and row and row['sequence'] == saved['sequence']
                and row['id'] == data['current'] and data['freshness'] == 'Current at refresh'
                and not row['duplicates'] and not row.get('inventoryUnknown'), 'Check the latest edit.')
        run = verify.receipt(home, saved['last'])
        require(run and run['editId'] == row['id'] and run['runId'] == row['run'],
                'Restore the receipt.')
        prefix = ('exports/' if 'imageStore' in run else 'runs/')+run['runId']+'/'
        checks = check_rows(run, prefix)
        require(checks == row['checks'], 'Refresh the evidence.')
        plan, current, model, problem = verify.snapshot(root, config)
        require(model and not problem and current == saved['source']
                and digest(current) == data['revision'] == row['source'] == run['candidate']['revision']
                and model['style'] == run['standard'], 'Recheck current styles.')
        scope = {p['id']: context(plan, p) for p in plan['pages']}
        require(all(scope[c['page']] == c['context'] for c in checks), 'Refresh the page views.')
        result = list(_observations(run, checks, model, data))
        require(load(local(home, 'state.json')) == saved and load(local(home, 'config.json')) == config,
                'Refresh the latest edit.')
        return result
    except INVALID + (RuntimeError, SubprocessError):
        return [dict(category='other', status='Unverified')]
