#!/usr/bin/env python3
"""Read the latest scoped V3 result without running a review or invoking a client."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

import verify
import verify_metrics as metrics
import verify_state as state


def current_result(root, home):
    # Match storage()'s protection without creating or repairing any files.
    if state.local(home, '.gitignore').read_text().strip() != '*':
        return None
    config_path = state.local(home, 'config.json')
    state_path = state.local(home, 'state.json')
    config = state.load(config_path)
    saved = state.load(state_path)
    plan, current, _, issue = verify.snapshot(root, config)
    if issue or saved.get('pending') or saved['source'] != current or not saved.get('last'):
        return None

    # Verify journal order and current evidence using the dashboard validators.
    # Repeats and historic report contents cannot establish freshness.
    warnings = set()
    rows = metrics.records(home, plan, saved, warnings, True)
    latest = rows[-1] if rows else None
    # Excluded branches and optional timing samples do not affect this scope.
    if (metrics.INVENTORY_GAP in warnings or not latest or latest['sequence'] != saved['sequence']
            or latest['source'] != state.digest(current) or latest['duplicates']
            or latest['origin'] not in metrics.ORIGINS
            or latest['observer'] not in metrics.ORIGINS):
        return None

    # Never contend for the hook writer lock. Revalidate the source, evidence
    # and checkpoint in case a writer or editor changed them during the scan.
    if verify.snapshot(root, config)[1] != current:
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
    return metrics.safe(dict(outcome=outcome, runId=latest['run'], revision=latest['source'],
                             observedBy=latest['observer'], producer=latest['origin'],
                             affected=latest['affected'], excluded=latest['excluded'],
                             counts={k:counts[k] for k in ('Match','Adjust','Unverified')}))


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    try:
        root = Path.cwd().resolve(strict=True)
        home = state.local(root, state.PRIVATE)
        result = current_result(root, home)
    except metrics.INVALID + (RuntimeError, subprocess.SubprocessError):
        result = None
    if result is None:
        print(json.dumps(dict(outcome='Unavailable',
                              nextAction='Run verify.py doctor and check the journal before relying on a result.')))
        return 3
    print(json.dumps(result))
    return {verify.PASS: 0, verify.ADJUST: 1, verify.GAP: 2}[result['outcome']]


if __name__ == '__main__':
    raise SystemExit(main())
