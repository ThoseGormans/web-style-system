"""Matched local V10 and V11 lookup. No trust, network or live browser calls."""
import hashlib
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import time

import enterprise_scale as scale

BASE = '45f7700f87cd95efbf485d4d0fed42f101bd63ba'
MODES = ('control','disabled','enabled')


def emit(**data):
    print(json.dumps(data,allow_nan=False),flush=True)


def inventory(folder):
    return {p:(hashlib.sha256(p.read_bytes()).digest(),p.stat().st_mtime_ns)
            for p in folder.rglob('*') if p.is_file()}


def worker(root,folder,n,mode,populated):
    # Import workload modules only after selecting this worker's code tree.
    sys.path.insert(0,str(root/scale.SCRIPT))
    import enterprise
    sys.path.insert(0,str(root/'tests'))
    # portfolio_scale inserts its own tree. Keep the selected installation first
    # before importing any additional runtime module, including lazy imports.
    import portfolio_scale
    assert portfolio_scale.ROOT==root
    sys.path.insert(0,str(root/scale.SCRIPT))
    import verify_state
    import verify_hooks

    store,ids=portfolio_scale.prepare(folder,n)
    apps=[Path(e['root']) for e in enterprise.registry.entries(store)]
    input_hashes=[]
    for i,app in enumerate(apps):
        home=app/verify_state.PRIVATE
        input_hashes.append(verify_state.snapshot(app,verify_state.read_plan(app,'plan.json'))['files'])

        def cli(*args,code=0):
            result=subprocess.run([sys.executable,'-B',root/scale.SCRIPT/'verify.py',*args,
                                   '--project',app],capture_output=True,timeout=120)
            assert result.returncode==code,(mode,i,result.returncode,result.stderr[-120:],result.stdout[-160:])
            return json.loads(result.stdout)

        if populated:
            cli('setup','--plan','plan.json','--host','manual')
        if mode!='control':
            import preference_store as prefs
            from preference_store_test import PROOF, rule
            verify_state.storage(app)
            choice=dict(rule(),task='secondary details')
            proposed=prefs.preview(home,[choice],evidence=dict(PROOF,name=app.name))
            prefs.record(home,proposed,proposed['reviewed'])
            if mode=='disabled':
                off=prefs.preview(home,[],action='disable')
                prefs.record(home,off,off['reviewed'])
            assert bool(prefs.identity(home))==(mode=='enabled')
        if populated:
            for _ in range(2 if i<2 else 1):
                result=cli('run','--full',code=2)
                assert result['counts']['Unverified'] and bool(result.get('preferenceReview'))==(mode=='enabled')
            assert len(list((home/'results').glob('*.json')))==(2 if i<2 else 1)

    scale.configure(store,ids)
    before=inventory(folder)
    assert Path(verify_hooks.__file__).resolve().parent==root/scale.SCRIPT
    fingerprint=verify_hooks.fingerprint()
    emit(ready=mode,inputs=verify_state.digest(input_hashes),fingerprint=fingerprint)
    status='current' if populated else 'never-verified'
    for line in sys.stdin:
        action,cold=json.loads(line)
        start=time.perf_counter_ns()
        if cold:
            raw=subprocess.run([sys.executable,'-B',enterprise.__file__,store,action],
                               capture_output=True,check=True,timeout=120).stdout
        else:
            raw=json.dumps(getattr(enterprise,action)(store),allow_nan=False)
        elapsed=(time.perf_counter_ns()-start)/1e6
        data=json.loads(raw)
        assert [a['id'] for a in data['apps']]==ids
        assert all(a['outcome']=='Incomplete' and a['status']==status for a in data['apps']), (
            mode,action,[(a['outcome'],a['status']) for a in data['apps']][:3])
        emit(ms=round(elapsed,3))
    assert fingerprint==verify_hooks.fingerprint(),'Verifier changed, discard no evidence and mark batch inconclusive'
    for module in sys.modules.copy().values():
        file=getattr(module,'__file__',None)
        if file and Path(file).parent.parts[-3:]==scale.SCRIPT.parts:
            assert Path(file).resolve().parent==root/scale.SCRIPT, file
    assert before==inventory(folder),'Read changed fixture'


def cohort(base,n,folder,populated):
    workers=[]
    inputs=set()
    try:
        for mode in MODES:
            path=base if mode=='control' else scale.ROOT
            p=subprocess.Popen([sys.executable,'-B',__file__,'worker',path,folder/mode,str(n),mode,str(int(populated))],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
            workers.append(p)
            for line in p.stdout:
                row=json.loads(line)
                if row.get('ready')==mode:
                    inputs.add(row['inputs'])
                    emit(n=n,receipts=5 if populated else 0,**row)
                    break
            else:
                raise RuntimeError('Cannot establish equivalent workload')
        assert len(inputs)==1
        for action in ('snapshot','lookup'):
            for cold in (True,False):
                for target in (1,2):
                    samples=[[],[]]
                    for pair in range(6):
                        for slot in (pair%2,1-pair%2):
                            p=workers[target if slot else 0]
                            print(json.dumps([action,cold]),file=p.stdin,flush=True)
                            ms=json.loads(p.stdout.readline())['ms']
                            samples[slot].append(ms)
                            emit(pair=pair,slot=slot,ms=ms,action=action,n=n,cold=cold,mode=MODES[target])
                    medians=list(map(statistics.median,samples))
                    emit(n=n,mode=MODES[target],action=action,cold=cold,median=medians,
                         receipts=5 if populated else 0,samples=samples,
                         overhead=100*(medians[1]/medians[0]-1))
    finally:
        for p in workers:
            p.stdin.close()
        statuses=[p.wait() for p in workers]
        if any(statuses):
            raise RuntimeError('Worker failure. Inconclusive group.')
    emit(complete=n,populated=populated)


if __name__=='__main__':
    assert __debug__
    if sys.argv[1]=='worker':
        worker(Path(sys.argv[2]),Path(sys.argv[3]),int(sys.argv[4]),sys.argv[5],bool(int(sys.argv[6])))
    else:
        emit(base=BASE,python=platform.python_version(),platform=platform.platform())
        for n in map(int,sys.argv[2:] or [1,10,50,3]):
            with tempfile.TemporaryDirectory() as folder:
                cohort(Path(sys.argv[1]).resolve(),n,Path(folder).resolve(),n==3)
