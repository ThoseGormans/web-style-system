from enterprise_baseline_test import projects, inventory
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import enterprise as e
import enterprise_policy as ep
from enterprise_authority import fixture


class Integration(unittest.TestCase):
    def setUp(self):
        self.folder=Path(self.enterContext(TemporaryDirectory())).resolve()
        self.store,self.entries=projects(self.folder)
        ep.enable(self.store,fictional=True)

    def test_snapshot_never_replaces_decisions(self):
        before=inventory(self.store)
        e.refresh(self.store)
        self.assertEqual(inventory(self.store)[Path(ep.FILE)],before[Path(ep.FILE)])
        self.assertEqual(len(e.snapshot(self.store)['apps']),3)

    def test_same_size_policy_replacement_during_lookup(self):
        import os
        from unittest.mock import patch
        import enterprise_evidence
        journal=self.store/ep.FILE
        original=journal.read_bytes()
        stamp=journal.stat()
        project=enterprise_evidence.application

        def replace(*args):
            app=project(*args)
            changed=original.replace(b'enterprise/10',b'enterprise/11')
            self.assertNotEqual(changed,original)
            journal.write_bytes(changed)
            os.utime(journal,ns=(stamp.st_atime_ns,stamp.st_mtime_ns))
            return app

        with patch.object(enterprise_evidence,'application',replace),self.assertRaises(ValueError):
            e.lookup(self.store,[self.entries[0]['id']])
        self.assertEqual(journal.stat().st_size,stamp.st_size)
        self.assertEqual(journal.stat().st_mtime_ns,stamp.st_mtime_ns)
        with self.assertRaises(ValueError):
            e.lookup(self.store)

    def test_checkout_changes_after_first_observation(self):
        from unittest.mock import patch
        build=e._build
        def switching(*args):
            result=build(*args)
            if not (self.folder/'displaced').exists():
                Path(self.entries[0]['root']).rename(self.folder/'displaced')
            return result
        from enterprise_scale import configure
        configure(self.store,[self.entries[0]['id']])
        original=(self.store/e.SNAPSHOT).read_bytes()
        with patch.object(e,'_build',switching),self.assertRaises(ValueError):
            e.refresh(self.store)
        self.assertEqual((self.store/e.SNAPSHOT).read_bytes(),original)

    def test_portfolio_read_only_tamper_and_disable(self):
        from enterprise_scale import configure
        ids=[row['id'] for row in self.entries]
        configure(self.store,ids[:2])
        before=inventory(self.folder)
        for result in (e.lookup(self.store),e.snapshot(self.store)):
            self.assertEqual([app['outcome'] for app in result['apps']],
                             ['Incomplete','Incomplete','Outside scope'])
        self.assertEqual(before,inventory(self.folder))
        p=self.store/e.SNAPSHOT
        p.write_bytes(p.read_bytes().replace(b'Harbor',b'Harb0r'))
        with self.assertRaises(ValueError):
            e.snapshot(self.store)
        self.assertEqual(e.lookup(self.store)['kpis']['gaps'],2)
        ep.disable(self.store)
        with self.assertRaises(ValueError):
            e.lookup(self.store)
        self.assertEqual(inventory(self.folder/'apps'),
                         {Path(*k.parts[1:]):v for k,v in before.items() if k.parts[0]=='apps'})

    def test_review_cannot_claim_invented_policy_pass(self):
        from enterprise_scale import configure
        key=self.entries[0]['id']
        configure(self.store,[key])
        valid=e.review(self.store,key,'labels','v1')['payload']
        forged=dict(valid,outcome='Meets policy')
        with self.assertRaises(ValueError):
            ep.preview(self.store,'evaluate',dict(valid,evidence='invented'))
        with self.assertRaises(ValueError):
            ep.preview(self.store,'evaluate',forged)

    def test_previous_review_is_scoped_to_current_adoption(self):
        from enterprise_scale import configure
        key=self.entries[0]['id']
        configure(self.store,[key])
        event=e.review(self.store,key,'labels','v1')
        self.assertEqual(event['payload']['outcome'],'Incomplete')
        self.assertEqual(e.lookup(self.store)['apps'][0]['change'],'Unknown')
        e.review(self.store,key,'labels','v1',event['reviewed'],fixture('owner','Owner'))
        self.assertEqual(e.lookup(self.store)['apps'][0]['change'],'Unchanged')
        self.assertEqual(e.lookup(self.store)['apps'][1]['change'],'Unknown')


    def test_failed_recheck_drops_derived_metrics(self):
        import enterprise_evidence as source
        from unittest.mock import patch
        key=self.entries[0]['id']
        from enterprise_scale import configure
        configure(self.store,[key])
        def stale(store,entry,app,images):
            app.update(comparisons=['untrusted'],automation={'eligible':1})
            app['obligations'][0].update(approved='untrusted',history=['untrusted'])
            raise ValueError('Changed during validation')
        with patch.object(source,'_read',stale):
            result=e.lookup(self.store,[key])
        self.assertNotIn('untrusted',str(result))
        self.assertIsNone(result['kpis']['automation']['eligible'])

    def test_shared_source_cause_requires_matching_artifacts(self):
        import enterprise_evidence as source
        from copy import deepcopy
        app=dict(id='a',revision='r',checkout='c',comparisons=[])
        item=dict(component='orders',platform='web',rule='TABLE-01',expected={'font-size':'16px'},
                  at='2026-01-01T00:00:00Z',policy='tables',version='v1',decision='first')
        check=dict(id='cell',ruleId=item['rule'],expected=item['expected'],observed={'font-size':'14px'},
                   outcome='Adjust',sheetHashes={'font-size':'a'*64})
        pair=dict(check='cell',reference={'sha256':'b'*64},current={'sha256':'c'*64})
        run=dict(runId='d'*32,time=item['at'],pages=[dict(page='orders',checks=[check],comparisons=[pair])])
        other=deepcopy(item)
        source._attach(app,item,None,run,[],False)
        source._attach(dict(app,id='b'),other,None,run,[],False)
        self.assertTrue(item.get('cause'))
        self.assertEqual(item['cause'],other['cause'])
        check['sheetHashes']['font-size']='e'*64
        source._attach(app,other,None,run,[],False)
        self.assertNotEqual(item['cause'],other['cause'])

    def test_repeat_renewal_count_is_scoped(self):
        from enterprise_scale import configure
        key=self.entries[0]['id']
        configure(self.store,[key])
        role=fixture('owner','Owner')
        def act(action,p):
            view=ep.preview(self.store,action,p)
            return ep.record(self.store,action,p,view['reviewed'],role)
        base=dict(policy='labels',version='v1',app=key,reason='reviewed')
        request=dict(base,condition='orders',evidence='original',risk='risk',mitigation='mitigate',
                     expiry='2098-03-01T00:00:00Z')
        for _ in range(2):
            decision=act('exception',request)
            act('revoke',dict(base,target=decision['id']))
        act('exception',request)
        self.assertEqual(e.lookup(self.store,[key])['kpis']['renewed'],1)

    def test_known_adopted_scope_survives_stale_evidence(self):
        from enterprise_scale import configure
        from unittest.mock import patch
        ids=[row['id'] for row in self.entries]
        configure(self.store,ids)
        with patch('portfolio.inspect_app',return_value={'status':'stale'}):
            result=e.lookup(self.store)
        self.assertEqual(result['kpis']['coverage'],dict(numerator=0,denominator=3,rate=0))
        self.assertEqual(result['kpis']['gaps'],3)
        self.assertTrue(all(a['outcome']=='Incomplete' for a in result['apps']))
        with patch('portfolio.inspect_app',return_value={'status':'unavailable'}):
            self.assertEqual(e.lookup(self.store)['kpis']['coverage']['rate'],'Unknown')
