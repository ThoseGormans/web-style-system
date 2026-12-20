"""List controls are counted once per recorded type and view, never per button."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
import list_metrics as lm


def role(name='previous', kind='pagination', status='Match', behavior='Match', variant='shared'):
    return dict(check='orders:list', component='table', variant=variant, type=kind, role=name,
                selector='#'+name, status=status, behavior=behavior, observed={'private':'omit'},
                expected={}, differences=[], reasons=['omit'])


def receipt(edit, *roles):
    page=dict(page='orders', listControls=list(roles),
              checks=[dict(id='orders:'+r, ruleId=r, selector='#'+r) for r in ['previous','list']],
              images=[dict(path='current.png')], engineVersion='Chromium')
    ctx=dict(state='first',viewport=dict(width=320,height=710))
    checks=[dict(page='orders',context=ctx,rule=r['ruleId'],current='current.png',reference='ref.png')
            for r in page['checks']]
    views=lm.views(dict(pages=[page]),'',checks)
    return dict(id=edit,run='run'+edit,checks=checks,at=edit,listControls=views,affected=['orders'])


def summary(*rows,events=()):
    return lm.project(dict(rows=rows,corrections=dict(status='Current',events=events)))


class ListMetrics(unittest.TestCase):
    def test_separate_optional_behavior_style_and_unknown(self):
        row=receipt('1',role(status='Adjust'),role('next',status='Adjust'),role('page','pagination','Absent','Absent'),
                    role('size','size','Absent','Absent'),role('search','search',behavior='Adjust'),
                    role('sort','sort','Unverified','Unverified'),role('filter','filter',variant='gallery'))
        self.assertNotIn('omit',str(row['listControls']))
        m=summary(row,dict(row,reused=True))['metrics']
        self.assertEqual([m['pagination'][k] for k in ['required','checked','mismatches','behaviorFailures']],[1,1,1,0])
        self.assertEqual(m['size']['required'],0)
        self.assertEqual(m['search']['behaviorFailures'],1)
        self.assertEqual(m['search']['mismatches'],0)
        self.assertEqual(m['filter']['variants'],1)
        self.assertEqual(m['sort']['unknown'],1)
        self.assertEqual(m['sort']['checked'],0)

    def test_recurrence_and_attributed_correction_require_matching_evidence(self):
        event=dict(id='x',edit='2',corrected='run2',attempted=True,credited=True,evidenceGap=False,
                   views=[dict(page='orders',rule='previous',status='Adjust',matched=True,
                               context=dict(state='first',viewport=dict(width=320,height=710)))])
        rows=[receipt('1',role(status='Adjust')),receipt('2',role()),receipt('3',role(status='Adjust')),
              receipt('4',role(status='Adjust'))]
        m=summary(*rows,events=[event])['metrics']['pagination']
        self.assertEqual((m['verified'],m['attempts'],m['recurring'],m['mismatches']),(1,1,1,3))
        self.assertEqual(m['verifiedCauses'],1)
        for bad in [dict(event,corrected='wrong'),dict(event,credited=False),dict(event,evidenceGap=True),
                    dict(event,views=[dict(event['views'][0],rule='other')])]:
            self.assertEqual(summary(*rows,events=[bad])['metrics']['pagination']['verified'],0)
        self.assertEqual(summary(receipt('2',role(behavior='Adjust')),events=[event])['metrics']['pagination']['verified'],0)

    def test_incomplete_history_and_unsupported_scope(self):
        self.assertIsNone(summary())
        gap=dict(id='2',at='2',affected=['orders'],outcome='Invalid')
        self.assertEqual(summary(receipt('1',role()),gap)['status'],'Incomplete')
        with self.assertRaises(ValueError):
            receipt('1',role(status='unexpected'))
        with self.assertRaises(ValueError):
            receipt('2',role(),role())

    def test_first_failure_after_clean_baseline_is_new(self):
        m=summary(receipt('1',role()),receipt('2',role(status='Adjust')))['metrics']['pagination']
        self.assertEqual(m['recurring'],0)

    def test_offline_capture_does_not_turn_optional_absence_into_unknown_requirement(self):
        page=dict(page='orders',listControls=[role('size','size','Absent','Absent'),role()],
                  checks=[dict(id='orders:list', ruleId='list')],images=[])
        result=lm.views(dict(pages=[page]),'',[dict(page='orders',rule='list')])
        self.assertEqual([v['roles'][0]['status'] for v in result],['Absent','Unverified'])

    def test_invalid_spec_never_counts_as_an_approved_variant(self):
        m=summary(receipt('1',role(status='Unverified',behavior='Unverified',variant='unknown')))
        self.assertEqual(m['metrics']['pagination']['variants'],0)

    def test_discovered_roles_need_approval_and_standalone_search_does_not_infer_a_list(self):
        page=dict(page='orders',listCandidates=[dict(role='search')],
                  checks=[dict(id='orders:list',ruleId='list')])
        checks=[dict(page='orders',rule='list',context={})]
        self.assertEqual(lm.views(dict(pages=[page]),'',checks),[])
        page['listCandidates'] += [dict(role=k) for k in ('previous','next','range')]
        groups=lm.views(dict(pages=[page]),'',checks)
        row=dict(id='1',run='test',at='1',checks=checks,listControls=groups)
        m=summary(row)['metrics']
        for key in ('pagination','search'):
            self.assertEqual((m[key]['checked'],m[key]['unknown']),(0,1))

    def test_unapproved_selector_is_unknown_even_if_formerly_optional(self):
        page=dict(page='orders',listCandidates=[dict(role='size')],
                  listControls=[dict(role('size','size','Absent','Absent'),selector=None)],
                  checks=[dict(id='orders:list',ruleId='list')])
        groups=lm.views(dict(pages=[page]),'',[dict(page='orders',rule='list')])
        self.assertEqual(groups[0]['roles'][0]['status'],'Unverified')

    def test_unreadable_journal_keeps_repair_totals_unknown(self):
        s=lm.project(dict(rows=[receipt('1',role())],corrections=dict(status='Unknown')))
        self.assertEqual(s['status'],'Incomplete')
        m=s['metrics']['pagination']
        self.assertEqual(m['checked'],1)
        for key in ('attempts','verified','verifiedCauses','recurring'):
            self.assertIsNone(m[key])


if __name__=='__main__':
    unittest.main()
