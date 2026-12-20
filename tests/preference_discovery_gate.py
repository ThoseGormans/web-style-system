"""Independent acceptance gate. Run separately from unit regressions. Never pool inventories."""
from collections import Counter
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from preference_discovery import inventory
from preference_garden_test import GARDEN, THEATER, Garden


def evaluate(cases):
    ids=set()
    mismatches=[]
    totals=Counter()
    correct=Counter()
    for key,family,tag,source in cases:
        if key in ids:
            raise ValueError('Duplicate opportunity')
        ids.add(key)
        totals[family]+=1
        rows=inventory(source)
        if [(r['family'],r['tag']) for r in rows]==[(family,tag)]:
            correct[family]+=1
        else:
            reason='missing' if not rows else 'multiple' if len(rows)>1 else 'classification'
            mismatches.append(dict(id=key,reason=reason,expected=family,actual=[r['family'] for r in rows]))
    if set(totals)!={f'{n:02}' for n in range(1,15)}:
        raise ValueError('Incomplete family inventory')
    return dict(total=len(ids),correct=sum(correct.values()),byFamily={
        k:[correct[k],totals[k]] for k in sorted(totals)},differences=mismatches,
        meetsThreshold=100*sum(correct.values())>=95*len(ids))


if __name__=='__main__':
    results={name:evaluate(Garden().frozen('preference_'+name+'.json',digest))
             for name,digest in [('garden',GARDEN),('theater',THEATER)]}
    print(json.dumps(results,indent=2))
    sys.exit(0 if all(row['meetsThreshold'] for row in results.values()) else 1)
