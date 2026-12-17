"""Real local files exercising the shared CSS writer. Browser evidence is tested separately."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
import style_transaction as tx
import verify_state as vs


class Migration(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = vs.storage(self.root)
        (self.root/'site').mkdir()
        self.css = '/* café */\r\n.a{color:red;color:red;}\r\n'
        self.paths = [self.root/name for name in ('site/a.css','site/b.css')]
        self.edits = []
        for i, path in enumerate(self.paths):
            path.write_bytes(self.css.encode())
            start = self.css.index('color')
            self.edits.append(dict(id=f'dup-{i}', path='site/'+path.name, kind='duplicate-declaration',
                                   start=start, end=start+10, before='color:red;', after=''))
        self.preview = self.prepare(self.edits)

    def prepare(self, edits):
        return tx.prepare(self.root, self.home, edits, 'fixture-revision')

    def approve(self, preview=None):
        p = preview or self.preview
        return tx.authorize(self.root,self.home,p,p['reviewed'],p['requiredScopes'],'owner')

    def run_batch(self, approval, verify, **kwargs):
        return tx.apply(self.root,self.home,self.preview,approval,verify,**kwargs)

    def original(self):
        for p in self.paths:
            self.assertEqual(p.read_bytes(),self.css.encode())

    def test_review_and_multi_file_commit(self):
        self.original()
        grant = self.approve()
        self.original()
        calls = []
        def verify():
            calls.append([p.read_bytes() for p in self.paths])
            return {'passed':True,'metrics':{'captured':2}}
        result = self.run_batch(grant,verify)
        self.assertEqual(result['status'],'verified')
        self.assertTrue(result['passed'])
        self.assertEqual(calls,[[self.css.replace('color:red;','',1).encode()]*2])
        with self.assertRaises(ValueError):
            self.run_batch(grant,verify)
        self.assertEqual(len(calls),1)

    def test_scope_and_review_binding(self):
        p = self.preview
        for reviewed, scopes, actor in [('stale',p['requiredScopes'],'owner'),
                (p['reviewed'],['local'],'owner'),(p['reviewed'],['consolidate','remove'],'owner'),
                (p['reviewed'],['consolidate'],' '),(p['reviewed'],[True],'owner')]:
            with self.assertRaises(ValueError):
                tx.authorize(self.root,self.home,p,reviewed,scopes,actor)
        grant = self.approve()
        with self.assertRaises(ValueError):
            self.run_batch(dict(grant,actor='other'),lambda:{'passed':True})
        with self.assertRaises(ValueError):
            self.approve(dict(p,files=p['files'][:1]))
        self.original()

    def test_reject_unreviewed_edits_or_paths(self):
        first = self.edits[0]
        for edit in [dict(start=True), dict(start=0), dict(kind='deploy'), dict(path='../other.css'),
                     dict(path='vendor/x.css'), dict(path='site/x.min.css'), dict(extra=True),
                     dict(after='@import "evil";'), dict(id=''), dict(before='wrong')]:
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                self.prepare([dict(first,**edit)])
        with self.assertRaises(ValueError):
            self.prepare([first,dict(first,id='overlap')])
        self.original()

    def test_guard_and_branch_change(self):
        grant = self.approve()
        with patch.object(vs,'branch',return_value='other'), self.assertRaises(ValueError):
            self.run_batch(grant,lambda:{'passed':True})
        with self.assertRaises(ValueError):
            self.run_batch(grant,lambda:{'passed':True},guard=lambda:False)
        self.original()

    def test_change_before_apply(self):
        grant = self.approve()
        self.paths[-1].write_text('changed')
        with self.assertRaises(ValueError):
            self.run_batch(grant,lambda:{'passed':True})
        self.assertEqual(self.paths[-1].read_text(),'changed')
        self.assertEqual(self.paths[0].read_bytes(),self.css.encode())

    def test_rejected_verification_rolls_back_and_consumes_grant(self):
        grant = self.approve()
        result = self.run_batch(grant,lambda:{'passed':1},restore_verify=lambda:{'passed':True})
        self.assertEqual(result['status'],'rolledBack')
        self.assertFalse(result['passed'])
        self.assertTrue(result['restorationVerified'])
        self.original()
        with self.assertRaises(ValueError):
            self.run_batch(grant,lambda:{'passed':True})

    def test_verifier_failure_rolls_back(self):
        result = self.run_batch(self.approve(),lambda:1/0)
        self.assertEqual(result['status'],'rolledBack')
        self.original()

    def test_concurrent_edit_preserved_after_capture(self):
        def verify():
            self.paths[-1].write_text('manual')
            return {'passed':True}
        result = self.run_batch(self.approve(),verify)
        self.assertEqual(result['status'],'conflict')
        self.assertFalse(result['passed'])
        self.assertEqual(self.paths[-1].read_text(),'manual')
        self.assertEqual(self.paths[0].read_bytes(),self.css.encode())

    def test_interrupt_and_restore(self):
        def abort():
            raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.run_batch(self.approve(),abort)
        rows = tx.recover(self.root,self.home)
        self.assertEqual([r['status'] for r in rows],['rolledBack'])
        self.original()
        self.assertEqual(tx.recover(self.root,self.home),[])

    def test_unreviewed_duplicate_and_wrong_scope_label(self):
        first = self.edits[0]
        with self.assertRaises(ValueError):
            self.prepare([dict(first,start=first['end'],end=first['end']+10)])
        with self.assertRaises(ValueError):
            self.prepare([dict(first,kind='shared-token',start=first['start']+6,
                               end=first['end']-1,before='red',after='blue')])

    def test_reject_shared_token_using_local_grant(self):
        original = ':root{--space: 18px}'
        self.paths[0].write_text(original)
        start = original.index('18px')
        e = dict(self.edits[0],kind='local-rule',start=start,end=start+4,before='18px',after='20px')
        with self.assertRaises(ValueError):
            self.prepare([e])
        preview = self.prepare([dict(e,kind='shared-token')])
        self.assertEqual(preview['requiredScopes'],['shared'])
        result = tx.apply(self.root,self.home,preview,self.approve(preview),lambda:{'passed':True})
        self.assertTrue(result['passed'])
        self.assertEqual(self.paths[0].read_text(),original.replace('18px','20px'))

    def test_tampered_permission_and_missing_callback(self):
        approved = self.approve()
        with self.assertRaises(ValueError):
            self.run_batch(approved,None)
        vs.save(next(self.home.glob('*.grant')),dict(approved,scopes=['shared']))
        with self.assertRaises(ValueError):
            self.run_batch(approved,lambda:{'passed':True})
        self.original()

    def test_mid_batch_interrupt(self):
        swap = tx.legacy.swap
        def move(path,*args):
            if path==self.paths[1]:
                raise KeyboardInterrupt()
            return swap(path,*args)
        with patch.object(tx.legacy,'swap',side_effect=move), self.assertRaises(KeyboardInterrupt):
            self.run_batch(self.approve(),lambda:{'passed':True})
        self.assertNotEqual(self.paths[0].read_bytes(),self.css.encode())
        with self.assertRaises(ValueError):
            self.approve(self.prepare(self.edits[1:]))
        self.assertEqual(tx.recover(self.root,self.home)[0]['status'],'rolledBack')
        self.original()

    def test_concurrent_change_between_replacements(self):
        swap = tx.legacy.swap
        def move(path,*args):
            swap(path,*args)
            if path==self.paths[0]:
                self.paths[1].write_text('concurrent')
        with patch.object(tx.legacy,'swap',side_effect=move):
            result = self.run_batch(self.approve(),lambda:{'passed':True})
        self.assertEqual(result['status'],'conflict')
        self.assertEqual(self.paths[0].read_bytes(),self.css.encode())
        self.assertEqual(self.paths[1].read_bytes(),b'concurrent')

    def test_loss_of_interrupted_original_is_not_success(self):
        def abort():
            raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.run_batch(self.approve(),abort)
        next(self.home.glob('*.0.original')).write_bytes(b'changed')
        self.assertEqual(tx.recover(self.root,self.home)[0]['status'],'conflict')
        self.assertEqual(self.paths[1].read_bytes(),self.css.encode())
        self.assertNotEqual(self.paths[0].read_bytes(),b'changed')

    def test_no_replace_race_recovery(self):
        move = tx.legacy.move_new
        def midway(src,dst):
            move(src,dst)
            if src==self.paths[0]:
                raise KeyboardInterrupt()
        with patch.object(tx.legacy,'move_new',side_effect=midway), self.assertRaises(KeyboardInterrupt):
            self.run_batch(self.approve(),lambda:{'passed':True})
        self.assertFalse(self.paths[0].exists())
        self.assertEqual(tx.recover(self.root,self.home)[0]['status'],'rolledBack')
        self.original()

    def test_recovery_rejects_redirected_journal(self):
        def abort():
            raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.run_batch(self.approve(),abort)
        path = next(self.home.glob('*.journal'))
        row = vs.load(path)
        row['files'][0]['path'] = 'site/different.css'
        vs.save(path,row)
        next(self.home.glob('*.0.original')).with_suffix('.stage').write_bytes(b'staged')
        self.assertEqual(tx.recover(self.root,self.home)[0]['status'],'conflict')
        self.assertFalse((self.root/'site/different.css').exists())

    def test_reject_corrupted_grant_schema(self):
        grant = dict(self.approve(),schema='unreviewed')
        vs.save(next(self.home.glob('*.grant')),grant)
        with self.assertRaises(ValueError):
            self.run_batch(grant,lambda:{'passed':True})
        self.original()

    def test_linked_file(self):
        self.paths[1].unlink()
        self.paths[1].hardlink_to(self.paths[0])
        with self.assertRaises(ValueError):
            self.prepare(self.edits)
        self.original()

    def test_unsupported_permission_cannot_bypass_duplicate_guard(self):
        for kind in ('unused-rule','component-refactor','consolidate'):
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                self.prepare([dict(self.edits[0],kind=kind)])

    def test_contradictory_verdict_rolls_back(self):
        result = self.run_batch(self.approve(),lambda:dict(passed=True,status='Unverified'))
        self.assertEqual(result['status'],'rolledBack')
        self.original()
