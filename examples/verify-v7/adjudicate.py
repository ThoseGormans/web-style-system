"""Read only the completed local exercise. Keep expected labels out of the detector."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[1] / 'skills/web-style-system'
sys.path.insert(0, str(SKILL / 'scripts'))
from usability_measure import analyze
from usability_metrics import evaluate
from verify_state import require

# LF-normalized so Windows checkout settings do not alter the frozen study.
PINS = {
    'expected': '037de952bd57772f5fd01e7044a8368d5bf3c96c1370ccaf71e0e8acd8cdad2a',
    'unseen': 'd7f9869ae3054202c3583c575b240dbbfd47277f3962fb852a924307687b6c2d',
    'views': '5a2bd1b7a863fed8fbb1f2fba724cc949a99dbc0a7d7c94ac235386e558661ff',
    'unseen-views': '21f696bd93a67b0c45b6dde7403055027627af45cdb196e2d6709188e6c5d49e',
}


def digest(path):
    return sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def frozen(name):
    path = HERE / (name + '.json')
    require(digest(path) == PINS[name], 'Study changed.')
    return json.loads(path.read_bytes())


def indexed(rows):
    result = {r['id']: r for r in rows}
    require(len(result) == len(rows), 'Duplicate observation.')
    return result


def adjudicate(folder, checks, unseen):
    name, oracle, specimen = ('unseen-views', 'unseen', 'holdout.html') if unseen else ('views', 'expected', 'index.html')
    inventory = indexed(frozen(name))
    cases = frozen(oracle)['rows']
    views = indexed(json.loads((folder / 'views.json').read_bytes()))
    independent = json.loads(checks.read_bytes())
    require(not independent['violations'] and independent['before'] == independent['after'] and
            all('error' not in row for row in independent['results']), 'Incomplete independent checks.')
    fixture = SKILL / 'examples/verify-v7' / specimen
    for path in (fixture, HERE / (name + '.json'), HERE / 'probe.cjs', HERE / 'exercise.cjs'):
        relative = path.relative_to(HERE.parents[1]).as_posix()
        require(independent['before'].get(relative) == sha256(path.read_bytes()).hexdigest(), 'Fixture revision mismatch.')
    result, = [r for r in independent['results'] if r['label'] == name]
    probes = indexed(result['data'])
    require(set(views) == set(inventory) == set(probes) == {c[0] for c in cases}, 'Incomplete trial.')
    observations, judgments, disagreements = {}, {}, []
    for key, kind, problem, blocker, _ in cases:
        view, probe = views[key], probes[key]
        require(all(view[k] == v for k, v in inventory[key].items()) and view['kind'] == kind and
                view['fixtureSha256'] == digest(fixture), 'Case scope mismatch.')
        for suffix, path_key, hash_key in [('', 'evidence', 'sha256'), ('-proposed', 'proposed', 'proposedSha256')]:
            file = folder / (key + suffix + '.png')
            require(view[path_key] == file.name and not file.is_symlink() and
                    sha256(file.read_bytes()).hexdigest() == view[hash_key], 'Changed capture.')
        findings = analyze(view)
        require(len(findings) <= 1, 'Adjudicate additional findings individually.')
        detected = observations[key] = bool(findings)
        if detected:
            judgments[key] = problem and probe['current'] is True and findings[0]['code'] == kind
        if (problem != detected or probe['current'] is not problem or probe['proposal'] is not False or
                (detected and (not judgments[key] or (findings[0]['priority'] == 'blocker') != blocker))):
            disagreements.append(dict(id=key, expected=problem, detected=detected, independent=probe))
    return dict(sample=name, oracle=PINS[oracle], evaluation=evaluate(cases, observations, judgments),
                observations=observations, judgments=judgments, disagreements=disagreements,
                measurements=digest(folder / 'views.json'), checks=digest(checks))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    cli.add_argument('checks', type=Path)
    cli.add_argument('--unseen', action='store_true')
    args = cli.parse_args()
    report = adjudicate(args.folder, args.checks, args.unseen)
    print(json.dumps(report, indent=2))
    sys.exit(int(bool(report['disagreements'])))
