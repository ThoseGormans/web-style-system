"""A combined Adjust can coexist with missing evidence or a second regression."""


def measured(check, spec, offsets):
    from verify_layout import evaluate
    if (check['outcome'] not in ('Match', 'Adjust')
            or check.get('baseOutcome', check['outcome']) not in ('Match', 'Adjust')
            or not check['context'] or not check['selector'] or not check['expected'] or not check['observed']
            or set(check['expected']) != set(check['observed'])):
        return False
    if 'button' in check:
        from verify_buttons import grade, policy
        button = check['button']
        if button['status']=='Unverified' or grade(button.get('facts'),policy(spec,check['expected'])) != button:
            return False
    if 'actionGroup' in spec:
        layout = check.get('layout')
        if not layout or evaluate(spec['actionGroup'], layout['facts']) != layout:
            return False
    if 'visual' in spec:
        visual = check['visual']
        if (visual['status'] not in ('Match', 'Adjust') or visual['missing'] or visual['shortened']
                or [tile['offset'] for tile in visual['tiles']] != offsets
                or not all(tile['diff'] for tile in visual['tiles'])):
            return False
    if 'accessibility' in spec:
        keys = spec['accessibility']
        access = check['access']
        if (not keys or len(access) != len(keys) or set(keys) != {a['check'] for a in access}
                or any(a['status'] not in ('Match', 'Adjust') or a['observed'] is None for a in access)):
            return False
    return True


def complete(data):
    """Require original and current evidence for every measured check and scroll position."""
    try:
        specs = {r['id']: r['rule'] for r in data['standard']['rules']}
        checks = data['checks']
        if (not checks or data['summary']['coverageGaps']
                or checks != [c for p in data['pages'] for c in p['checks']]
                or len({c['id'] for c in checks}) != len(checks)):
            return False
        import verify_lists
        if verify_lists.gaps(data['pages'], data['standard']):
            return False
        for page in data['pages']:
            pairs = page['comparisons']
            offsets = page['offsets']
            if (not offsets or len(offsets) != len(page['images']) or not page['checks']
                    or [p['check'] for p in pairs] != [c['id'] for c in page['checks']]
                    or not all(p['current'] and p['reference'] for p in pairs)):
                return False
            for check in page['checks']:
                if not measured(check, specs[check['ruleId']], offsets):
                    return False
        return True
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def no_regression(old, new):
    if ('button' in old) != ('button' in new):
        return False
    if 'button' in new and (new['button']['status']=='Unverified' or
                            not set(new['button']['problems']) <= set(old['button']['problems'])):
        return False
    earlier = {a['check']: a for a in old.get('access', [])}
    access = new.get('access', [])
    if (len(earlier) != len(access) or earlier.keys() != {a['check'] for a in access}
            or ('layout' in old) != ('layout' in new)):
        return False
    for item in access:
        if item['status'] == 'Match':
            continue
        previous = earlier[item['check']]
        if (item['status'] != 'Adjust' or previous['status'] != 'Adjust'
                or item['check'] == 'contrast' and item['observed'] < previous['observed']):
            return False
    if 'layout' in new and not set(new['layout']['problems']) <= set(old['layout']['problems']):
        return False
    prior, current = old.get('visual'), new.get('visual')
    if not prior or not current:
        return prior == current
    if current['status'] == 'Match':
        return True
    return (current['status'] == prior['status'] == 'Adjust'
            and current['changed'] <= prior['changed']
            and len(current['tiles']) == len(prior['tiles'])
            and all(now['offset'] == was['offset'] and (not now['exceeds']
                    or was['exceeds'] and now['changed'] <= was['changed'])
                    for now, was in zip(current['tiles'], prior['tiles']))
            and len(current['delta']) == len(prior['delta'])
            and all(abs(now) <= abs(was) for now, was in zip(current['delta'], prior['delta'])))


def consistent(before, after, fixed):
    """Check comparable conditions and every unaffected sibling, including existing Adjust rows."""
    try:
        original = {c['id']: c for c in before}
        if (not original or len(original) != len(before) or len(after) != len(before)
                or {c['id'] for c in after} != set(original) or not set(fixed) <= original.keys()):
            return False
        for check in after:
            previous = original[check['id']]
            if (any(previous.get(k) != check.get(k) for k in ('context', 'expected', 'ruleId', 'selector'))
                    or not no_regression(previous, check)):
                return False
            if check['id'] in fixed:
                if previous['outcome'] != 'Adjust' or check['outcome'] != 'Match':
                    return False
            elif fixed and previous['outcome'] == 'Adjust' and check['outcome'] == 'Match':
                # Fixing an approved container can restore its children's intended size.
                continue
            elif (check['outcome'], check['observed']) != (previous['outcome'], previous['observed']):
                return False
        return True
    except (KeyError, TypeError, ValueError, AttributeError):
        return False
