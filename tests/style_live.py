"""Run V11.2 against a dedicated local ChromeDriver. Use only generated fictional pages.

Set WSS_CHROMIUM_BINARY to the installed Chrome or Chromium executable.
Run python -B tests/style_live.py http://127.0.0.1:9515 --output trial.json
Use --comparisons with a new folder to keep 12 labeled PNGs.
The optional new JSON file contains counters, version and comparison hashes.
The temporary project expires.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from verify_state_test import ROOT, SCRIPTS, vs
import style_render
import styles
import verify_buttons
from verify_state import require

SIZES=((320,710),(768,1024),(1280,800))
PAGES={'orders':'Send order','returns':'Save return'}
CLEAN=b""":root{--action:#154b78}
body{margin:16px;background:white;color:#152334;font-family:sans-serif}
h1{font-size:22px;margin:18px 0}
button{display:inline-grid;box-sizing:border-box;align-items:center;justify-content:center;
padding:12px 18px;min-height:48px;border:1px solid #154b78;border-radius:6px;
background:white;color:#154b78;font:16px/1.375 sans-serif}
.primary{background-color:var(--action);color:white}
"""
ORIGINAL=CLEAN.replace(b'color:white',b'color:white;color:white')
UPDATED=CLEAN.replace(b'--action:#154b78',b'--action:#7b2155')
PAGE="""<!doctype html><html lang="en" data-wss-state="default" data-wss-theme="light"
data-wss-role="guest" data-wss-fixture="training"><head><meta charset="utf-8">
<link rel="stylesheet" href="actions.css"></head><body><h1>{title}</h1>
<button type="button" id="primary" class="primary">{label}</button>
<button type="button" id="cancel">Cancel</button></body></html>"""


def setup(root,driver=None,origin=None):
    require(not any(root.iterdir()),'Use a new empty fixture directory.')
    require(bool(driver)==bool(origin),'Supply both loopback endpoints.')
    connection=['--driver',vs.endpoint(driver),'--origin',vs.endpoint(origin)] if driver else []
    for name in ('site','style'):
        (root/name).mkdir()
    (root/'site/actions.css').write_bytes(ORIGINAL)
    standard=root/'style/standard.css'
    standard.write_bytes(CLEAN)
    template=ROOT/'examples/verify-v2'
    model=vs.read_json(template/'style/approval.json')
    rule=dict(id='ACTION-01',expected={'min-height':'48px'},rule=dict(selector='#primary',buttonGeometry={}))
    model['style'].update(rules=[rule],version='fixture-11.2',cssSha256=vs.file_hash(standard))
    model['style']['approval']['scope']='Minimum target height in the fictional migration trial'
    approval=root/'style/approval.json'
    approval.write_text(json.dumps(model))
    plan=vs.read_json(template/'plan.json')
    plan['standard']['sha256']=vs.file_hash(approval)
    plan['styleAuthority']={'entry':'site/actions.css'}
    plan['pages']=[]
    targets={}
    for page,label in PAGES.items():
        name=f'site/{page}.html'
        (root/name).write_text(PAGE.format(title=page.title(),label=label))
        for width,height in SIZES:
            key=f'{page}-{width}'
            plan['pages'].append(dict(id=key,file=name,route=f'/{page}.html',rules=[rule['id']],
                styleButtons=['#primary','#cancel'],context={'viewport':dict(width=width,height=height)}))
            targets[key]={'e2':{'background-color':'rgb(123, 33, 85)'}}
    (root/'targets.json').write_text(json.dumps(targets))
    (root/'plan.json').write_text(json.dumps(plan))
    subprocess.run([sys.executable,'-B',SCRIPTS/'verify.py','setup','--plan','plan.json',
                    '--host','manual','--project',str(root),*connection],
                   cwd=root,check=True,stdout=subprocess.DEVNULL)
    return plan


def protected(root):
    return {name:vs.file_hash(root/name) for name in (
        'style/approval.json','style/standard.css','plan.json','targets.json','site/orders.html','site/returns.html')}


def command(root,*args):
    return styles.run(styles.parse([*args,'--project',str(root)]))


def bind(root):
    scan=command(root,'scan')
    require(not scan['bound'] and not scan['gaps'] and scan['review'] and scan['pages']==6
            and scan['metrics']['duplicates']==1 and scan['metrics']['candidates']==1,'Unexpected discovery.')
    command(root,'bind','--owner','fixture','--reviewed',scan['review'])
    return set(command(root,'explain','--name=--action')['pages'])


def check(home,preview,result,ids,shared):
    require(result['passed'] and result['status']=='verified','Migration did not pass.')
    proof=result['verification']
    metrics=proof['metrics']
    require(proof['passed'] and proof['status']=='Match' and not proof['findings']
            and len(proof['artifacts'])==len(ids)==6 and {a['case'] for a in proof['artifacts']}==ids
            and all(metrics[k]==6 for k in ('affectedPages','pagesCaptured','pagesVerified'))
            and all(metrics[k]==0 for k in ('unexpectedPixels','layoutShifts','functionalRegressions',
                                           'accessibilityRegressions','unverifiedPages'))
            and metrics['equivalentPages']==(0 if shared else 6)
            and metrics['approvedDifferences']==(6 if shared else 0),'Incomplete preservation evidence.')
    folder=vs.local(home,preview['baseline'],must_exist=True)
    baseline=vs.load(folder/'baseline.json',expected_digest=proof['baseline'])
    previous={r['id']:r for r in baseline['captures']}
    reviewed=vs.local(home,proof['path'],must_exist=True)
    require(vs.load(reviewed/'report.json')==proof,'Comparison changed.')
    versions=set()
    for row in proof['artifacts']:
        old,new=previous[row['case']],row['capture']
        versions.add(new['engine'])
        require(row['baseline']==old['sha256']==vs.file_hash(vs.local(folder,old['image']))
                and vs.file_hash(vs.local(reviewed,new['image']))==new['sha256']
                and vs.file_hash(vs.local(reviewed,row['preview']))==row['sha256'],'Changed evidence image.')
        def cancel(page):
            return next(c for c in page['components'] if c['id']=='e3')
        require(cancel(old)==cancel(new) and new['dom']['items'][3]==old['dom']['items'][3],
                'Cancel changed.')
        require(len(new['flows'])==2 and len(new['access'])==6 and all(new['flows'].values())
                and all(new['access'].values()),'Missing control checks.')
        for button in new['dom']['items'][2:4]:
            require(verify_buttons.grade(button['button'],{})['status']=='Match','Button geometry changed.')
        def color(page):
            return page['dom']['items'][2]['styles']['background-color']
        require(color(old)=='rgb(21, 75, 120)' and color(new)==('rgb(123, 33, 85)' if shared else color(old))
                and (row['changed']>0 if shared else row['changed']==0),'Wrong primary appearance.')
    require(len(versions)==1,'A single browser version is required.')
    health=vs.read_json(home/'dashboard-summary.v3.json')['styleHealth']['current']
    summary=health['metrics']
    require(summary['coverage']==100 and summary['verifiedPages']==summary['capturedPages']==6
            and summary['savedBytes']==(0 if shared else len(ORIGINAL)-len(CLEAN))
            and summary['visualEquivalence']==(0 if shared else 100)
            and summary['approvedPixels']==metrics['approvedPixels'] and summary['unexpectedPixels']==0
            and any(c['id']==result['id'] and c['status']=='verified' for c in health['corrections']),
            'Dashboard totals disagree with the comparison.')
    return dict(engine=versions.pop(),metrics=metrics,cssBytes=summary['afterBytes'],
                comparisonHashes={a['case']:a['sha256'] for a in proof['artifacts']})


def save_comparisons(destination,batches):
    allowed={f'{page}-{width}' for page in PAGES for width,_ in SIZES}
    destination.mkdir(mode=0o700)
    output=destination.resolve(strict=True)
    for phase,folder,artifacts in batches:
        for row in artifacts:
            key=row['case']
            require(phase in ('consolidate','shared') and key in allowed,'Unexpected comparison case.')
            raw=vs.state_bytes(vs.local(folder,row['preview'],must_exist=True))
            require(sha256(raw).hexdigest()==row['sha256'],'Comparison changed during export.')
            with vs.local(output,f'{phase}-{key}.png').open('xb') as picture:
                picture.write(raw)


def trial(driver,comparisons=None):
    vs.endpoint(driver)
    binary=vs.chromium_binary()
    require(binary and Path(binary).is_absolute() and Path(binary).is_file(),
            'Set WSS_CHROMIUM_BINARY to an installed executable for exact mobile viewports.')
    # Verify setup requires a local origin. Each rendered case uses its own pinned server.
    with tempfile.TemporaryDirectory() as folder,style_render._serve({}) as origin:
        root=Path(folder).resolve()
        plan=setup(root,driver,origin)
        frozen=protected(root)
        ids=bind(root)
        require(ids=={p['id'] for p in plan['pages']},'Missing shared-token consumers.')
        report=dict(fictional=True,conditions=len(ids),beforeBytes=len(ORIGINAL))
        batches=[]
        css=root/'site/actions.css'
        for phase,before,after in [('consolidate',ORIGINAL,CLEAN),('shared',CLEAN,UPDATED)]:
            args=['--token=--action','--value','#7b2155','--targets','targets.json'] if phase=='shared' else []
            proposal=command(root,'preview',*args)
            require(proposal.get('review') and proposal['comparison']['status']=='Preview'
                    and proposal['scopes']==[phase] and set(proposal['impact'])==ids
                    and len(proposal['edits'])==1 and css.read_bytes()==before and protected(root)==frozen,
                    'Unexpected preview, write or approval scope.')
            result=command(root,'apply','--scope',phase,'--owner','fixture','--reviewed',proposal['review'])
            require(css.read_bytes()==after and protected(root)==frozen,'Unexpected source or approval change.')
            report[phase]=check(root/vs.PRIVATE,proposal,result,ids,phase=='shared')
            proof=result['verification']
            batches.append((phase,vs.local(root/vs.PRIVATE,proof['path']),proof['artifacts']))
        require(report['consolidate']['engine']==report['shared']['engine'],'Browser changed between trials.')
        if comparisons is not None:
            save_comparisons(comparisons,batches)
        return dict(report,approvalUnchanged=True,cancelUnchanged=True)


def write_report(path,report):
    with path.open('x',encoding='utf8') as output:
        json.dump(report,output,indent=2,allow_nan=False)
        output.write('\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('driver')
    parser.add_argument('--output',type=Path)
    parser.add_argument('--comparisons',type=Path)
    args=parser.parse_args()
    if args.comparisons and args.comparisons.exists():
        parser.error('Choose a new comparison folder.')
    if args.output and args.output.exists():
        parser.error('Choose a new report file.')
    result=trial(args.driver,args.comparisons)
    if args.output:
        write_report(args.output,result)
    print(json.dumps(result,indent=2))
