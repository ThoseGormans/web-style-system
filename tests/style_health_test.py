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

    def test_preservation_alias_overrides_ordinary_counts(self):
        # The preservation bundle takes precedence over the ordinary Verify scan.
        result=health.record(self.home,report(extra=dict(affectedPages=4,pagesCaptured=4,
                             pagesVerified=3,equivalentPages=2,unverifiedPages=1)))
        m=result['metrics']
        self.assertEqual((m['verifiedPages'],m['coverage'],m['visualEquivalence']),(3,75,66.66))

    def test_incompatible_counts_cannot_create_success(self):
        for changes in [dict(capturedPages=1),dict(capturedPages=3),dict(unverifiedPages=1),
                        dict(verifiedPages=3),dict(verifiedPages=2,pagesVerified=1),dict(equivalentPages=3)]:
            with self.subTest(changes=changes):
                data=health.record(self.home,report(extra=dict(equivalentPages=2)|changes))
                self.assertFalse(data['complete'])
                self.assertFalse({'coverage','compliance','visualEquivalence'} & data['metrics'].keys())
        failed=health.record(self.home,report(extra=dict(attempts=1,verified=1,rollbacks=1)))
        self.assertNotIn('repairSuccess',failed['metrics'])

    def test_rejected_head_write_preserves_history(self):
        from unittest.mock import patch
        def fail(path,data):
            if path.name==health.HEAD:
                raise OSError('failed write')
            vs.save(path,data)
        for count in (0,1):
            with self.subTest(count=count), tempfile.TemporaryDirectory() as directory:
                home=vs.storage(Path(directory).resolve())
                if count:
                    health.record(home,report())
                before=health.snapshot(home)
                with patch.object(health,'save',fail), self.assertRaises(OSError):
                    health.record(home,report())
                self.assertEqual(health.snapshot(home),before)
                health.record(home,report())
                self.assertEqual(health.snapshot(home)['observations'],count+1)

    def test_invalid_anchor_cannot_bypass_digest(self):
        health.record(self.home,report())
        vs.save(self.home/health.HEAD,None)
        self.assertEqual(health.snapshot(self.home),dict(status='Unverified'))

    def test_new_finding_links_and_truncated_history(self):
        initial=health.record(self.home,report())
        for _ in range(12):
            health.record(self.home,report())
        latest=report()
        latest['findings'].append(dict(id='F2',kind='hardcoded-value',path='site/base.css'))
        health.record(self.home,latest)
        snapshot=health.snapshot(self.home)
        self.assertEqual(snapshot['baseline'],health.summary(initial))
        self.assertEqual((len(snapshot['history']),snapshot['observations']),(12,14))
        self.assertEqual([f['id'] for f in snapshot['current']['findings'] if f.get('new')],['F2'])

    def test_ambiguous_previous_identifiers_hide_new_count(self):
        duplicate=report()
        duplicate['findings']*=2
        health.record(self.home,duplicate)
        self.assertNotIn('newDeviations',health.record(self.home,report())['metrics'])

    def test_source_gaps_are_distinct_and_unmapped_gaps_remain_unknown(self):
        import style_scan
        root=self.home.parents[2]
        site=root/'site'
        site.mkdir()
        page=site/'orders.html'
        page.write_text('<link rel="stylesheet" href="base.css"><button>Save</button>')
        sheet=site/'base.css'
        sheet.write_text('button{color:red}')
        def scan():
            return style_scan.scan(root,['site'],[dict(id='orders',file='site/orders.html')])
        clean=health.record(self.home,scan())
        self.assertEqual(clean['metrics']['unverifiedSources'],0)
        sheet.write_text('button{content:"sample";padding:/**/12px}')
        gaps=scan()
        self.assertGreaterEqual(len(gaps['gaps']),2)
        value=health.record(self.home,gaps)
        self.assertEqual(value['metrics']['unverifiedSources'],1)
        self.assertEqual([s['path'] for s in value['sources'] if s.get('unverified')],['site/base.css'])
        gaps['gaps'].append('inaccessible source')
        self.assertNotIn('unverifiedSources',health.record(self.home,gaps)['metrics'])
        self.assertFalse(health.record(self.home,report(extra={'unverifiedSources':-1}))['complete'])
