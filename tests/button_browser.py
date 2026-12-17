"""Run explicitly with a local Chromium executable. No network or application data."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
import verify_buttons


def run():
    browser=os.environ.get('WSS_CHROMIUM_BINARY') or shutil.which('chromium') or shutil.which('google-chrome')
    if not browser:
        raise SystemExit('Unverified. Set WSS_CHROMIUM_BINARY.')
    icon='<svg width="16" height="16" aria-hidden="true"><rect width="16" height="16"/></svg>'
    html="""<!doctype html><meta charset="utf-8"><style>
    body{width:320px}
    button{display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;
      gap:8px;min-height:44px;padding:12px 18px;border:1px solid;font:16px/1.4 sans-serif}
    div{display:flex;gap:12px}div button{width:125px}
    </style><button>OK</button><button>Save all selected documents!</button>
    <button aria-label="Add">ICON</button><button style="width:100%">Send →</button>
    <div><button>Cancel</button><button>Delete</button></div>
    <button disabled aria-busy="true">ICON<span>Saving…</span></button>
    <button disabled>Remove</button><button>¿Guardar?</button>
    <button style="font-size:32px">Save</button>
    <button style="padding-left:1px">Offset</button>
    <button style="overflow:hidden;white-space:nowrap;width:64px">Very long label!</button>
    <button style="width:240px"><span>Save<br>now</span></button>
    <button style="gap:2px">ICON<span>Wrong gap</span></button>
    <button style="display:inline-grid;grid-auto-flow:column">ICON<span>Saving…</span></button>
    <button style="padding:10px 16px">Apply</button>
    <button style="width:200px;justify-content:flex-start">Shift</button>
    <button style="height:70px;align-items:flex-start">Top</button>
    <button style="padding:22px 40px">Empty</button>
    <button style="display:inline-grid;grid-auto-flow:column">SHIFT<span>Up</span></button>
    """.replace('ICON',icon).replace('SHIFT',icon.replace('<svg','<svg style="position:relative;top:4px"'))
    if '--recheck' in sys.argv:
        html=html.replace('<button disabled aria-busy',
                          '<button style="display:inline-grid;grid-auto-flow:column" disabled aria-busy')
        html=html.replace('padding:10px 16px','padding:10px 17px')
    script=verify_buttons.measurement()+"""
    document.fonts.ready.then(()=>{document.body.textContent='MEASURE'+
      JSON.stringify([...document.querySelectorAll('button')].map(buttonFacts))+'END';});
    """
    with tempfile.TemporaryDirectory() as folder:
        page=Path(folder)/'buttons.html'
        page.write_text(html+'<script>'+script+'</script>',encoding='utf8')
        result=subprocess.run([browser,'--headless','--disable-background-networking',
            '--user-data-dir='+str(Path(folder)/'profile'),'--virtual-time-budget=1000','--dump-dom',
            page.as_uri()],capture_output=True,timeout=40)
        match=re.search(rb'MEASURE(\[.*?\])END',result.stdout)
        if result.returncode or not match:
            raise SystemExit('Unverified. Chromium did not return rendered button evidence.')
        observations=json.loads(match[1])
        expected=[None]*10+['unequal padding','clipping','unnecessary wrapping','icon spacing',
                            None,None,'horizontal center','vertical center','excess whitespace','icon alignment']
        if len(observations)!=len(expected):
            raise SystemExit('Incomplete rendered cases.')
        failures=[]
        for i,(facts,problem) in enumerate(zip(observations,expected)):
            report=verify_buttons.grade(facts,{})
            print(i+1,json.dumps(report))
            if (problem is None and report['status']!='Match') or (problem and problem not in report['problems']):
                failures.append(i+1)
        if failures:
            raise SystemExit('Review cases '+str(failures))


if __name__=='__main__':
    run()
