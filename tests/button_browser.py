"""Run explicitly with a local Chromium executable. No network or application data."""
import json
from html import escape
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
import verify_buttons


def fixture(recheck):
    icon='<svg width="16" height="16" aria-hidden="true"><rect width="16" height="16"/></svg>'
    html="""<!doctype html><meta charset="utf-8"><style>
    body{margin:0;padding:6px;display:flex;flex-wrap:wrap;align-items:center;gap:4px;background:white}
    button{display:inline-flex;align-items:center;justify-content:center;box-sizing:border-box;
      gap:8px;min-height:44px;padding:12px 18px;border:1px solid;font:16px/1.4 sans-serif}
    button{margin:2px}button.full{display:inline-grid;grid-auto-flow:column;width:100%;margin:0}div{display:grid;grid-template-columns:repeat(2,125px);gap:12px;margin:2px}div button{width:125px;margin:0}
    </style><button>OK</button><button>Save all selected documents!</button>
    <button aria-label="Add">ICON</button><button class="full"><span>Send</span><span data-button-icon style="font-family:DejaVu Sans,sans-serif">→</span></button>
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
    if recheck:
        # Use whole CSS pixels at both font sizes. Fit all 20 examples without shrinking targets.
        html=html.replace('</style>', """
        body{padding:2px;gap:2px}
        button,div{margin:0}
        button{line-height:1.375}
        </style>""")
        html=html.replace('<button disabled aria-busy',
                          '<button style="display:inline-grid;grid-auto-flow:column" disabled aria-busy')
        html=html.replace('padding:10px 16px','padding:10px 17px')
    return html


VIEWPORTS = [(320,710),(393,852),(768,1024)]


def viewport_page(width,height,recheck):
    # Desktop window minimums do not constrain a frame's actual CSS viewport.
    html=fixture(recheck)
    script=verify_buttons.measurement()+"""
    window.addEventListener('load',async()=>{
      await document.fonts.ready;
      const root=document.documentElement;
      parent.document.body.textContent='MEASURE'+JSON.stringify([
        innerWidth,innerHeight,root.scrollWidth,root.scrollHeight,
        ...[...document.querySelectorAll('button')].map(buttonFacts)])+'END';
    });
    """
    src=escape(html+'<script>'+script+'</script>',quote=True)
    return f'<!doctype html><body><iframe width="{width}" height="{height}" srcdoc="{src}"></iframe>'


def check(width,height,observed):
    if observed[:4]!=[width,height,width,height]:
        raise ValueError(f'Unexpected viewport or page overflow {observed[:4]}')
    observations=observed[4:]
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




def run():
    browser=os.environ.get('WSS_CHROMIUM_BINARY') or shutil.which('chromium') or shutil.which('google-chrome')
    if not browser:
        raise SystemExit('Unverified. Set WSS_CHROMIUM_BINARY.')
    for width,height in VIEWPORTS:
        print(width,height)
        render(browser,width,height,'--recheck' in sys.argv)


def render(browser,width,height,recheck):
    with tempfile.TemporaryDirectory() as folder:
        page=Path(folder)/'buttons.html'
        page.write_text(viewport_page(width,height,recheck),encoding='utf8')
        result=subprocess.run([browser,'--headless','--disable-background-networking',
            '--user-data-dir='+str(Path(folder)/'profile'),'--virtual-time-budget=1000','--dump-dom',
            page.as_uri()],capture_output=True,timeout=40)
        match=re.search(rb'MEASURE(\[.*?\])END',result.stdout)
        if result.returncode or not match:
            raise SystemExit('Unverified. Chromium did not return rendered button evidence.')
        check(width,height,json.loads(match[1]))


if __name__=='__main__':
    run()
