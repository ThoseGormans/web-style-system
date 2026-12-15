#!/usr/bin/env python3
"""Read the latest scoped V3 result without running a review or invoking a client."""
import sys
from collections import Counter
import json
from pathlib import Path
import subprocess

import verify
import verify_metrics as metrics
import verify_state as state
from verify_state import corrections_configured as configured


def current_result(root, home, *, check_binding=None):
    # Match storage()'s protection without creating or repairing any files.
    if state.local(home, '.gitignore').read_text().strip() != '*':
        return None
    config_path = state.local(home, 'config.json')
    state_path = state.local(home, 'state.json')
    config = state.load(config_path)
    saved = state.load(state_path)
    snapshot = verify.snapshot(root, config)
    plan, current, _, issue = snapshot
    if issue or saved.get('pending') or saved['source'] != current or not saved.get('last'):
        return None

    # Verify journal order and current evidence using the dashboard validators.
    # Repeats and historic report contents cannot establish freshness.
    warnings = set()
    # Retained repairs still need their primary receipts after governance is disabled.
    has_corrections = configured(home)
    current_only = not (config.get('governance') or has_corrections)
    rows = metrics.records(home, plan, saved, warnings, current_only, False)
    latest = next((row for row in reversed(rows) if not row.get('reused')),None)
    # Excluded branches and optional timing samples do not affect this scope.
    if (metrics.INVENTORY_GAP in warnings or not latest or latest['sequence'] != saved['sequence']
            or latest['source'] != state.digest(current) or latest['duplicates']
            or latest['origin'] not in metrics.ORIGINS
            or latest['observer'] not in metrics.ORIGINS):
        return None

    governance=None
    if config.get('governance'):
        import verify_governance
        governance=verify_governance.project(root,home,config,plan,saved,rows,warnings,snapshot)
    corrections=None
    if has_corrections:
        import correction_metrics
        corrections=correction_metrics.project(home,config,rows,saved,governance)
    if plan.get('usability'):
        from usability import projection
        view=projection(home,latest['source'],latest['run'])
    if "platforms" in plan:
        from platform_compare import projection
        platforms = projection(home, plan["platforms"])
    # Never contend for the hook writer lock. Revalidate the source, evidence
    # and checkpoint in case a writer or editor changed them during the scan.
    if check_binding is not None:
        check_binding()
    _, final, _, problem = verify.snapshot(root, config)
    if problem and config.get('governance'):
        return dict(outcome='Unavailable',governance=dict(schema='governance/5',status='Unknown'),
                    nextAction='Check the current approval and decision history.')
    if final != current or problem:
        return None
    run = verify.receipt(home, saved['last'])
    if (not run or run['editId'] != latest['id'] or run['runId'] != latest['run']
            or state.load(config_path) != config or state.load(state_path) != saved):
        return None
    outcome = latest['outcome']
    if outcome == 'Verified':
        if latest['scopeUnknown'] or latest['validArtifacts'] != latest['requiredArtifacts']:
            return None
        outcome = verify.PASS
    counts = Counter(c['status'] for c in latest['checks'])
    result=metrics.safe(dict(outcome=outcome, runId=latest['run'], revision=latest['source'],
                             observedBy=latest['observer'], producer=latest['origin'],
                             affected=latest['affected'], excluded=latest['excluded'],
                             counts={k:counts[k] for k in ('Match','Adjust','Unverified')}))
    if config.get('governance'):
        result['governance']=governance
    if corrections:
        result['corrections']=corrections
    if plan.get('usability'):
        result['usability']=({k:view[k] for k in ('schema','period','required','gaps')} if view else None)
    if "platforms" in plan:
        result["platforms"] = platforms
    return result


def main():
    if sys.argv[1:]:
        import argparse
        argparse.ArgumentParser(description=__doc__).parse_args()
    home = None
    try:
        root = Path.cwd().resolve(strict=True)
        home = state.local(root, state.PRIVATE)
        result = current_result(root, home)
    except metrics.INVALID + (RuntimeError, subprocess.SubprocessError):
        result = None
    if result is None:
        unavailable=dict(outcome='Unavailable',
                         nextAction='Run verify.py doctor and check the journal before relying on a result.')
        try:
            if home and state.load(state.local(home,'config.json')).get('governance'):
                unavailable['governance']=dict(schema='governance/5',status='Unknown')
            if home and configured(home):
                unavailable['corrections']=dict(schema='corrections/6',status='Unknown')
        except metrics.INVALID+(RuntimeError,):
            pass
        print(json.dumps(unavailable))
        return 3
    print(json.dumps(result))
    return {verify.PASS: 0, verify.ADJUST: 1, verify.GAP: 2, 'Unavailable': 3}[result['outcome']]


if __name__ == '__main__':
    raise SystemExit(main())
