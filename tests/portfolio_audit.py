"""Independent V9 audit after portfolio_browser.py. Use only its disposable fictional roots."""
import json
import os
import sys
from pathlib import Path
from contextlib import contextmanager

from portfolio_browser import inventory, state
import portfolio
import portfolio_registry as registry


@contextmanager
def substitute(path, data):
    """Corrupt only the disposable artifact while preserving length and modification time."""
    before = path.stat()
    original = path.read_bytes()
    assert before.st_nlink==1 and before.st_size==len(data)
    try:
        path.write_bytes(data)
        os.utime(path, ns=(before.st_atime_ns,before.st_mtime_ns))
        yield
    finally:
        path.write_bytes(original)
        os.utime(path, ns=(before.st_atime_ns,before.st_mtime_ns))


def audit(folder):
    apps = state.local(folder,'apps',must_exist=True)
    store = state.local(folder,'audit')
    projects = []
    for brand in ['Harbor','Papertrail','Cedar']:
        root = state.local(apps,brand,must_exist=True)
        info = state.read_json(state.local(root,'inventory.json'))
        assert info['fictional'] is True and info['name'].split()[0]==brand
        projects.append((root,info))
    initial = inventory(apps)
    entries = [registry.register(store,root,info['name'],info['platforms']) for root,info in projects]
    report = portfolio.refresh(store)
    assert all(a['status']=='current' for a in report['apps'])
    assert [a['policy'] for a in report['apps']]==['automatic','preview','verify']
    assert [a['coverage'][0]['counts']['Match'] for a in report['apps']]==[3,0,3]
    assert [a['coverage'][0]['counts']['Adjust'] for a in report['apps']]==[0,3,0]
    assert report['totals']==dict(fresh=9,required=None,defects=1,decisions=0)
    assert len(report['apps'][2]['coverage'])==1
    assert [a['coverage'][1]['status'] for a in report['apps'][:2]]==['never-verified']*2
    assert report['apps'][0]['repairs']['verified']==1
    assert report['apps'][1]['repairs']['attempted']==0
    before = inventory(store)
    for i in (0,1,2,1,0):
        target = entries[i]
        assert portfolio.current(store,target)['runId']==report['apps'][i]['receipt']
        assert portfolio.snapshot(store,target['id'])['apps']==[report['apps'][i]]
    assert before==inventory(store) and initial==inventory(apps)
    for i, (root,_) in enumerate(projects):
        row = report['apps'][i]
        home = state.local(root,state.PRIVATE)
        ledger = state.local(home,'runs/'+row['receipt']+'/page-verification.json')
        run = json.loads(ledger.read_bytes())
        assert run['runId']==row['receipt']
        assert run['candidate']['revision']==row['source']
        assert run['summary']['counts']['Adjust']==row['coverage'][0]['counts']['Adjust']
        assert run['checks'] and run['fictional'] is True
        picture = state.local(ledger.parent,'orders-0.png',must_exist=True)
        with substitute(picture,bytes(picture.stat().st_size)):
            changed = portfolio.validate(store)
            assert changed['apps'][i]['status']=='stale' and changed['apps'][i]['fresh']==0
            assert changed['totals']['fresh']==6
            assert sum(a['status']=='current' for a in changed['apps'])==2
    assert initial==inventory(apps)
    assert len(registry.entries(store))==3
    print(json.dumps(dict(applications=3,opens=5,tamperDetected=3,unchanged=len(initial),
                          totals=report['totals'])))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required.')
    audit(Path(sys.argv[1]).absolute())
