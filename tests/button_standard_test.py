"""Synthetic geometry, distinct from rendered browser tests."""
import unittest
from verify_state_test import SCRIPTS
import verify_buttons as buttons


def facts(**overrides):
    return dict(dict(width=120,height=44,padding=[16,16,10,10],clear=[28,28,12,12],
                     gap=None,iconOffset=None,lines=1,avoidable=False,clipped=False,overflow=False),**overrides)


class Standard(unittest.TestCase):
    def test_required_findings(self):
        for code, changes in [
                ('horizontal center',dict(clear=[20,36,12,12])),
                ('vertical center',dict(clear=[28,28,10,14])),
                ('unequal padding',dict(padding=[18,16,10,10])),
                ('border clearance',dict(clear=[8,8,12,12])),
                ('minimum padding',dict(padding=[8,8,9,9])),
                ('button height',dict(height=42)),
                ('icon alignment',dict(iconOffset=3,gap=8)),
                ('icon spacing',dict(iconOffset=0,gap=2)),
                ('clipping',dict(clipped=True)),('overflow',dict(overflow=True)),
                ('unnecessary wrapping',dict(lines=2,avoidable=True))]:
            with self.subTest(code=code):
                self.assertIn(code,buttons.grade(facts(**changes),{})['problems'])

    def test_approved_dimensions(self):
        self.assertEqual(buttons.grade(facts(),{})['status'],'Match')
        self.assertIn('dimensions',buttons.grade(facts(),{'width':145})['problems'])
        self.assertIn('excess whitespace',buttons.grade(facts(),{'maxClearX':25})['problems'])
        compact=facts(height=36,padding=[8,8,6,6],clear=[8,8,6,6])
        self.assertEqual(buttons.grade(compact,dict(x=8,y=6,minHeight=36))['status'],'Match')
        self.assertEqual(buttons.grade(facts(lines=2),{})['status'],'Match')

    def test_incomplete_evidence(self):
        for data in [None,{},facts(clear=[float('nan')]*4),facts(gap=3),facts(lines=True)]:
            self.assertEqual(buttons.grade(data,{})['status'],'Unverified')
        self.assertEqual(buttons.grade(facts(),{'x':-1})['status'],'Unverified')

    def test_proposal_requires_matching_capture(self):
        call=dict(ruleId='go',bounds=dict(width=120,height=44))
        manifest=dict(worksheet=dict(rules=[dict(id='go',topics=['button-primary'])]),
                      sheets=[dict(status='Proposed',callouts=[call])])
        with self.assertRaises(ValueError):
            buttons.proposals(manifest)
        call['buttonFacts']=facts()
        buttons.proposals(manifest)
        call['buttonFacts']['width']=160
        with self.assertRaises(ValueError):
            buttons.proposals(manifest)

    def test_capture_history_and_correction_guard(self):
        from unittest.mock import patch
        import action_group_test as fixture
        import verify_metrics
        from correction_checks import no_regression
        case=fixture.Actions()
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.model['style']['rules'][0]['rule']['buttonGeometry']={}
        case.findings[1]['buttonFacts']=facts(clipped=True)
        with patch.object(fixture.vc,'capture',return_value=case.capture):
            page=fixture.vc.inspect(case.root,case.root,case.plan,case.page,case.model,'hash',{})
        checks=page['checks']
        self.assertEqual([x['outcome'] for x in checks],['Unverified','Adjust','Match'])
        run=dict(standard=case.model['style'],impact=dict(affected=[page['page']]),
                 candidate=dict(revision='hash'),checks=checks,pages=[page])
        for check in checks:
            check.update(context=page['context'],evidence=page['images'],approval='applicable')
        for pair in page['comparisons']:
            pair.update(context=page['context'])
        rows=verify_metrics.check_rows(run,'')
        self.assertEqual(rows[1]['button']['problems'],['clipping'])
        fixed=dict(button=buttons.grade(facts(),{}))
        self.assertFalse(no_regression(fixed,checks[1]))
        self.assertFalse(no_regression(fixed,checks[0]))
        checks[1]['button']['problems']=[]
        with self.assertRaises(ValueError):
            verify_metrics.check_rows(run,'')

    def test_kpis_exclude_reuse_and_unknown(self):
        checks=[dict(button=buttons.grade(x,{})) for x in
                [None,facts(),facts(clipped=True,clear=[9,47,12,12],lines=2,avoidable=True)]]
        event=dict(attempted=True,mode='automatic',credited=True,views=[dict(buttonFailure=True)])
        stats=buttons.summarize(dict(rows=[dict(checks=checks),dict(reused=True,checks=checks)],
            corrections=dict(events=[event,dict(event,credited=False),dict(event,mode='manual')])))
        self.assertEqual(stats,dict(measured=2,unknown=1,aligned=1,padded=1,clipped=1,wrapped=1,
                                    attempts=2,verified=1))

    def test_project_defaults_and_whitespace(self):
        scoped=buttons.policy({}, {'padding':'6px 8px','min-height':'36px','gap':'6px'})
        self.assertEqual(scoped,dict(x=8,y=6,minHeight=36,gap=6))
        self.assertIn('excess whitespace',buttons.grade(facts(padding=[40,40,10,10]),{})['problems'])
        self.assertEqual(buttons.grade(facts(width=360,clear=[150,150,12,12]),{})['status'],'Match')

    def test_discovery_audit(self):
        sample=dict(schemaVersion='dom-sample-1.0',truncated=True,components=[
            dict(id='a',tag='button',buttonFacts=facts()),dict(id='b',role='button'),
            dict(id='c',tag='p'),dict(id='d',tag='button',buttonFacts=facts(overflow=True))])
        result=buttons.audit(sample)
        self.assertEqual([r['status'] for r in result['results']],['Match','Unverified','Adjust'])
        self.assertFalse(result['ready'])
        sample.update(truncated=False,components=sample['components'][:1])
        self.assertTrue(buttons.audit(sample)['ready'])
        sample['components']=[]
        self.assertFalse(buttons.audit(sample)['ready'])

    def test_rendered_evidence_replay(self):
        import json
        from pathlib import Path
        evidence=json.loads((Path(__file__).resolve().parents[1]/'docs/V11-1-BUTTON-EVIDENCE.json').read_text())
        issues={11:'unequal padding',12:'clipping',13:'unnecessary wrapping',14:'icon spacing',
                17:'horizontal center',18:'vertical center',19:'excess whitespace',20:'icon alignment'}
        for phase in ['initial','corrected']:
            self.assertEqual(len(evidence[phase]),20)
            expected=issues.copy()
            if phase=='initial':
                expected.update({7:'icon spacing',16:'border clearance'})
            for index,measurement in enumerate(evidence[phase],1):
                result=buttons.grade(measurement,{})
                if index in expected:
                    self.assertIn(expected[index],result['problems'])
                else:
                    self.assertEqual(result['status'],'Match')
