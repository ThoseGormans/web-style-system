"""Isolated decision history. Fictional selections never authorize an application."""
import argparse
import json
import subprocess
import sys
from unittest.mock import patch
from verify_state_test import Fixture, SCRIPTS, vs
import governance_decisions as gd


class Decisions(Fixture):
    def setUp(self):
        super().setUp()
        self.home = vs.storage(self.root)
        self.cfg = dict(root=vs.digest(str(self.root)), plan='plan.json', planHash=vs.digest(self.plan))
        vs.save(self.home/'config.json', self.cfg)
        self.file = self.root/'proposal.json'
        self.model = vs.standard(self.root, self.plan)
        self.proposal = dict(kind='adopt', rule='TABLE-01', pages=['orders'],
                             version='compact-v1', expected={'font-size': '15px'}, reason='Fictional variant')

    def cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, '-B', SCRIPTS/'governance_decisions.py',
                            '--project', self.root, *args], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0 if ok else 2, (p.stdout, p.stderr))
        return json.loads(p.stdout)

    def read(self):
        cfg = vs.load(self.home/'config.json')
        return gd.read(self.root, self.home, cfg, self.plan, self.model)

    def preview(self, proposal=None, ok=True):
        self.file.write_text(json.dumps(proposal or self.proposal))
        return self.cli('preview', '--proposal', self.file.name, ok=ok)

    def record(self, preview, ok=True, flag='--fictional-consent'):
        return self.cli('record', '--proposal', self.file.name, '--reviewed', preview['reviewed'],
                        '--owner', 'Fictional owner', flag, ok=ok)

    def test_scoped_adoption_supersession_withdrawal_and_rollback(self):
        self.assertIsNone(self.read())
        self.cli('enable')
        initial = self.read()
        rule = initial['rules']['orders']['TABLE-01']
        self.assertEqual(rule['version'], 'training-1')
        self.assertEqual(self.cli('guide', '--page', 'orders')['rules'], {'TABLE-01': rule})
        preview = self.preview()
        self.assertEqual(preview['affected'], ['orders'])
        self.assertIn('returns:TABLE-01', preview['unchanged'])
        self.assertEqual(self.read(), initial)
        self.record(preview)
        first = self.read()
        self.assertNotEqual(first['identity'], initial['identity'])
        for page, size in [('orders', '15px'), ('shipments', '16px')]:
            effective = gd.for_page(self.model, first, page)
            self.assertEqual(effective['style']['rules'][0]['expected']['font-size'], size)
        self.assertEqual(self.model['style']['rules'][0]['expected']['font-size'], '16px')
        self.preview(ok=False)  # same scope already has an adopted variant
        self.record(self.preview(dict(self.proposal, kind='replace', version='compact-v2',
                                      expected={'font-size': '14px'})))
        self.assertEqual(self.read()['rules']['orders']['TABLE-01']['version'], 'compact-v2')
        common = dict(rule='TABLE-01', pages=['orders'], reason='Review the original layout')
        self.record(self.preview(dict(common, kind='withdraw')))
        self.assertEqual(gd.for_page(self.model, self.read(), 'orders')['style']['rules'], [])
        self.record(self.preview(dict(common, kind='rollback', target=rule['decision'])))
        restored = self.read()
        self.assertEqual(restored['rules']['orders']['TABLE-01']['expected'], rule['expected'])
        self.assertNotEqual(restored['identity'], initial['identity'])
        self.assertEqual(len(restored['history']), 4)
        self.assertEqual(restored['history'][1]['previous'], restored['history'][0]['id'])
        self.cli('disable')
        self.assertIsNone(self.read())
        self.cli('enable')
        self.assertEqual(self.read(), restored)

    def test_consent_replay_rejection_and_deferral_are_separate(self):
        self.cli('enable')
        initial = self.read()
        preview = self.preview()
        self.record(preview, ok=False, flag='--consent')
        self.file.write_text(json.dumps(dict(self.proposal, reason='Changed scope')))
        self.record(preview, ok=False)
        self.assertEqual(self.read(), initial)
        common = dict(rule='TABLE-01', pages=['orders'], reason='Review alternative')
        self.record(self.preview(dict(common, kind='reject')))
        self.assertEqual(self.read()['identity'], initial['identity'])
        self.file.write_text(json.dumps(self.proposal))
        self.record(preview, ok=False)
        self.record(self.preview(dict(common, kind='defer', due='2099-12-12T15:00:00Z')))
        deferred = self.read()
        self.assertEqual(len(deferred['deferred']), 1)
        self.assertEqual(deferred['identity'], initial['identity'])

    def test_no_expansion_when_context_or_consumers_change(self):
        self.cli('enable')
        self.record(self.preview())
        self.plan['pages'][0]['context'] = {'locale': 'nl'}
        self.plan['pages'].append(dict(self.plan['pages'][1], id='new', route='/new.html'))
        registry = self.read()
        self.assertEqual(registry['rules']['orders']['TABLE-01']['status'], 'obsolete')
        self.assertEqual(registry['rules']['new']['TABLE-01']['status'], 'missing')
        for key in ('orders', 'new'):
            self.assertEqual(gd.for_page(self.model, registry, key)['style']['rules'], [])

    def test_unsafe_proposal_or_corrupt_record_cannot_become_consent(self):
        self.cli('enable')
        self.cli('preview', '--proposal', '../other.json', ok=False)
        self.preview(dict(self.proposal, reference='site/candidate.png'), ok=False)
        self.preview(dict(self.proposal, pages=['unknown']), ok=False)
        self.preview(dict(self.proposal, expected={}), ok=False)
        self.preview(dict(self.proposal, pages=['orders', 'orders']), ok=False)
        with vs.lock(self.home):
            self.record(self.preview(), ok=False)
        self.assertEqual(self.read()['history'], [])
        self.record(self.preview())
        db = self.home/gd.FILE
        doc = vs.load(db)
        doc['history'][0]['owner'] = 'unreviewed'
        vs.save(db, doc)
        with self.assertRaises(ValueError):
            self.read()
        self.cli('enable', ok=False)

    def test_changed_source_stale_review_and_cross_project_history(self):
        self.cli('enable')
        preview = self.preview()
        self.edit()
        self.record(preview, ok=False)
        db = self.home/gd.FILE
        doc = vs.load(db)
        doc['project'] = 'b' * 64
        vs.save(db, doc)
        with self.assertRaises(ValueError):
            self.read()

    def test_exception_scope_and_time_validation(self):
        self.cli('enable')
        base = dict(kind='exception', pages=['orders'], rule='TABLE-01', reason='Trial',
                    expires='2099-12-12T15:00:00Z')
        self.preview(dict(base, expires='2099-12-12'), ok=False)
        self.preview(dict(base, expires='1999-01-01T00:00:00Z'), ok=False)
        self.preview(dict(base, pages=['orders','returns']), ok=False)
        self.preview(base, ok=False)  # no measured failure in this project

    def test_disabled_project_can_opt_in_once(self):
        self.cli('disable')
        self.assertIsNone(self.read())
        self.cli('enable')
        self.assertEqual(self.read()['rules']['orders']['TABLE-01']['status'], 'active')

    def test_version_conflict_across_conditions_and_exact_rejection(self):
        self.cli('enable')
        initial = self.read()
        review = self.preview()
        self.cli('record', '--owner', 'Fictional owner', '--reviewed', review['reviewed'],
                 '--proposal', self.file.name, '--fictional-consent', '--reject')
        rejected = self.read()
        self.assertEqual(rejected['history'][0]['reviewed'], review['reviewed'])
        self.assertEqual(rejected['history'][0]['disposition'], 'rejected')
        self.assertEqual(rejected['identity'], initial['identity'])
        self.record(self.preview())
        self.preview(dict(self.proposal, pages=['returns'], expected={'font-size':'18px'}), ok=False)

    def test_unknown_consent_fails_even_with_recomputed_digest(self):
        self.cli('enable')
        self.record(self.preview())
        db = self.home/gd.FILE
        doc = vs.load(db)
        event = doc['history'][0]
        event['owner'] = 'unreviewed'
        event['id'] = vs.digest({k:v for k,v in event.items() if k != 'id'})
        doc['head'] = event['id']
        vs.save(db, doc)
        with self.assertRaises(ValueError):
            self.read()

    def test_defer_same_evidence_until_decision_materially_changes(self):
        self.cli('enable')
        self.record(self.preview(dict(kind='defer', rule='TABLE-01', pages=['orders'], reason='Later')))
        first = self.read()['deferred'][0]
        self.edit()
        reg = self.read()
        self.assertEqual(first['scope'], vs.digest({'orders': reg['rules']['orders']['TABLE-01']}))
        self.record(self.preview())
        self.assertNotEqual(first['scope'], vs.digest({'orders': self.read()['rules']['orders']['TABLE-01']}))

    def test_explicit_exception_and_revocation_retain_history(self):
        self.cli('enable')
        base = self.read()
        p = dict(kind='exception', rule='TABLE-01', pages=['orders'], reason='Trial',
                 expires='2099-12-12T14:00:00Z')
        with patch.object(gd, 'validated_failure'):
            view = gd.preview(self.root, self.home, self.cfg, self.plan, self.model, base, p,
                              gd.utc('2099-12-12T13:59:59Z'))
            with self.assertRaises(ValueError):
                gd.preview(self.root, self.home, self.cfg, self.plan, self.model, base, p,
                           gd.utc('2099-12-12T14:00:00Z'))
            args = argparse.Namespace(action='record', proposal='proposal.json', owner='Fictional owner',
                                         reviewed=vs.digest(view), fictional_consent=True, reject=False)
            self.file.write_text(json.dumps(p))
            gd.execute(self.root, self.home, args)
        current = self.read()
        self.assertEqual(current['identity'], base['identity'])
        scope = current['exceptions'][0]
        self.assertEqual(scope['context'], vs.digest(vs.context(self.plan, self.plan['pages'][0])))
        self.assertEqual(scope['decision'], base['rules']['orders']['TABLE-01']['decision'])
        ungrant = dict(kind='revoke', rule='TABLE-01', pages=['orders'], reason='Trial ended', target=scope['id'])
        self.preview(dict(ungrant, pages=['returns']), ok=False)
        old = (self.home/gd.FILE).read_bytes()
        self.record(self.preview(ungrant))
        self.assertIsNotNone(self.read()['exceptions'][0]['revoked'])
        self.assertEqual(len(self.read()['history']), 2)
        (self.home/gd.FILE).write_bytes(old)
        with self.assertRaises(ValueError):
            self.read()
        self.cli('disable')
        self.cli('enable', ok=False)

    def test_torn_decision_write_leaves_no_readable_clearance(self):
        self.cli('enable')
        review = self.preview()
        args = argparse.Namespace(action='record', proposal='proposal.json', owner='Fictional owner',
                                     reviewed=review['reviewed'], fictional_consent=True, reject=False)
        def save_until_config(path, value):
            if path.name == 'config.json':
                raise OSError('simulated failure writing the anchor')
            vs.save(path, value)
        with patch.object(gd, 'save', side_effect=save_until_config):
            with self.assertRaises(OSError):
                gd.execute(self.root, self.home, args)
        with self.assertRaises(ValueError):
            self.read()
        self.cli('enable', ok=False)

    def test_scope_ambiguous_references_cannot_supply_approval(self):
        ctx = vs.context(self.plan, self.plan['pages'][0])
        self.model['references']['TABLE-01'] = [dict(context=ctx, image=dict(path='style/one.png', sha256='x')),
                                                dict(context=ctx, image=dict(path='style/two.png', sha256='y'))]
        self.assertEqual(gd.bindings(self.plan, self.model)['orders']['TABLE-01']['status'], 'ambiguous')

    def test_external_reference_changed_after_preview_cannot_be_approved(self):
        image = self.root/'style/approved.png'
        image.write_bytes(b'approved')
        self.model['style']['rules'][0]['rule']['visual'] = dict(pixels=0)
        self.model['references']['TABLE-01'] = [
            dict(context=vs.context(self.plan, self.plan['pages'][0]),
                 image=dict(path='style/approved.png', sha256=vs.file_hash(image)))]
        (self.root/'style/approval.json').write_text(json.dumps(self.model))
        self.cli('enable')
        preview = self.preview()
        image.write_bytes(b'unapproved')
        self.record(preview, ok=False)
        self.assertEqual(self.read()['history'], [])

    def test_page_guide_uses_one_condition_without_a_source_scan(self):
        self.cli('enable')
        with patch.object(gd, 'snapshot', side_effect=AssertionError('unexpected source scan')), \
             patch.object(gd, 'bindings', wraps=gd.bindings) as indexed:
            args = argparse.Namespace(action='guide', page='orders')
            result = gd.execute(self.root, self.home, args)
        self.assertEqual(list(result['rules']), ['TABLE-01'])
        self.assertEqual([p['id'] for p in indexed.call_args.args[0]['pages']], ['orders'])
