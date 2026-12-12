
"""Exercise supported entry points. Never synthesize live-host evidence here."""
import json
from unittest.mock import patch
from verify_cli_test import Command, vs
import verify


class Dashboard(Command):
    def test_legacy_observation_without_lifecycle_is_uncertain(self):
        self.setup('codex')
        self.edit()
        self.hook('PostToolUse')
        path=next((self.home/'edits').glob('*.json'))
        data=vs.load(path)
        data.pop('schema',None)
        vs.save(path,data)
        self.call('dashboard')
        self.assertEqual(self.summary()['all']['uncertain'],1)

    def summary(self):
        return vs.read_json(self.home/'dashboard-summary.v3.json')

    def test_no_edits_and_unseen_page(self):
        self.setup()
        self.call('dashboard')
        s=self.summary()
        self.assertEqual(s['all']['eligible'],0)
        self.assertIsNone(s['all']['browserRate'])
        self.assertEqual(len(s['pages']),4)
        self.assertTrue(all(p['status']=='Unknown' for p in s['pages']))

    def test_interruption_restoration_and_duplicate_callbacks(self):
        self.setup('codex')
        self.edit()
        self.hook('PostToolUse')
        self.hook('PostToolUse')
        self.call('dashboard')
        self.assertEqual(self.summary()['all']['pending'],1)
        self.hook('Interrupt')
        self.restore_header()
        event=dict(cwd=str(self.root),session_id='synthetic',turn_id='2')
        for hook in ('PostToolUse','Stop','Stop'):
            self.call('hook','--host','codex',event=dict(event,hook_event_name=hook))
        s=self.summary()
        self.assertEqual([r['outcome'] for r in s['rows']],['Missing','Incomplete'])
        self.assertEqual([s['all'][k] for k in ('native','missingChecks','Unverified','duplicates')],[1,3,3,0])
        self.assertEqual(s['all']['nativeRate'],50)
        self.assertEqual(s['rows'][-1]['kind'],'restored')
        self.assertEqual(s['pages'][-1]['status'],'Excluded')

    def test_pending_change_cannot_destroy_an_earlier_observation(self):
        self.setup()
        self.edit()
        self.call('dashboard')
        self.restore_header()
        self.assertEqual(self.call('dashboard')['eligible'],2)
        self.assertEqual(self.call('dashboard')['eligible'],2)
        self.assertEqual(self.summary()['all']['uncertain'],1)
        self.assertEqual(self.summary()['all']['missing'],1)

    def test_manual_remains_manual_and_stop_only_is_separate(self):
        self.setup('codex')
        self.edit()
        self.hook('PostToolUse')
        self.call('run',code=2)
        self.hook('Stop')
        self.restore_header()
        self.hook('Stop')
        totals=self.summary()['all']
        self.assertEqual([totals[k] for k in ('eligible','native','stopOnly','manual')],[2,1,1,1])

    def test_invalid_artifact_does_not_erase_inventory_or_offer_links(self):
        self.setup()
        self.edit()
        out=self.call('run',code=2)
        (self.home/out['ledger']).with_name('PAGE-VERIFICATION.md').write_text('damaged')
        self.call('dashboard')
        s=self.summary()
        self.assertEqual(s['all']['invalid'],1)
        self.assertEqual(s['all']['expected'],3)
        self.assertFalse(any(row['links'] for row in s['rows']))
        self.assertNotIn('runs/'+out['runId'],json.dumps(s))

    def test_failed_publication_preserves_previous_files_and_receipt(self):
        import verify_dashboard
        self.setup()
        self.call('dashboard')
        before=[p.read_bytes() for p in (self.home/'dashboard.html', self.home/'dashboard-summary.v3.json')]
        self.edit()
        def fail(path,data):
            if path.name=='dashboard.html':
                raise OSError('injected')
            vs.atomic(path,data)
        with patch.object(verify_dashboard,'atomic',side_effect=fail):
            with self.assertRaisesRegex(ValueError,'dashboard'):
                verify.run(self.root,self.home,vs.load(self.home/'config.json'),'manual')
        self.assertEqual(before,[p.read_bytes() for p in (self.home/'dashboard.html',self.home/'dashboard-summary.v3.json')])
        self.assertEqual(len(list((self.home/'results').glob('*.json'))),1)
        self.call('dashboard')
        self.assertEqual(self.summary()['all']['recorded'],1)

    def test_malformed_legacy_entry_no_executable_link(self):
        self.setup()
        (self.home/'edits/bad.json').write_text('[]')
        self.call('dashboard')
        self.assertTrue(self.summary()['warnings'])
        self.assertIsNone(self.summary()['all']['compliance'])
        self.assertNotIn(str(self.root),json.dumps(self.summary()))

    def test_deleted_page_and_unmapped_route(self):
        self.setup()
        (self.root/'site/about.html').rename(self.root/'site/info.html')
        self.call('dashboard')
        summary=self.summary()
        self.assertTrue(summary['pages'][-1]['deleted'])
        self.assertIn('site/info.html',summary['gaps'])
        self.assertEqual(summary['pages'][-1]['renamed'],'site/info.html')
