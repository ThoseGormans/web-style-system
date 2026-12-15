"""Score every independent target and surrounding opportunity, separately from regression."""
from collections import Counter
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import sys

from preference_discovery_gate import evaluate
from preference_discovery import _Inventory, inventory

DIGESTS = {
    'finalblind': 'ef575523b7583106433ae8eb0ebcb4d40e460105edab5ec6c9f63ce67ef0d55c',
    'v11contextsealed': '59883a16b7a133eccd45202245d93124ab1338751fbce4c0aa4aa4ec875fe5f4',
    'v11contextparents': '315d1dd8927ef14c004887e46177e8ba114f41e5ab723d7ef3c73ac7d6f5a01e',
}


def frozen(name):
    data = Path(__file__).with_name('preference_' + name + '.json').read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError('Inventory changed')
    return json.loads(data)


class Observer(_Inventory):
    """Associate output by source position without passing the marker as a hint."""
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_data(self, data):
        before = len(self.items)
        super().handle_data(data)
        if self.targets and self.targets[-1] == ('span', before, before) and self.current_target:
            self.targets[-1] = ('span', before, len(self.items))

    def handle_endtag(self, tag):
        self.current_target = False
        super().handle_endtag(tag)

    def handle_starttag(self, tag, attrs):
        self.current_target = 'data-probe' in dict(attrs)
        start = len(self.items)
        super().handle_starttag(tag, [(k, v) for k, v in attrs if k != 'data-probe'])
        if 'data-probe' in dict(attrs):
            self.targets.append((tag, start, len(self.items)))


def assess():
    cases = frozen('v11contextsealed')
    surroundings = frozen('v11contextparents')
    if len(cases) != 112 or len(surroundings) != 112 or {x[0] for x in cases} != set(surroundings):
        raise ValueError('Missing or duplicate context')
    total, correct, failures = Counter(), Counter(), []
    for key, family, tag, source in cases:
        parser = Observer()
        parser.feed(source)
        parser.close()
        (observed, start, end), = parser.targets
        if observed != tag:
            raise ValueError(key)
        rows = [[r['family'], r['tag']] for r in parser.items]
        if rows != [[r['family'], r['tag']] for r in inventory(source.replace(" data-probe", ""))]:
            raise ValueError('Marker influenced result: ' + key)
        for scope, expected, found in [
            ('target', [[family, tag]], rows[start:end]),
            ('surrounding', surroundings[key], rows[:start] + rows[end:]),
        ]:
            total.update(f for f, t in expected)
            # Match tags in source order, never choose an alignment by family score.
            alignment = SequenceMatcher(None, [t for f,t in expected], [t for f,t in found], autojunk=False)
            for op, a, b, c, d in alignment.get_opcodes():
                if op != 'equal':
                    failures.append([key, scope, op, expected[a:b], found[c:d]])
                    continue
                for wanted, actual in zip(expected[a:b], found[c:d]):
                    if wanted == actual:
                        correct[wanted[0]] += 1
                    else:
                        failures.append([key, scope, 'classification', wanted, actual])
    if sum(total.values()) != 171 or set(total) != {f'{n:02}' for n in range(1,15)}:
        raise ValueError('Incomplete scope')
    return dict(correct=sum(correct.values()), total=sum(total.values()),
                byFamily={k:[correct[k], total[k]] for k in sorted(total)}, differences=failures,
                meetsThreshold=sum(correct.values()) * 100 >= 95 * sum(total.values()))


if __name__ == '__main__':
    results = dict(standalone=evaluate(frozen('finalblind')), context=assess())
    print(json.dumps(results, indent=2))
    sys.exit(0 if all(r['meetsThreshold'] for r in results.values()) else 1)
