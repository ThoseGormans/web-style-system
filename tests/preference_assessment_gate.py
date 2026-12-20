"""Independent application gate. Count all expected opportunities and extra outputs."""
from collections import Counter
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import sys

from preference_discovery_gate import inventory


def score(cases):
    total, correct, failures = Counter(), Counter(), []
    for key, source, expected in cases:
        actual = [[item['family'], item['tag']] for item in inventory(source)]
        total.update(family for family, tag in expected)
        alignment = SequenceMatcher(None, [t for f,t in expected], [t for f,t in actual], autojunk=False)
        for op, a, b, c, d in alignment.get_opcodes():
            if op != 'equal':
                failures.append([key, op, expected[a:b], actual[c:d]])
                continue
            for wanted, found in zip(expected[a:b], actual[c:d]):
                if wanted == found:
                    correct[wanted[0]] += 1
                else:
                    failures.append([key, 'classification', wanted, found])
    if set(total) != {f'{n:02}' for n in range(1,15)}:
        raise ValueError('Incomplete application scope')
    return dict(correct=sum(correct.values()), total=sum(total.values()),
                byFamily={k:[correct[k], total[k]] for k in sorted(total)}, differences=failures)


SETS = {
    'assessment': ('3221d80e1229325544fd735b639832e2c97be431078b1085cd322d40a068f492', {'birch':59,'reed':56}),
    'sourceaudit': ('d66419017bb3f0b126e3fbe16574f27241ae245f23b5add19643c9ab70ae5f6d', {'harbor':70,'clay':70}),
    'sealedpair': ('f4ad227a91c97069c75ccbf86b7b2ddfadbf42e573b910dff05d37f8c424ee39', {'beacon':70,'ochre':70}),
}


def assess(name='assessment'):
    digest, apps = SETS[name]
    data = Path(__file__).with_name('preference_' + name + '.json').read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Inventory changed')
    cases = json.loads(data)
    if len({key for key, source, expected in cases}) != len(cases):
        raise ValueError('Duplicate example')
    results = {app:score([row for row in cases if row[0].startswith(app + '-')]) for app in apps}
    if any(results[app]['total'] != count for app,count in apps.items()):
        raise ValueError('Incomplete inventory')
    results['overall'] = score(cases)
    return results


if __name__ == '__main__':
    results = {name:assess(name) for name in SETS}
    print(json.dumps(results, indent=2))
    sys.exit(0 if all(r['overall']['correct'] * 100 >= 95 * r['overall']['total']
                      for r in results.values()) else 1)
