"""A known Adjust may otherwise hide an independent uncertainty or a new defect."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from correction_checks import complete, consistent


def signal(name, status='Match'):
    return dict(check=name, status=status, observed=True)


def check(name):
    return dict(id='home:'+name, ruleId=name, selector='#'+name, outcome='Adjust',
                context={'state':'saved'}, expected={'font-size':'16px'}, observed={'font-size':'14px'},
                differences=['font-size'], baseOutcome='Adjust', access=[signal('contrast'),signal('fit')])


class Consistency(unittest.TestCase):
    def setUp(self):
        self.before = [check('target'), check('sibling')]
        self.after = deepcopy(self.before)
        self.fixed = {'home:target'}
        self.fix(self.after[0])

    def fix(self, item):
        item.update(outcome='Match', observed=item['expected'], baseOutcome='Match', differences=[])

    def test_repaired_with_unchanged_or_improved_sibling(self):
        self.assertTrue(consistent(self.before, self.after, self.fixed))
        self.fix(self.after[1])
        self.assertTrue(consistent(self.before, self.after, self.fixed))
        self.assertFalse(consistent(self.before, self.after, set()))
        self.assertTrue(consistent(self.before, deepcopy(self.before), set()))

    def test_new_or_lost_access_evidence_behind_existing_adjust(self):
        for access in ([signal('fit'),signal('contrast','Adjust')], [signal('contrast','Unverified'),signal('fit')],
                       [signal('contrast')], [signal('fit'),signal('fit')]):
            with self.subTest(access=access):
                self.after[1]['access'] = access
                self.assertFalse(consistent(self.before, self.after, self.fixed))

    def test_layout_or_visual_regression_behind_existing_adjust(self):
        for field, before, after in (
            ('layout', {'problems':['overlap']}, {'problems':['overlap','clipping']}),
            ('visual', {'status':'Match'}, {'status':'Adjust'}),
            ('visual', {'status':'Adjust','changed':20}, {'status':'Adjust','changed':25}),
            ('visual', {'status':'Adjust','delta':[1,0,0,0]}, {'status':'Adjust','delta':[2,0,0,0]}),
        ):
            with self.subTest(field=field, after=after):
                self.before[1][field] = before
                self.after[1][field] = after
                self.assertFalse(consistent(self.before, self.after, self.fixed))

    def test_a_better_total_must_not_hide_a_new_tile_failure(self):
        def visual(a,b):
            return dict(status='Adjust', delta=[0]*4, changed=a+b,
                        tiles=[dict(offset=i,changed=v,exceeds=v>5) for i,v in enumerate((a,b))])
        self.before[1]['visual'] = visual(10,0)
        self.after[1]['visual'] = visual(0,8)
        self.assertFalse(consistent(self.before, self.after, self.fixed))
        self.after[1]['visual'] = visual(6,0)
        self.assertTrue(consistent(self.before, self.after, self.fixed))

    def test_worsening_existing_contrast_failure(self):
        self.before[1]['access'][0].update(status='Adjust',observed=3.8)
        self.after[1]['access'][0].update(status='Adjust',observed=2.0)
        self.assertFalse(consistent(self.before, self.after, self.fixed))

    def test_missing_targets_duplicate_siblings_and_changed_conditions(self):
        self.assertFalse(consistent(self.before, self.after, {'unseen'}))
        self.assertFalse(consistent(self.before, self.after[:1], self.fixed))
        self.assertFalse(consistent(self.before, [self.after[0]]*2, self.fixed))
        for change in ({'context':{'state':'loading'}}, {'ruleId':'unknown'}, {'expected':{'font-size':'14px'}}):
            after = deepcopy(self.after)
            after[0].update(change)
            self.assertFalse(consistent(self.before, after, self.fixed))


class Completeness(unittest.TestCase):
    def setUp(self):
        self.item = check('target')
        self.item['visual'] = dict(status='Adjust', missing=[], shortened=[], changed=21, delta=[0,0,0,0],
                                   tiles=[dict(offset=y,diff='tile.png') for y in (0,300)])
        self.spec = dict(accessibility=['contrast','fit'], visual={'pixels':0,'geometry':0})
        self.page = dict(page='home', offsets=[0,300], checks=[self.item], images=['a','b'],
                         comparisons=[dict(check=self.item['id'], current='a', reference='ref')])
        self.data = dict(standard=dict(rules=[dict(id='target',rule=self.spec)]),
                         summary={'coverageGaps':[]}, checks=[self.item], pages=[self.page])

    def test_known_adjust_is_comparable(self):
        self.assertTrue(complete(self.data))

    def test_partial_scroll_or_missing_images(self):
        for field, value in (('status','Unverified'), ('missing',[600]), ('shortened',[600]),
                             ('tiles',[]), ('tiles',[{'offset':0,'diff':'a'}]*2)):
            with self.subTest(field=field):
                self.setUp()
                self.item['visual'][field] = value
                self.assertFalse(complete(self.data))
        self.setUp()
        self.page['comparisons'][0]['reference'] = None
        self.assertFalse(complete(self.data))

    def test_missing_group_or_required_signal(self):
        for change in ({'baseOutcome':'Unverified'}, {'visual':{}}, {'observed':{}}, {'access':[]},
                       {'access':[signal('contrast'),signal('fit','Unverified')]}):
            with self.subTest(change=change):
                self.setUp()
                self.item.update(change)
                self.assertFalse(complete(self.data))
        self.setUp()
        self.spec['actionGroup'] = {'layout':'auto'}
        self.assertFalse(complete(self.data))

    def test_missing_or_duplicate_rows(self):
        for checks in ([], [self.item,self.item], [dict(self.item, outcome='Unverified')]):
            self.data['checks'] = checks
            self.assertFalse(complete(self.data))
