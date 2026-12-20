"""Independent family assignment count by exact element position, without duplicate credit."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from verify_state_test import SCRIPTS
from preference_discovery import controls, OBLIGATIONS


def score(cases):
    expected, found = set(), set()
    seen=set()
    for key, source, targets in cases:
        if key in seen:
            raise ValueError('Duplicated context')
        seen.add(key)
        ids=set()
        positions=set()
        for row in controls(source, key):
            pos=(key,row['tag'],row['ordinal'])
            if row['controlId'] in ids or pos in positions:
                raise ValueError('Duplicated control')
            ids.add(row['controlId'])
            positions.add(pos)
            for obligation in row['obligations']:
                item=(*pos,obligation['family'])
                if item in found:
                    raise ValueError('Duplicated obligation')
                found.add(item)
        for tag,index,families in targets:
            for family in families:
                item=(key,tag,index,family)
                if item in expected or family not in OBLIGATIONS:
                    raise ValueError('Invalid inventory')
                expected.add(item)
    hits=expected & found
    totals=Counter(i[-1] for i in expected)
    correct=Counter(i[-1] for i in hits)
    if set(totals)!=set(OBLIGATIONS):
        raise ValueError('Incomplete scope')
    return dict(total=len(expected),correct=len(hits),
                expectedControls=len({i[:3] for i in expected}),
                identifiedControls=len({i[:3] for i in expected} & {i[:3] for i in found}),
                exactControls=len({i[:3] for i in expected}-{i[:3] for i in expected ^ found}),
                byFamily={k:[correct[k],totals[k]] for k in sorted(totals)},
                missing=sorted(expected-found),extra=sorted(found-expected),
                passes=100*len(hits)>=95*len(expected))


INVENTORIES = {
    'sealed': ('1c16f357b9464b8ac58539f3160344c56bd0f7bb89760710a3df5e671bbe0076',
               {'tidebook':85,'kilnfolio':93}),
    'final': ('a0d41dfa17cba7ed5b39e656993bbac71c2c971f18edde3a0f468e1882a2e609',
              {'harbor':101,'loom':114}),
    'context': ('b8b59b7fb133289d7782e56c73cbadd2a4f686da7f8af18bba3b64308dd84c25',
                {'dock':90,'loom':89}),
}


def assess(name='sealed'):
    digest,counts=INVENTORIES[name]
    data=Path(__file__).with_name('preference_multi'+name+'.json').read_bytes().replace(b'\r\n',b'\n')
    if sha256(data).hexdigest()!=digest:
        raise ValueError('Inventory changed')
    cases=json.loads(data)
    results={app:score([c for c in cases if c[0].startswith(app+'-')]) for app in counts}
    results['all']=score(cases)
    if (any(results[k]['total']!=v for k,v in counts.items())
            or results['all']['total']!=sum(counts.values())):
        raise ValueError('Missing inventory')
    return results


if __name__=='__main__':
    results={name:assess(name) for name in INVENTORIES}
    print(json.dumps(results,indent=2))
    sys.exit(0 if all(r['all']['passes'] for r in results.values()) else 1)
