"""Time the optional portfolio layer only. No client, network or genuine approvals."""
import json
import os
from pathlib import Path
import platform
import runpy
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'skills/web-style-system/scripts'
sys.path.insert(0, str(SCRIPTS))
import portfolio


def emit(**fields):
    print(json.dumps(fields, allow_nan=False), flush=True)


def prepare(folder, size):
    folder.mkdir()
    store = folder / 'store'
    fixture = runpy.run_path(str(ROOT/'examples/verify-v9/prepare.py'))['prepare']
    expected = []
    for i in range(size):
        batch = folder/str(i//3)
        if i%3 == 0:
            fixture(batch)
        app = batch/('Harbor','Papertrail','Cedar')[i%3]
        meta = json.loads((app/'inventory.json').read_bytes())
        entry = portfolio.registry.register(store, app, meta['name']+' '+str(i), meta['platforms'])
        expected.append(entry['id'])
    data = portfolio.refresh(store)
    assert len(set(expected)) == size
    assert [a['id'] for a in data['apps']] == expected
    assert all(a['status']=='never-verified' for a in data['apps'])
    emit(size=size, summaryBytes=(store/portfolio.SUMMARY).stat().st_size, primaryReceipts=0)
    return store, expected


def timed(store, ids, action, cold):
    if action=='refresh':
        # Deliberately damage only the temporary derived snapshot before the timed recovery.
        (store/portfolio.SUMMARY).write_bytes(b'{"interrupted":')
    start = time.perf_counter_ns()
    if cold:
        result = subprocess.run([sys.executable,'-B',str(SCRIPTS/'portfolio.py'),str(store),action],
                                capture_output=True, check=True)
        raw = result.stdout
    else:
        operation = {'lookup':portfolio.snapshot,'validate':portfolio.validate,'dashboard':portfolio.dashboard,'refresh':portfolio.refresh}
        raw = json.dumps(operation[action](store), allow_nan=False)
    elapsed = (time.perf_counter_ns()-start)/1e6
    data = json.loads(raw)
    if action=='dashboard':
        html=(store/'portfolio.html').read_text(encoding='utf8')
        assert data['mode']=='snapshot' and all(identity in html for identity in ids)
    else:
        assert [a['id'] for a in data['apps']] == ids
        assert all(a['status']=='never-verified' and a['fresh']==0 for a in data['apps'])
        assert data['mode']==('snapshot' if action=='lookup' else 'validated')
    if action=='refresh':
        assert portfolio.snapshot(store)['apps']==data['apps']
    return round(elapsed,3)


def main():
    assert __debug__
    emit(python=platform.python_version(),os=platform.system(),release=platform.release(),logicalCPUs=os.cpu_count())
    with tempfile.TemporaryDirectory() as directory:
        stores = {n:prepare(Path(directory).resolve()/str(n),n) for n in (10,50)}
        for action in ('lookup','dashboard','validate','refresh'):
            for size, fixture in stores.items():
                samples = {True:[],False:[]}
                for pair in range(5):
                    for cold in ((True,False) if pair%2==0 else (False,True)):
                        try:
                            ms=timed(*fixture,action,cold)
                        except Exception as error:
                            emit(action=action,size=size,cold=cold,pair=pair,error=type(error).__name__)
                            continue
                        samples[cold].append(ms)
                        emit(action=action,size=size,cold=cold,pair=pair,ms=ms)
                for cold, values in samples.items():
                    emit(action=action,size=size,cold=cold,failed=5-len(values),
                         median=statistics.median(values) if values else None,
                         bounds=[min(values),max(values)] if values else None)


if __name__=='__main__':
    main()
