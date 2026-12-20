"""A list cannot clear verification on the strength of unrelated CSS checks."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/web-style-system/scripts'))
import verify_lists


class Integrity(unittest.TestCase):
    def test_no_injected_rows(self):
        with self.assertRaises(ValueError):
            verify_lists.gaps([dict(page='orders', checks=[], listControls=[{}])], {})

    def test_failed_capture_requires_coverage_and_cannot_be_dropped(self):
        spec = dict(component='table', variant='shared', records='[data-record]',
                    controls=dict(previous='#previous', next='#next', range='#range', current='#current'),
                    expected=dict(ids=['r1'], total=1, size=5, page=1,
                                  labels=dict(previous='Previous', next='Next')))
        standard = dict(rules=[dict(id='Pager', rule=dict(listControls=spec))])
        page = dict(page='orders', checks=[dict(id='orders:Pager', ruleId='Pager', outcome='Unverified')])
        self.assertTrue(verify_lists.gaps([page], standard, capture=True))
        self.assertTrue(verify_lists.gaps([page], standard))
        page['listControls'].pop()
        with self.assertRaises(ValueError):
            verify_lists.gaps([page], standard)

    def test_inventory_does_not_hide_behavior_failure_behind_matching_css(self):
        import verify_metrics
        p = dict(id='orders', file='orders.html', route='/orders', rules=['Pager'])
        check = dict(page='orders', rule='Pager', measured=True, context=dict(page='/orders'), status='Match')
        role = dict(status='Match', behavior='Adjust')
        view = dict(page='orders', rule='Pager', roles=[role, role])
        receipt = dict(id='1', origin='Stop', outcome='Incomplete', affected=['orders'], excluded=[],
                       checks=[check], listControls=[view])
        result = verify_metrics.inventory(dict(pages=[p]), dict(files={'orders.html':'hash'}), [receipt])[0]
        self.assertEqual((result['result'], result['unresolved']), ('Adjust', 1))

    def test_duplicate_pager_requires_review(self):
        from list_controls import discover
        html = '<button id="previous"></button><span id="current"></span><button id="next"></button>'
        rows = [dict(role=key, selector='#'+key) for key in ('previous', 'current', 'next')]
        page = dict(listCandidates=discover(html+'<button id="other-next"></button>'))
        self.assertTrue(verify_lists.discovery_gap(page, rows))
