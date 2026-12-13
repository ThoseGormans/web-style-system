"""Reconcile approved list scopes with captured facts before repair or reuse."""
from verify_state import digest, require


def gaps(pages, standard, *, capture=False):
    specs = {r['id']: r['rule']['listControls'] for r in (standard or {}).get('rules', [])
             if 'listControls' in r.get('rule', {})}
    if not specs and not any('listControls' in p or p.get('listCandidates') for p in pages):
        return []
    from list_controls import grade, repairable
    problems = []
    for page in pages:
        rows = [row for c in page['checks'] if c['ruleId'] in specs
                for row in grade(c['id'], specs[c['ruleId']], c.get('listObserved'), c.get('listExpected'))]
        if rows and capture:
            # An inactive governance binding can suppress measurement. Keep that scope unknown.
            page['listControls'] = rows
        require(digest(rows) == digest(page.get('listControls', [])), 'Inconsistent list evidence.')
        hint = discovery_gap(page, rows)
        if hint:
            problems.append(page['page'] + ' / ' + hint)
        if not repairable(rows, page['checks']):
            reason = ('List behavior failed. Review the affected records and controls separately.'
                      if any(row['behavior'] == 'Adjust' for row in rows)
                      else 'Resolve list coverage or presentation differences before correction.')
            problems.append(page['page'] + ' / ' + reason)
    return problems


def notes(page):
    for row in page.get('listControls', []):
        if row['status'] != 'Absent':
            details = ', '.join(row['differences'] + row['reasons'])
            yield (f"{row['check']} / {row['role']} / presentation {row['status']} / "
                   f"behavior {row['behavior']}" + (' / ' + details if details else ''))

def inventory(root, path, page):
    """Record static control hints separately from the rendered approval."""
    from verify_state import local
    if not path.lower().endswith(('.htm', '.html')):
        return
    from list_controls import discover
    try:
        found = discover(local(root, path, must_exist=True).read_text(encoding='utf-8', errors='replace'))
    except (ValueError, OSError, AssertionError):
        page['listInventoryUnavailable'] = True
        return
    if found:
        page['listCandidates'] = found


def undeclared(page, rows):
    from collections import Counter
    found = Counter(item['role'] for item in page.get('listCandidates', []))
    declared = Counter(row['role'] for row in rows if row['selector'])
    # A search field or a next link alone is not evidence of pagination.
    likely = {'previous', 'next'} <= found.keys() and {'current', 'range', 'size'} & found.keys()
    return set(found - declared) if rows or likely else set()


def discovery_gap(page, rows):
    if (rows and page.get('listInventoryUnavailable')) or undeclared(page, rows):
        return 'Compare unapproved list controls and agree on the affected pages before correction.'
