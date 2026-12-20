"""Versioned V8 receipts, legacy exports and negative controls."""
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import time
from unittest.mock import patch

from verify_cli_test import Command, vs
from verify_capture_test import image, mock_capture
import verify
import verify_images as store


class Bundles(Command):
    def setUp(self):
        super().setUp()
        self.home = vs.storage(self.root)
        self.key = 'a' * 32
        self.stage = self.home/'exports'/('.pending-' + self.key)
        self.stage.mkdir(parents=True)
        self.target = self.home/'exports'/self.key
        (self.home/'runs').mkdir(exist_ok=True)
        self.files = {'view.png': b'a'*280000, 'ref.webp': b'reference',
                      'view-before.png': b'before', 'view-v5-0.png': b'flag',
                      'PAGE-VERIFICATION.md': b'markdown', 'PAGE-VERIFICATION.pdf': b'pdf'}
        for name, raw in self.files.items():
            (self.stage/name).write_bytes(raw)
        def item(name):
            return dict(path=name, sha256=sha256(self.files[name]).hexdigest())
        page = dict(images=[item('view.png')], before=item('view-before.png'),
                    comparisons=[dict(reference=item('ref.webp'))])
        self.run = dict(runId=self.key, summary={}, pages=[page], full=True,
                        artifacts={name:item(name)['sha256'] for name in list(self.files)[3:]})

    def publish(self):
        return store.publish(self.home, self.stage, self.run, time.monotonic())

    def test_legacy_round_trip_and_export_mutation(self):
        folder = self.publish()
        verify._artifacts(folder, self.run)
        legacy = vs.read_json(self.target/store.LEDGER)
        self.assertNotIn('imageStore', legacy)
        verify._artifacts(self.target, legacy)
        for name, data in self.files.items():
            self.assertEqual((self.target/name).read_bytes(), data)
        ledger = self.target/store.LEDGER
        ledger.write_bytes(ledger.read_bytes().replace(b'true', b'1'))
        with self.assertRaises(ValueError):
            store.check_export(self.target, self.run)
        ledger.write_bytes(store.portable(self.run))
        (self.target/'view.png').write_bytes(b'changed')
        with self.assertRaises(ValueError):
            store.check_export(self.target, self.run)

    def test_shadow_member_rejected_even_if_original_bundle_is_intact(self):
        folder = self.publish()
        (folder/'VIEW.png').write_bytes(b'other')
        with self.assertRaises(ValueError):
            verify._artifacts(folder, self.run)

    def test_tampering_cannot_fall_back_to_exports(self):
        folder = self.publish()
        path = folder/store.BUNDLE
        raw = path.read_bytes()
        stat = path.stat()
        for bad in (raw[:-1], raw+b'x', raw[:-1]+bytes([raw[-1]^1]), b'\xff'*8+raw[8:]):
            path.write_bytes(bad)
            os.utime(path, ns=(stat.st_atime_ns,stat.st_mtime_ns))
            with self.assertRaises(ValueError):
                verify._artifacts(folder, self.run)
            changed = deepcopy(self.run)
            changed['imageStore'].update(size=len(bad),sha256=sha256(bad).hexdigest())
            with self.assertRaises(ValueError):
                verify._artifacts(folder, changed)
        path.write_bytes(raw)
        self.run['imageStore']['schema'] = 'unknown'
        with self.assertRaises(ValueError):
            verify._artifacts(folder, self.run)

    def test_file_discovery_does_not_authorize_stale_prompts_or_highlights(self):
        for name in ('AI-FIX-PROMPT.md', 'stray-v5-0.png'):
            (self.stage/name).write_bytes(b'unrelated')
        self.run['summary']['pdf'] = 'generated, inspection pending'
        self.run['checks'] = [dict(outcome='Match',highlight=dict(
            path='view-v5-0.png',sha256=self.run['artifacts']['view-v5-0.png']))]
        self.assertEqual(store.report_artifacts(self.stage, self.run), self.run['artifacts'])
        with self.assertRaises(ValueError):
            self.publish()

    def test_undeclared_files_refused_on_publish_and_read(self):
        (self.stage/'AI-FIX-PROMPT.md').write_text('stale')
        with self.assertRaises(ValueError):
            self.publish()
        self.assertFalse(self.target.exists())
        with self.assertRaises(ValueError):
            store.check_export(self.stage, self.run)

    def test_interrupted_export_never_commits_ledger(self):
        with patch.object(Path, 'rename', side_effect=OSError('interrupted')):
            with self.assertRaises(OSError):
                self.publish()
        self.assertFalse(self.target.exists())
        self.assertFalse((self.home/'runs'/self.key/store.LEDGER).exists())

    def test_ambiguous_or_external_name_rejected(self):
        for name in ('../outside.png', 'VIEW.png', 'view.png'):
            entry = deepcopy(self.run)
            entry['pages'][0]['before']['path'] = name
            with self.assertRaises(ValueError):
                store.members(entry)


class PlatformPublication(Command):
    def configure_platforms(self):
        ref = self.root/'style/approved.png'
        ref.write_bytes(image(color='navy'))
        path = self.root/'style/approval.json'
        approved = vs.read_json(path)
        approved['references'] = {'TABLE-01': [
            dict(context=vs.context(self.plan,p),image=dict(path='style/approved.png',sha256=vs.file_hash(ref)))
            for p in self.plan['pages'][:3]]}
        path.write_text(json.dumps(approved))
        targets = {p:dict(availability='supported',owner='Fictional',screen='Orders',component='heading',
                         revision='r1',build=p+'-1',implementation=p,measurements={},accessibility={})
                   for p in ('web','ios','android')}
        targets['web'].update(files=['site/header.css'], sourceHash=vs.file_hash(self.header))
        self.plan['platforms'] = dict(schema='platform-plan/1',fixture='orders-1',scope='Fictional',days=30,
            tasks=[dict(id='orders',feature='Orders',task='Read heading',state='default',rule='TABLE-01',
                        role='guest',intent='Read the heading',start='Open orders',actions=['Read'],alternatives=[],
                        outcomes=dict(readable=True),targets=targets)])
        (self.root/'plan.json').write_text(json.dumps(self.plan))
        self.setup()
        return vs.load(self.home/'config.json')

    def test_retry_after_interruption_keeps_unpublished_run_out_of_history(self):
        config = self.configure_platforms()
        self.edit()
        def capture(settings,ctx,revision,rules):
            return mock_capture(ctx,revision,'14px')
        with patch.object(verify.browser,'capture',side_effect=capture):
            with patch.object(Path,'rename',side_effect=OSError('interrupted')):
                with self.assertRaises(OSError):
                    verify.run(self.root,self.home,config,'manual')
            self.assertTrue(self.call('doctor')['pending'])
            self.assertFalse(list((self.home/'results').glob('*.json')))
            retry = verify.run(self.root,self.home,config,'manual')
            self.assertEqual(retry['outcome'],'Needs adjustment')
            self.assertEqual(len(list((self.home/'results').glob('*.json'))),1)
            rows = vs.read_json(self.home/'dashboard-summary.v3.json')['rows']
            self.assertEqual([r['run'] for r in rows if r.get('run')],[retry['runId']])

    def test_edit_before_reuse_and_corruption(self):
        config = self.configure_platforms()
        def run():
            return verify.run(self.root,self.home,config,'manual')
        def capture(settings,ctx,revision,rules):
            return mock_capture(ctx,revision,size)
        with patch.object(verify.browser,'capture',side_effect=capture) as renderer:
            self.edit()
            size = '14px'
            first = run()
            self.assertEqual(first['outcome'],'Needs adjustment')
            self.restore_header()
            size = '16px'
            second = run()
            self.assertEqual(second['outcome'],verify.PASS)
            self.assertEqual(run()['reusedChecks'],3)
            self.assertEqual(renderer.call_count,6)
            original = self.home/'exports'/first['runId']
            exported = self.home/'exports'/second['runId']
            self.assertEqual((exported/'orders-before.png').read_bytes(),(original/'orders-0.png').read_bytes())
            folder = (self.home/second['ledger']).parent
            self.assertTrue((folder/store.BUNDLE).is_file())
            self.assertFalse((folder/'orders-before.png').exists())
            markup = (self.home/'dashboard.html').read_text(encoding='utf8')
            self.assertIn('exports/'+second['runId']+'/orders-0.png',markup)
            self.assertIn(second['ledger'],markup)
            import verify_metrics
            preview = exported/'orders-0.png'
            raw = preview.read_bytes()
            preview.write_bytes(b'corrupt')
            damaged = verify_metrics.collect(self.home)
            self.assertTrue(damaged['warnings'])
            self.assertFalse(any(r.get('run') == second['runId'] and r.get('links')
                                 for r in damaged['rows']))
            preview.write_bytes(raw)
            self.assertFalse(verify_metrics.collect(self.home)['warnings'])
            (folder/store.BUNDLE).write_bytes(b'changed')
            self.assertTrue(self.call('doctor')['pending'])
            self.assertNotEqual(run()['runId'],second['runId'])

    def test_switching_plans_keeps_both_formats_readable(self):
        config = self.configure_platforms()
        def capture(settings,ctx,revision,rules):
            return mock_capture(ctx,revision,'16px')
        with patch.object(verify.browser,'capture',side_effect=capture):
            first = verify.run(self.root,self.home,config,'manual',full=True)
            folder = (self.home/first['ledger']).parent
            self.assertTrue((folder/store.BUNDLE).exists())
            previous = vs.file_hash(folder/store.BUNDLE)
            del self.plan['platforms']
            (self.root/'plan.json').write_text(json.dumps(self.plan))
            self.setup()
            config = vs.load(self.home/'config.json')
            second = verify.run(self.root,self.home,config,'manual',full=True)
            loose = (self.home/second['ledger']).parent
            self.assertTrue((loose/'orders-0.png').is_file())
            self.assertFalse((loose/store.BUNDLE).exists())
            self.assertEqual(previous,vs.file_hash(folder/store.BUNDLE))
            dashboard = vs.read_json(self.home/'dashboard-summary.v3.json')
            self.assertFalse(dashboard['warnings'])
            self.assertEqual([r['run'] for r in dashboard['rows']],[first['runId'],second['runId']])
