from pathlib import Path
import tempfile,unittest,json
from datetime import datetime,timezone,timedelta
from unittest.mock import patch
import verify_state_test as fixtures
import governance_decisions as gd
import verify_governance as gov
import verify_state as vs
import shared_standards as shared
import portfolio_registry as registry
import portfolio
from types import SimpleNamespace


class Shared(unittest.TestCase):
    def setUp(self):
        self.store=Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()/'portfolio'
        self.projects=[]
        self.participants={}
        for name,size in [('Alpha','16px'),('Beta','18px'),('Gamma',None)]:
            fixture=fixtures.Fixture()
            fixture.setUp()
            self.addCleanup(fixture.doCleanups)
            root=fixture.root
            home=vs.storage(root)
            vs.save(home/'config.json',dict(root=vs.digest(str(root)),plan='plan.json',setupAt='2026-01-01T00:00:00Z',planHash=vs.digest(fixture.plan)))
            gd.execute(root,home,SimpleNamespace(action='enable'))
            entry=registry.register(self.store,root,name,['web'])
            self.projects.append(entry)
            if size:
                self.participants[entry['id']]=dict(rule='TABLE-01',pages=['orders'],expected={'font-size':size})
        self.a,self.b,self.c=self.projects
        self.file=self.store/'shared'/'labels.json'
        self.file.parent.mkdir(exist_ok=True)
        self.source=dict(schema='shared/9',standard='labels',version='v2',intent='Inline (required)',participants=self.participants)
        self.publish()

    def publish(self):
        self.file.write_text(json.dumps(self.source))

    def inspect(self,entry):
        root=Path(entry['root'])
        return gd.execute(root,root/vs.PRIVATE,SimpleNamespace(action='inspect'))

    def preview(self,entry,action='adopt'):
        return shared.preview(self.store,entry['id'],'labels',action)

    def record(self,entry,action='adopt',view=None):
        view=view or self.preview(entry,action)
        return shared.record(self.store,entry['id'],'labels',action,view['reviewed'],'Fictional owner',fictional_consent=True)

    def test_independent_decisions_and_rollback(self):
        before=[self.inspect(x) for x in self.projects]
        self.assertEqual(self.preview(self.b)['expected'],{'font-size':'18px'})
        self.assertEqual([self.inspect(x) for x in self.projects],before)
        with self.assertRaises(ValueError):
            self.preview(self.c)
        self.record(self.a)
        self.record(self.b,'defer')
        self.assertEqual(shared.summary(self.store,self.b)[0]['status'],'deferred')
        self.assertEqual(self.inspect(self.a)['rules']['orders']['TABLE-01']['version'],'v2')
        self.assertEqual(self.inspect(self.a)['rules']['returns'],before[0]['rules']['returns'])
        b=self.inspect(self.b)
        self.record(self.a,'rollback')
        a=self.inspect(self.a)
        self.assertEqual(a['rules']['orders']['TABLE-01']['version'],'training-1')
        self.assertEqual(len(a['history']),2)
        self.assertEqual(self.inspect(self.b),b)
        self.assertEqual(self.inspect(self.c),before[2])

    def test_active_pin_is_separate_from_latest_proposal(self):
        def check(status,pins):
            rows=shared.summary(self.store,self.a)
            self.assertEqual(rows[0]['pinnedVersions'],pins)
            self.assertEqual(portfolio.measures([dict(status='current',rules=rows)])['adoption'],
                             {status:1,'currently pinned':int(bool(pins))})
        self.record(self.a)
        self.source['version']='v3'
        self.publish()
        self.record(self.a,'defer')
        check('deferred',['v2'])
        self.record(self.a)
        check('adopted',['v3'])
        self.record(self.a,'rollback')
        check('rolled-back',['v2'])
        self.record(self.a,'rollback')
        check('rolled-back',[])

    def test_source_and_identity_bound(self):
        view=self.preview(self.a)
        with self.assertRaises(ValueError):
            self.record(self.b,view=view)
        self.source['version']='v3'
        self.publish()
        with self.assertRaises(ValueError):
            self.record(self.a,view=view)
        self.record(self.a)
        self.assertFalse(shared.summary(self.store,self.a)[0]['changed'])
        self.source['intent']='Changed'
        self.publish()
        self.assertTrue(shared.summary(self.store,self.a)[0]['changed'])
        self.assertEqual(self.preview(self.a)['conflicts'],['orders'])
        self.record(self.b,'reject')
        self.assertEqual(shared.summary(self.store,self.b)[0]['status'],'rejected')
        self.file.unlink()
        self.assertIsNone(shared.summary(self.store,self.a)[0]['changed'])
        self.record(self.a,'rollback')

    def test_scoped_exception_boundary(self):
        now=datetime.now(timezone.utc)
        reg=self.inspect(self.a)
        binding=reg['rules']['orders']['TABLE-01']
        reg['exceptions'].append(dict(rule='TABLE-01',page='orders',id='fixture',version=binding['version'],
            decision=binding['decision'],context=binding['context'],at=(now-timedelta(days=1)).isoformat(),
            expires=now.isoformat(),reason='Fictional',revoked=None))
        for seconds,status in [(-1,'Expiring'),(0,'Expired'),(1,'Expired')]:
            when=now+timedelta(seconds=seconds)
            self.assertEqual(next(gov.exceptions(reg,when))['status'],status)
            self.assertEqual(list(gov.exceptions(self.inspect(self.b),when)),[])

    def test_source_race_refused_before_journal_write(self):
        before=self.inspect(self.a)
        original=registry.recheck
        def changed(store,entry):
            if list((Path(entry['root'])/vs.PRIVATE).glob('tmp*.json')):
                self.source['intent']='Race'
                self.publish()
            return original(store,entry)
        with patch.object(registry,'recheck',changed):
            with self.assertRaises(ValueError):
                self.record(self.a)
        self.assertEqual(self.inspect(self.a),before)
        self.assertFalse(list((Path(self.a['root'])/vs.PRIVATE).glob('tmp*.json')))

    def test_versioned_intent_preserves_exception_and_local_override(self):
        root=Path(self.a['root'])
        home=root/vs.PRIVATE
        def decide(proposal):
            (root/'proposal.json').write_text(json.dumps(proposal))
            args=SimpleNamespace(action='preview',proposal='proposal.json',owner='Fictional owner',
                                 fictional_consent=True,consent=False,reject=False)
            args.reviewed=gd.execute(root,home,args)['reviewed']
            args.action='record'
            gd.execute(root,home,args)
        self.source['version']='v2.1'
        self.publish()
        self.assertEqual(self.preview(self.a)['version'],'v2.1')
        with patch.object(gd,'validated_failure'):
            decide(dict(kind='exception',rule='TABLE-01',reason='Fictional',pages=['orders'],
                        expires='2099-01-01T00:00:00Z'))
        self.assertEqual(self.preview(self.a)['conflicts'],['orders'])
        self.assertFalse(self.preview(self.b)['conflicts'])
        decide(dict(kind='adopt',rule='TABLE-01',reason='Variant',pages=['returns'],
                    version='custom',expected={'font-size':'17px'}))
        self.participants[self.a['id']]['pages']=['orders','returns']
        self.publish()
        self.assertEqual(self.preview(self.a)['conflicts'],['orders','returns'])
        with self.assertRaises(ValueError):
            self.record(self.a)

    def test_new_version_after_adoption_and_rollback(self):
        self.record(self.a)
        for version in ('v3','v4'):
            self.source['version']=version
            self.publish()
            self.record(self.a)
            self.assertEqual(self.inspect(self.a)['rules']['orders']['TABLE-01']['version'],version)
            self.record(self.a,'rollback')
            self.assertEqual(self.inspect(self.a)['rules']['orders']['TABLE-01']['version'],'v2')

    def test_exact_dependency_narrowing(self):
        import verify
        root=Path(self.a['root'])
        def snap():
            return verify.snapshot(root,vs.load(root/vs.PRIVATE/'config.json'))[1]
        old=snap()
        self.record(self.a)
        new=snap()
        def check(prev,cur):
            delta=shared.narrow(prev,cur,self.inspect(self.a),vs.impact(prev,cur))
            self.assertTrue(delta['invalidate'])
            return set(delta['affected'])
        self.assertEqual(check(old,new),{'orders'})
        self.assertEqual(check(dict(old,engine='unknown'),new),set(new['pages']))
        self.assertEqual(check(dict(old,governance='unknown'),new),set(new['pages']))
        (root/'site/header.css').write_text('/* changed */')
        self.assertEqual(check(old,snap()),{'orders','returns','shipments'})
        self.record(self.a,'rollback')
        self.assertEqual(check(old,snap()),{'orders','returns','shipments'})

    def test_inventory_narrows_only_verified_projection(self):
        import verify
        root=Path(self.a['root'])
        home=root/vs.PRIVATE
        cfg=vs.load(home/'config.json')
        (home/'edits').mkdir(exist_ok=True)
        original=verify.snapshot(root,cfg)[1]
        vs.save(home/'state.json',dict(source=original))
        self.record(self.a)
        _,_,_,issue,_,edit,_=verify.inventory(root,home,vs.load(home/'config.json'),'manual')
        self.assertFalse(issue)
        self.assertTrue(edit['invalidate'])
        self.assertEqual(list(edit['affected']),['orders'])
        self.assertEqual(edit['expected'],{'orders':['TABLE-01']})

    def test_shared_dependencies_part_of_installation(self):
        import verify_hooks
        with tempfile.TemporaryDirectory() as folder,patch.object(verify_hooks,'HERE',Path(folder)):
            for name in ['shared_standards.py','portfolio_registry.py']:
                old=verify_hooks.fingerprint()
                (Path(folder)/name).write_text('# test')
                self.assertNotEqual(old,verify_hooks.fingerprint())
