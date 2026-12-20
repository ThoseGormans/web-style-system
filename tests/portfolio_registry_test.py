"""Fictional checkouts only. No network or client hooks."""
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from directory_link import directory_link

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/web-style-system/scripts'))
import portfolio_registry as reg
import verify_state as state


class Registry(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name).resolve()
        self.store = home / 'private'
        self.a, self.b = home / 'one', home / 'two'
        for root in [self.a, self.b]:
            root.mkdir()
            (root / 'item').write_text('fixture')

    def add(self, root):
        return reg.register(self.store, root, 'Harbor', ['web'])

    def test_association_lifecycle_never_edits_source(self):
        self.assertEqual(reg.entries(self.store), [])
        self.assertFalse(self.store.exists())
        a = self.add(self.a)
        self.assertEqual(a, self.add(self.a))
        self.assertEqual(len(reg.entries(self.store)), 1)
        self.assertNotEqual(a['id'], self.add(self.b)['id'])
        reg.rename(self.store, a['id'], 'Archive A')
        reg.archive(self.store, a['id'])
        with self.assertRaises(ValueError):
            reg.resolve(self.store, a['id'])
        self.assertEqual(reg.restore(self.store, a['id'])['name'], 'Archive A')
        reg.unregister(self.store, a['id'])
        self.assertEqual(len(reg.entries(self.store)), 1)
        self.assertEqual(list(self.a.iterdir()), [self.a / 'item'])

    def test_alias_nested_root_and_store_refused(self):
        self.add(self.a)
        nested = self.a / 'sub'
        nested.mkdir()
        with self.assertRaises(ValueError):
            self.add(nested)
        with self.assertRaises(ValueError):
            reg.register(self.a / 'store', self.a, 'X', ['web'])
        self.assertFalse((self.a / 'store').exists())

    def test_switch_conflict_and_relink(self):
        a, b = self.add(self.a), self.add(self.b)
        with reg.bound(self.store, a['id']) as active:
            self.assertEqual(reg.resolve(self.store, b['id']), b)
            with self.assertRaises(ValueError):
                reg.archive(self.store, a['id'])
            moved = self.a.rename(self.a.parent / 'moved')
            shutil.copytree(moved, self.a)
            with self.assertRaises(ValueError):
                reg.recheck(self.store, active)
        with self.assertRaises(ValueError):
            reg.relink(self.store, a['id'], self.a)
        with self.assertRaises(ValueError):
            self.add(moved)
        self.assertEqual(reg.relink(self.store, a['id'], moved)['id'], a['id'])
        self.assertEqual(reg.resolve(self.store, b['id']), b)

    def test_branch_revision_copy_and_worktree(self):
        git = self.a / '.git'
        (git / 'refs/heads').mkdir(parents=True)
        (git / 'HEAD').write_text('ref: refs/heads/trial')
        ref = git / 'refs/heads/trial'
        ref.write_text('a' * 40)
        a = self.add(self.a)
        ref.write_text('b' * 40)
        with self.assertRaises(ValueError):
            reg.resolve(self.store, a['id'])
        self.assertEqual(reg.relink(self.store, a['id'], self.a)['revision'], 'b'*40)
        shutil.copytree(git, self.b / '.git')
        with self.assertRaises(ValueError):
            self.add(self.b)
        shutil.rmtree(self.b / '.git')
        (self.b / '.git').write_text('gitdir: ../one/.git/worktrees/test')
        with self.assertRaises(ValueError):
            self.add(self.b)

    def test_invalid_and_interrupted_registry(self):
        a = self.add(self.a)
        with patch.object(state, 'save', side_effect=OSError):
            with self.assertRaises(ValueError):
                reg.rename(self.store, a['id'], 'Test')
        self.assertEqual(reg.resolve(self.store, a['id']), a)
        f = self.store / 'registry.v9.json'
        f.write_text('{}')
        with self.assertRaises(ValueError):
            self.add(self.b)
        self.assertEqual(f.read_text(), '{}')

    def test_linked_alias_refused(self):
        self.add(self.a)
        alias = self.a.parent / 'alias'
        with directory_link(alias, self.a):
            with self.assertRaises(ValueError):
                self.add(alias)

    def test_copy_of_installation_refused_even_after_registration(self):
        a = self.add(self.a)
        config = state.storage(self.a) / 'config.json'
        state.save(config, dict(root=state.digest(str(self.a))))
        shutil.copytree(self.a / '.local', self.b / '.local')
        with self.assertRaises(ValueError):
            self.add(self.b)
        self.assertEqual(reg.resolve(self.store, a['id']), a)

    def test_copied_receipts_never_joined(self):
        saved = dict(last={'runId':'test'})
        for root in (self.a,self.b):
            state.save(state.storage(root) / 'state.json', saved)
        self.add(self.a)
        with self.assertRaises(ValueError):
            reg.register(self.store, self.b, 'Copy', ['web'], independent=True)

    def test_missing_application_does_not_exclude_others(self):
        a,b = self.add(self.a), self.add(self.b)
        shutil.rmtree(self.a)
        self.assertEqual(reg.entries(self.store),[a,b])
        with self.assertRaises(ValueError):
            reg.resolve(self.store,a['id'])
        self.assertEqual(reg.resolve(self.store,b['id']), b)

    def test_recomputed_invalid_registry_rejected(self):
        row = self.add(self.a)
        row['branch']='../not-a-branch'
        state.save(self.store / 'registry.v9.json',dict(version='portfolio/1',applications=[row]))
        with self.assertRaises(ValueError):
            reg.entries(self.store)

    def test_conflicting_requests_preserve_identity(self):
        a = self.add(self.a)
        for name, platforms in [('X',['web']), ('Harbor',['android']), ('../Bad',['web'])]:
            with self.assertRaises(ValueError):
                reg.register(self.store,self.a,name,platforms)
        self.assertEqual(reg.entries(self.store), [a])

    def test_copied_receipts_after_registration(self):
        self.add(self.a)
        for root in (self.a,self.b):
            state.save(state.storage(root) / 'state.json',dict(last='copied'))
        with self.assertRaises(ValueError):
            self.add(self.b)

    def test_unc_manifest_refused_before_filesystem_query(self):
        with patch.object(Path,'resolve',side_effect=AssertionError('remote path queried')):
            with self.assertRaises(ValueError):
                reg.entries(Path('//fictional.invalid/store/apps'))

    def test_excessive_branch_refused(self):
        git = self.a / '.git'
        git.mkdir()
        (git / 'HEAD').write_text('ref: refs/heads/' + 'a'*180)
        with self.assertRaises(ValueError):
            self.add(self.a)
