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
