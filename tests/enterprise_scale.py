"""Matched V9/V10 local CLI and loaded-module trials on disposable fictional stores."""
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path('skills/web-style-system/scripts')
ACTIONS = {'snapshot':'lookup','lookup':'validate','refresh':'refresh','dashboard':'dashboard'}


def worker(root, store, modern):
    sys.path.insert(0,str(root/SCRIPT))
    import portfolio
    if modern:
        import enterprise as api
    else:
        api = portfolio
    print('ready',flush=True)
    for line in sys.stdin:
        action,cold,ids = json.loads(line)
        args = []
        preview = None
        if action=='export':
            from enterprise_authority import fixture
            owner = fixture('owner','Scale')
            preview = api.export(store,ids,owner)
            args = ['--fictional-owner','Scale',*[arg for i in ids for arg in ('--app',i)]]
        cmd = action if modern else ACTIONS[action]
        start = time.perf_counter_ns()
        if cold:
            raw = subprocess.run([sys.executable,'-B',api.__file__,store,cmd,*args],capture_output=True,
                                input=json.dumps(preview).encode() if preview else None,check=True,timeout=120).stdout
        else:
            if action=='export':
                value = api.export(store,ids,owner,reviewed=preview)
            else:
                name = 'snapshot' if not modern and cmd=='lookup' else cmd
                value = getattr(api,name)(store)
            raw = json.dumps(value,allow_nan=False)
        elapsed = (time.perf_counter_ns()-start)/1e6
        data = json.loads(raw)
        if action=='dashboard':
            html = (store/('enterprise.html' if modern else 'portfolio.html')).read_text(encoding='utf8')
            assert all(i in html for i in ids)
        elif action=='export':
            import enterprise_export
            assert len(preview['included']['applications'])==len(ids)
            enterprise_export.validate((store/data).read_bytes(),preview['included'])
        else:
            assert [a['id'] for a in data['apps']]==ids
            if modern:
                assert all(a['outcome']=='Incomplete' for a in data['apps'])
            else:
                assert all(a['status']=='never-verified' for a in data['apps'])
        print(round(elapsed,3),flush=True)


def configure(store, ids):
    import enterprise as api
    from enterprise_authority import fixture
    ep=api.policy
    assert ep.FILE!=api.SNAPSHOT
    ep.enable(store,fictional=True)
    draft=dict(id='labels',version='v1',rule='TABLE-01',pages=['orders'],platform='web',
               mandatory=True,severity='high',role='maintainer',purpose='Readable labels',
               remedy='Restore size',effective='2020-01-01T00:00:00Z',review='2099-01-01T00:00:00Z',
               expected={'font-size':'16px'},invited=ids,reason='Initial',dependencies=[],evidence=['receipt'])
    ref=dict(policy='labels',version='v1')
    for action,payload,role in [('draft',draft,'author'),('review',ref,'reviewer'),('approve',ref,'owner'),
                                *(('adopt',dict(ref,app=i),'owner') for i in ids)]:
        check=ep.preview(store,action,payload)
        ep.record(store,action,payload,check['reviewed'],fixture(role,role))
    api.refresh(store)
    print(json.dumps(dict(events=3+len(ids),enterpriseBytes=(store/api.SNAPSHOT).stat().st_size)),flush=True)


def run(v9,n,folder,pairs,lookup_only):
    from portfolio_scale import prepare
    store,ids=prepare(folder,n)
    configure(store,ids)
    workers=[]
    try:
        for modern,root in enumerate((v9,ROOT)):
            p=subprocess.Popen([sys.executable,'-B',__file__,'worker',root,store,str(modern)],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
            workers.append(p)
            assert p.stdout.readline().strip()=='ready'
        actions=('snapshot','lookup') if lookup_only else (*ACTIONS,'export')
        for action in actions:
            for cold in (True,False):
                samples=[[],[]]
                for index in range(pairs):
                    for i in (index%2,1-index%2):
                        if action=='export' and i==0:
                            continue
                        p=workers[i]
                        print(json.dumps([action,cold,ids]),file=p.stdin,flush=True)
                        ms=p.stdout.readline().strip()
                        if not ms:
                            raise RuntimeError((action,cold,index,i,'worker failed'))
                        samples[i].append(float(ms))
                for i,values in enumerate(samples):
                    if values:
                        print(json.dumps(dict(action=action,n=n,cold=cold,version=i+9,
                                              median=statistics.median(values),samples=values)),flush=True)
    finally:
        for p in workers:
            p.stdin.close()
            p.wait()


if __name__=='__main__':
    assert __debug__
    if sys.argv[1]=='worker':
        worker(Path(sys.argv[2]),Path(sys.argv[3]),int(sys.argv[4]))
    else:
        print(json.dumps(dict(python=platform.python_version(),system=platform.platform())),flush=True)
        with tempfile.TemporaryDirectory() as d:
            for size in (1,10,50):
                run(Path(sys.argv[1]).resolve(),size,Path(d).resolve()/str(size),6,'--lookup-only' in sys.argv[2:])
