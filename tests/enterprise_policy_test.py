"""Enterprise decisions checked against explicit expectations in unrelated disposable folders."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import verify_state_test
import enterprise_policy as ep
import portfolio_registry as registry
import verify_state as state
from enterprise_authority import fixture,require_role

NOW='2026-12-12T12:00:00Z'
LATER='2026-12-12T13:00:00Z'
END='2027-01-01T00:00:00Z'
OWNER=fixture('owner','Owner')
AUTHOR=fixture('author','Author')
REVIEWER=fixture('reviewer','Reviewer')


class Governance(unittest.TestCase):
    def setUp(self):
        base=Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.store=base/'private'
        self.ids=[]
        for name in ('Alpha','Beta','Gamma'):
            root=base/name
            root.mkdir()
            (root/'page').write_bytes(b'unchanged')
            self.ids.append(registry.register(self.store,root,name,['web'])['id'])
        self.a,self.b,self.c=self.ids
        self.ref=dict(policy='labels',version='v1')
        self.scope=dict(self.ref,app=self.a)
        self.draft=dict(id='labels',version='v1',rule='TABLE-01',pages=['orders'],platform='web',
                        mandatory=True,severity='high',role='maintainer',purpose='Readable labels',
                        remedy='Restore size',effective=NOW,review=END,expected={'font-size':'16px'},
                        invited=[self.a,self.b],reason='Initial',dependencies=[],evidence=['receipt'])
        ep.enable(self.store,fictional=True)

    def submit(self,action,payload,actor=OWNER,now=NOW):
        check=ep.preview(self.store,action,payload,now)
        return ep.record(self.store,action,payload,check['reviewed'],actor,now)

    def publish(self,rule=None):
        rule=rule or self.draft
        ref=dict(policy=rule['id'],version=rule['version'])
        self.submit('draft',rule,AUTHOR)
        self.submit('review',ref,REVIEWER)
        self.submit('approve',ref)
        return dict(ref,app=self.a)

    def view(self,now=NOW):
        return ep.snapshot(self.store,now)['apps']

    def test_optout_separate_votes_and_no_git_or_source_changes(self):
        def inventory():
            return {p:(p.read_bytes(),p.stat().st_mtime_ns) for p in self.store.parent.rglob('*')
                    if p.is_file() and self.store not in p.parents}
        before=inventory()
        reg=registry.entries(self.store)
        self.publish()
        self.submit('adopt',self.scope)
        self.submit('defer',dict(self.scope,app=self.b,reason='Investigate'))
        self.assertNotIn(self.c,self.view())
        self.assertFalse(self.view()[self.b]['policies'])
        self.assertEqual(len(self.view()[self.a]['policies']),1)
        previous=ep.snapshot(self.store,NOW)
        ep.disable(self.store)
        self.assertFalse(ep.snapshot(self.store)['enabled'])
        self.assertRaises(ValueError,ep.enable,self.store)
        ep.enable(self.store,fictional=True)
        self.assertEqual(ep.snapshot(self.store,NOW),previous)
        self.assertEqual(registry.entries(self.store),reg)
        self.assertEqual(inventory(),before)

    def test_stale_approval_cannot_publish_and_independent_review(self):
        check=ep.preview(self.store,'draft',self.draft,NOW)
        self.assertRaises(ValueError,ep.record,self.store,'draft',dict(self.draft,reason='Changed'),
                          check['reviewed'],AUTHOR,NOW)
        self.submit('draft',self.draft,AUTHOR)
        for actor in (None,{'role':'reviewer'},fixture('reviewer','Author'),fixture('auditor','Reader')):
            self.assertRaises(ValueError,self.submit,'review',self.ref,actor)
        self.submit('review',self.ref,REVIEWER)
        self.assertRaises(ValueError,self.submit,'approve',self.ref,fixture('owner','Reviewer'))
        self.submit('approve',self.ref)
        self.assertRaises(ValueError,self.submit,'adopt',self.scope,fixture('maintainer','Other',[self.b]))
        self.assertRaises(ValueError,require_role,OWNER,'release',True)
        self.assertRaises(ValueError,require_role,OWNER,'export',False)
        self.assertRaises(ValueError,require_role,REVIEWER,'export',True,[self.a])

    def test_expiry_equality_revoke_and_readonly(self):
        self.publish()
        self.submit('adopt',self.scope)
        request=dict(self.scope,condition='orders',risk='Visual variance',mitigation='Monitor',
                     reason='Awaiting repair',evidence='result-1',expiry=LATER)
        self.assertRaises(ValueError,self.submit,'exception',dict(request,condition='other'))
        event=self.submit('exception',request)
        path=self.store/ep.FILE
        baseline=(path.read_bytes(),path.stat().st_mtime_ns)
        for now,expected in [(NOW,'active'),(LATER,'expired'),(END,'expired')]:
            self.assertEqual(self.view(now)[self.a]['exceptions'][0]['status'],expected)
        self.assertEqual((path.read_bytes(),path.stat().st_mtime_ns),baseline)
        self.submit('revoke',dict(self.scope,target=event['id'],reason='Owner request'))
        self.assertEqual(self.view()[self.a]['exceptions'][0]['status'],'revoked')

    def test_conflict_review_resolution_variant_and_rollback(self):
        self.publish()
        self.submit('adopt',self.scope)
        self.submit('adopt',dict(self.scope,app=self.b))
        v2=self.publish(dict(self.draft,version='v2',effective=LATER,variants={self.a:{'font-size':'18px'}}))
        self.submit('adopt',v2)
        self.assertEqual(self.view()[self.a]['policies'][0]['version'],'v1')
        self.assertEqual(self.view(LATER)[self.a]['policies'][0]['expected'],{'font-size':'18px'})
        self.assertEqual(self.view(LATER)[self.b]['policies'][0]['version'],'v1')
        other=self.publish(dict(self.draft,id='large',expected={'font-size':'20px'}))
        self.assertRaises(ValueError,self.submit,'adopt',other)
        self.submit('rollback',dict(v2,reason='Restore original'),now=LATER)
        self.assertEqual(self.view(LATER)[self.a]['policies'][0]['version'],'v1')
        self.submit('withdraw',dict(self.scope,reason='Reviewed conflict'),now=LATER)
        self.submit('adopt',other,now=LATER)
        self.assertEqual(self.view(LATER)[self.a]['policies'][0]['id'],'large')
        self.assertEqual(self.view(LATER)[self.b]['policies'][0]['id'],'labels')

    def test_recovery_contention_and_checkout_change(self):
        self.publish()
        check=ep.preview(self.store,'adopt',self.scope,NOW)
        path=self.store/ep.FILE
        before=path.read_bytes()
        with state.lock(self.store,'registry.lock'):
            self.assertRaises(ValueError,self.submit,'adopt',self.scope)
        with patch.object(Path,'replace',side_effect=OSError):
            self.assertRaises(OSError,self.submit,'adopt',self.scope)
        self.assertEqual(before,path.read_bytes())
        root=self.store.parent/'Alpha'
        (root/'.git').mkdir()
        (root/'.git/HEAD').write_text('ref: refs/heads/changed')
        self.assertRaises(ValueError,ep.record,self.store,'adopt',self.scope,check['reviewed'],OWNER,NOW)
        doc=state.load(path)
        doc['events'][0]['payload']['reason']='tampered'
        state.save(path,doc)
        self.assertRaises(ValueError,ep.snapshot,self.store)

    def test_scheduled_dependency_blocks_early_withdrawal(self):
        self.publish()
        self.submit('adopt',self.scope)
        other=self.publish(dict(self.draft,id='dependent',effective=LATER,dependencies=['labels']))
        self.submit('adopt',other)
        self.assertRaises(ValueError,self.submit,'withdraw',dict(self.scope,reason='Pending activation'))

    def test_review_cannot_transfer_after_relink(self):
        self.submit('draft',self.draft,AUTHOR)
        self.submit('review',self.ref,REVIEWER)
        root=self.store.parent/'Alpha'
        (root/'.git').mkdir()
        (root/'.git/HEAD').write_text('ref: refs/heads/changed')
        registry.relink(self.store,self.a,root)
        self.assertRaises(ValueError,self.submit,'approve',self.ref)

    def test_mixed_bindings_remain_visible(self):
        self.publish()
        self.submit('adopt',self.scope)
        root=self.store.parent/'Alpha'
        (root/'.git').mkdir()
        (root/'.git/HEAD').write_text('ref: refs/heads/changed')
        registry.relink(self.store,self.a,root)
        other=self.publish(dict(self.draft,id='other',pages=['invoices']))
        self.submit('adopt',other)
        self.assertIsNone(self.view()[self.a]['binding'])
