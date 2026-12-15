"""Read-only V6 projection. The writer journal never establishes a passing check."""
from collections import Counter
import subprocess

import verify_metrics as metrics
import verify_state as state


def run_evidence(home, run_id, edit_id, branch):
    import verify
    from correction_checks import complete
    from correction_engine import groups
    try:
        run = verify.correction_evidence(home, run_id)
        if not run or run['editId'] != edit_id or run['runId'] != run_id or run['candidate']['branch'] != branch:
            return None
        if 'imageStore' in run:
            import verify_images
            verify_images.check_export(state.local(home,'exports/'+run_id,must_exist=True),run)
        result = metrics.evidence(home, run['impact'], run, dashboard=False)
        grouped = {}
        for key, targets in groups(run).items():
            affected = sorted({page for page,_ in targets})
            cause = state.digest([key,affected,sorted(run['impact']['changes'])])
            grouped[cause] = [(page, check['ruleId']) for page,check in targets]
        result.update(edit=edit_id, hashes=run['candidate']['hashes'], revision=run['candidate']['revision'],
                      raw=run['checks'],complete=complete(run),
                      groups=grouped, gaps=run['summary']['coverageGaps'] or run['summary']['fitConcerns'])
        return result
    except metrics.INVALID:
        return None


def compare(event, original, final):
    """Pair equivalent views only. A different state or approval cannot close the cause."""
    if not original:
        return [], False
    pages = set(event['affected'])
    views = []
    targets = set(original['groups'].get(event['cause'],[])) if 'groups' in original else {
        (p,event['rule']) for p in pages}
    if {page for page,_ in targets} != pages or event['rule'] not in {rule for _,rule in targets}:
        return [], False
    keys = [(c['page'],c['rule']) for c in original['checks']]
    results = {(c['page'],c['rule']):c for c in final['checks']} if final else {}
    valid = bool(final and not final.get('gaps') and len(keys) == len(results) == len(final['checks'])
                 and set(keys) == results.keys() and targets <= results.keys()
                 and original.get('governanceId') == final.get('governanceId'))
    for check in original['checks']:
        page = check['page']
        key = (page,check['rule'])
        result = results.get(key)
        same = ('context', 'expected', 'component', 'approval')
        if result and any(result.get(k) != check.get(k) for k in same):
            result = None
        matched = bool(result and result['measured'] and result['current'] and result['reference']
                       and result['status'] == 'Match' and result['fit'] == 'Confirmed')
        if key not in targets:
            unchanged = (result and check['status'] == result['status']
                         and check['observed'] == result['observed'])
            valid = valid and (unchanged or (check['status']=='Adjust' and matched))
            continue
        valid = valid and check['status']=='Adjust' and check['measured'] and check['current'] and check['reference'] and matched
        views.append(dict(page=page, rule=check['rule'], component=check['component'],
                          context=check['context'], expected=check['expected'], observed=check['observed'],
                          status=check['status'], differences=check['differences'], measured=check['measured'],
                          original=check['current'], reference=check['reference'],
                          highlight=check.get('highlight'), actual=result and result['observed'],
                          corrected=result and result['current'], result=result and result['status'], matched=matched))
    views.sort(key=lambda view: view['status'] != 'Adjust')
    return views, bool(valid and views)


def regression_count(first, last):
    """Count worsened comparable checks, including secondary regressions in Adjust rows."""
    from correction_checks import no_regression
    if not first or not last or not first.get('complete') or not last.get('complete'):
        return None
    previous = {c['id']:c for c in first['raw']}
    if set(previous) != {c['id'] for c in last['raw']}:
        return None
    count = 0
    for current in last['raw']:
        old = previous[current['id']]
        if any(old.get(k)!=current.get(k) for k in ('context','expected','ruleId','selector')):
            return None
        if ((old['outcome']=='Match' and current['outcome']=='Adjust') or not no_regression(old,current)):
            count += 1
    return count


def summarize(history, runs):
    events = []
    skipped = Counter()
    attempts = Counter()
    regressions = []
    typography = {}
    recurring = set()
    resolved = set()
    observed = set()
    eligible = verified = failed = rejected = rolled_back = gaps = 0
    for record in history:
        event = {k:record[k] for k in ('id','edit','cause','rule','file','original','affected','at',
                                       'mode','status','reason','changes','eligible','attempted','interrupted',
                                       'corrected','restored','patchMs','recheckMs')}
        first = runs.get(event['original'])
        last = runs.get(event['corrected'])
        views, supported = compare(event, first, last)
        status = event['status']
        automatic = event['mode'] == 'automatic'
        key = (event['edit'], event['cause'])
        if event['eligible'] and automatic:
            eligible += 1
        if not event['eligible']:
            skipped[event['reason']] += 1
        if event['attempted'] and automatic:
            attempts[key] += 1
            regressions.append(regression_count(first,last))
            failed += status in ('rolledBack','conflict','rejected','interrupted')
        rejected += status == 'rejected'
        rolled_back += status == 'rolledBack'
        credited = bool(automatic and event['eligible'] and event['attempted'] and status == 'verified'
                        and supported and event['corrected'] != event['original'])
        gap = (not first or not views or (event['corrected'] is not None and not last)
               or (status == 'verified' and not credited)
               or (status == 'rolledBack' and (record.get('restorationVerified') is not True
                                               or not runs.get(event['restored']))))
        gaps += bool(gap)
        verified += credited
        evidence = [rid for rid in (event['original'],event['corrected'],event['restored']) if runs.get(rid)]
        event.update(views=views, credited=credited, evidenceGap=bool(gap), detectionMs=first and first['internal'],
                     evidence=evidence)
        events.append(event)
        for view in views:
            for prop in view['expected'] or {}:
                if not (prop.startswith('font-') or prop in ('line-height','letter-spacing')):
                    continue
                # A field may occur in multiple cause records for the same edit.
                field = (view['page'],view['component'],view['rule'],prop,state.digest(view['context']),
                         first.get('governanceId'))
                identity = (event['edit'],field)
                # A combined Adjust can come from a different property or from layout.
                # Count only explicit differences after tolerances have been applied.
                if view['status']=='Adjust' and prop in view['differences']:
                    if identity not in observed and field in resolved:
                        recurring.add(identity)
                        resolved.discard(field)
                    observed.add(identity)
                    if credited:
                        resolved.add(field)
                if not credited and identity in typography:
                    continue
                unchanged=(not event['attempted'] and view['status'] in ('Match','Adjust')
                           and view['measured'] and view['original'] and view['reference']
                           and prop in (view['observed'] or {}) and prop not in view['differences'])
                typography[identity] = dict(page=view['page'],component=view['component'],
                    rule=view['rule'],property=prop,state=view['context']['state'],
                    match=bool(credited or unchanged))
    duplicate = sum(n-1 for n in attempts.values())
    totals = dict(eligible=eligible,attempted=sum(attempts.values()),verified=verified,failed=failed,
                  rollbacks=rolled_back,rejected=rejected,skipped=dict(skipped),evidenceGaps=gaps,
                  rate=round(100*verified/eligible,2) if eligible and not gaps and not duplicate else None,
                  duplicateRepairs=duplicate,interruptions=sum(e['interrupted'] for e in events),
                  typography=dict(match=sum(r['match'] for r in typography.values()),required=len(typography),
                                  fields=list(typography.values()),recurrences=len(recurring)),
                  ownerRequestsAvoided=None,unauthorizedWrites=None,falsePasses=None,
                  newRegressions=sum(regressions) if regressions and None not in regressions else None,
                  agents=None,lookupMs=None,endToEndMs=None)
    return dict(events=events,latest=events[-1] if events else None,metrics=totals)


def observations(home, result, receipts, governance):
    totals = result['metrics']
    timings = (governance or {}).get('metrics',{})
    if timings.get('lookupCount',0)>=5:
        totals['lookupMs'] = timings.get('lookupMs')
    if result['latest']:
        rid = receipts.get(result['latest']['edit'])
        if rid and rid in result['latest']['evidence']:
            folder = state.local(home,'runs/'+rid,must_exist=True)
            totals['endToEndMs'] = metrics.observation(folder,folder/'page-verification.json').get('receipt')


def audit(home, result, receipts, revision):
    """Optional observer counts need the complete branch sample and its retained evidence."""
    edits = {event['edit'] for event in result['events']}
    if not edits or result['metrics']['evidenceGaps']:
        return {}
    try:
        audit = state.read_json(state.local(home,'correction-audit.v6.json',must_exist=True))
        proof = state.local(home,'correction-audit.v6.txt',must_exist=True)
        rows = audit['edits']
        if (audit['schema']!='correction-audit/6' or audit['revision']!=revision
                or not proof.stat().st_size or audit['proofSha256']!=state.file_hash(proof)
                or audit['journalSha256']!=state.file_hash(state.local(home,'corrections.v6.json',must_exist=True))
                or len(rows)!=len(edits) or {r['edit'] for r in rows}!=edits):
            return {}
        for row in rows:
            rid = receipts[row['edit']]
            if (not rid or row['runId']!=rid or row['ledgerSha256']!=state.file_hash(
                    state.local(home,'runs/'+rid+'/page-verification.json',must_exist=True))):
                return {}
        def count(value):
            return type(value) is int and metrics.valid_number(value)
        measured = {}
        for key in ('unauthorizedWrites','falsePasses','ownerRequestsAvoided'):
            if all(count(r.get(key)) for r in rows):
                total = sum(r[key] for r in rows)
                if count(total):
                    measured[key] = total
        if count(audit.get('agents')):
            measured['agents'] = audit['agents']
        return measured
    except metrics.INVALID + (RuntimeError,):
        return {}


def read_runs(home, scoped, branch):
    """Validate independent ledgers in bounded batches before reconciling chains."""
    owners = {}
    for record in scoped:
        for key in ('original', 'corrected', 'restored'):
            rid = record[key]
            if rid:
                state.require(owners.setdefault(rid, record['edit']) == record['edit'],
                              'Wrong correction owner.')

    def read(rid):
        return rid, run_evidence(home, rid, owners[rid], branch)

    return dict(metrics.read_history(read, list(owners), True))


def project(home, config, rows, saved, governance=None):
    """Malformed sidecars cannot alter V5 outcomes."""
    import correction_policy as policy
    import correction_transaction as transaction
    from correction_checks import consistent
    root = home.parents[2]
    try:
        permissions = policy.current(root, home)
        history = transaction.history(home)
        branch = saved['source']['branch']
        scoped = [record for record in history if record['branch'] == branch]
        runs = read_runs(home, scoped, branch)
        primary = {r['id']:r.get('run') for r in rows if not r.get('reused') and not r.get('duplicates')}
        receipts = primary.copy()
        # Work back from the single published receipt through intermediate repairs.
        for record in reversed(scoped):
            state.require(all(type(record[k]) is bool for k in ('attempted','eligible','interrupted'))
                          and all(record[k] is None or metrics.valid_number(record[k]) for k in ('patchMs','recheckMs'))
                          and isinstance(record['affected'],list) and all(isinstance(p,str) for p in record['affected']),
                          'Invalid correction record.')
            if record['status'] == 'verified':
                before,after = runs.get(record['original']),runs.get(record['corrected'])
                targets = before and before['groups'].get(record['cause'])
                fixed = set()
                if targets:
                    fixed = {raw['id'] for raw,check in zip(before['raw'],before['checks'])
                             if (check['page'],check['rule']) in targets}
                if (not before or not after or primary.get(record['edit']) != record['corrected']
                        or not fixed or not before['complete'] or not after['complete']
                        or not consistent(before['raw'],after['raw'],fixed)
                        or not record['file'] or not record['before'] or not record['after']
                        or before['hashes'].get(record['file']) != record['before']
                        or after['hashes'].get(record['file']) != record['after']
                        or {**before['hashes'],record['file']:record['after']} != after['hashes']
                        or before['revision'] == after['revision']):
                    runs[record['corrected']] = None
                else:
                    primary[record['edit']] = record['original']
            elif record['status'] == 'rolledBack':
                restored = runs.get(record['restored'])
                first = runs.get(record['original'])
                if (restored and first and primary.get(record['edit']) == record['restored']
                        and restored['hashes'] == first['hashes']):
                    primary[record['edit']] = record['original']
                else:
                    runs[record['restored']] = None
        result = summarize(scoped, runs)
        observations(home, result, receipts, governance)
        result['metrics'].update(audit(home, result, receipts, state.digest(saved['source'])))
        state.require(permissions == policy.current(root, home) and history == transaction.history(home)
                      and state.load(state.local(home,'config.json')) == config
                      and state.load(state.local(home,'state.json')) == saved, 'Concurrent update.')
        result.update(schema='corrections/6',mode=permissions['mode'],files=permissions['files'],
                      excluded=len(history)-len(scoped),
                      rules=permissions['rules'],status='Current')
        return metrics.safe(result)
    except metrics.INVALID + (RuntimeError, subprocess.SubprocessError):
        return dict(schema='corrections/6',status='Unknown',mode='Unknown',
                    nextAction='Check the correction policy and history. Refresh the dashboard.')


def configured(home):
    return any((home/name).exists() for name in ('policy.v6.json','corrections.v6.json','corrections-head.v6.json'))
