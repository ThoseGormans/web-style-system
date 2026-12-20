"""A shared standard cannot carry a V11 decision to an independent consumer."""
from pathlib import Path
import unittest

from preference_store_test import PROOF, rule, store, vs
import shared_standards_test as legacy


class Consumer(unittest.TestCase):
    def test_consumer_adoption_preserves_behavior_exceptions(self):
        apps=legacy.Shared()
        apps.setUp()
        self.addCleanup(apps.doCleanups)
        alpha,beta,gamma=[Path(entry['root'])/vs.PRIVATE for entry in apps.projects]
        exception=dict(page='returns',reason='Keep existing route',expires='2099-01-01T00:00:00Z')
        for home,decision in [(alpha,'required'),(beta,'prohibited')]:
            item=dict(rule(decision),task='secondary details',exceptions=[exception])
            draft=store.preview(home,[item],evidence=PROOF)
            store.record(home,draft,draft['reviewed'])
        prior=[store.active(home) for home in (alpha,beta,gamma)]
        apps.source['version']='v3'
        apps.publish()
        previews=[apps.preview(entry) for entry in (apps.a,apps.b)]
        self.assertEqual([p['version'] for p in previews],['v3','v3'])
        self.assertEqual([p['expected']['font-size'] for p in previews],['16px','18px'])
        with self.assertRaises(ValueError):
            apps.preview(apps.c)
        with self.assertRaises(ValueError):
            apps.record(apps.b,view=previews[0])
        apps.record(apps.a,view=previews[0])
        apps.record(apps.b,'defer')
        self.assertEqual(apps.inspect(apps.a)['rules']['orders']['TABLE-01']['version'],'v3')
        self.assertEqual(legacy.shared.summary(apps.store,apps.b)[0]['status'],'deferred')
        self.assertEqual(prior,[store.active(home) for home in (alpha,beta,gamma)])
        for home in (alpha,beta):
            self.assertFalse(store.applicable(store.active(home)['rules'][0],'returns'))
        apps.record(apps.a,'rollback')
        self.assertEqual(prior,[store.active(home) for home in (alpha,beta,gamma)])
