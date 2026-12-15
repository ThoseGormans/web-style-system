from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from verify_state_test import vs
import verify_hooks


class Boundaries(unittest.TestCase):
    def test_preference_probe_participates_in_trust(self):
        with TemporaryDirectory() as d, patch.object(verify_hooks,'HERE',Path(d)):
            probe=Path(d)/'preference_probe.js'
            probe.write_bytes(b'one')
            before=verify_hooks.fingerprint()
            probe.write_bytes(b'two')
            self.assertNotEqual(before,verify_hooks.fingerprint())

    def test_activation_invalidation_without_edit(self):
        prior=dict(files={},index={},pages={'orders':{}},gaps=[],branch='none')
        impact=vs.impact(prior,dict(prior,preferences='new'))
        self.assertTrue(impact['invalidate'])
        self.assertIn('orders',impact['affected'])

    def test_obligation_survives_missing_target(self):
        from preference_runtime import project
        rule=dict(id='row',pages=['orders'],task='secondary details',decision='required',
                  family='disclosure',pattern='inline')
        row=dict(page='orders',images=[],checks=[])
        report=project([row],[rule],[],[])
        self.assertEqual(report['checks'][0]['outcome'],'Unverified')
        self.assertEqual(report['unknowns'],[])

    def test_unmapped_scope_never_measured(self):
        from preference_runtime import project
        report=project([],[],['new'],['unmapped'])
        self.assertEqual(report['unknowns'],['unmapped'])
        self.assertEqual(report['pending'],['new'])
        self.assertFalse(report['checks'])

    def test_partial_observation_keeps_known_failure_and_unknown(self):
        from preference_runtime import attach
        rule=dict(id='row',pages=['orders','returns'],task='secondary details',
                  decision='prohibited',family='disclosure',pattern='inline')
        plan=dict(pages=[dict(id=key,file='site/shared.html') for key in rule['pages']])
        data=dict(runId='fictional',pages=[
            dict(page='orders',images=['checked'],preferenceObservation=dict(complete=True,
                 source='shared',rows=[dict(pattern='inline',accessible=True)])),
            dict(page='returns',images=[],preferenceObservation=dict(complete=False))],
            summary=dict(outcome='Incomplete',coverageGaps=['Virtualized scope not observed']))
        scope=dict(version='v1',identity='example',rules=[rule],pending=[],unknowns=[])
        attach(data,scope,plan)
        self.assertEqual([r['outcome'] for r in data['preferences']['checks']],['Adjust','Unverified'])
        self.assertEqual(data['summary']['outcome'],'Needs adjustment')
        self.assertIn('Virtualized scope not observed',data['summary']['coverageGaps'])
        self.assertIn('Preference behavior unverified. Review the affected controls.',data['summary']['coverageGaps'])
