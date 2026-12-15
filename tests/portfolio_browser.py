"""Disposable Chromium 151 integration. Simulated hook calls only. No native delivery credit."""
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import sys
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT/'skills/web-style-system/scripts'
sys.path[:0] = [str(ROOT/'examples/verify-v9'),str(SCRIPTS)]
import prepare
import serve
import verify
import verify_state as state
import correction_transaction


def inventory(root):
    return {p.relative_to(root).as_posix():[state.file_hash(p),p.stat().st_mtime_ns]
            for p in root.rglob('*') if p.is_file()}


@contextmanager
def serving(demo):
    with demo.server() as http:
        worker = Thread(target=http.serve_forever,daemon=True)
        worker.start()
        try:
            yield
        finally:
            http.shutdown()
            worker.join()


def cli(root,script,*args):
    completed = subprocess.run([sys.executable,'-B',str(SCRIPTS/script),*args],
                               cwd=root,capture_output=True,text=True,timeout=240)
    if completed.returncode:
        raise RuntimeError((script,completed.returncode,completed.stdout[:220]))
    return json.loads(completed.stdout)


def log(root, phase, data):
    print(json.dumps(dict(project=root.name,phase=phase,data=data)),flush=True)


def baseline(root,mode,driver):
    demo = serve.fixture(root)
    settings = ('--host','manual','--origin','http://127.0.0.1:8124','--driver',driver,'--plan')
    cli(root,'verify.py','setup',*settings,'plan.json')
    with serving(demo):
        plan = demo.reference()
        cli(root,'verify.py','setup',*settings,plan)
        cli(root,'governance_decisions.py','enable')
        if mode!='verify':
            policy = cli(root,'correct.py',mode,'--file','site/header.css','--rule','TABLE-01')
            assert policy['mode']==mode
        assert cli(root,'verify.py','doctor')['watcher']=='inactive'
        home = root/state.PRIVATE
        config = state.load(home/'config.json')
        refs = verify.snapshot(root,config)[2]['references']['TABLE-01']
        assert len(refs)==3 and all(r['engineVersion']=='151.0.7922.34' for r in refs)
        with state.lock(home):
            result = verify.run(root,home,config,'manual',full=True)
        log(root,'baseline',result)
        assert result['counts']==dict(Match=3,Adjust=0,Unverified=1)


def simulate(root,mode):
    header = root/'site/header.css'
    clean = header.read_bytes()
    fault = clean.replace(b'16px',b'14px')
    assert clean!=fault
    home = root/state.PRIVATE
    config = state.load(home/'config.json')
    prior = set((home/'results').glob('*.json'))
    turn = state.digest(['simulated',root.name])
    with serving(serve.fixture(root)):
        header.write_bytes(fault)
        with state.lock(home):
            assert verify.run(root,home,config,'PostToolUse',turn=turn,observe=True)['pending']
        with state.lock(home):
            result = verify.run(root,home,config,'Stop',turn=turn)
    log(root,'simulated',result)
    assert len(set((home/'results').glob('*.json'))-prior)==1
    assert result['observedBy']=='PostToolUse' and result['trigger']=='Stop'
    assert set(result['affected'])=={'orders','shipments','returns'}
    assert header.read_bytes()==(clean if mode=='automatic' else fault)
    assert result['counts']['Match' if mode=='automatic' else 'Adjust']==3
    events = correction_transaction.history(home)
    assert events
    log(root,'correction',[e['status'] for e in events])


def exercise(folder,driver):
    if not __debug__ or folder.exists() or folder.resolve()!=folder:
        raise ValueError('Use a fresh disposable directory and enable assertions.')
    state.endpoint(driver)
    prepare.prepare(folder)
    for name,*_,mode in prepare.CASES:
        baseline(folder/name,mode,driver)
    for name,*_,mode in prepare.CASES[:2]:
        others = [folder/other[0] for other in prepare.CASES if other[0]!=name]
        before = [inventory(p) for p in others]
        simulate(folder/name,mode)
        assert before==[inventory(p) for p in others]
        log(folder/name,'unchanged',[dict(name=p.name,count=len(data),digest=state.digest(data))
                                      for p,data in zip(others,before)])


if __name__=='__main__':
    exercise(Path(sys.argv[1]).absolute(),sys.argv[2])
