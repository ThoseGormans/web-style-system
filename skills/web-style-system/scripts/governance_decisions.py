"""Explicit local governance choices. Preview is read-only. No command changes the application."""
from contextlib import nullcontext
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from verify_state import (PRIVATE, context, digest, load, local, lock, read_json,
                          read_plan, require, save, snapshot, standard)
from worksheet_io import scan_private

FILE = 'decisions.v5.json'
SCHEMA = 'decisions/5'
CHANGES = {'adopt', 'replace', 'withdraw', 'rollback'}


def utc(value):
    require(isinstance(value, str) and re.fullmatch(
        r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|\+00:00)', value),
        'Use an explicit UTC timestamp.')
    return datetime.fromisoformat(value)


def bindings(plan, model):
    """Each plan ID is a single exact consumer, including any locale or state override."""
    from verify_capture import comparable
    style = model['style']
    index = {r['id']: r for r in style['rules']}
    result = {}
    for p in plan['pages']:
        ctx = context(plan, p)
        rules = result[p['id']] = {}
        for key in p['rules']:
            rule = index.get(key, {})
            spec = rule.get('rule', {})
            refs = [ref for ref in model['references'].get(key, []) if comparable(ref, ctx)
                    and ref['context'].get('locale') == ctx.get('locale')]
            status = 'active'
            if not rule.get('expected') or not spec.get('selector'):
                status = 'missing'
            elif rule.get('pages') and p['route'] not in rule['pages']:
                status = 'conflict'
            elif spec.get('controlColorScope') and spec['controlColorScope'].get('state') != ctx['state']:
                status = 'conflict'
            elif len(refs) > 1:
                status = 'ambiguous'
            decision = digest([style['version'], style['approval'], style['cssSha256'], rule])
            # Runtime availability is tracked in the verification identity. A missing
            # image must not erase an otherwise observable property difference.
            images = [dict(image=ref['image'], engine=ref.get('engineVersion'),
                           scroll={offset: img.get('sha256') for offset, img in ref.get('scrollImages', {}).items()})
                      for ref in refs]
            evidence = digest([decision, images, plan['standard'], p['file'], ctx])
            rules[key] = dict(version=style['version'], decision=decision, expected=rule.get('expected'),
                              context=digest(ctx), conditions=ctx, status=status, source=plan['standard']['file'],
                              component=rule.get('component') or spec.get('selector') or key,
                              selector=spec.get('selector'), evidence=evidence)
    return result


def journal(home, config):
    doc = load(local(home, FILE))
    require(doc['schema'] == SCHEMA and doc['project'] == config['root'], 'Wrong decision history.')
    scan_private(doc)
    head = digest([SCHEMA, doc['project'], doc['initial']])
    for event in doc['history']:
        view = event['preview']
        require(view['project'] == config['root'] and event['owner'] == view['approver']
                and event['fictional'] is view['fictional'] and event['disposition'] in {'recorded', 'rejected'},
                'Unbound consent.')
        proposal_shape(view['proposal'])
        require(event['previous'] == head and event['id'] == digest({k:v for k,v in event.items() if k != 'id'})
                and event['reviewed'] == digest(event['preview']) and event['preview']['head'] == head,
                'Invalid decision chain.')
        utc(event['at'])
        head = event['id']
    require(head == doc['head'] == config.get('governanceHead'), 'Incomplete or stale decision chain.')
    return doc


def read(root, home, config, plan, model):
    if 'governance' not in config or config['governance'] is False:
        return None
    try:
        require(config['governance'] is True and config['root'] == digest(str(root))
                and home == local(root, PRIVATE) and model, 'Invalid project or approval.')
        doc = journal(home, config)
        rules = bindings(plan, model)
        initial = doc['initial']
        for page, entries in rules.items():
            for key, value in entries.items():
                earlier = initial.get(page, {}).get(key)
                if value['status'] == 'active' and earlier != value['evidence']:
                    value['status'] = 'obsolete' if earlier else 'missing'
        exceptions, deferred = [], []
        for event in doc['history']:
            if event['disposition'] == 'rejected':
                continue
            view = event['preview']
            p = view['proposal']
            key, kind = p['rule'], p['kind']
            info = dict(id=event['id'], rule=key, at=event['at'], owner=event['owner'], reason=p['reason'])
            if kind in CHANGES:
                for page, after in view['after'].items():
                    current = rules.get(page, {}).get(key)
                    if current and current['evidence'] == after['evidence']:
                        current.update(after, decision=event['id'], source=FILE)
            elif kind == 'exception':
                page = p['pages'][0]
                before = view['before'][page]
                exceptions.append(dict(**info, page=page, version=before['version'], decision=before['decision'],
                                       context=before['context'], conditions=before['conditions'],
                                       expires=p['expires'], revoked=None))
            elif kind == 'revoke':
                target = next(e for e in exceptions if e['id'] == p['target'])
                target['revoked'] = event['at']
            elif kind == 'defer':
                deferred.append(dict(**info, pages=p['pages'], due=p.get('due'), evidence=view['evidence'],
                                     scope=digest(view['before'])))
            else:
                require(kind == 'reject', 'Unknown decision type.')
        return dict(schema=SCHEMA, identity=digest(rules), rules=rules, head=doc['head'],
                    history=doc['history'], exceptions=exceptions, deferred=deferred)
    except (OSError, TypeError, ValueError, KeyError, AttributeError, StopIteration) as error:
        raise ValueError('Cannot establish decision history. Check the project, approval and journal.') from error


def for_page(model, registry, page_id):
    """Do not mutate the shared model, even when several browsers inspect it concurrently."""
    if registry is None or not model:
        return model
    selected = registry['rules'][page_id]
    rules, references = [], {}
    for rule in model['style']['rules']:
        key = rule['id']
        binding = selected.get(key, {})
        if binding.get('status') != 'active':
            continue
        rules.append(dict(rule, expected=binding['expected']))
        # A changed expectation needs a separately approved matching reference.
        if rule['expected'] == binding['expected']:
            references[key] = [ref for ref in model['references'].get(key, [])
                               if ref['context'].get('locale') == binding['conditions'].get('locale')]
    return dict(model, style=dict(model['style'], rules=rules), references=references)


def validated_failure(root, home, config, key, page, before):
    import verify
    import verify_metrics
    saved = load(local(home, 'state.json'))
    run = verify.receipt(home, saved.get('last'))
    require(run and not saved.get('pending') and saved['source'] == verify.snapshot(root, config)[1]
            and run['candidate']['revision'] == digest(saved['source']), 'Review this source before requesting an exception.')
    row = verify_metrics.evidence(home, run['impact'], run)
    matches = [c for c in row['checks'] if c['page'] == page and c['rule'] == key]
    from verify_governance import complete
    require(len(matches) == 1 and complete(row,matches[0]),
            'A complete measured comparison is required.')
    c = matches[0]
    binding = c.get('binding', {})
    require(c['status'] == 'Adjust' and c['measured'] and c['reference'] and c['current']
            and c['expected'] == before['expected'] and digest(c['context']) == before['context']
            and binding.get('decision') == before['decision'] and binding.get('version') == before['version']
            and all(a['status'] == 'Match' for a in c.get('access', []))
            and c.get('visual', {}).get('status') != 'Unverified',
            'An exception cannot cover missing evidence or a required accessibility check.')


def proposal_shape(p):
    from verify_metrics import safe
    safe(p)
    kind = p['kind']
    extra = {'adopt': {'version', 'expected'}, 'replace': {'version', 'expected'},
             'withdraw': set(), 'reject': set(), 'rollback': {'target'}, 'exception': {'expires'},
             'revoke': {'target'}, 'defer': {'due'} if 'due' in p else set()}
    require(kind in extra and set(p) == {'kind', 'rule', 'pages', 'reason'} | extra[kind],
            'Supply only the documented proposal fields.')
    pages = p['pages']
    require(isinstance(pages, list) and pages and all(isinstance(v, str) for v in pages)
            and len(pages) == len(set(pages)), 'Specify distinct plan page IDs.')
    require(isinstance(p['reason'], str) and p['reason'].strip() and len(p['reason']) <= 500,
            'Supply a short reason.')
    if 'due' in p:
        utc(p['due'])


def change(p, page, before, base, history):
    kind = p['kind']
    key = p['rule']
    if kind == 'withdraw':
        require(before['status'] == 'active', 'Only active decisions can be withdrawn.')
        return dict(before, status='withdrawn')
    require(base['status'] == 'active', 'Resolve the underlying approval and scope first.')
    versions = {event['id']: event['preview']['after'] for event in history
                if event['disposition'] == 'recorded' and event['preview']['proposal']['rule'] == key}
    if kind == 'rollback':
        target = (base if p['target'] == base['decision'] else versions.get(p['target'], {}).get(page))
        require(target and target['status'] == 'active' and target['evidence'] == base['evidence']
                and p['target'] != before['decision'], 'Choose an earlier applicable decision.')
        return target
    if kind == 'replace':
        require(before['status'] == 'active', 'Replace an active rule only.')
    else:
        require(before['status'] != 'active' or before['decision'] == base['decision'],
                'Conflict with an adopted variant. Preview an explicit replacement.')
    expected = p['expected']
    require(isinstance(expected, dict) and set(expected) == set(base['expected'])
            and all(isinstance(v, str) and v.strip() and len(v) <= 256 for v in expected.values()),
            'Keep the approved property set and supply explicit expected values.')
    require(isinstance(p['version'], str) and re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9._-]{0,79}', p['version'])
            and base['version'] != p['version']
            and all(v['version'] != p['version'] for views in versions.values() for v in views.values()),
            'Choose a distinct version.')
    return dict(base, expected=expected, version=p['version'])


def preview(root, home, config, plan, model, reg, proposal, when):
    proposal_shape(proposal)
    p = proposal
    pages, key, kind = p['pages'], p['rule'], p['kind']
    require(all(key in reg['rules'].get(page, {}) for page in pages), 'Use an explicitly mapped rule and page.')
    before = {page: reg['rules'][page][key] for page in pages}
    after = {}
    if kind in CHANGES:
        original = bindings(plan, model)
        after = {page: change(p, page, before[page], original[page][key], reg['history']) for page in pages}
    elif kind in {'exception', 'revoke'}:
        require(len(pages) == 1, 'Specify exactly one exception condition.')
        page = pages[0]
        current = before[page]
        active = [e for e in reg['exceptions'] if e['page'] == page and e['rule'] == key and not e['revoked']]
        if kind == 'exception':
            require(current['status'] == 'active' and utc(p['expires']) > when,
                    'An exception needs a current decision and future UTC expiry.')
            require(not any(e['decision'] == current['decision'] and utc(e['expires']) > when for e in active),
                    'An exception already covers this condition.')
            validated_failure(root, home, config, key, page, current)
        else:
            require(any(e['id'] == p['target'] for e in active), 'Choose the exact unrevoked exception.')
    state_file = local(home, 'state.json')
    state = load(state_file) if state_file.exists() else {}
    revision = digest(snapshot(root, plan))
    receipt = state.get('last')
    if receipt and kind in CHANGES:
        from verify import receipt as checked_receipt
        require(checked_receipt(home, receipt), 'Restore the missing reviewed artifacts first.')
    affected = [f'{page}:{key}' for page in after]
    return dict(project=config['root'], head=reg['head'], proposal=p, source=revision, receipt=receipt,
                approver=model['style']['approval']['by'], fictional=bool(plan.get('fictional')),
                evidence=digest([revision, receipt, before, model]), affected=pages, before=before, after=after,
                invalidated=affected, newlyUncovered=[page for page, rule in after.items()
                    if rule['status'] != 'active' or rule['expected'] != original[page][key]['expected']],
                unchanged=[f'{page}:{k}' for page, rules in reg['rules'].items()
                           for k in rules if page not in after or k != key])


def execute(root, home, args):
    path = local(home, 'config.json')
    config = load(path)
    require(config['root'] == digest(str(root)) and local(home, '.gitignore').read_text().strip() == '*',
            'Review the current installation and private directory.')
    if args.action == 'disable':
        if 'governance' in config:
            save(path, dict(config, governance=False))
        return dict(enabled=False, historyPreserved=True)
    plan = read_plan(root, config['plan'])
    require(digest(plan) == config['planHash'], 'Review the plan and repeat setup.')
    if args.action == 'guide':
        # Validate the shared approval and history, but resolve only the requested consumer.
        pages = [p for p in plan['pages'] if p['id'] == args.page]
        require(pages, 'Select a plan page ID.')
        plan = dict(plan, pages=pages)
    model = standard(root, plan)
    db = local(home, FILE)
    if args.action == 'enable':
        if not db.exists():
            require('governance' not in config and 'governanceHead' not in config,
                    'Recover the previous decisions before enabling.')
            initial = {page: {k: r['evidence'] for k,r in rules.items()}
                       for page, rules in bindings(plan, model).items()}
            save(db, dict(schema=SCHEMA, project=config['root'], initial=initial, history=[],
                          head=digest([SCHEMA, config['root'], initial])))
        if 'governance' not in config and 'governanceHead' not in config:
            # A new installation may reconnect to a retained project history.
            # An existing installation must never adopt a different saved head.
            config['governanceHead'] = load(db)['head']
        config['governance'] = True
        reg = read(root, home, config, plan, model)
        save(path, config)
        return dict(enabled=True, head=reg['head'], nextAction='Run a fresh full verification.')
    reg = read(root, home, config, plan, model)
    require(reg is not None, 'Governance is disabled.')
    if args.action == 'inspect':
        return reg
    if args.action == 'guide':
        return dict(page=args.page, rules=reg['rules'][args.page], sharedStyle=model['style']['path'])
    file = local(root, args.proposal)
    when = datetime.now(timezone.utc)
    view = preview(root, home, config, plan, model, reg, read_json(file), when)
    reviewed = digest(view)
    if args.action == 'preview':
        return dict(view, reviewed=reviewed)
    require(args.reviewed == reviewed, 'Proposal, evidence or decision history changed. Preview again.')
    fictional = bool(plan.get('fictional'))
    require(args.owner == model['style']['approval']['by'] and
            (args.fictional_consent if fictional else args.consent), 'Record the applicable owner response explicitly.')
    doc = journal(home, config)
    require(doc['head'] == view['head'] and load(path) == config and read_json(file) == view['proposal']
            and read_plan(root, config['plan']) == plan and standard(root, plan) == model
            and digest(snapshot(root, plan)) == view['source'],
            'Decision inputs changed. Preview again.')
    event = dict(at=when.isoformat(), previous=doc['head'], owner=args.owner, fictional=fictional,
                 disposition='rejected' if args.reject else 'recorded', preview=view, reviewed=reviewed)
    event['id'] = digest(event)
    doc['history'].append(event)
    doc['head'] = event['id']
    # Neither file alone can roll back a revocation. A partial publication
    # deliberately leaves two different heads and cannot produce clearance.
    save(db, doc)
    save(path, dict(config, governanceHead=doc['head']))
    return dict(id=event['id'], recorded=True, requiresVerification=bool(view['after']) and not args.reject)


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['enable', 'disable', 'inspect', 'guide', 'preview', 'record'])
    parser.add_argument('--project', type=Path, default=Path.cwd())
    parser.add_argument('--reject', action='store_true', help='Record rejection of this exact preview.')
    for field in ('page', 'proposal', 'reviewed', 'owner'):
        parser.add_argument('--'+field)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--consent', action='store_true')
    mode.add_argument('--fictional-consent', action='store_true')
    args = parser.parse_args()
    try:
        root = args.project.resolve(strict=True)
        home = local(root, PRIVATE)
        with lock(home) if args.action in {'enable', 'disable', 'record'} else nullcontext():
            print(json.dumps(execute(root, home, args), allow_nan=False))
    except (ValueError, OSError, TypeError, KeyError, AttributeError):
        print(json.dumps(dict(status='Unknown', reason='Review the installation, proposal, evidence and explicit consent.')))
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
