"""Correction access is local, opt-in, narrow and independently revocable."""
from pathlib import Path
from types import SimpleNamespace
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from directory_link import directory_link

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
import verify_state as vs
import correction_policy as policy
import governance_decisions
import verify_hooks


def setup_training(root, home):
    shutil.copytree(Path(__file__).resolve().parents[1]/'examples/verify-v2', root, dirs_exist_ok=True)
    plan = vs.read_plan(root, 'plan.json')
    vs.save(home/'config.json', dict(plan='plan.json', root=vs.digest(str(root)), planHash=vs.digest(plan),
                                   installation=verify_hooks.fingerprint(), setupAt='2026-12-13T00:00:00Z'))
    governance_decisions.execute(root, home, SimpleNamespace(action='enable'))


class PolicyTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = vs.storage(self.root)
        self.css = self.root/'site/header.css'
        setup_training(self.root, self.home)
        self.css.write_bytes(b'h1 { color: black; }')

    def configure(self, mode='automatic', rules=('TABLE-01',), files=('site/header.css',)):
        return policy.configure(self.root, self.home, mode, rules, files)

    def test_replaying_old_grant_after_disable_cannot_restore_writes(self):
        prior=self.configure()
        policy.configure(self.root,self.home,'verify')
        vs.save(self.home/policy.FILE,prior)
        with self.assertRaises(ValueError):
            policy.validate(self.root,self.home,prior)

    def test_default_read_is_non_mutating_and_disable_does_not_wait_for_writer(self):
        self.assertEqual(policy.current(self.root, self.home)['mode'], 'verify')
        self.assertFalse((self.home/policy.FILE).exists())
        self.configure()
        with vs.lock(self.home):
            policy.configure(self.root, self.home, 'verify')
        current = policy.current(self.root, self.home)
        self.assertEqual((current['mode'], current['rules'], current['files']), ('verify', [], []))
        self.assertEqual(self.css.read_bytes(), b'h1 { color: black; }')

    def test_unchanged_project_and_branch_required(self):
        permission = self.configure()
        self.assertEqual(policy.current(self.root, self.home), permission)
        other = self.root/'other'
        other.mkdir()
        copy = vs.storage(other)
        shutil.copy2(self.home/policy.FILE, copy/policy.FILE)
        with self.assertRaises(ValueError):
            policy.current(other, copy)
        with patch.object(vs, 'branch', return_value='other-branch'):
            with self.assertRaises(ValueError):
                policy.current(self.root, self.home)
            policy.configure(self.root, self.home, 'verify')

    def test_no_implicit_scope_wildcards_or_non_source_targets(self):
        for rules in ([], 'header', ['*'], ['header','header'], [1]):
            with self.subTest(rules=rules), self.assertRaises(ValueError):
                self.configure(rules=rules)
        for name in ('tests/a.css', 'node_modules/a.css', 'site/build/a.css',
                     '.local/run.css', 'site/a.js', 'site/a.min.css'):
            path = self.root/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'')
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.configure(files=[name])
        for files in ([], 'site/header.css', ['site/../site/header.css'], ['site/*.css']):
            with self.subTest(files=files), self.assertRaises(ValueError):
                self.configure(files=files)
        with self.assertRaises(ValueError):
            self.configure('auto')
        self.assertEqual(policy.current(self.root, self.home)['mode'], 'verify')

    def test_refuse_aliased_source(self):
        alias = self.root/'site/other.css'
        alias.hardlink_to(self.css)
        with self.assertRaises(ValueError):
            self.configure()
        alias.unlink()
        with directory_link(self.root/'alias', self.css.parent):
            with self.assertRaises(ValueError):
                self.configure(files=['alias/header.css'])

    def test_permission_does_not_extend_to_new_consumer_or_new_setup(self):
        permission = self.configure()
        self.css.write_bytes(b'h1 { color: red; }')
        policy.validate(self.root, self.home, permission)
        new = self.root/'site/new.html'
        new.write_bytes(b'<link rel="stylesheet" href="header.css">')
        with self.assertRaises(ValueError):
            policy.validate(self.root, self.home, permission)
        new.unlink()
        config = vs.load(self.home/'config.json')
        for updates in ({'setupAt':'later'}, {'governance':False}, {'installation':'changed'}):
            vs.save(self.home/'config.json', dict(config, **updates))
            with self.assertRaises(ValueError):
                policy.validate(self.root, self.home, permission)

    def test_tampering_refuses_authority_but_not_revocation(self):
        self.configure()
        path = self.home/policy.FILE
        path.write_bytes(path.read_bytes().replace(b'header', b'body'))
        with self.assertRaises(ValueError):
            policy.current(self.root,self.home)
        policy.configure(self.root, self.home, 'verify')
        self.assertEqual(policy.current(self.root, self.home)['mode'], 'verify')

    def test_preview_scope_cannot_be_reused_for_a_different_permission(self):
        grant = self.configure('preview')
        for changes in ({'mode':'automatic'}, {'files':['site/table.css']}, {'permission':'x'}):
            candidate = dict(grant, **changes)
            vs.save(self.home/policy.FILE, candidate)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                policy.validate(self.root, self.home, candidate)
