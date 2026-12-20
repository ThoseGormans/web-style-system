"""Actual Chromium on three fictional apps. Synthetic roles and hook calls only."""
import json
from pathlib import Path
import sys

import portfolio_browser as browser
from enterprise_baseline_test import inventory
import enterprise as e
from enterprise_authority import fixture
import enterprise_export as bundle
import enterprise_policy as ep
import portfolio_registry as registry

OWNER=fixture('owner','Owner')
REF=dict(policy='headers',version='v1')


def submit(store,action,payload,role='owner'):
    preview=ep.preview(store,action,payload)
    return ep.record(store,action,payload,preview['reviewed'],fixture(role,role))


def setup(base,driver):
    apps,store=base/'apps',base/'store'
    browser.prepare.prepare(apps)
    rows=[]
    for name,*_,mode in browser.prepare.CASES:
        root=apps/name
        info=json.loads((root/'inventory.json').read_bytes())
        rows.append(registry.register(store,root,info['name'],info['platforms']))
    ep.enable(store,fictional=True)
    ids=[row['id'] for row in rows]
    draft=dict(id='headers',version='v1',rule='TABLE-01',pages=['orders','shipments','returns'],
               platform='web',mandatory=True,severity='high',role='maintainer',purpose='Readable headers',
               remedy='Restore 16 px',effective='2020-01-01T00:00:00Z',review='2099-12-01T00:00:00Z',
               expected={'font-size':'16px'},invited=ids,reason='Initial',dependencies=[],evidence=['receipt'])
    submit(store,'draft',draft,'author')
    submit(store,'review',REF,'reviewer')
    submit(store,'approve',REF)
    for key in ids:
        submit(store,'adopt',dict(REF,app=key))
    for name,*_,mode in browser.prepare.CASES:
        browser.baseline(apps/name,mode,driver)
    for name,*_,mode in browser.prepare.CASES[:2]:
        others=[apps/n for n,*_ in browser.prepare.CASES if n!=name]
        before=[inventory(root) for root in others]
        browser.simulate(apps/name,mode)
        assert before==[inventory(root) for root in others]
    # Deliberate post-verification change outside the original review.
    css=apps/'Cedar/site/header.css'
    css.write_bytes(css.read_bytes()+b'\n/* changed */\n')


def audit(base):
    store=base/'store'
    ids=[r['id'] for r in registry.entries(store)]
    before=inventory(base)
    review=e.lookup(store,selected=('headers','v1'))
    print([(a['status'],a['outcome'],a['counts']) for a in review['apps']],flush=True)
    assert [a['outcome'] for a in review['apps']]==['Meets policy','Blocked','Incomplete']
    assert inventory(base)==before
    assert review['kpis']['coverage']==dict(numerator=6,denominator=9,rate=66.67)
    assert review['kpis']['blockers']==3 and review['kpis']['gaps']==3
    assert review['kpis']['adoption']['numerator']==3
    e.refresh(store,('headers','v1'))
    assert e.snapshot(store)['kpis']==review['kpis']
    e.dashboard(store,('headers','v1'))
    html=(store/'enterprise.html').read_text(encoding='utf8')
    payload=json.loads(html.split('id="snapshot">')[1].split('</script>')[0])
    assert payload['kpis']==review['kpis']
    for a in payload['apps'][:2]:
        assert all(set(o['images'])=={'reference','actual'} for o in a['obligations'])
    preview=e.export(store,ids[:2],OWNER)
    name=e.export(store,ids[:2],OWNER,reviewed=preview)
    bundle.validate((store/name).read_bytes(),preview['included'])
    assert preview['included']['kpis']==e.lookup(store,ids[:2])['kpis']
    assert inventory(base/'apps')=={Path(*p.parts[1:]):v for p,v in before.items() if p.parts[0]=='apps'}
    print('PASS scope, KPI, comparison pairs, excluded application, original hashes and mtimes')


if __name__=='__main__':
    folder=Path(sys.argv[1]).absolute()
    if len(sys.argv)>2:
        folder.mkdir()
        setup(folder,sys.argv[2])
    audit(folder)
