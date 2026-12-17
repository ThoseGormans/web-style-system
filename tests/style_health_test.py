"""Local Style Health projection integrity, privacy, and denominators."""
import json
from pathlib import Path
import tempfile
import unittest
from verify_state_test import SCRIPTS, vs
import style_health as health
import verify_dashboard


def report(**kw):
    return dict(dict(revision='a'*64,complete=True,
        sources=[dict(path='site/base.css',kind='css',ownership='shared',consumers=['orders'])],
        declarations=[dict(value="do-not-copy",selector='PRIVATE')],
        findings=[dict(id='F1',kind='duplicate-declaration',path='site/base.css',line=8,
                       severity='medium',property='color',consumers=['orders'])],
        gaps=[],metrics=dict(affectedPages=2,verifiedPages=2,compliant=3,assessed=3,
                             sharedTokens=2,eligibleTokens=3,attempts=0,verified=0)),**kw)


class Health(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home=vs.storage(Path(tmp.name).resolve())

    def test_empty_and_ratios(self):
        self.assertIsNone(health.snapshot(self.home))
        row=health.record(self.home,report())
        self.assertEqual(row['metrics']['compliance'],100)
        self.assertEqual(row['metrics']['tokenAdoption'],66.66)
        self.assertNotIn('repairSuccess',row['metrics'])
        self.assertNotIn('newDeviations',row['metrics'])
        self.assertEqual(health.snapshot(self.home,'b'*64),dict(status='Stale'))
        health.record(self.home,report(gaps=['unmapped']))
        value=health.snapshot(self.home)
        self.assertEqual(value['status'],'Partial')
        self.assertNotIn('compliance',value['current']['metrics'])
        self.assertEqual(value['baseline']['metrics']['compliance'],100)
        self.assertEqual(value['observations'],2)

    def test_unverified_scans(self):
        for changes in [dict(complete=False),dict(sources=[]),dict(extra={'unverifiedSources':1}),
                        dict(extra={'verifiedPages':1}),dict(extra={'affectedPages':0}),
                        dict(extra={'verifiedPages':4})]:
            self.assertNotIn('compliance',health.record(self.home,report(**changes))['metrics'])

    def test_counter_integrity(self):
        row=health.record(self.home,report(extra=dict(affectedPages=4,pagesVerified=3,
            verifiedPages=3,attempts=2,verified=1,memoryBytes=-4,cleanupMs=float('nan'),aiCalls=False,
            afterBytes=230,beforeBytes=220,equivalentPages=2,pagesCaptured=4)))
        m=row['metrics']
        self.assertEqual((m['coverage'],m['repairSuccess'],m['savedBytes'],m['capturedPages']),(75,50,-10,4))
        self.assertEqual(m['visualEquivalence'],66.66)
        self.assertEqual(m['unverifiedPages'],1)
        self.assertFalse({'memoryBytes','cleanupMs','aiCalls'} & m.keys())

    def test_integrity_and_private_values(self):
        health.record(self.home,report(sources=[dict(path='/home/user/secret.css',consumers=['user@example.test'])],
            findings=[dict(kind='<script>',recommendation='do-not-copy',path='../bad.css')]))
        raw=(self.home/health.INDEX).read_text()
        for text in ('<script>','secret.css','../bad','user@example.test','PRIVATE','do-not-copy'):
            self.assertNotIn(text,raw)
        payload=vs.load(self.home/health.INDEX)
        payload['current']['metrics']['compliance']=1
        vs.save(self.home/health.INDEX,payload)
        self.assertEqual(health.snapshot(self.home),dict(status='Unverified'))
        with self.assertRaises(ValueError):
            health.record(self.home,report())

    def test_refresh_and_new_findings(self):
        health.record(self.home,report())
        next_report=report()
        next_report['findings'].append(dict(id='F2',kind='hardcoded-value',path='site/base.css'))
        health.record(self.home,next_report)
        data=dict(rows=[],revision='a'*64,all=dict(eligible=0,recorded=0,automatic=0))
        verify_dashboard.render(self.home,data)
        dashboard=json.loads((self.home/'dashboard-summary.v3.json').read_text())
        self.assertEqual(dashboard['styleHealth']['current']['metrics']['newDeviations'],1)
        self.assertEqual(dashboard['styleHealth']['observations'],2)
        verify_dashboard.render(self.home,data)
        self.assertEqual(health.snapshot(self.home)['observations'],2)
