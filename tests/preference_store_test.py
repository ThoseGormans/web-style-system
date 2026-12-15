"""Synthetic local owner decisions, never real authorization."""
from unittest.mock import patch
from base64 import b64encode
from io import BytesIO
from PIL import Image
import os
import shutil
import tempfile
from pathlib import Path

from verify_state_test import Fixture, vs
import preference_choices as choices
import preference_store as store


def picture(color):
    stream=BytesIO()
    Image.new('RGB',(8,8),color).save(stream,format='PNG')
    return 'data:image/png;base64,'+b64encode(stream.getvalue()).decode()


PROOF=dict(name='Harbor',unknowns=[],comparisons={'d1':dict(current=picture('red'),proposed=picture('blue'))})


def rule(kind='required'):
    return dict(id='d1',family='disclosure',pattern='inline',task='Secondary details',
                pages=['orders','returns'],decision=kind,reason='Reduce navigation')


class Preferences(Fixture):
    def setUp(self):
        super().setUp()
        self.home=vs.storage(self.root)

    def apply(self, rules, **kwargs):
        p=store.preview(self.home,rules,evidence=PROOF,**kwargs)
        return store.record(self.home,p,p['reviewed'])

    def test_partial_and_defer_preserve_previous(self):
        first=self.apply([rule()])
        pending=dict(rule('undecided'),id='d2',pages=['shipments'])
        second=self.apply([pending])
        self.assertIn(rule(),second['rules'])
        self.assertIn(pending,second['rules'])
        self.assertEqual(first['version'],'v1')
        self.assertEqual(self.original,self.header.read_text())
        for output in second['outputs'].values():
            self.assertIn('v2',output)
        self.assertFalse(store.applicable(pending,'shipments'))

    def test_no_silent_widening_or_conflict(self):
        first=self.apply([rule()])
        with self.assertRaises(ValueError):
            self.apply([dict(rule('prohibited'),id='other')])
        with self.assertRaises(ValueError):
            self.apply([dict(rule(),pages=['outside'])])
        self.assertEqual(first,store.active(self.home))

    def test_replay_changed_input_and_source(self):
        before=store.preview(self.home,[rule()],evidence=PROOF)
        with self.assertRaises(ValueError):
            store.record(self.home,before,'yes')
        self.edit()
        with self.assertRaises(ValueError):
            store.record(self.home,before,before['reviewed'])
        self.assertIsNone(store.active(self.home))
        current=store.preview(self.home,[rule()],evidence=PROOF)
        current['outputs']['css']='body{}'
        with self.assertRaises(ValueError):
            store.record(self.home,current,current['reviewed'])
        self.apply([rule('preferred')])
        with self.assertRaises(ValueError):
            store.record(self.home,before,before['reviewed'])

    def test_project_boundary_and_copied_store(self):
        other=Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        shutil.copytree(self.root,other,dirs_exist_ok=True)
        h=other/vs.PRIVATE
        p=store.preview(self.home,[rule()],evidence=PROOF)
        with self.assertRaises(ValueError):
            store.record(h,p,p['reviewed'])
        self.apply([rule()])
        shutil.copyfile(self.home/store.FILE,h/store.FILE)
        with self.assertRaises(ValueError):
            store.active(h)

    def test_crash_then_rollback_and_disable(self):
        first=self.apply([rule()])
        with patch('verify_state.atomic',side_effect=OSError),self.assertRaises(OSError):
            self.apply([rule('prohibited')])
        self.assertEqual(store.active(self.home),first)
        self.apply([rule('prohibited')])
        restored=self.apply([],action='rollback',target='v1')
        self.assertEqual(restored['rules'],first['rules'])
        self.assertNotEqual(first['digest'],restored['digest'])
        self.assertIsNone(self.apply([],action='disable'))
        self.assertEqual(len(store.history(self.home)),4)

    def test_tamper_preserving_timestamp(self):
        self.apply([rule()])
        p=self.home/store.FILE
        stamp=p.stat()
        p.write_bytes(p.read_bytes().replace(b'Reduce',b'REDUCE'))
        os.utime(p,ns=(stamp.st_atime_ns,stamp.st_mtime_ns))
        with self.assertRaises(ValueError):
            store.active(self.home)

    def test_scope_expiry_and_removal(self):
        exp='2032-02-01T00:00:00Z'
        r=dict(rule(),exceptions=[dict(page='orders',expires=exp,reason='Pilot')])
        self.apply([r])
        now='2032-01-31T23:59:59Z'
        self.assertFalse(store.applicable(r,'orders',now))
        self.assertTrue(store.applicable(r,'returns',now))
        self.assertTrue(store.applicable(r,'orders',exp))
        self.assertNotEqual(store.identity(self.home,now),store.identity(self.home,exp))
        revision=self.apply([rule()])
        self.assertEqual(revision['revised'],[r])
        self.assertTrue(store.applicable(store.active(self.home)['rules'][0],'orders',now))

    def test_missing_visual_and_deleted_journal(self):
        p=store.preview(self.home,[rule()])
        with self.assertRaises(ValueError):
            store.record(self.home,p,p['reviewed'])
        self.apply([rule()])
        (self.home/store.FILE).unlink()
        with self.assertRaises(ValueError):
            store.active(self.home)

    def test_interrupted_initial_publish_can_retry(self):
        def crash(path,data):
            if path.name==store.FILE:
                raise OSError()
            vs.save(path,data)
        with patch.object(store,'save',side_effect=crash),self.assertRaises(OSError):
            self.apply([rule()])
        self.assertIsNone(store.active(self.home))
        self.assertEqual(self.apply([rule()])['version'],'v1')

    def test_context_rebinding_and_preserved_guide(self):
        import json
        first=self.apply([rule()])
        self.assertIn(PROOF['comparisons']['d1']['current'],first['outputs']['guide'])
        plan=self.plan
        plan['context']['role']='maintainer'
        (self.root/'plan.json').write_text(json.dumps(plan))
        with self.assertRaises(ValueError):
            store.validate_scope(first,plan)
        with self.assertRaises(ValueError):
            self.apply([dict(rule('undecided'),id='new',pages=['shipments'])])
        renewed=self.apply([rule()])
        store.validate_scope(renewed,plan)
        self.assertNotEqual(first['digest'],renewed['digest'])

    def test_opt_out_when_plan_is_damaged(self):
        self.apply([rule()])
        (self.root/'plan.json').unlink()
        self.assertIsNone(self.apply([],action='disable'))

    def test_reject_private_details(self):
        with self.assertRaises(ValueError):
            self.apply([dict(rule(),reason='E:'+ '/Personal/')])

    def test_malformed_visual(self):
        bad=dict(PROOF,comparisons={'d1':{'current':picture('blue'),'proposed':'data:image/png;base64,YQ=='}})
        p=store.preview(self.home,[rule()],evidence=bad)
        with self.assertRaises(ValueError):
            store.record(self.home,p,p['reviewed'])
        self.assertIsNone(store.active(self.home))

    def test_deletion_or_reversion_against_saved_verification(self):
        self.apply([rule()])
        previous={key:(self.home/key).read_bytes() for key in (store.FILE,store.MARKER)}
        latest=self.apply([rule('prohibited')])
        vs.save(self.home/'state.json',dict(source=dict(preferenceHead=latest['digest'])))
        for key,data in previous.items():
            (self.home/key).write_bytes(data)
        with self.assertRaises(ValueError):
            store.active(self.home)
        for key in previous:
            (self.home/key).unlink()
        with self.assertRaises(ValueError):
            store.active(self.home)

    def test_disable_requires_deliberate_reapproval(self):
        self.apply([rule()])
        self.apply([],action='disable')
        with self.assertRaises(ValueError):
            self.apply([dict(rule(),id='d2',pages=['shipments'])])
        self.assertIsNone(store.active(self.home))
        self.assertEqual(self.apply([rule()])['version'],'v3')

    def test_input_changes_during_publication(self):
        first=self.apply([rule()])
        def late_edit(path,data):
            vs.save(path,data)
            if path.name==store.MARKER:
                self.edit()
        with patch.object(store,'save',side_effect=late_edit),self.assertRaises(ValueError):
            self.apply([rule('prohibited')])
        self.assertEqual(first,store.active(self.home))

    def test_sheet_recheck_rejects_late_replacement(self):
        p=store.preview(self.home,[rule()],evidence=PROOF)
        with self.assertRaises(ValueError):
            store.record(self.home,p,p['reviewed'],recheck=lambda:False)
        self.assertIsNone(store.active(self.home))
        first=store.record(self.home,p,p['reviewed'],recheck=lambda:True)
        self.assertEqual(first['version'],'v1')

    def test_replace_preserves_other_consumers(self):
        self.apply([rule()])
        replacement=dict(rule(),id='d2',pattern='navigation',pages=['orders'])
        with self.assertRaises(ValueError):
            store.preview(self.home,[replacement],superseded=['d1'])
        keep=dict(rule(),id='d3',pages=['returns'])
        evidence=dict(PROOF,comparisons={k:PROOF['comparisons']['d1'] for k in ('d2','d3')})
        p=store.preview(self.home,[replacement,keep],superseded=['d1'],evidence=evidence)
        self.assertEqual(p['removed'],[rule()])
        result=store.record(self.home,p,p['reviewed'])
        self.assertEqual(result['rules'],[replacement,keep])

    def test_language(self):
        self.assertEqual(choices.interpret('I like expanders')['decision'],'preferred')
        self.assertEqual(choices.interpret('Do not use expanders')['decision'],'prohibited')
        self.assertIn('question',choices.interpret('No expanders here'))
        self.assertIn('question',choices.interpret('I like expanders except here'))
