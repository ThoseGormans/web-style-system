"""Recovery and conflict cases use actual temporary CSS files and local storage."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
import correction_transaction as tx
import correction_policy as policy
import verify_state as vs
from correction_policy_test import setup_training


class TransactionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = vs.storage(self.root)
        self.css = self.root/'site/header.css'
        setup_training(self.root, self.home)
        self.before = b'/* keep */\r\nh1 { font-size: 14px; }\r\n'
        self.after = self.before.replace(b'14px', b'16px')
        self.css.write_bytes(self.before)
        self.stages = []
        self.details = dict(edit='a'*32, cause='header:size', rule='TABLE-01',
                            original='b'*32, affected=['orders', 'returns'])
        self.configure()

    def configure(self, mode='automatic'):
        policy.configure(self.root,self.home,mode,['TABLE-01'],['site/header.css'])

    def verify(self, stage):
        self.stages.append((stage, self.css.read_bytes()))
        return {'run': ('c' if stage=='corrected' else 'd')*32, 'passed': stage=='corrected'}

    def run_tx(self, **updates):
        args = dict(self.details, file='site/header.css', before=self.before, after=self.after,
                    guard=lambda:True, verify=self.verify)
        return tx.execute(self.root, self.home, **{**args, **updates})

    def test_preview_is_exact_and_no_source_change(self):
        self.configure('preview')
        stamp = self.css.stat().st_mtime_ns
        row = self.run_tx()
        self.assertEqual(row['status'], 'preview')
        self.assertIn('-h1 { font-size: 14px; }', row['patch'])
        self.assertIn('+h1 { font-size: 16px; }', row['patch'])
        self.assertEqual((self.css.read_bytes(), self.css.stat().st_mtime_ns), (self.before, stamp))
        self.assertEqual(self.stages, [])

    def test_single_attempt_and_later_recurring_defect(self):
        first = self.run_tx()
        self.assertEqual((first['status'], first['corrected']), ('verified','c'*32))
        self.assertEqual(self.css.read_bytes(), self.after)
        self.assertEqual(self.run_tx(), first)
        self.assertEqual(self.stages, [('corrected', self.after)])
        self.css.write_bytes(self.before)
        later = self.run_tx(edit='e'*32)
        self.assertNotEqual(later['id'], first['id'])
        self.assertEqual(tx.history(self.home), [first, later])

    def test_rejection_when_rules_or_evidence_stale(self):
        for index, args in enumerate(({'rule':'other'}, {'guard': lambda:False},
                                      {'before':b'old'}, {'file':'site/other.css'})):
            item = self.run_tx(edit=f'{index:032x}', **args)
            self.assertEqual(item['status'], 'rejected')
            self.assertFalse(item['attempted'])
        self.assertEqual(self.css.read_bytes(), self.before)
        self.assertEqual(self.stages, [])

    def test_revoke_during_guard(self):
        def disable():
            policy.configure(self.root,self.home,'verify')
            return True
        self.assertEqual(self.run_tx(guard=disable)['status'], 'rejected')
        self.assertEqual(self.css.read_bytes(), self.before)

    def test_editor_during_guard_is_preserved(self):
        def edit():
            self.css.write_bytes(b'user edit')
            return True
        self.assertEqual(self.run_tx(guard=edit)['status'], 'rejected')
        self.assertEqual(self.css.read_bytes(), b'user edit')
        self.assertEqual(self.stages, [])

    def test_success_claim_requires_fresh_run_and_explicit_pass(self):
        for index, result in enumerate(({'run':'b'*32,'passed':True}, {'run':'e'*32,'passed':1}, None)):
            def bad_result(stage):
                return result if stage=='corrected' else self.verify(stage)
            row = self.run_tx(edit=f'{index:032x}',verify=bad_result)
            self.assertEqual(row['status'], 'rolledBack')
            self.assertEqual(self.css.read_bytes(), self.before)
            self.assertEqual(row['restored'], 'd'*32)

    def test_rollback_reverifies_original_and_cannot_loop(self):
        def fail(stage):
            return dict(self.verify(stage), passed=False)
        row = self.run_tx(verify=fail)
        self.assertEqual(self.run_tx(), row)
        self.assertEqual(self.stages, [('corrected', self.after), ('restored', self.before)])
        self.assertEqual((row['status'], row['corrected'], row['restored']),
                         ('rolledBack','c'*32,'d'*32))
        self.assertEqual(self.css.read_bytes(), self.before)

    def test_capture_error_is_rolled_back_without_leaking_details(self):
        def outage(stage):
            if stage=='corrected':
                raise OSError('private detail')
            return self.verify(stage)
        row = self.run_tx(verify=outage)
        self.assertEqual(row['status'], 'rolledBack')
        self.assertNotIn('private detail', str(tx.history(self.home)))
        self.assertEqual(self.stages, [('restored', self.before)])

    def test_conflicting_edit_during_capture_never_overwritten(self):
        def edit(stage):
            result = self.verify(stage)
            self.css.write_bytes(b'unrelated user content')
            return result
        row = self.run_tx(verify=edit)
        self.assertEqual(row['status'], 'conflict')
        self.assertEqual(self.css.read_bytes(), b'unrelated user content')
        self.assertTrue(row['reason'])
        self.assertEqual(len(self.stages), 1)

    def test_interrupted_transaction_restores_before_reverification_once(self):
        def interrupt(stage):
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.run_tx(verify=interrupt)
        self.assertEqual(self.css.read_bytes(), self.after)
        rows = tx.recover(self.root, self.home, self.verify)
        self.assertEqual(rows[0]['status'], 'rolledBack')
        self.assertTrue(rows[0]['interrupted'])
        self.assertEqual(tx.recover(self.root, self.home, self.verify), [])
        self.assertEqual(self.stages, [('restored', self.before)])
        self.assertEqual(self.run_tx(), rows[0])

    def test_recovery_distinguishes_restored_bytes_from_verified_measurements(self):
        for index, passed in enumerate((False, True)):
            with self.subTest(passed=passed):
                def interrupt(stage):
                    raise KeyboardInterrupt
                with self.assertRaises(KeyboardInterrupt):
                    self.run_tx(edit=f'{index:032x}', verify=interrupt)
                def recheck(stage):
                    self.assertEqual(stage, 'restored')
                    return dict(self.verify(stage), passed=passed)
                row, = tx.recover(self.root, self.home, recheck)
                self.assertEqual(self.css.read_bytes(), self.before)
                self.assertEqual(row['status'], 'rolledBack')
                self.assertEqual(row['restored'], 'd'*32)
                self.assertIs(tx.history(self.home)[-1].get('restorationVerified'), passed)
                if not passed:
                    self.assertIn('Verify again', row['reason'])

    def test_interrupt_then_edited_content_requires_manual_recovery(self):
        with self.assertRaises(KeyboardInterrupt):
            self.run_tx(verify=lambda stage: (_ for _ in ()).throw(KeyboardInterrupt))
        self.css.write_bytes(b'new main')
        rows = tx.recover(self.root, self.home, self.verify)
        self.assertEqual(rows[0]['status'], 'conflict')
        self.assertEqual(self.css.read_bytes(), b'new main')
        self.assertEqual(self.stages, [])

    def test_nested_writer_refused(self):
        def nested(stage):
            with self.assertRaises(ValueError):
                self.run_tx(edit='e'*32)
            return self.verify(stage)
        self.assertEqual(self.run_tx(verify=nested)['status'], 'verified')
        self.assertEqual(len(tx.history(self.home)), 1)

    def test_failed_publication_preserves_bytes_and_records_attempt(self):
        move = tx.move_new
        def fail(src, dst):
            if src.suffix == '.stage':
                raise PermissionError
            move(src, dst)
        with patch.object(tx, 'move_new', fail):
            row = self.run_tx()
        self.assertEqual(row['status'], 'rejected')
        self.assertTrue(row['attempted'])
        self.assertEqual(self.css.read_bytes(), self.before)
        self.assertEqual(self.run_tx(), row)
        self.assertEqual(self.stages, [])

    def test_writer_creating_destination_between_moves_wins(self):
        move = tx.move_new
        def competing(src, dst):
            if src.suffix == '.stage':
                self.css.write_bytes(b'competing editor')
            move(src, dst)
        with patch.object(tx, 'move_new', competing):
            row = self.run_tx()
        self.assertEqual(row['status'], 'conflict')
        self.assertEqual(self.css.read_bytes(), b'competing editor')
        self.assertEqual(self.stages, [])
        self.css.write_bytes(self.before)
        self.assertEqual(self.run_tx(edit='e'*32)['status'], 'rejected')

    def test_changed_permissions_on_restart_require_manual_recovery(self):
        def interrupt(stage):
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.run_tx(verify=interrupt)
        policy.configure(self.root, self.home, 'verify')
        row = tx.recover(self.root, self.home, self.verify)[0]
        self.assertEqual(row['status'], 'conflict')
        self.assertEqual(self.css.read_bytes(), self.after)
        self.assertEqual(self.stages, [])

    def test_editor_removal_during_capture_is_not_reversed(self):
        def remove(stage):
            self.css.unlink()
            return {'run':'c'*32, 'passed':False}
        self.assertEqual(self.run_tx(verify=remove)['status'], 'conflict')
        self.assertFalse(self.css.exists())

    def test_restart_after_new_setup_does_not_reuse_old_write_permission(self):
        def interrupt(stage):
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.run_tx(verify=interrupt)
        path = self.home/'config.json'
        vs.save(path, dict(vs.load(path), setupAt='new installation'))
        self.assertEqual(tx.recover(self.root, self.home, self.verify)[0]['status'], 'conflict')
        self.assertEqual(self.css.read_bytes(), self.after)

    def test_rollback_recheck_conflict_disables_later_writes(self):
        def fail(stage):
            result = self.verify(stage)
            if stage=='restored':
                self.css.write_bytes(b'editor input')
            return dict(result, passed=False)
        row = self.run_tx(verify=fail)
        self.assertEqual(row['status'], 'conflict')
        self.assertEqual(self.css.read_bytes(), b'editor input')
        self.css.write_bytes(self.before)
        self.assertEqual(self.run_tx(edit='e'*32)['status'], 'rejected')

    def test_recovery_after_shutdown_mid_publication(self):
        move = tx.move_new
        def shutdown(src, dst):
            move(src, dst)
            if dst.suffix == '.original':
                raise KeyboardInterrupt
        with patch.object(tx,'move_new',shutdown), self.assertRaises(KeyboardInterrupt):
            self.run_tx()
        self.assertFalse(self.css.exists())
        recovered = tx.recover(self.root, self.home, self.verify)
        self.assertEqual(recovered[0]['status'], 'rolledBack')
        self.assertEqual(self.css.read_bytes(), self.before)
        self.assertEqual(self.stages, [('restored', self.before)])

    def test_lost_restoration_record_does_not_erase_user_work(self):
        def fail(stage):
            if stage == 'restored':
                raise KeyboardInterrupt
            return dict(self.verify(stage),passed=False)
        with self.assertRaises(KeyboardInterrupt):
            self.run_tx(verify=fail)
        self.assertEqual(self.css.read_bytes(), self.before)
        self.css.write_bytes(b'editor input')
        self.assertEqual(tx.recover(self.root, self.home, self.verify)[0]['status'], 'conflict')
        self.assertEqual(self.css.read_bytes(), b'editor input')

    def test_invalid_summary_metadata_cannot_change_css(self):
        row = self.run_tx(changes=[{'property':'font-size','from':'14px','to':'<script>'}])
        self.assertEqual(row['status'], 'rejected')
        self.assertEqual(self.css.read_bytes(), self.before)

    def test_missing_journal_does_not_reactivate_old_authority(self):
        self.run_tx()
        (self.home/tx.FILE).unlink()
        self.css.write_bytes(self.before)
        with self.assertRaises(ValueError):
            self.run_tx(edit='e'*32)
        self.assertEqual(self.css.read_bytes(), self.before)

    def test_replaying_valid_applied_record_cannot_undo_verified_source(self):
        def capture(stage):
            self.applied = vs.load(self.home/tx.FILE)
            return self.verify(stage)
        self.assertEqual(self.run_tx(verify=capture)['status'], 'verified')
        vs.save(self.home/tx.FILE, self.applied)
        with self.assertRaises(ValueError):
            tx.recover(self.root, self.home, self.verify)
        self.assertEqual(self.css.read_bytes(), self.after)
        self.assertEqual(len(self.stages), 1)

    def test_resaved_conflict_does_not_lift_write_hold(self):
        def conflict(stage):
            self.css.write_bytes(b'editor input')
            return self.verify(stage)
        self.assertEqual(self.run_tx(verify=conflict)['status'], 'conflict')
        doc = vs.load(self.home/tx.FILE)
        doc['events'][0]['status'] = 'skipped'
        vs.save(self.home/tx.FILE, doc)
        self.css.write_bytes(self.before)
        with self.assertRaises(ValueError):
            self.run_tx(edit='e'*32)
        self.assertEqual(self.css.read_bytes(), self.before)

    @unittest.skipUnless(sys.platform == 'win32', 'Windows open-file replacement semantics')
    def test_brief_journal_reader_does_not_repeat_or_undo_edit(self):
        self.check_brief_reader(tx.FILE)

    @unittest.skipUnless(sys.platform == 'win32', 'Windows open-file replacement semantics')
    def test_brief_head_reader_does_not_repeat_or_undo_edit(self):
        self.check_brief_reader(tx.HEAD)

    @unittest.skipUnless(sys.platform == 'win32', 'Windows open-file replacement semantics')
    def test_brief_stage_reader_does_not_repeat_or_undo_edit(self):
        self.check_brief_reader(tx.STAGE)

    def check_brief_reader(self, name):
        replace = Path.replace
        blocked = []

        def observe(source, target):
            observed = source if name == tx.STAGE else target
            if observed.name == name and not blocked and self.css.read_bytes() == self.after:
                with observed.open('rb'):
                    try:
                        return replace(source, target)
                    except PermissionError as error:
                        blocked.append(error.winerror)
                        raise
            return replace(source, target)

        with patch.object(Path, 'replace', observe):
            result = self.run_tx()
        self.assertEqual(len(blocked), 1)
        self.assertEqual(result['status'], 'verified')
        self.assertEqual(tx.history(self.home), [result])
        self.assertEqual(self.run_tx(), result)
        self.assertEqual(self.stages, [('corrected', self.after)])
        self.assertEqual(self.css.read_bytes(), self.after)

    def test_persistent_contention_preserves_readable_stage_without_republishing(self):
        staged, path, expected = self.stage_checkpoint()
        error = PermissionError()
        error.winerror = 32
        with patch.object(Path, 'replace', side_effect=error) as move:
            with self.assertRaises(PermissionError):
                tx.publish(self.home, staged, path, expected)
        self.assertEqual(move.call_count, 2)
        self.assertEqual(tx.checkpoint(self.home)[0], self.home/tx.STAGE)
        self.assertFalse((self.home/tx.FILE).exists())
        self.assertEqual(self.css.read_bytes(), self.before)

    def stage_checkpoint(self):
        staged = self.home/tx.STAGE
        expected = vs.digest([])
        vs.save(staged, [])
        vs.save(self.home/tx.HEAD, expected)
        return staged, self.home/tx.FILE, expected

    def test_changed_checkpoint_cannot_be_published_on_retry(self):
        for name in (tx.STAGE, tx.HEAD):
            with self.subTest(name=name):
                staged, path, expected = self.stage_checkpoint()
                changed = self.home/'changed'
                vs.save(changed, 'changed')

                def change(*_):
                    (self.home/name).write_bytes(changed.read_bytes())
                    error = PermissionError()
                    error.winerror = 5
                    raise error

                with patch.object(Path, 'replace', side_effect=change) as move:
                    with self.assertRaisesRegex(ValueError, 'checkpoint changed'):
                        tx.publish(self.home, staged, path, expected)
                self.assertEqual(move.call_count, 1)
                self.assertFalse(path.exists())

    def test_interrupted_journal_publication_keeps_recoverable_checkpoint(self):
        save = vs.save
        def stop_at_head(path, data):
            save(path, data)
            if path.name == 'corrections-head.v6.json' and self.css.read_bytes() == self.after:
                raise KeyboardInterrupt
        with patch.object(vs, 'save', stop_at_head), self.assertRaises(KeyboardInterrupt):
            self.run_tx()
        self.assertEqual(tx.history(self.home)[0]['status'], 'applied')
        row, = tx.recover(self.root, self.home, self.verify)
        self.assertEqual(row['status'], 'rolledBack')
        self.assertEqual(self.css.read_bytes(), self.before)
        self.assertEqual(tx.history(self.home), [row])

    def test_skip_and_damaged_history(self):
        row = tx.skip(self.home, **self.details, reason='No approved reference')
        self.assertFalse(row['eligible'])
        self.assertEqual(self.run_tx(), row)
        (self.home/tx.FILE).write_bytes(b'{}')
        with self.assertRaises(ValueError):
            self.run_tx(edit='e'*32)
        self.assertEqual(self.css.read_bytes(), self.before)
