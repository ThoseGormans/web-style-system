
"""Exercise supported entry points. Never synthesize live-host evidence here."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from directory_link import directory_link
from verify_cli_test import Command, SCRIPTS, vs
import verify
import verify_metrics


class PrivateLabels(unittest.TestCase):
    def test_privacy_prefilters_preserve_path_and_credential_boundaries(self):
        for value in ('/uSeRs/fiction', '/hOmE/test', r'Z:\folder', 'a:/task', 'Bearer\t' + 'a'*8,
                      'auth0|example', 'PASSword = x', 'https://a:b@' + 'example.invalid',
                      'gh' + 'p_' + 'a'*20, 'github_' + 'pat_' + 'a'*20,
                      '-----BEGIN ' + 'RSA PRIVATE KEY-----'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                verify_metrics.safe([{'label': value}])
        with self.assertRaises(ValueError):
            verify_metrics.safe({'password': 'plain'})
        for label in ('abc123', 'référence', 'word:/path', 'go/homepage/', 'gh', 'https://example.invalid'):
            self.assertEqual(verify_metrics.safe(label), label)

    def test_unbroken_label_and_incomplete_address_finish_promptly(self):
        # Bound the probe in a child so a quadratic regression cannot hang discovery.
        probe = """
from verify_metrics import safe
for suffix in ('', '@local'):
    label = 'a' * 65536 + suffix
    if safe(label) != label:
        raise ValueError('Label changed')
"""
        subprocess.run([sys.executable, '-B', '-c', probe], cwd=SCRIPTS, timeout=10, check=True)

    def test_nested_identifiers_and_paths_are_still_private(self):
        for value in ('a@b.c', 'owner+label@sub.example.test', '-@x.y', 'é@x.y',
                      'a' * 65536 + '@x.y', r'Z:\private', '/HOME/example', '/Users/example'):
            with self.subTest(prefix=value[:12]):
                with self.assertRaises(ValueError):
                    verify_metrics.safe([{'label': value}])
                with self.assertRaises(ValueError):
                    verify_metrics.safe({value: 'label'})
        for value in ('@example.test', 'x@localhost', 'x @example.test', 'status-ok'):
            self.assertEqual(verify_metrics.safe(value), value)


class Dashboard(Command):
    def test_standard_grouping_reuses_the_run_identity(self):
        self.setup()
        self.call("run","--full",code=2)
        run=verify.receipt(self.home,vs.load(self.home/"state.json")["last"])
        style=run["standard"]
        run["impact"]["standard"]=vs.digest(style)
        with patch.object(verify_metrics,"digest",wraps=vs.digest) as hashed:
            current=verify_metrics.check_rows(run,"")
            known=sum(call.args[0] is style for call in hashed.call_args_list)
            hashed.reset_mock()
            del run["impact"]["standard"]
            legacy=verify_metrics.check_rows(run,"")
            fallback=sum(call.args[0] is style for call in hashed.call_args_list)
        self.assertGreater(len(current),1)
        self.assertEqual(current,legacy)
        self.assertEqual((known,fallback),(0,1))

    def test_linked_journal_cannot_replace_a_snapshot(self):
        self.setup()
        self.edit()
        self.call('run',code=2)
        outputs = [self.home/'dashboard.html', self.home/'dashboard-summary.v3.json']
        before = [p.read_bytes() for p in outputs]
        edits = self.home/'edits'
        backup = self.home/'saved-edits'
        edits.rename(backup)
        try:
            with tempfile.TemporaryDirectory() as outside, directory_link(edits, Path(outside)):
                self.assertIn('Linked', self.call('dashboard',code=3)['error'])
                self.assertEqual([p.read_bytes() for p in outputs], before)
                self.assertEqual(list(Path(outside).iterdir()), [])
        finally:
            backup.rename(edits)
        self.assertEqual(self.call('dashboard')['eligible'], 1)

    def test_prior_receipt_cannot_stand_in_for_an_intervening_miss(self):
        self.setup('codex')
        self.call('run','--full',code=2)
        self.edit()
        self.hook('PostToolUse')
        interrupted=vs.load(self.home/'state.json')['pending']
        self.hook('Interrupt')
        css=self.root/'site/header.css'
        css.write_bytes(css.read_bytes()+b' ')
        self.call('run',code=2)
        record=self.summary()['rows'][-1]
        journal=vs.load(self.home/'edits'/(record['id']+'.json'))
        self.assertEqual(journal.get('previous'),interrupted['source'])
        self.assertFalse(any(c.get('before') for c in record['checks']))

    def test_repeat_history_and_dashboard_preparation(self):
        self.setup()
        self.edit()
        self.call('run',code=2)
        self.call('run',code=2)
        self.call('dashboard')
        s=self.summary()
        self.assertEqual(len(s['rows']),2)
        self.assertEqual(s['all']['eligible'],1)
        self.assertEqual(s['rows'][1]['retryOf'],s['rows'][0]['id'])
        self.assertTrue(all(g['generation']['n']==1 for g in s['performance']))

    def test_duplicate_receipt_and_escaped_project_values(self):
        self.plan['context']['role']='</script><script>throw 42</script>'
        (self.root/'plan.json').write_text(json.dumps(self.plan))
        self.setup()
        self.edit()
        self.call('run',code=2)
        results=self.home/'results'
        (results/'extra.json').write_bytes(next(results.glob('*.json')).read_bytes())
        self.call('dashboard')
        s=self.summary()
        self.assertEqual([s['all']['duplicates'],s['all']['eligible']],[1,1])
        self.assertNotIn('<script>throw 42',(self.home/'dashboard.html').read_text())

    def test_branch_change_cannot_adopt_older_results(self):
        self.setup()
        self.edit()
        self.call('run',code=2)
        cfg=vs.load(self.home/'config.json')
        with patch.object(vs,'branch',return_value='synthetic-other'):
            verify.inventory(self.root,self.home,cfg,'audit',observe=True)
            from verify_metrics import collect
            s=collect(self.home)
        self.assertIsNone(s['all']['nativeRate'])
        self.assertEqual(s['all']['eligible'],0)
        self.assertFalse(any(p['evidence'] for p in s['pages']))

    def test_full_review_of_a_pending_page_still_checks_the_plan(self):
        self.setup()
        self.edit()
        self.call('dashboard')
        out=self.call('run','--full',code=2)
        self.assertEqual(set(out['affected']),{'orders','shipments','returns','about'})
        self.assertEqual(self.summary()['all']['eligible'],1)

    def test_source_loss_fails_closed(self):
        self.setup()
        self.edit()
        self.call('run',code=2)
        self.restore_header()
        self.call('dashboard')
        newest=vs.load(self.home/'state.json')['pending']
        (self.home/'edits'/(newest['id']+'.json')).write_text('{}')
        self.call('dashboard')
        s=self.summary()
        self.assertIsNone(s['all']['nativeRate'])
        self.assertIsNone(s['all']['automaticRate'])
        self.assertIsNone(s['current'])
        self.assertEqual(s['pages'][0]['status'],'Stale')

    def test_lost_interrupted_edit_cannot_improve_delivery(self):
        self.setup('codex')
        self.edit()
        self.hook('PostToolUse')
        first = next((self.home/'edits').glob('*.json'))
        self.hook('Interrupt')
        self.restore_header()
        self.call('hook','--host','codex',event=dict(hook_event_name='Stop',cwd=str(self.root),
                  session_id='synthetic',turn_id='2'))
        self.assertEqual(self.summary()['all']['nativeRate'], 50)
        saved = first.read_bytes()
        first.unlink()
        self.call('dashboard')
        s = self.summary()
        self.assertIsNone(s['all']['nativeRate'])
        self.assertIsNone(s['recent']['browserRate'])
        self.assertIsNone(s['current'])
        self.assertEqual(s['freshness'], 'Unknown')
        self.assertTrue(s['warnings'])
        first.write_bytes(saved)
        self.call('dashboard')
        self.assertEqual(self.summary()['all']['nativeRate'], 50)

    def test_separate_turn_does_not_inherit_prior_pages(self):
        self.setup('codex')
        self.edit()
        self.hook('PostToolUse')
        self.hook('Interrupt')
        about=self.root/'site/about.html'
        about.write_bytes(about.read_bytes()+b' ')
        self.call('hook','--host','codex',event=dict(hook_event_name='Stop',cwd=str(self.root),
                  session_id='synthetic',turn_id='next'))
        self.assertEqual(self.summary()['rows'][-1]['affected'],['about'])

    def test_receipt_survives_checkpoint_failure(self):
        self.setup('codex')
        self.edit()
        self.hook('PostToolUse')
        config=vs.load(self.home/'config.json')
        def fail(path,data):
            if path.name=='state.json' and data.get('last'):
                raise OSError('interrupted after receipt')
            vs.save(path,data)
        with patch.object(verify,'save',side_effect=fail), self.assertRaises(OSError):
            verify.run(self.root,self.home,config,'Stop')
        self.hook('Stop')
        self.assertEqual(len(list((self.home/'runs').iterdir())),1)

    def test_restarted_checkpoint_preserves_all_readable_reports(self):
        self.setup()
        self.edit()
        reports = [self.call('run',code=2)]
        self.restore_header()
        reports.append(self.call('run',code=2))
        (self.home/'state.json').write_text('broken')
        reports.append(self.call('run',code=2))
        self.call('dashboard')
        s = self.summary()
        self.assertCountEqual([r.get('run') for r in s['rows']], [r['runId'] for r in reports])
        self.assertIsNone(s['all']['nativeRate'])
        self.assertIsNone(s['current'])

    def test_before_checkpoint_failure_keeps_one_observation_on_retry(self):
        self.setup()
        self.edit()
        config = vs.load(self.home/'config.json')
        def fail(path,data):
            if path.name=='state.json' and data.get('pending'):
                raise OSError('interrupted before checkpoint')
            vs.save(path,data)
        with patch.object(verify,'save',side_effect=fail), self.assertRaises(OSError):
            verify.inventory(self.root,self.home,config,'PostToolUse',observe=True)
        first = next((self.home/'edits').glob('*.json'))
        out = self.call('run',code=2)
        self.assertEqual(list((self.home/'edits').glob('*.json')), [first])
        s = self.summary()
        self.assertEqual(s['all']['eligible'], 1)
        self.assertEqual(s['all']['manual'], 1)
        self.assertEqual(s['rows'][0]['observer'], 'PostToolUse')
        self.assertEqual(s['rows'][0]['run'], out['runId'])

    def test_unmatched_legacy_receipt_invalidates_denominator(self):
        self.setup('codex')
        self.edit()
        self.hook('Stop')
        # V2 had no sequence. A surviving receipt is evidence of a lost journal entry.
        vs.save(self.home/'results'/('a'*32+'.json'),dict(runId='b'*32,sha256='c'*64))
        self.call('dashboard')
        self.assertIsNone(self.summary()['all']['nativeRate'])

    def test_unassigned_legacy_edit_is_excluded_after_branch_change(self):
        self.setup()
        self.edit()
        self.call('dashboard')
        path = next((self.home/'edits').glob('*.json'))
        fields = 'changes indexChanges affected excluded gaps invalidate id source trigger time eligible'.split()
        legacy = {k:v for k,v in vs.load(path).items() if k in fields}
        vs.save(path,legacy)
        state = vs.load(self.home/'state.json')
        state.pop('sequence')
        state['pending'] = legacy
        vs.save(self.home/'state.json',state)
        self.call('dashboard')
        self.assertEqual(self.summary()['all']['uncertain'],1)
        with patch.object(vs,'branch',return_value='synthetic-other'):
            verify.inventory(self.root,self.home,vs.load(self.home/'config.json'),'audit',observe=True)
            from verify_metrics import collect
            s = collect(self.home)
        self.assertEqual(s['all']['eligible'],0)
        self.assertIsNone(s['all']['nativeRate'])
        self.assertTrue(s['warnings'])

    def test_exclusive_usage_only_with_a_bound_source(self):
        self.setup()
        self.edit()
        out=self.call('run',code=2)
        path=self.home/out['ledger']
        record=dict(schema='observation/3',runId=out['runId'],ledgerSha256=vs.file_hash(path),
                    scope='single-edit',turn=900,receipt=500,usage=dict(scope='exclusive-turn',
                    model='fictional',source='client',input=120,cached=90,output=30,cost=0.02,
                    currency='USD',pricingSource='https://example.invalid/pricing',pricingDate='2026-12-12'))
        path.with_name('observation.v3.json').write_text(json.dumps(record))
        self.call('dashboard')
        self.assertEqual(self.summary()['rows'][0]['usage']['input'],120)
        record['scope']='cumulative'
        path.with_name('observation.v3.json').write_text(json.dumps(record))
        self.call('dashboard')
        self.assertNotIn('usage',self.summary()['rows'][0])

    def test_unreliable_usage_cannot_supply_cost_or_erase_turn_time(self):
        from verify_metrics import observation
        ledger = self.root/'ledger.json'
        ledger.write_text('{}')
        record = dict(schema='observation/3',runId=self.root.name,ledgerSha256=vs.file_hash(ledger),
                      scope='single-edit',turn=900,receipt=500)
        tokens = dict(input=120,cached=90,output=30,model='fictional')
        price = dict(cost=0,currency='USD',pricingSource='Published rate card',pricingDate='2026-12-12')
        def observed(**changes):
            usage = dict(scope='exclusive-turn',source='client',**tokens,**price)
            usage.update(changes)
            (self.root/'observation.v3.json').write_text(json.dumps(dict(record,usage=usage)))
            result = observation(self.root,ledger)
            self.assertEqual((result.get('turn'),result.get('receipt')), (900,500))
            return result.get('usage')
        self.assertEqual(observed(), {**tokens,**price})
        for bad in [dict(pricingDate='2026-02-30'),dict(pricingDate=True),dict(pricingSource=' '),
                    dict(pricingSource={'label':'fictional'}),dict(currency=['USD']),dict(cost=-1),
                    dict(pricingSource='https://example.invalid/?key=private'),dict(currency=' '),
                    dict(cost=10**400),dict(pricingSource='example@example.invalid')]:
            with self.subTest(**bad):
                self.assertEqual(observed(**bad), tokens)
        for bad in [dict(model='  '),dict(scope='cumulative'),dict(input=2**53+1),
                    dict(cached=121),dict(output=True)]:
            with self.subTest(**bad):
                self.assertIsNone(observed(**bad))
        (self.root/'observation.v3.json').write_text(json.dumps(dict(record,usage=[])))
        self.assertEqual(observation(self.root,ledger), dict(turn=900,receipt=500))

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
