"""Behavioral proposals must not create CSS authority. Only fictional state and observations."""
from pathlib import Path
from types import SimpleNamespace
import json
import tempfile
import unittest

from verify_state_test import Fixture, vs
import governance_decisions as decisions
import list_controls
import portfolio_registry as registry
import required_fields
from required_fields_test import behavior
import shared_standards
import verify_layout


def inventory(root):
    return {p.relative_to(root):(vs.file_hash(p),p.stat().st_mtime_ns)
            for p in root.rglob('*') if p.is_file()}


class BehavioralScope(unittest.TestCase):
    def setUp(self):
        self.store=Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()/'portfolio'
        self.apps={}
        for name,body,options,order in [('Harbor',16,[5,10],'ascending'),('Papertrail',18,[8,20],'descending')]:
            case=Fixture()
            case.setUp()
            self.addCleanup(case.doCleanups)
            root=case.root
            css=root/'site/base.css'
            css.write_text(css.read_text().replace('16px',f'{body}px'))
            approval=root/'style/approval.json'
            model=vs.read_json(approval)
            style=model['style']
            style['approval']['scope']='Fictional presentation anchors in Orders'
            style['rules']+=[dict(id=code,expected={'font-size':'16px'},rule=dict(selector=selector))
                             for code,selector in [('DOC','article'),('PAGER','.pager'),
                                                   ('ACTIONS','.buttons'),('FIELD','label')]]
            approval.write_text(json.dumps(model))
            case.plan['pages'][0]['rules']+=['DOC','PAGER','ACTIONS','FIELD']
            (root/'plan.json').write_text(json.dumps(case.plan))
            home=vs.storage(root)
            vs.save(home/'config.json',dict(root=vs.digest(str(root)),plan='plan.json',planHash=vs.digest(case.plan)))
            decisions.execute(root,home,SimpleNamespace(action='enable'))
            # One saved, application-specific fictional list state.
            expected=dict(total=9,page=2,size=options[0],options=options,filter='open',
                          filterOptions=['open','all'],filterLabels=['Open','All'],sort=order,
                          labels=dict(previous='Previous',next='Next',sort='Date'),
                          ids=[f'r{i}' for i in range(options[0]+1,10)])
            spec=dict(component='table',variant='common',records='[data-record]',expected=expected,
                      controls={role:'#'+role for role in ('previous','next','size','filter','sort')})
            self.assertTrue(list_controls.valid(spec))
            vs.save(home/'saved-list.json',spec)
            row=registry.register(self.store,root,name,['web'])
            self.apps[row['id']]=(root,body)
        (self.store/'shared').mkdir(exist_ok=True)

    def test_local_preferences_and_behavior_are_not_style_approval(self):
        before=[inventory(root) for root,_ in self.apps.values()]
        for code,intent in [('PAGER','Preserve page size on restart. Keep filtering, sorting and pagination local.'),
                            ('ACTIONS','Keep Cancel before Save and preserve draft on cancellation.'),
                            ('FIELD','Inline (required) only for applicable fields. Keep optional fields and validate on Save.'),
                            ('DOC','Use local document body typography.')]:
            candidate=dict(schema='shared/9',standard=code,version='v2',intent=intent,
                participants={app:dict(rule=code,pages=['orders'],expected={'font-size':f'{body}px'} if code=='DOC' else {})
                              for app,(_,body) in self.apps.items()})
            (self.store/'shared'/f'{code}.json').write_text(json.dumps(candidate))
            for app,(root,body) in self.apps.items():
                self.assertIn(f'{body}px',(root/'site/base.css').read_text())
                view=shared_standards.preview(self.store,app,code,'adopt' if code=='DOC' else 'defer')
                self.assertEqual(view['intent'],intent)
                self.assertEqual(view['affected'],['orders'])
                self.assertEqual(view['missingEvidence'],['orders'])
                self.assertTrue(view['reviewed'])
                if code=='DOC':
                    self.assertEqual(view['expected'],{'font-size':f'{body}px'})
                else:
                    with self.assertRaises(ValueError):
                        shared_standards.preview(self.store,app,code,'adopt')
        self.assertEqual(before,[inventory(root) for root,_ in self.apps.values()])
        a,b=[vs.load(root/vs.PRIVATE/'saved-list.json') for root,_ in self.apps.values()]
        self.assertFalse(list_controls.valid(dict(a,expected=dict(a['expected'],options=b['expected']['options']))))
        self.assertFalse(list_controls.valid(dict(b,expected=dict(b['expected'],sort='unknown'))))
        self.assertFalse(list_controls.valid(dict(a,expected=dict(a['expected'],filter='missing'))))
        self.assertFalse(list_controls.valid(dict(b,expected=dict(b['expected'],page=3))))

    def test_missing_and_adverse_behavior_remains_visible(self):
        for _,body in self.apps.values():
            policy=dict(layout='auto',members=['#cancel','#save'],minTarget=44,gap=8,tolerance=1,clearance=2)
            buttons=[dict(x=108*i,y=0,w=100,h=48,intrinsic=body*3,extra=16,minimum=44,clearance=2,
                          clipped=False,offscreen=False,focusSafe=True,lines=1,order=i) for i in (0,1)]
            facts=dict(width=208,rtl=False,buttons=buttons)
            self.assertFalse(verify_layout.evaluate(policy,facts)['problems'])
            buttons[1]['order']=0
            self.assertIn('keyboard order',verify_layout.evaluate(policy,facts)['problems'])
        rows=[behavior(2,'blank required field',invalidSubmissions=1),
              behavior(4,'duplicate Save','request',duplicates=1)]
        metrics=required_fields.summarize(rows)
        self.assertEqual(metrics['byType']['behavior']['adjust'],2)
        self.assertGreater(metrics['byType']['behavior']['unverified'],0)
