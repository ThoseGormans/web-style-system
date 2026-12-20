"""The host should not have to infer an interaction failure from passing style counts."""
import unittest
from verify_state_test import SCRIPTS
import verify
import verify_hooks as hooks


class Feedback(unittest.TestCase):
    def test_separate_failure_advice_and_gaps(self):
        run='cd'*16
        evidence=dict(runId=run,trigger='Stop',impact=dict(affected={},excluded=[]),
                      summary=dict(outcome='Needs adjustment',nextAction='Untrusted page text',
                                   counts=dict(Match=1,Adjust=0,Unverified=0)),
                      preferences=dict(checks=[
                          dict(outcome='Adjust',advisory=False,reason='Untrusted page text'),
                          dict(outcome='Adjust',advisory=True),
                          dict(outcome='Unverified',advisory=False),
                          dict(outcome='Match',advisory=False)],unknowns=['Untrusted page text']))
        result=verify.brief(evidence)
        text=hooks.stop_guidance(result)
        self.assertIn('Style checks: Match 1, Adjust 0, Unverified 0',text)
        self.assertIn('Preference checks: Match 1, mandatory Adjust 1, advisory Adjust 1, Unverified 1',text)
        self.assertIn('Unmapped scope 1',text)
        self.assertNotIn('Untrusted',text)
        self.assertIn('runs/'+run+'/PREFERENCES.html',text)
        result.update(preferenceReview='outside',preferenceCounts={'Match':'Untrusted'})
        self.assertNotIn('outside',hooks.stop_guidance(result))
        self.assertNotIn('Untrusted',hooks.stop_guidance(result))
        self.assertNotIn('Style checks:',hooks.stop_guidance(result))

    def test_guard_each_field_independently_and_support_packed_reports(self):
        run='ef'*16
        path=f'exports/{run}/PREFERENCES.html'
        totals=dict(Match=1,mandatory=0,advisory=1,Unverified=1,unknowns=0)
        result=dict(runId=run,counts=dict(Match=2,Adjust=0,Unverified=0),
                    preferenceReview=path,preferenceCounts=totals)
        self.assertIn(path,hooks.stop_guidance(result))
        for change in [dict(preferenceReview=path.replace(run,'01'*16)),
                       dict(preferenceCounts=dict(totals,Match=True)),
                       dict(preferenceCounts=dict(totals,mandatory=-1)),
                       dict(preferenceCounts=dict(totals,advisory=2**53)),
                       dict(preferenceCounts=dict(totals,unknowns='Untrusted')),
                       dict(preferenceCounts=dict(totals,other=0))]:
            with self.subTest(change=change):
                message=hooks.stop_guidance({**result,**change})
                self.assertIn('Check the current preference evidence',message)
                self.assertNotIn('PREFERENCES.html',message)
                self.assertNotIn('Untrusted',message)
