"""Synthetic Verify receipts exercise the quick projection and its trust boundaries."""
import json
import unittest
from copy import deepcopy
from unittest.mock import patch

from verify_cli_test import Command, vs
from verify_capture_test import image, mock_capture
import verify
import verify_access
import verify_layout
import verify_metrics
import quick_design
from verify_quick import _measurements, _observations, build, category


class VerifyQuick(Command):
    def setUp(self):
        super().setUp()
        self.approval = self.root / 'style/approval.json'
        self.ref = self.root / 'style/approved.png'
        self.ref.write_bytes(image())
        model = vs.read_json(self.approval)
        model['references']['TABLE-01'] = [
            dict(context=vs.context(self.plan, p),
                 image=dict(path='style/approved.png', sha256=vs.file_hash(self.ref)))
            for p in self.plan['pages'][:3]]
        self.approval.write_text(json.dumps(model))
        self.setup()
        self.config = vs.load(self.home / 'config.json')

    def measure(self, size, full=False):
        def capture(settings, ctx, revision, rules):
            return mock_capture(ctx, revision, size)
        with patch.object(verify.browser, 'capture', side_effect=capture):
            verify.run(self.root, self.home, self.config, 'manual', full=full)
        return verify_metrics.collect(self.home)

    def assert_open(self, data):
        result = build(self.home, data)
        self.assertTrue(result)
        self.assertEqual({row['status'] for row in result}, {'Unverified'})

    def test_measures_shared_pages_preserves_scope_and_ignores_repeat(self):
        self.edit()
        data = self.measure('14px')
        summary = quick_design.read(self.home)
        self.assertEqual(summary['groupCount'], 1)
        self.assertEqual(summary['differences'][0]['count'], 3)
        self.assertTrue(all("px)" in p for p in summary['differences'][0]['pages']))
        self.assertIn("16px", (self.home / quick_design.NOTE).read_text(encoding="utf8"))
        self.assertIn('PAGE-VERIFICATION.md', summary['evidence'])
        self.assertEqual(self.call("quick-check"), summary)
        rows = build(self.home, data)
        self.assertEqual({r['page'] for r in rows}, {'orders', 'returns', 'shipments'})
        self.assertEqual({(r['category'], r['status'], r['expected'], r['actual']) for r in rows},
                         {('type', 'Adjust', '16px', '14px')})
        self.restore_header()
        self.assert_open(data)
        stale = self.call("quick-check")
        self.assertEqual(stale["outcome"], "Unverified")
        self.assertNotIn('evidence', stale)
        verified = build(self.home, self.measure('16px'))
        self.assertEqual([r['status'] for r in verified], ['Match'] * 3)
        self.assertEqual(build(self.home, self.measure('16px')), verified)
        self.assert_open(data)

    def test_full_page_with_missing_rule_remains_open(self):
        rows = build(self.home, self.measure('16px', full=True))
        self.assertIn(('about', 'Unverified'), [(r.get('page'), r['status']) for r in rows])
        self.assertEqual(sum(r['status'] == 'Match' for r in rows), 3)

    def test_compare_distinct_edits_and_ignore_cached_repeats(self):
        def compare(size):
            changes = {}
            build(self.home, self.measure(size), changes=changes)
            return changes

        self.edit()
        self.assertEqual(compare('14px'), {})
        self.restore_header()
        fixed = dict(nowMatch=3, new=0, still=0, same=0, unverified=0)
        self.assertEqual(compare('16px'), fixed)
        self.assertEqual(compare('16px'), fixed)
        self.edit()
        self.assertEqual(compare('14px'), dict(fixed, nowMatch=0, new=3))
        self.header.write_text(self.original.replace('16px', '15px'), newline='\n')
        self.assertEqual(compare('15px'), dict(fixed, nowMatch=0, still=3))

    def test_partial_recheck_cannot_clear_unseen_pages(self):
        self.edit()
        self.measure('14px')
        page = self.root / 'site/orders.html'
        page.write_bytes(page.read_bytes() + b'\n')
        changes = {}
        build(self.home, self.measure('14px'), changes=changes)
        self.assertEqual(changes, dict(nowMatch=0, new=0, still=1, same=0, unverified=2,
                                       recheck=['returns', 'shipments']))
        summary = quick_design.read(self.home)
        self.assertEqual(summary['recheck'], ['returns', 'shipments'])
        self.assertEqual(summary['changes']['unverified'], 2)
        for name in (quick_design.CHECK, quick_design.NOTE):
            self.assertIn('Earlier differences to recheck — returns, shipments',
                          (self.home / name).read_text(encoding='utf8'))
        page.write_bytes(page.read_bytes() + b'\n')
        data = self.measure('16px')
        self.assertEqual(len(data['rows']), 3)
        current = build(self.home, data)
        for invalid in (dict(duplicates=1), dict(inventoryUnknown=True), dict(checks=[]), dict(sequence=1)):
            with self.subTest(invalid=invalid):
                altered = deepcopy(data)
                altered['rows'][-2].update(invalid)
                changes = {}
                self.assertEqual(build(self.home, altered, changes=changes), current)
                self.assertEqual(changes, {})
        # Old evidence may change between dashboard collection and checklist generation.
        folder = self.home / 'runs' / data['rows'][-2]['run']
        (folder / 'page-verification.json').write_bytes(b'{}')
        changes = {'nowMatch': 99}
        self.assertEqual(build(self.home, data, changes=changes), current)
        self.assertEqual(changes, {})

    def test_changed_engine_and_missing_prior_capture_cannot_claim_a_fix(self):
        def capture(settings, ctx, revision, rules):
            sample = mock_capture(ctx, revision, '16px' if ctx['page'] == '/orders.html' else '14px')
            if ctx['page'] == '/returns.html':
                sample['engineVersion'] = 'previous browser'
            return sample

        self.edit()
        with patch.object(verify.browser, 'capture', side_effect=capture):
            verify.run(self.root, self.home, self.config, 'manual')
        self.restore_header()
        changes = {}
        build(self.home, self.measure('16px'), changes=changes)
        self.assertEqual(changes, dict(nowMatch=1, new=0, still=0, same=1, unverified=1))

    def test_same_source_manual_retry_cannot_claim_a_change(self):
        self.edit()
        self.measure('14px')
        changes = {}
        current = build(self.home, self.measure('16px'), changes=changes)
        self.assertEqual([r['status'] for r in current], ['Match'] * 3)
        self.assertEqual(changes, {})

    def test_damaged_or_stale_inputs_do_not_repeat_prior_success(self):
        self.edit()
        data = self.measure('16px')
        changed = deepcopy(data)
        changed['rows'][-1]['checks'][0]['observed'] = {'font-size': 'malformed'}
        self.assert_open(changed)
        changed = deepcopy(data)
        changed['rows'][-1]['duplicates'] = 1
        self.assert_open(changed)
        for path in [self.root / 'plan.json', self.root / 'style/standard.css',
                     self.ref, self.home / 'config.json', self.home / 'state.json']:
            with self.subTest(name=path.name):
                saved = path.read_bytes()
                path.write_bytes(b'changed')
                self.assert_open(data)
                path.write_bytes(saved)
        state = vs.load(self.home / 'state.json')
        ledger = self.home / 'runs' / state['last']['runId'] / 'page-verification.json'
        ledger.write_bytes(b'{}')
        self.assert_open(data)

    def test_no_receipt_or_pending_observation(self):
        self.assertEqual(build(self.home, {}), [])
        self.edit()
        data = self.measure('16px')
        self.restore_header()
        verify.run(self.root, self.home, self.config, 'PostToolUse', observe=True, turn='synthetic')
        self.assert_open(data)
        self.assert_open(verify_metrics.collect(self.home))


class Classification(unittest.TestCase):
    def test_directional_facts_and_component_roles(self):
        for kind, props in [
            ('type', ['font-size', 'lineHeight', 'letterSpacing']),
            ('horizontal', ['columnGap', 'gap-right', 'inset-left', 'align-center-x', 'paddingInlineStart']),
            ('vertical', ['row-gap', 'inset-top', 'gap-below', 'align-baseline', 'marginBlockEnd']),
            ('layout', ['max-width', 'overflow', 'display', 'grid-template-columns'])]:
            for prop in props:
                with self.subTest(prop=prop):
                    self.assertEqual(category(prop), kind)
        self.assertEqual(category('color', 'Product card'), 'cards')
        self.assertEqual(category('color', 'Save button'), 'buttons')
        self.assertEqual(category('gap-right', 'Save button'), 'horizontal')
        self.assertEqual(category('color', 'Body copy'), 'other')

    def test_measured_gaps_render_only_the_observed_direction(self):
        model = dict(style=dict(rules=[dict(id='R1', rule=dict(actionGroup=dict(gap=16)))]))
        check = dict(page='checkout', rule='R1', measured=True, status='Adjust',
                     expected={'font-size': '16px'}, observed={'font-size': '15.9px'},
                     tolerance={'font-size': .25})
        for direction, axis in [('row', 'horizontal'), ('stack', 'vertical')]:
            check['layout'] = dict(arrangement=direction, gap=10, problems=['gap or focus clearance'])
            rows = list(_observations(dict(summary=dict(coverageGaps=[])), [check], model, {}))
            self.assertEqual(rows, [dict(category=axis, status='Adjust', page='checkout',
                                         rule='R1 gap', expected='16px', actual='10px')])

    def test_focus_clearance_is_not_a_gap_mismatch_in_rows_or_stacks(self):
        first = dict(x=0, y=0, w=90, h=44, intrinsic=40, extra=12, minimum=44, clearance=8,
                     lines=1, order=0, clipped=False, offscreen=False, focusSafe=True)
        for mode, axis, x, y in [('row', 'horizontal', 106, 0), ('stack', 'vertical', 0, 60)]:
            policy = dict(layout=mode, members=['.cancel', '.save'], minTarget=44, gap=16,
                          tolerance=.25, clearance=9)
            second = dict(first, x=x, y=y, order=1, clearance=11)
            layout = verify_layout.evaluate(policy, dict(width=300, rtl=False, buttons=[first, second]))
            check = dict(page='edit', rule='pair', measured=True, status='Adjust', layout=layout)
            row, = _measurements(check, dict(actionGroup=policy))
            self.assertEqual((row['category'], row['status'], row['expected'], row['actual']),
                             (axis, 'Adjust', '20px', '16px'))
            self.assertIn('focus clearance', row['rule'])

    def test_mixed_rule_keeps_all_problems_and_missing_evidence(self):
        check = dict(page='edit', rule='pair', measured=True, status='Adjust', reference='before',
                     current='after', fit='Review', expected={'font-size':'16px'}, observed={'font-size':'14px'},
                     access=verify_access.grade(['contrast'], {'contrast':2}),
                     visual=dict(status='Unverified'), layout=dict(problems=['unbalanced row'], gap=16,
                                                                    arrangement='row'))
        spec = dict(actionGroup=dict(gap=16))
        rows = {r['rule']:r['status'] for r in _measurements(check, spec)}
        self.assertEqual(rows, {'pair font-size':'Adjust', 'pair unbalanced row':'Adjust',
                                'pair accessibility contrast':'Adjust', 'pair visual comparison':'Unverified'})
        del check['layout']
        self.assertIn(('layout', 'Unverified'), [(r['category'], r['status']) for r in _measurements(check, spec)])

    def test_matching_sibling_needs_its_own_complete_evidence(self):
        check = dict(page='edit', rule='pair', measured=True, status='Adjust', reference='before',
                     current='after', fit='Confirmed', expected={'font-size':'16px', 'column-gap':'8px'},
                     observed={'font-size':'16px', 'column-gap':'4px'})
        self.assertEqual([(r['category'], r['status']) for r in _measurements(check, {})],
                         [('type', 'Match'), ('horizontal', 'Adjust')])
        for missing in (dict(fit='Review'), dict(reference=None), dict(current=None)):
            self.assertNotIn('Match', [r['status'] for r in _measurements(dict(check, **missing), {})])
        check.update(baseOutcome='Unverified', observed=check['expected'],
                     access=verify_access.grade(['contrast'], {'contrast':2}))
        self.assertEqual([r['status'] for r in _measurements(check, {})], ['Unverified', 'Unverified', 'Adjust'])

    def test_redacted_measurements_group_only_identical_differences(self):
        rows = []
        for page, font in [('orders', 'Arial'), ('billing', 'Georgia'), ('returns', 'Arial')]:
            check = dict(page=page, rule='heading', measured=True, status='Adjust',
                         expected={'font-family': 'Inter'}, observed={'font-family': font})
            rows.extend(_measurements(check, {}))
        result = quick_design.summarize(rows, 'Checked pages', 'Review.')
        self.assertEqual([d['pages'] for d in result['differences']], [['orders', 'returns'], ['billing']])
        public = str(result) + str(quick_design.documents(result))
        for private in ('Arial', 'Georgia', 'Inter', '_group', rows[0]['_group']):
            self.assertNotIn(private, public)

    def test_exception_requires_live_scoped_proof_and_preserves_raw_outcome(self):
        binding = dict(version='v1', decision='approved', context='phone')
        retained = dict(binding, page='checkout', rule='R1', id='E1', reason='Retained',
                        at='2020-01-01T00:00:00+00:00', expires='2099-01-01T00:00:00+00:00')
        model = dict(style=dict(rules=[dict(id='R1')]),
                     governance=dict(exceptions=[retained], rules={'checkout': {'R1': dict(binding, status='active')}}))
        check = dict(page='checkout', rule='R1', component='Product card', measured=True, status='Adjust',
                     reference='before', current='after', expected={'color': '#000'}, observed={'color': 'url(private)'})

        def observe(**overrides):
            rows = _observations(dict(summary=dict(coverageGaps=[])), [dict(check, **overrides)],
                                 model, dict(governance=dict(status='Current')))
            return [{k: v for k, v in row.items() if k != '_group'} for row in rows]
        raw = [dict(page='checkout', rule='R1 color', category='cards', status='Adjust')]
        self.assertEqual(observe(), [dict(page='checkout', rule='R1', category='exceptions', status='Match')])
        self.assertEqual(check['status'], 'Adjust')
        self.assertEqual(observe(reference=None), raw)
        self.assertEqual(observe(page='other'), [dict(raw[0], page='other')])
        retained['expires'] = '2020-01-02T00:00:00+00:00'
        self.assertEqual(observe(), raw)
        retained['expires'] = '2099-01-01T00:00:00+00:00'
        retained['revoked'] = '2020-01-02T00:00:00+00:00'
        self.assertEqual(observe(), raw)
