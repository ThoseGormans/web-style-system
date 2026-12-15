"""Per-control evidence, including multiple decisions and incomplete traces."""
from hashlib import sha256
import unittest

from verify_state_test import vs
import preference_behavior as behavior
import preference_runtime as runtime


RULE=dict(id='inline',task='secondary details',family='disclosure',pages=['orders'],
          pattern='inline',decision='required')


def state(panel):
    return dict(panel=panel,trigger=True,focus=True,named=True,linked=True,route=False,
                transition=True,leak=False,expanded=str(panel).lower(),role='button')


def page(kind='inline'):
    revision='1'*64
    source=sha256(behavior.fixture(kind,revision).encode()).hexdigest()
    rows=[dict(pattern='inline',accessible=True,states=[state(i%2==1) for i in range(7)])
          for _ in range(2 if kind=='rows' else 1)]
    return dict(page='orders',images=['a'],revision=revision,
                preferenceObservation=dict(complete=True,source=source,rows=rows))


class Obligations(unittest.TestCase):
    def test_two_rules_share_one_trace_per_control(self):
        rules=[RULE,dict(RULE,id='other',pattern='navigation',decision='prohibited')]
        groups=runtime.controls([page('rows')],rules)
        self.assertEqual(len({g['controlId'] for g in groups}),2)
        for group in groups:
            checks=group['obligations']
            self.assertEqual([c.get('rule') for c in checks if c['category']=='pattern'],['inline','other'])
            self.assertEqual(sum(c['category']=='keyboard' for c in checks),1)
            self.assertTrue(all(c['outcome']=='Match' for c in checks))

    def test_pointer_failure_is_mandatory_even_when_pattern_preferred(self):
        data=page()
        data['preferenceObservation']['rows'][0]['states'][5]=state(False)
        rules=[dict(RULE,decision='preferred')]
        checks=runtime.controls([data],rules)[0]['obligations']
        self.assertEqual([c['category'] for c in checks if c['outcome']=='Adjust'],['action'])
        result=runtime.project([data],rules,[],[])['checks'][0]
        self.assertEqual(result['outcome'],'Adjust')
        self.assertFalse(result['advisory'])

    def test_keyboard_only_fixture_does_not_claim_pointer_coverage(self):
        data=page('keyboard')
        states=data['preferenceObservation']['rows'][0]['states']
        states[0]['keyboardOnly']=True
        states[5]=state(False)
        checks=runtime.controls([data],[RULE])[0]['obligations']
        self.assertNotIn('action',[c['category'] for c in checks])
        self.assertEqual(runtime.project([data],[RULE],[],[])['checks'][0]['outcome'],'Match')

    def test_navigation_return_and_keyboard_are_distinct(self):
        data=page('navigation')
        start=dict(state(False),role='a')
        visit=dict(start,route=True,trigger=False,panel=True,focus=False)
        data['preferenceObservation']['rows'][0].update(pattern='navigation',
            states=[start,visit,dict(start,route=True),visit])
        checks=runtime.controls([data],[dict(RULE,pattern='navigation')])[0]['obligations']
        self.assertEqual([c['category'] for c in checks if c['outcome']=='Adjust'],['navigation'])

    def test_incomplete_trace_and_changed_source_cannot_pass(self):
        data=page()
        proof=data['preferenceObservation']
        proof['rows'][0]['states'].pop()
        self.assertEqual(runtime.project([data],[RULE],[],[])['checks'][0]['outcome'],'Unverified')
        proof['source']='changed'
        self.assertEqual(runtime.controls([data],[RULE]),[])
        self.assertEqual(runtime.project([data],[RULE],[],[])['checks'][0]['outcome'],'Unverified')
        self.assertEqual(runtime.controls([page()],[dict(RULE,pages=['returns'])]),[])
