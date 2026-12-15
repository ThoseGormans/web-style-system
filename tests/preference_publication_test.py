"""Independent generation boundaries and concurrent confirmation on disk."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from verify_state_test import Fixture, vs
from preference_store_test import PROOF, rule, store


class Publication(Fixture):
    def setUp(self):
        super().setUp()
        self.home=vs.storage(self.root)

    def draft(self,decision):
        return store.preview(self.home,[rule(decision)],evidence=PROOF)

    def publish(self,draft):
        return store.record(self.home,draft,draft['reviewed'])

    def test_one_winner(self):
        barrier=Barrier(2)
        def race(draft):
            barrier.wait(timeout=10)
            try:
                return self.publish(draft)
            except (ValueError,RuntimeError):
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(race,[self.draft('required'),self.draft('prohibited')]))
        valid=[r for r in results if r]
        self.assertEqual(len(valid),1)
        self.assertEqual(store.history(self.home),valid)

    def test_each_publication_boundary(self):
        first=self.publish(self.draft('required'))
        for boundary in (1,2,3):
            with self.subTest(boundary=boundary):
                count=0
                def cut(path,data):
                    nonlocal count
                    count+=1
                    if count==boundary:
                        raise OSError('simulated interruption before atomic replace')
                    vs.save(path,data)
                draft=self.draft('prohibited')
                with patch.object(store,'save',side_effect=cut),self.assertRaises(OSError):
                    self.publish(draft)
                rows=store.history(self.home)
                self.assertEqual(rows[0],first)
                if boundary<3:
                    self.assertEqual(rows,[first])
                else:
                    self.assertEqual(rows[-1]['rules'],draft['rules'])
                    self.assertEqual(rows[-1]['outputs'],draft['outputs'])
                    with self.assertRaises(ValueError):
                        self.publish(store.preview(self.home,[],action='rollback',target='v1'))
                    recovered=self.publish(store.preview(self.home,[],action='rollback',target='v1',
                        evidence=dict(name='Historical comparisons',comparisons=first['images'])))
                    self.assertEqual(recovered['rules'],first['rules'])
                    self.assertEqual(len(store.history(self.home)),3)

    def test_approved_shared_consumers_and_route_loss(self):
        import preference_runtime as runtime
        draft=self.draft('required')
        self.publish(draft)
        def snapshot():
            data=self.snapshot()
            runtime.bind(self.home,data)
            return data
        original=snapshot()
        self.edit()
        changed=snapshot()
        self.assertEqual(set(vs.impact(original,changed)['affected']),{'orders','returns','shipments'})
        self.assertEqual(original['preferences'],changed['preferences'])
        self.publish(self.draft('prohibited'))
        revised=snapshot()
        self.assertTrue(vs.impact(changed,revised)['invalidate'])
        self.assertEqual(set(vs.impact(changed,revised)['affected']),set(changed['pages']))
        (self.root/'site/orders.html').rename(self.root/'site/moved.html')
        after=snapshot()
        impact=vs.impact(revised,after)
        self.assertIn('orders',impact['affected'])
        self.assertTrue(impact['gaps'])
        self.assertTrue(runtime.inputs(self.root,self.plan,after,self.home)['unknowns'])

    def test_probe_and_interface_bytes_bound(self):
        import verify_hooks
        from pathlib import Path
        folder=self.root/'installed'
        folder.mkdir()
        with patch.object(verify_hooks,'HERE',folder):
            for name in ('preference_probe.js','preference_view.mjs','preference_view.css',
                         'preference_runtime.py','preferences.py','portfolio_dashboard.css'):
                path=folder/name
                path.write_bytes(b'alpha')
                before=verify_hooks.fingerprint()
                path.write_bytes(b'bravo')
                self.assertNotEqual(before,verify_hooks.fingerprint(),name)
