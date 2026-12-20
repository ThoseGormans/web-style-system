"""Explicit, isolated required-field verification. Never operate a project form."""
import argparse
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import re
import sys

from verify_state import HERE, atomic, digest, file_hash, local, require
from worksheet_io import parse_json

SCHEMA = 'required-fields/1'
FIXTURE = 'required-fields/index.html'
REPORT = 'required-fields.json'
EVENTS = ('draft', 'requests', 'queue', 'navigation', 'invalidSubmissions', 'invalidQueue', 'duplicates')
KINDS = ('presentation', 'behavior', 'speech')
CASES = range(1, 13)
# Each independent submission path needs its own event record.
ATTEMPTS = {'AC-04': {'request', 'queue'}, 'AC-06': {'blank', 'malformed'}, 'AC-10': {'denied', 'locked'}}
STATUSES = ('Match', 'Adjust', 'Unverified')
# Minimum independent observations (presentation, behavior) in the bundled exercise.
PLAN = ((2, 1), (2, 2), (2, 3), (2, 4), (1, 4), (2, 2),
        (2, 3), (1, 3), (1, 1), (2, 2), (1, 1), (1, 1))


def revision():
    paths = [HERE / name for name in ('required_cases.py', 'required_fields.py')]
    paths.append(HERE.parent / 'examples' / FIXTURE)
    return digest({p.name: file_hash(p) for p in paths})


def row(case, rules, condition, viewport, kind, expected, observed, passed, *,
        artifact=None, reason='', action='', events=None, attempt='default'):
    require(type(passed) in (bool, type(None)), 'Expected an explicit result.')
    status = 'Unverified' if passed is None else 'Match' if passed else 'Adjust'
    return dict(case=f'AC-{case:02}', rules=[f'RF-{r:02}' for r in rules],
                condition=condition, viewport=viewport, kind=kind, expected=expected,
                observed=observed, status=status, artifact=artifact, events=events, attempt=attempt,
                reason=reason or {'Match': 'Observed as expected.', 'Adjust': 'Observed difference.',
                                  'Unverified': 'Evidence unavailable.'}[status],
                action=action or {'Match': 'Retain evidence.', 'Adjust': 'Review the affected rule.',
                                  'Unverified': 'Collect missing evidence.'}[status])


def validate(item):
    case = item['case']
    require(case in {f'AC-{i:02}' for i in CASES} and item['kind'] in KINDS
            and item['status'] in STATUSES, 'Invalid assertion.')
    require(isinstance(item['rules'], list) and item['rules'] and
            set(item['rules']) <= {f'RF-{i:02}' for i in range(1, 34)}, 'Unknown rule.')
    require(all(isinstance(item[k], str) and item[k].strip() for k in
                ('condition', 'viewport', 'reason', 'action')), 'Missing context.')
    require(item['expected'] is not None and (item['status'] == 'Unverified'
            or item['observed'] is not None), 'Missing evidence.')
    if item['kind'] == 'speech':
        require(case == 'AC-12' and item['status'] == 'Unverified', 'Browser inspection cannot verify speech.')
    if item['kind'] == 'presentation' and item['status'] != 'Unverified':
        require(item['artifact'], 'Missing capture.')
    if item['artifact'] is not None:
        require(re.fullmatch(r'[a-zA-Z0-9_-]{1,100}\.png', item['artifact']), 'Unsafe capture name.')
    events = item['events']
    observed, expected = item['observed'], item['expected']
    if item['status'] != 'Unverified' and (item['kind'] == 'behavior' or isinstance(expected, dict)):
        require(isinstance(expected, dict) and expected and isinstance(observed, dict)
                and expected.keys() <= observed.keys(), 'Missing observations.')
        agrees = digest({key: observed[key] for key in expected}) == digest(expected)
        require(agrees == (item['status'] == 'Match'), 'Result contradicts observations.')
    if events is not None:
        require(item['kind'] == 'behavior' and isinstance(events, dict) and set(events) == set(EVENTS)
                and all(type(v) is int and 0 <= v <= 1000000 for v in events.values()), 'Invalid event record.')
        require(isinstance(observed, dict) and digest(events) == digest(observed.get('counts')),
                'Event totals contradict observations.')
        require(not any(events[k] for k in EVENTS[-3:]) or item['status'] == 'Adjust',
                'Unsafe effects cannot pass.')


def summarize(rows):
    require(isinstance(rows, list) and len(rows) <= 256, 'Invalid evidence size.')
    grouped = {(f'AC-{i:02}', kind): [] for i in CASES for kind in KINDS if kind != 'speech' or i == 12}
    seen = set()
    for item in rows:
        validate(item)
        key = tuple(item[k] for k in ('case', 'kind', 'condition', 'viewport'))
        require(key not in seen, 'Duplicate assertion.')
        seen.add(key)
        grouped[key[:2]].append(item)
    totals = {kind: dict(applicable=0, tested=0, adjust=0, unverified=0) for kind in KINDS}
    incomplete = set()
    counts = {key: 0 for key in EVENTS}
    missing_events = False
    for (case, kind), checks in grouped.items():
        values = totals[kind]
        values['applicable'] += 1
        minimum = 1 if kind == 'speech' else PLAN[int(case[-2:])-1][KINDS.index(kind)]
        unknown = len(checks) < minimum or any(c['status'] == 'Unverified' for c in checks)
        if kind == 'behavior':
            attempts = [c for c in checks if c['events'] is not None]
            names = {c['attempt'] for c in attempts}
            expected = ATTEMPTS.get(case, {'default'})
            require(len(names) == len(attempts) and names <= expected, 'Unexpected or repeated event counts.')
            if names != expected or any(c['status'] == 'Unverified' for c in attempts):
                missing_events = unknown = True
            for attempt in attempts:
                for key in EVENTS:
                    counts[key] += attempt['events'][key]
        if unknown:
            incomplete.add(case)
        values['tested'] += int(not unknown)
        values['unverified'] += int(unknown)
        values['adjust'] += int(any(c['status'] == 'Adjust' for c in checks))
    return dict(tested=len(CASES)-len(incomplete), applicable=len(CASES), byType=totals,
                events={k: (f'At least {v}' if v else None) if missing_events else v for k, v in counts.items()})


def captures(folder, rows, recorded=None):
    from PIL import Image
    hashes = {}
    for item in rows:
        name = item['artifact']
        if not name:
            continue
        path = local(folder, name, must_exist=True)
        require(path.is_file() and path.stat().st_size <= 8 * 1024**2, 'Invalid capture.')
        hashes[name] = file_hash(path)
        if recorded is not None:
            require(hashes[name] == recorded[name], 'Capture hash changed.')
        try:
            with Image.open(path, formats=['PNG']) as image:
                require(image.size in ((320, 844), (390, 844)) and
                        item['viewport'] == f'{image.width}x{image.height}', 'Unexpected viewport.')
                image.verify()
        except (Image.DecompressionBombError, SyntaxError) as error:
            raise ValueError('Invalid screen capture.') from error
    return hashes


def display(value):
    return escape(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2))


def dashboard(data):
    summary = data['summary']
    panels = []
    for kind, values in summary['byType'].items():
        panels.append(f'<section><h2>{kind.title()}</h2><strong>{values["tested"]} / {values["applicable"]}</strong>'
                      f'<p>Adjust {values["adjust"]} · Unverified {values["unverified"]}</p></section>')
    counters = ''.join(f'<div>{label}<b>{value if value is not None else "Unknown"}</b></div>'
                       for label, value in zip(('Draft writes', 'Final requests', 'Queue entries', 'Navigation',
                                                'Invalid submissions', 'Invalid admissions', 'Duplicates'),
                                               (summary['events'][k] for k in EVENTS)))
    records = []
    for item in data['assertions']:
        image = item['artifact']
        link = f'<a href="{image}">View capture</a>' if image else ''
        records.append(f'<details><summary>{item["case"]} · {item["kind"].title()} · {item["status"]} — '
                       f'{display(item["condition"])}</summary><p>{", ".join(item["rules"])} · '
                       f'{display(item["viewport"])} {link}</p><b>Expected</b><pre>{display(item["expected"])}</pre>'
                       f'<b>Observed</b><pre>{display(item["observed"])}</pre>'
                       f'<p>{display(item["reason"])} {display(item["action"])}</p></details>')
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Required fields | Synthetic verification</title>
<style>
body{{background:#f3f6f9;color:#162e43;font:1rem/1.55 system-ui;margin:0;overflow-wrap:anywhere}}
main{{max-width:65rem;margin:auto;padding:clamp(1rem,4vw,3rem)}}
h1,h2,p{{margin:.4rem 0}}h2{{font-size:1.15rem}}strong{{font-size:1.8rem;color:#12596b}}
article,aside{{display:grid;gap:.7rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));margin:1rem 0}}
section,details,div{{background:white;padding:1rem;border:1px solid #cdd8e0;border-radius:.65rem}}
div b{{display:block;font-size:1.3rem}}details{{margin:.45rem 0}}summary{{cursor:pointer;font-weight:650}}
pre{{white-space:pre-wrap;font:inherit;background:#f3f6f9;padding:.75rem}}a{{color:#065e79}}
:focus-visible{{outline:3px solid #075992;outline-offset:3px}}
</style><main><b>Web Style System · Synthetic verification</b><h1>Required fields</h1>
<p>{summary["tested"]} of 12 cases fully tested · Isolated fixture only · No application coverage</p>
<article>{''.join(panels)}</article><p>Counts are cases. A case can have both a difference and missing evidence.</p>
<h2>Observed effects</h2><p>Target zero invalid submissions, invalid admissions and duplicates.</p>
<aside>{counters}</aside><h2>Assertion evidence</h2><p>{display(data["created"])} · {FIXTURE} · Revision {display(data["revision"])}</p>
<p><a href="{REPORT}">Open JSON evidence</a></p>{''.join(records)}</main></html>""".encode()


def publish(folder, rows, source):
    summary = summarize(rows)
    require(source == revision(), 'Fixture or verifier changed during testing.')
    report = dict(schema=SCHEMA, revision=source, fixture=FIXTURE, created=datetime.now(timezone.utc).isoformat(),
                  assertions=rows, summary=summary, captures=captures(folder, rows))
    encoded = json.dumps(report, ensure_ascii=True, allow_nan=False).encode()
    require(len(encoded) <= 4 * 1024**2, 'Report too large.')
    atomic(local(folder, REPORT), encoded)
    atomic(local(folder, 'dashboard.html'), dashboard(report))
    atomic(local(folder, 'receipt.json'), json.dumps(dict(sha256=digest(report))).encode())
    if any(v['adjust'] for v in summary['byType'].values()):
        return 1
    return 2 if summary['tested'] < len(CASES) else 0


def snapshot(home):
    """Only project fixed aggregates. Never embed external paths or raw field data."""
    try:
        folder = local(home, 'required-fields', must_exist=True)
        receipt = local(folder, 'receipt.json', must_exist=True)
        path = local(folder, REPORT, must_exist=True)
        require(receipt.is_file() and path.is_file() and receipt.stat().st_size <= 256
                and path.stat().st_size <= 4 * 1024**2, 'Invalid evidence file.')
        data = parse_json(path.read_bytes())
        require(data['schema'] == SCHEMA and data['fixture'] == FIXTURE and data['revision'] == revision()
                and parse_json(receipt.read_bytes()) == dict(sha256=digest(data)), 'Stale or changed report.')
        rows = data['assertions']
        summary = summarize(rows)
        require(digest(summary) == digest(data['summary']) and captures(folder, rows, data['captures']) == data['captures'],
                'Evidence mismatch.')
        page = local(folder, 'dashboard.html', must_exist=True)
        require(page.is_file() and page.stat().st_size <= 32 * 1024**2
                and page.read_bytes() == dashboard(data), 'Changed dashboard.')
        return summary
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, OverflowError, ImportError, SyntaxError):
        return None


def main():
    from verify_capture import endpoint
    from required_cases import run
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--driver', required=True)
    parser.add_argument('--output', required=True, help='New private folder relative to the working directory')
    args = parser.parse_args()
    try:
        driver = endpoint(args.driver)
        source = revision()
        folder = local(Path.cwd().resolve(), args.output)
        folder.mkdir(mode=0o700, parents=True, exist_ok=False)
        atomic(local(folder, '.gitignore'), b'*\n')
        result = publish(folder, run(driver, folder), source)
        print('Synthetic verification recorded. Review dashboard.html and required-fields.json.')
        return result
    except (OSError, ValueError, RuntimeError, ImportError):
        print('Unverified. Check dedicated loopback driver, unchanged fixture and a new output folder.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
