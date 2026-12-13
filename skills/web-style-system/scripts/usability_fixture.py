"""Project an isolated V7 fictional capture into a fresh, offline dashboard."""
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO

from usability_measure import analyze
from usability_measure_browser import check_manifest, source as exercise
from usability_metrics import evaluate
from usability_reports import export
from usability_review import build as review
from verify_dashboard import render
from verify_metrics import summarize
from verify_state import atomic, local, require
from worksheet_io import read_json


def build(home, source, manifest, *, adjudication=None, cases=()):
    """Read the unchanged measurement adapter output. Never append to a project dashboard."""
    from PIL import Image

    require(home.is_dir() and home.resolve() == home and not any(home.iterdir()),
            'Use a fresh fictional dashboard folder.')
    revision = sha256(exercise(check_manifest(manifest))).hexdigest()
    path = local(source, 'views.json', must_exist=True)
    timestamp = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()
    checksum = sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    views = read_json(path)
    require(isinstance(views, list) and len(views) == len(manifest), 'Missing fixture evidence.')
    local(home, 'usability').mkdir(mode=0o700)
    observations = {}
    for task, view in zip(manifest, views):
        key = task['id']
        require(all(view[k] == value for k, value in task.items()) and view['fixtureSha256'] == revision,
                'Changed fictional review conditions.')
        require(set(view) == set(task) | {'engineVersion','fixtureSha256','metrics','evidence','sha256',
                                          'proposalMetrics','proposed','proposedSha256'}, 'Unexpected capture fields.')
        observations[key] = analyze(view)
        for label, suffix, field in [('evidence', '.png', 'sha256'), ('proposed', '-proposed.png', 'proposedSha256')]:
            require(view[label] == key+suffix, 'Mismatched image.')
            raw = local(source, view[label], must_exist=True).read_bytes()
            require(sha256(raw).hexdigest() == view[field], 'Changed capture.')
            with Image.open(BytesIO(raw), formats=['PNG']) as img:
                require(img.size == tuple(map(int, task['viewport'].split('x'))), 'Mismatched viewport.')
                img.verify()
            view[label] = 'usability/' + view[field] + '.png'
            atomic(local(home, view[label]), raw)
    evaluation = None
    if adjudication is not None:
        detected = {key: bool(results) for key, results in observations.items()}
        require(adjudication['measurements'] == checksum and adjudication['observations'] == detected
                and {c[0]: c[1] for c in cases} == {t['id']: t['kind'] for t in manifest},
                'Mismatched independent review.')
        evaluation = evaluate(cases, detected, adjudication['judgments'])
        require(evaluation == adjudication['evaluation'], 'Mismatched review totals.')
    report = review(manifest, views, revision, timestamp, fixture=True,
                    analyze=lambda view: observations[view['id']], evaluation=evaluation)
    require(sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == checksum, 'Changed measurements.')
    report['captureDigest'] = checksum
    if adjudication is not None:
        report['adjudication'] = adjudication
    export(home, report)
    data = summarize(dict(rows=[], pages=[], warnings=[], fictional=True, updated=timestamp))
    data['usability'] = report
    render(home, data)
    return report
