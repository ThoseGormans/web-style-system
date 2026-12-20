"""Supplemental V8/V9 paired workload with disposable Harbor fixtures.

Run from a trusted source checkout with the existing Python environment:
  python -B tools/benchmark_portfolio.py NEW_PRIVATE_FOLDER --driver http://127.0.0.1:PORT
Use a dedicated, isolated local Chromium 151 driver and an unused loopback
build port 8124. The operator retains responsibility for driver lifecycle
and checking the driver log. No account, hook trust or watcher. Simulated
PostToolUse and Stop calls cannot establish native delivery or token savings.
Keep all generated applications, logs and timing files private.
"""
import argparse
from contextlib import nullcontext
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from io import BytesIO
import json
import multiprocessing
import os
from pathlib import Path
import platform
import re
import runpy
from statistics import median
import subprocess
import sys
import time
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = 'bbecac0ae466e2e777f80ce901cf77687c7c3c2a'
PACKAGE = Path('skills/web-style-system')
ARMS = ('V8','V9')


def record(folder, **event):
    line = json.dumps(event)
    print(line,flush=True)
    with (folder/'events.jsonl').open('a',encoding='utf8') as log:
        log.write(line+'\n')


def hashes(path):
    return {p.relative_to(path).as_posix():sha256(p.read_bytes()).hexdigest()
            for p in path.rglob('*') if p.is_file()}


def copy_inputs(folder):
    # Use only local committed V8 bytes. Copy trusted V9 package sources once.
    data = subprocess.check_output(['git','-C',ROOT,'archive','--format=zip',BASE,
                                    'examples/verify-v2',PACKAGE.as_posix()])
    for arm in ARMS:
        dest = folder/arm
        with ZipFile(BytesIO(data)) as archive:
            assert all((dest/name).resolve().is_relative_to(dest) for name in archive.namelist())
            members = [name for name in archive.namelist() if arm=='V8' or name.startswith('examples/')]
            archive.extractall(dest, members=members)
        sources = ['examples/verify-v9/prepare.py','examples/verify-v9/serve.py','tests/portfolio_browser.py']
        if arm=='V9':
            sources += [p.relative_to(ROOT) for p in (ROOT/PACKAGE).rglob('*')
                        if p.is_file() and '__pycache__' not in p.parts]
        for name in sources:
            src = ROOT/name
            assert src.resolve(strict=True)==src
            dst = dest/name
            dst.parent.mkdir(parents=True,exist_ok=True)
            dst.write_bytes(src.read_bytes())
        (folder/(arm+'.json')).write_text(json.dumps(hashes(dest)),encoding='utf8')


def edit_fixture(dest, root, cycle, pins):
    """Allow only the fixed Orders attribute toggle and the demo's numeric CSS edit."""
    spec = spec_from_file_location('training',dest/'examples/verify-v2/demo.py')
    demo = module_from_spec(spec)
    spec.loader.exec_module(demo)
    demo.ROOT = root
    files = {key:(root/key).read_bytes() for key in demo.FILES}
    page = files['site/orders.html']
    initial = page.replace(b' data-demo="one"',b'')
    changed = initial.replace(b'<h1>',b'<h1 data-demo="one">')
    assert initial!=changed and page==(changed if cycle%2 else initial)

    def pin(html):
        digest = sha256()
        for key in demo.FILES:
            data = html if key=='site/orders.html' else files[key]
            digest.update(key.encode()+b'\0'+data.replace(b'\r\n',b'\n'))
        return digest.hexdigest()

    assert pin(initial)==pins['Harbor']
    updated = initial if cycle%2 else changed
    demo.FROZEN = pin(updated)
    return demo,updated


def child(folder,driver,arm,cycle):
    dest = folder/arm
    sys.path.insert(0,str(dest/'tests'))
    import portfolio_browser as p
    apps = dest/'apps'
    root = apps/'Harbor'
    store = dest/'registry'
    home = root/p.state.PRIVATE
    if arm=='V9':
        import portfolio
        import portfolio_registry as reg
    if cycle<0:
        p.prepare.prepare(apps)
        p.baseline(root,'automatic',driver)
        if arm=='V9':
            reg.register(store,root,'Harbor',['web','ios'])
        refs = p.verify.snapshot(root,p.state.load(home/'config.json'))[2]['references']['TABLE-01']
        record(folder,case='setup',arm=arm,refs=[x['image']['sha256'] for x in refs],source=hashes(root/'site'))
        return

    if arm=='V9':
        app = reg.entries(store)[0]['id']
        lookup = [p.SCRIPTS/'portfolio.py',store,'open',app]

        def warm():
            return portfolio.current(store,reg.resolve(store,app))
    else:
        lookup = [p.SCRIPTS/'local-result.py']
        reader = runpy.run_path(str(lookup[0]))['current_result']

        def warm():
            return reader(root,home)

    def measure(kind,func,*args):
        event = dict(arm=arm,cycle=cycle,case=kind,history=len(list((home/'results').glob('*.json'))),
                     status='failed')
        start = time.perf_counter()
        try:
            result = func(*args)
            event.update(status='ok',run=result['runId'],counts=result['counts'])
            return result
        finally:
            event['ms'] = round((time.perf_counter()-start)*1000,3)
            record(folder,**event)

    page = root/'site/orders.html'
    header = root/'site/header.css'
    original = header.read_bytes()
    assert original==(root/'style/standard.css').read_bytes()
    demo,updated = edit_fixture(dest,root,cycle,p.serve.PINS)

    def edit(name,path,data,count):
        turn = p.state.digest([cycle,name])
        cfg = p.state.load(home/'config.json')
        with reg.bound(store,app) if arm=='V9' else nullcontext() as entry:
            if arm=='V9':
                reg.recheck(store,entry)
            path.write_bytes(data)
            with p.state.lock(home):
                assert p.verify.run(root,home,cfg,'PostToolUse',turn=turn,observe=True)['pending']
            with p.state.lock(home):
                result = p.verify.run(root,home,cfg,'Stop',turn=turn)
            if arm=='V9':
                reg.recheck(store,entry)
        assert result['counts']==dict(Match=count,Adjust=0,Unverified=0)
        assert header.read_bytes()==original and page.read_bytes()==updated
        return result

    with p.serving(demo):
        measure('single',edit,'single',page,updated,1)
        reviewed = measure('shared',edit,'shared',header,original.replace(b'16px',b'14px'),3)

    def cold():
        cli = subprocess.run([sys.executable,'-B',*lookup],cwd=root,capture_output=True,text=True,timeout=120)
        assert cli.returncode==0
        parsed = json.loads(cli.stdout)
        return parsed['result'] if arm=='V9' else parsed

    before = p.inventory(root)
    for case,func in [('cold',cold),('prime',warm),('warm',warm)]:
        observed = measure(case,func)
        assert observed['runId']==reviewed['runId'] and observed['counts']==reviewed['counts']
    assert before==p.inventory(root)


def summarize(events):
    results = {}
    for case in ('single','shared','cold','warm'):
        stats = {}
        for arm in ARMS:
            values = [r['ms'] for r in events if r['case']==case and r['arm']==arm and r['status']=='ok']
            assert len(values)==6
            stats[arm] = dict(n=len(values),minMs=min(values),medianMs=median(values),maxMs=max(values))
        stats['overheadPercent'] = 100*(stats['V9']['medianMs']/stats['V8']['medianMs']-1)
        results[case] = stats
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--driver',required=True)
    args = parser.parse_args()
    folder = args.folder.absolute()
    match = re.fullmatch(r'http://127\.0\.0\.1:([1-9]\d{0,4})',args.driver)
    if not match or int(match[1])>65535 or int(match[1])==8124:
        parser.error('Provide a dedicated loopback driver endpoint.')
    if (not __debug__ or not sys.dont_write_bytecode or folder.as_posix().startswith('//')
            or folder.resolve()!=folder or folder.is_relative_to(ROOT)):
        parser.error('Run with -B, assertions enabled and a fresh private directory outside the repository.')
    folder.mkdir(mode=0o700)
    os.environ['WSS_CHROMIUM_SESSIONS']='3'
    copy_inputs(folder)
    record(folder,case='host',cpu=os.cpu_count(),platform=platform.platform(),
           python=platform.python_version(),sessions=3)

    def events():
        return [json.loads(line) for line in (folder/'events.jsonl').read_text(encoding='utf8').splitlines()]

    for cycle in range(-1,6):
        for arm in (ARMS if cycle<=0 or cycle%2==0 else reversed(ARMS)):
            process = multiprocessing.get_context('spawn').Process(target=child,args=(folder,args.driver,arm,cycle))
            process.start()
            process.join()
            if process.exitcode:
                record(folder,case='aborted',arm=arm,cycle=cycle,exit=process.exitcode)
                raise SystemExit('Retain the failed evidence. Investigate before a fresh run.')
        if cycle==-1:
            a,b = [r for r in events() if r['case']=='setup']
            assert a['source']==b['source'] and a['refs']==b['refs']
    summary = summarize(events())
    (folder/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    print(json.dumps(summary))


if __name__=='__main__':
    main()
