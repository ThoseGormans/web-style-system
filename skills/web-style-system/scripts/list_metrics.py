"""List control coverage from validated local receipts and the independent V6 journal."""
from collections import defaultdict

from list_controls import TYPES as ROLE_TYPES
from verify_lists import undeclared
from verify_state import digest, require

TYPES = ('pagination', 'size', 'search', 'filter', 'sort')
STATES = ('Match', 'Adjust', 'Unverified', 'Absent')


def inventory(page):
    """Static hints never establish an approval, a style mismatch or a repair."""
    rows = page.get('listControls', [])
    missing = undeclared(page, rows)
    if not missing and not page.get('listInventoryUnavailable'):
        return rows
    if not rows:
        return [dict(check=page['checks'][0]['id'], component='Unapproved list', variant='unknown',
                     type=ROLE_TYPES[role], role=role, selector=None, status='Unverified',
                     behavior='Unverified', differences=[], discovered=True) for role in sorted(missing)]
    return [dict(r, status='Unverified', behavior='Unverified', discovered=True)
            if r['role'] in missing or (page.get('listInventoryUnavailable') and r['selector']) else r
            for r in rows]


def views(run, prefix, checks):
    """Keep labels and evidence pointers. Omit DOM text, field values and record IDs."""
    result = []
    by_rule = {(c['page'], c['rule']): c for c in checks}
    for page in run['pages']:
        key = page['page']
        owners = {c['id']: c['ruleId'] for c in page['checks']}
        selectors = defaultdict(list)
        for c in page['checks']:
            if c.get('selector'):
                selectors[c['selector']].append(c['ruleId'])
        groups = {}
        for role in inventory(page):
            rule = owners[role['check']]
            check = by_rule[key, rule]
            kind = role['type']
            status, behavior = role['status'], role['behavior']
            require(kind in TYPES and status in STATES and behavior in STATES
                    and (status == 'Absent') == (behavior == 'Absent'), 'Invalid list scope.')
            identity = (rule, kind)
            if identity not in groups:
                groups[identity] = dict(page=key, rule=rule, type=kind, component=role['component'],
                                        variant=role['variant'], roles=[])
            group = groups[identity]
            if role.get('discovered'):
                group['discoveryGap'] = True
            require(group['component'] == role['component'] and group['variant'] == role['variant']
                    and all(r['role'] != role['role'] for r in group['roles']), 'Ambiguous list roles.')
            if status != 'Absent' and not (check.get('current') and check['current'].startswith(prefix)
                                           and page.get('engineVersion') and page['images']):
                status = behavior = 'Unverified'
            failures = [name for name, passed in (role.get('observed') or {}).get('checks', {}).items()
                        if passed is False] if behavior == 'Adjust' else []
            group['roles'].append(dict(role=role['role'], status=status, behavior=behavior,
                                       differences=role['differences'], failures=failures,
                                       rules=selectors.get(role['selector'], [])))
        result.extend(groups.values())
    return result


def project(data):
    """Count view occurrences across this branch, including baselines but excluding reuse."""
    rows = [r for r in data['rows'] if not r.get('reused')]
    pages = {v['page'] for r in rows for v in r.get('listControls', [])}
    if not pages:
        return None
    journal = data.get('corrections') or {}
    events = defaultdict(list)
    for event in journal.get('events', []):
        for view in event['views']:
            if view['status'] == 'Adjust':
                events[event['edit'], view['page'], view['rule']].append((event, view))
    totals = {kind: dict(required=0, checked=0, mismatches=0, behaviorFailures=0, unknown=0,
                         variants=0, recurring=0, verified=0, attempts=0, absent=0) for kind in TYPES}
    gaps = []
    causes = defaultdict(set)
    seen = set()
    resolved = set()
    for row in rows:
        if row.get('inventoryUnknown') or (not row.get('run') and pages.intersection(row['affected'])):
            gaps.append(row['id'])
        checks = {(c['page'], c['rule']): c for c in row.get('checks', [])}
        for group in row.get('listControls', []):
            m = totals[group['type']]
            roles = [r for r in group['roles'] if r['status'] != 'Absent']
            if not roles:
                m['absent'] += 1
                continue
            page = group['page']
            ctx = checks[page, group['rule']]['context']
            scope = digest([ctx, page, group['component'], group['variant'], group['rule'],
                            row.get('governanceId'), row.get('version')])
            unknown = any('Unverified' in (r['status'], r['behavior']) for r in roles)
            mismatch = any(r['status'] == 'Adjust' for r in roles)
            failure = any(r['behavior'] == 'Adjust' for r in roles)
            recurring = False
            attempted = set()
            verified = set()
            for role in roles:
                identity = (scope, role['role'])
                defective = role['status'] == 'Adjust'
                for rule in role['rules']:
                    for event, view in events[row['id'], page, rule]:
                        if view['context'] != ctx:
                            continue
                        defective = True
                        if event['attempted']:
                            attempted.add(event['id'])
                        if (event['credited'] and not event['evidenceGap'] and view['matched']
                                and event['corrected'] == row['run'] and not (unknown or mismatch or failure)):
                            verified.add(event['id'])
                if defective:
                    seen.add(identity)
                    recurring |= identity in resolved
                    resolved.discard(identity)
                # A corrected primary receipt can both introduce and close a defect.
                if identity in seen and role['status'] == role['behavior'] == 'Match':
                    resolved.add(identity)
            group.update(attempted=sorted(attempted), verified=sorted(verified), recurring=recurring)
            causes[group['type']].update(verified)
            m['required'] += 1
            m['checked'] += not unknown
            m['unknown'] += unknown
            m['mismatches'] += mismatch
            m['behaviorFailures'] += failure
            m['variants'] += group['variant'] not in ('shared', 'unknown')
            m['attempts'] += bool(attempted)
            m['verified'] += bool(verified)
            m['recurring'] += recurring
    journal_gap = journal.get('status', 'Current') != 'Current'
    for kind, metrics in totals.items():
        metrics['verifiedCauses'] = len(causes[kind])
        if journal_gap:
            metrics.update(attempts=None, verified=None, verifiedCauses=None, recurring=None)
    incomplete = bool(gaps or journal_gap or any(event['evidenceGap'] for event in journal.get('events', []))
                      or any(m['unknown'] for m in totals.values()))
    return dict(schema='list-controls/6', status='Incomplete' if incomplete else 'Recorded',
                metrics=totals, gaps=gaps, start=rows[0]['at'], end=rows[-1]['at'])
