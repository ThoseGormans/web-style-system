"""Run python -B tests/v113_performance.py in a checkout with c626795.

Compare local inventory, impact and approval validation in one warm process.
No browser, hook, rendering or end-to-end timing is implied.
"""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import platform
import shutil
from statistics import median
import subprocess
import sys
import tempfile
from time import perf_counter_ns

ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=Path('skills/web-style-system/scripts')
BASE='c626795e7127b6262cced5a7bbf45ed6ee134041'
sys.path.insert(0,str(ROOT/SCRIPTS))
import verify_state as current


def baseline(folder):
    def read(name):
        return subprocess.check_output(['git','--no-replace-objects','show',
                                        BASE+':'+(SCRIPTS/name).as_posix()],cwd=ROOT,timeout=20)
    # Only the inventory module differs between the two measurements.
    current.require(read('worksheet_io.py').replace(b'\r\n',b'\n') ==
                    (ROOT/SCRIPTS/'worksheet_io.py').read_bytes().replace(b'\r\n',b'\n'),
                    'Shared file IO differs from the control.')
    code=read('verify_state.py')
    current.require(sha256(code).hexdigest()=='37ebd3a4672990cda9d2556fc5f666f580454e0430e057335dc7bcfbf040e9dd',
                    'Wrong control module.')
    path=folder/'baseline.py'
    path.write_bytes(code)
    spec=spec_from_file_location('baseline',path)
    control=module_from_spec(spec)
    spec.loader.exec_module(control)
    return control


def fixture(root):
    example=ROOT/'examples/verify-v2'
    shutil.copytree(example/'style',root/'style')
    folder=root/'site'
    folder.mkdir()
    plan=current.read_json(example/'plan.json')
    pages=plan['pages']=[]
    for n in range(100):
        (folder/f'page{n}.html').write_text('<link rel="stylesheet" href="table.css">')
        for w in range(5):
            pages.append(dict(id=f'page{n}-{w}',file=f'site/page{n}.html',route=f'/page{n}.html',
                              rules=['TABLE-01'],context={'viewport':{'width':390+w,'height':844}}))
    (folder/'table.css').write_text(''.join(f'@import "./s{x}.css";\n' for x in range(100)))
    for n in range(100):
        (folder/f's{n}.css').write_text(f'.note{n} {{ padding: 8px; }}')
    image=root/'style/approved.png'
    image.write_bytes(b'x'*(512*1024))
    path=root/'style/approval.json'
    model=current.read_json(path)
    model['references']={'TABLE-01':[dict(context=current.context(plan,p),
        image=dict(path='style/approved.png',sha256=current.file_hash(image))) for p in pages[::5]]}
    path.write_text(json.dumps(model))
    return plan


def timed(control,action):
    versions=(control,current)
    expected=action(control)
    current.require(action(current)==expected,'Control mismatch.')
    pairs=[]
    for index in range(12):
        pair=[None,None]
        for side in ((0,1) if index%2==0 else (1,0)):
            start=perf_counter_ns()
            measured=action(versions[side])
            pair[side]=round((perf_counter_ns()-start)/1e6,6)
            current.require(measured==expected,'Result changed during measurement.')
            del measured
        pairs.append(pair)
    return dict(medianMs=[round(median(values),3) for values in zip(*pairs)],pairsMs=pairs)


def compare(folder):
    control=baseline(folder)
    root=folder/'fixture'
    plan=fixture(root)
    old=control.snapshot(root,plan)
    current.require(old==current.snapshot(root,plan),'Initial inventory mismatch.')
    (root/'site/s3.css').write_text('.note3 { padding: 9px; }')
    new=control.snapshot(root,plan)
    delta=control.impact(old,new)
    current.require(len(delta['affected'])==500 and not delta['gaps'],'Missing CSS consumers.')
    return dict(platform=platform.system(),python=platform.python_version(),baseline=BASE,
                candidate=current.file_hash(ROOT/SCRIPTS/'verify_state.py'),
                snapshot=timed(control,lambda m:m.snapshot(root,plan)),
                impact=timed(control,lambda m:m.impact(old,new)),
                standard=timed(control,lambda m:m.standard(root,plan)))


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as temp:
        print(json.dumps(compare(Path(temp).resolve()),indent=2))
