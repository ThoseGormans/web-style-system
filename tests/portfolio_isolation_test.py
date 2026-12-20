"""Negative controls on the real V6 transaction with simulated measurements."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import correction_pipeline_test as pipeline
from portfolio_test import inventory
import portfolio
import portfolio_registry as registry
import verify_state as state
import correction_transaction


class Isolation(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.store = Path(private.name).resolve()/'portfolio'
        self.cases = []
        for name in ('Harbor','Papertrail','Cedar'):
            case = pipeline.Pipeline('test_failed_recheck_restores_original')
            self.addCleanup(case.doCleanups)
            case.setUp()
            app = registry.register(self.store,case.root,name,['web'])
            self.cases.append((case,app))

    def test_failed_repair_after_switch_never_redirects_or_leaks(self):
        (a,target),(b,other),(c,_) = self.cases
        before = [inventory(p.root) for p in (b,c)]
        normal = a.measure

        def unavailable(*args):
            # A read of B occurs between patching A and rechecking its presentation.
            if '16px' in a.header.read_text():
                self.assertEqual(registry.resolve(self.store,other['id']),other)
                raise ValueError('Synthetic renderer outage')
            return normal(*args)

        a.measure = unavailable
        with registry.bound(self.store,target['id']) as original:
            registry.recheck(self.store,original)
            result = a.check('automatic')
        self.assertIn('14px',a.header.read_text())
        self.assertEqual(result['counts']['Adjust'],3)
        self.assertEqual(correction_transaction.history(a.home)[0]['status'],'rolledBack')
        self.assertEqual(before,[inventory(p.root) for p in (b,c)])
        self.assertEqual(portfolio.current(self.store,target)['runId'],result['runId'])

    def test_copied_receipt_and_stale_revision_refused(self):
        (a,target),(b,other),_ = self.cases
        a.check('preview')
        b.check('preview')
        with self.assertRaises(ValueError):
            portfolio.current(self.store,dict(target,root=other['root']))
        before = inventory(a.root)
        saved = state.load(b.home/'state.json')
        saved['last'] = state.load(a.home/'state.json')['last']
        state.save(b.home/'state.json',saved)
        with self.assertRaises(ValueError):
            portfolio.current(self.store,other)
        self.assertEqual(before,inventory(a.root))
        actual = registry.recheck

        def switch(store,entry):
            if switch.calls:
                a.header.write_text(a.original)
            switch.calls += 1
            return actual(store,entry)
        switch.calls = 0
        with patch.object(registry,'recheck',side_effect=switch):
            with self.assertRaises(ValueError):
                portfolio.current(self.store,target)
