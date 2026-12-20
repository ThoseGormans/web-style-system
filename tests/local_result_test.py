"""Local lookup must never create verification evidence or revive a stale pass."""
import json
import subprocess
import sys
import runpy
from unittest.mock import patch

from verify_cli_test import Command, SCRIPTS, vs
from verify_capture_test import image, mock_capture
import verify


class LocalResult(Command):
    def test_damaged_interruption_still_blocks_lookup(self):
        self.recorded()
        old = next((self.home/'results').glob('*.json'))
        self.restore_header()
        self.call('run', code=2)
        old.unlink()
        interruptions = self.home/'interruptions'
        interruptions.mkdir(exist_ok=True)
        (interruptions/old.name).write_bytes(b'damaged')
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')

    def test_duplicate_of_older_result_does_not_hide_latest(self):
        self.recorded()
        old = next((self.home/'results').glob('*.json'))
        self.restore_header()
        current = self.call('run', code=2)
        old.with_name('a'*32+'.json').write_bytes(old.read_bytes())
        self.assertEqual(self.lookup(2)['runId'], current['runId'])

    def test_current_lookup_leaves_historical_reports_to_dashboard(self):
        old = self.recorded()
        self.restore_header()
        current = self.call('run', code=2)
        lookup = runpy.run_path(str(SCRIPTS/'local-result.py'))['current_result']
        old_report = (self.home/old['ledger']).parent/'PAGE-VERIFICATION.pdf'
        with patch.object(verify, 'file_hash', wraps=vs.file_hash) as hashed:
            self.assertEqual(lookup(self.root, self.home)['runId'], current['runId'])
            self.assertNotIn(old_report, [call.args[0] for call in hashed.call_args_list])
        old_report.write_bytes(b'damaged')
        import verify_metrics
        rows = verify_metrics.records(self.home, self.plan, vs.load(self.home/'state.json'), set())
        self.assertEqual(rows[0]['outcome'], 'Invalid')
        self.assertEqual(self.lookup(2)['runId'], current['runId'])
        next(p for p in (self.home/'edits').glob('*.json') if vs.load(p)['sequence']==1).unlink()
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')

    def test_newer_timestamp_on_prior_sequence_withholds_current_result(self):
        self.recorded()
        self.restore_header()
        self.call('run', code=2)
        path = next(p for p in (self.home/'edits').glob('*.json') if vs.load(p)['sequence']==1)
        vs.save(path, dict(vs.load(path), time='2099-01-01T00:00:00+00:00'))
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')

    def test_lookup_leaves_the_writer_available_during_scans(self):
        self.recorded()
        import verify_metrics
        original = verify_metrics.records
        def concurrent(*args):
            with vs.lock(self.home):
                return original(*args)
        main = runpy.run_path(str(SCRIPTS/'local-result.py'))['main']
        with patch.object(verify_metrics,'records',side_effect=concurrent) as scan, \
                patch.object(sys,'argv',['local-result.py']), patch('builtins.print'), \
                patch('pathlib.Path.cwd', return_value=self.root):
            self.assertEqual(main(), 0)
            scan.assert_called_once()

    def test_changes_during_read_withhold_the_result(self):
        run = self.recorded()
        import verify_metrics
        original = verify_metrics.records
        lookup = runpy.run_path(str(SCRIPTS/'local-result.py'))['current_result']
        def race(*args):
            rows = original(*args)
            (self.home/run['ledger']).parent.joinpath('PAGE-VERIFICATION.pdf').write_bytes(b'changed')
            return rows
        with patch.object(verify_metrics,'records',side_effect=race):
            self.assertIsNone(lookup(self.root, self.home))

    def test_other_branch_history_does_not_hide_current_receipt(self):
        self.recorded()
        self.edit()
        self.call('run', code=2)
        for path in (self.home/'edits').glob('*.json'):
            edit = vs.load(path)
            if edit['sequence']==1:
                vs.save(path,dict(edit,branch='another-branch'))
        self.assertEqual(self.lookup(2)['outcome'], 'Incomplete')

    def lookup(self, code):
        p = subprocess.run([sys.executable, '-B', str(SCRIPTS/'local-result.py')],
                           cwd=self.root, capture_output=True, text=True, timeout=15)
        self.assertEqual(p.returncode, code, p.stdout+p.stderr)
        self.assertFalse(p.stderr)
        return json.loads(p.stdout)

    def recorded(self, size='16px'):
        ref = self.root/'style/approved.png'
        ref.write_bytes(image(color='navy'))
        path = self.root/'style/approval.json'
        model = vs.read_json(path)
        model['references'] = {'TABLE-01': [
            dict(context=vs.context(self.plan, p),
                 image=dict(path='style/approved.png', sha256=vs.file_hash(ref)))
            for p in self.plan['pages'][:3]]}
        path.write_text(json.dumps(model))
        self.setup()
        self.header.write_text(self.original.replace('16px',size)+'\n')
        def capture(settings, ctx, revision, rules):
            return mock_capture(ctx, revision, size)
        with patch.object(verify.browser, 'capture', side_effect=capture):
            return verify.run(self.root, self.home, vs.load(self.home/'config.json'), 'manual')

    def test_no_setup_or_no_receipt(self):
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')
        self.assertFalse((self.root/vs.PRIVATE).exists())
        self.setup()
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')

    def test_unprotected_evidence_or_duplicate_receipt(self):
        self.recorded()
        ignore = self.home/'.gitignore'
        ignore.write_text('')
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')
        self.assertEqual(ignore.read_bytes(), b'')
        ignore.write_text('*\n')
        results = self.home/'results'
        (results/'duplicate.json').write_bytes(next(results.glob('*.json')).read_bytes())
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')

    def test_scoped_result_after_repeat_is_read_only(self):
        run = self.recorded()
        self.assertTrue(self.call('run')['reused'])
        def files():
            return {p:vs.file_hash(p) for p in self.home.rglob('*') if p.is_file()}
        before = files()
        result = self.lookup(0)
        self.assertEqual(result['outcome'], verify.PASS)
        self.assertEqual(result['counts'], dict(Match=3, Adjust=0, Unverified=0))
        self.assertEqual(result['runId'], run['runId'])
        self.assertEqual(result['producer'], 'manual')
        self.assertEqual(result['excluded'], ['about'])
        self.assertEqual(files(), before)
        self.edit()
        self.assertNotIn('counts',self.lookup(3))
        self.assertEqual(files(), before)

    def test_unresolved_results_remain_unresolved(self):
        self.recorded('14px')
        self.assertEqual(self.lookup(1)['counts']['Adjust'], 3)
        self.restore_header()
        self.call('run', code=2)
        self.assertEqual(self.lookup(2)['counts']['Unverified'], 3)

    def test_pending_change_then_revert_cannot_resurrect_pass(self):
        self.recorded()
        self.edit()
        self.call('dashboard')
        self.header.write_text(self.original+'\n')
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')

    def test_tampered_report_and_approval(self):
        run = self.recorded()
        report = (self.home/run['ledger']).parent/'PAGE-VERIFICATION.pdf'
        original = report.read_bytes()
        report.write_bytes(b'changed')
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')
        report.write_bytes(original)
        (self.root/'style/approved.png').write_bytes(image(color='red'))
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')

    def test_missing_journal_and_corrupt_state(self):
        self.recorded()
        state = self.home/'state.json'
        original = state.read_bytes()
        state.write_text('private invalid data')
        self.assertNotIn('private',json.dumps(self.lookup(3)))
        state.write_bytes(original)
        next((self.home/'edits').glob('*.json')).unlink()
        self.assertEqual(self.lookup(3)['outcome'], 'Unavailable')
