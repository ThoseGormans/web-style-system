
"""Build isolated example dashboards from explicitly selected fictional training archives."""
import argparse
from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path
import shutil
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'skills/web-style-system/scripts'))
from verify_metrics import inventory, records, summarize
from verify_state import PRIVATE, digest, load, local, read_plan, require, storage
from verify_dashboard import render


def read_trial(root, interrupted):
    home=local(root,PRIVATE)
    state=load(local(home,'state.json'))
    plan=read_plan(root,PRIVATE+'/training-plan.json')
    # The explicitly named archive may have moved after its adapter was removed.
    require(plan.get('fictional') is True and (state['source']['root']==digest(str(root))
            or not (home/'config.json').exists())
            and state['source']['plan']==digest(plan),'Choose the original fictional trial.')
    warnings=set()
    rows=records(home,plan,state,warnings)
    eligible=[r for r in rows if r['eligible']]
    require(not warnings and [r['outcome'] for r in eligible]==(
        ['Unknown'] if interrupted else ['Needs adjustment','Verified','Incomplete']),
        'Expected the documented V2 trial and intact evidence.')
    if interrupted:
        require(not eligible[0]['origin'],'Interrupted edit unexpectedly has a receipt.')
        # This label comes from the explicitly selected, independently confirmed interruption.
        eligible[0]['outcome']='Missing'
        for c in eligible[0]['checks']:
            c['status']='Missing'
    return eligible,plan,state['source'],home


def copy_links(row, source, dest):
    files=list(row['links'].values())
    for c in row['checks']:
        files.extend(c.get('images',[]))
        files.extend(c.get(k) for k in ('before','current','reference'))
    for name in set(filter(None,files)):
        path=local(dest,name)
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(local(source,name),path)


def build(completed,interrupted,out):
    fixture=json.loads((HERE/'scenarios.json').read_bytes())
    edits,plan,snapshot,archive=read_trial(completed,False)
    require(all(r['origin']=='Stop' and r['observer']=='PostToolUse' for r in edits),
            'Expected the original native training records.')
    require(all(r['affected']==fixture['pages'] and len(r['checks'])==3 for r in edits),
            'Unexpected training scope.')
    for r,value in zip(edits,['14px','16px',None]):
        require(all(c['rule']==fixture['rule'] and c['expected']=={'font-size':'16px'}
                    and c['observed']==({'font-size':value} if value else None) for c in r['checks']),
                'Invalid measurements.')
    edits[1]['kind']='restored'
    scenarios={'completed':edits}
    if interrupted:
        prior,_,_,_=read_trial(interrupted,True)
        scenarios['combined']=prior+edits
    sample=[]
    for i,status in enumerate(fixture['scenarios']['demo'],1):
        row=deepcopy(edits[0 if status=='Adjust' else 1])
        row.update(id=f'demo-{i}',at=(datetime(2026,12,12,6)+timedelta(minutes=i)).isoformat()+'Z',
                   source=f'example-{i}',links={},run=None,receipt=None,turn=None,internal=None,usage=None,
                   generation=None,estimated=False,notes={},kind='shared',validArtifacts=0,requiredArtifacts=0)
        if status=='Missing':
            row.update(outcome='Missing',origin=None,engine=None,owner='Unknown',
                       action='Check the trigger and review the current revision.')
            row['checks']=[dict(page=k,rule=fixture['rule'],status='Missing',measured=False) for k in row['affected']]
        else:
            previous={c['page']:c.get('current') for c in sample[-1]['checks']} if sample else {}
            for c in row['checks']:
                c['before']=previous.get(c['page'])
        sample.append(row)
    scenarios['demo']=sample
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in scenarios.items():
        home=storage(out/name)
        for row in rows:
            copy_links(row,archive,home)
        # Keep the reference time for the original sample, never predate a newer training run.
        stamp='2026-12-12T06:20:21.337Z'
        if datetime.fromisoformat(rows[-1]['at'])>datetime.fromisoformat(stamp):
            stamp=datetime.now().astimezone().isoformat(timespec='milliseconds')
        data=summarize(dict(schema='dashboard/3',fictional=True,example=name,updated=stamp,
                            revision=rows[-1]['source'],freshness='Current at refresh',rows=rows,
                            warnings=[],pages=inventory(plan,snapshot,rows),gaps=[],
                            basis='Fictional illustration using archived training images.' if name=='demo'
                            else 'Explicit training archive selection. Manual baselines excluded.'))
        render(home,data)
        print(name, data['all']['nativeRate'], data['all']['measured'], data['all']['expected'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--completed',type=Path,required=True)
    parser.add_argument('--interrupted',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    a=parser.parse_args()
    build(a.completed.resolve(),a.interrupted.resolve() if a.interrupted else None,a.out.resolve())
