"""V11-29. Run directly with a disposable loopback driver for the Chromium checks."""
from pathlib import Path
import re
import runpy
import sys
import tempfile
import unittest

from correction_policy_test import setup_training, policy, vs
from preference_store_test import PROOF, rule
from required_fields_test import behavior, rf
import preference_store as store
from verify_capture import request, chromium_binary

ROOT = Path(__file__).resolve().parents[1]
DRIVER = None


class Compatibility(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.home = vs.storage(self.root)
        setup_training(self.root, self.home)
        folder = self.home/'required-fields'
        folder.mkdir()
        rf.publish(folder, [behavior(2, 'blank required field')], rf.revision())
        self.snapshot = rf.snapshot(self.home)
        self.assertIsNotNone(self.snapshot)
        self.baseline = self.sources()

    def sources(self):
        return {p: (vs.file_hash(p), p.stat().st_mtime_ns)
                for name in ('site', 'style') for p in (self.root/name).rglob('*') if p.is_file()}

    def transitions(self):
        def apply(rules, **kw):
            preview = store.preview(self.home, rules, evidence=PROOF, **kw)
            return store.record(self.home, preview, preview['reviewed'])

        yield 'baseline'
        first = apply([rule(), dict(rule('undecided'), id='d2', pages=['shipments'])])
        self.assertEqual(len(first['rules']), 2)
        yield 'partial'
        apply([rule('preferred')])
        yield 'revision'
        restored = apply([], action='rollback', target=first['version'])
        self.assertEqual(restored['rules'], first['rules'])
        yield 'rollback'
        self.assertIsNone(apply([], action='disable'))
        yield 'disabled'

    def test_granted_and_revoked_correction_authority(self):
        for enabled in (True, False):
            if enabled:
                policy.configure(self.root, self.home, 'automatic', ('TABLE-01',), ('site/header.css',))
            else:
                policy.configure(self.root, self.home, 'verify')
            original = policy.current(self.root, self.home)
            self.assertEqual(original['mode'], 'automatic' if enabled else 'verify')
            for stage in self.transitions():
                with self.subTest(enabled=enabled, stage=stage):
                    self.assertEqual(policy.current(self.root, self.home), original)
                    self.assertEqual(self.snapshot, rf.snapshot(self.home))
                    self.assertEqual(self.sources(), self.baseline)

    def test_inherited_controls(self):
        if not DRIVER:
            self.skipTest('Pass dedicated driver URL to test file to exercise Chromium 151')
        files = runpy.run_path(str(ROOT/'examples/verify-v6-lists/demo.py'))['inputs']()
        self.cards = self.root/'site/documents.html'
        self.cards.write_bytes(files['site/documents.html'])
        (self.cards.parent/'pager.css').write_bytes(b'.pager-action { font-size: 16px; }')
        self.form = self.root/'site/tasks.html'
        self.form.write_bytes((ROOT/'skills/web-style-system/examples/required-fields/index.html').read_bytes())
        options = {'browserName':'chrome', 'goog:chromeOptions':{
            'binary':chromium_binary(), 'args':['--headless', '--disable-background-networking']}}
        session = request(DRIVER, 'POST', '/session', {'capabilities':{'alwaysMatch':options}})
        base = '/session/' + session['sessionId']
        self.addCleanup(request, DRIVER, 'DELETE', base)
        self.assertTrue(session['capabilities']['browserVersion'].startswith('151.'))

        def post(route, **kw):
            return request(DRIVER, 'POST', base + '/' + route, kw)

        def run(script):
            return post('execute/sync', script=script, args=[])

        for stage in self.transitions():
            with self.subTest(stage=stage):
                post('url', url=self.form.as_uri())
                self.assertEqual(run("""
                  const field = document.getElementById('name'), label = field.labels[0];
                  document.getElementById('save').click();
                  return [label.innerText.trim(), field.required, field===document.activeElement,
                          field.getAttribute('aria-invalid'), document.getElementById('name-error').hidden];
                """), ['Task name (required)', True, True, 'true', False])
                post('url', url=self.cards.as_uri()+'#saved')
                if stage != 'baseline':
                    self.assertEqual(run("return document.getElementById('size').value"), '5')
                self.assertEqual(run("""
                  const el = id => document.getElementById(id);
                  for (const value of ['15','5']) {
                    el('size').value=value;
                    el('size').dispatchEvent(new Event('change'));
                  }
                  el('next').click();
                  return [el('page').value, document.activeElement.id, el('next').disabled,
                          Array.from(document.querySelectorAll('[data-record]'), e => e.dataset.record)];
                """), ['2', 'previous', True, ['r6','r7','r8','r9']])
                post('refresh')
                self.assertEqual(run("return [history.state.page,document.getElementById('page').value]"), [2,'2'])


if __name__ == '__main__':
    if len(sys.argv) > 1 and re.fullmatch(r'http://127\.0\.0\.1:\d+', sys.argv[1]):
        DRIVER = sys.argv.pop(1)
    unittest.main()
