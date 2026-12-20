"""Owner workflow, counter integrity, proposed reuse and approval boundaries."""
from copy import deepcopy
import json
from unittest.mock import patch

import style_authority_test as fixtures
import style_authority as sa
import style_transaction as tx
import style_health
import styles
import verify_state as vs


class Owner(fixtures.Command):
    # Keep the same isolated setup without repeating the other integration tests.
    invoke=fixtures.Authority.invoke
    simulated=fixtures.Authority.simulated

    def setUp(self):
        super().setUp()
        self.css=self.root/'site/style.css'
        self.css.write_text(':root{--pad:16px;--shade:#154b78}th{padding:16px;padding:16px;color:var(--shade)}'
                            '.item{padding:16px}.muted{color:#154b78}')
        for p in self.plan['pages']:
            (self.root/p['file']).write_text('<link rel="stylesheet" href="style.css"><table><tr><th>A</th></tr></table>')
        self.plan['styleAuthority']={'entry':'site/style.css'}
        (self.root/'plan.json').write_text(json.dumps(self.plan))
        self.setup('codex')
        self.initial=self.invoke('scan')
        self.approval=self.invoke('bind','--owner','fixture','--reviewed',self.initial['review'])['approval']

    def info(self):
        return vs.load(self.home/self.invoke('scan')['inventory'])

    def test_master_index_does_not_claim_unapproved_definitions(self):
        unbound=vs.load(self.home/self.initial['inventory'])
        self.assertTrue(all(row['approval'] is None for row in unbound['authority']['definitions']))
        index=self.info()['authority']
        self.assertTrue(all(row['approval']==self.approval for row in index['definitions']))
        self.assertEqual(index['definitions'][0]['scope'],'application')
        self.assertEqual(index['definitions'][0]['category'],'token')
        self.assertEqual(index['components']['.item']['consumers'],sorted(p['id'] for p in self.plan['pages']))
        self.css.write_text(self.css.read_text().replace('16px','14px'))
        changed=self.info()
        self.assertTrue(all(d['approval'] is None for d in changed['authority']['definitions'] if d['value']=='14px'))
        self.assertGreater(changed['metrics']['unapprovedHardcoded'],0)

    def test_review_drift_without_making_it_an_approval(self):
        self.css.write_text(self.css.read_text()+'.added{font-size:18px}')
        drift=self.invoke('scan')
        self.assertTrue(drift['gaps'])
        self.assertTrue(drift['review'])
        with self.assertRaises(ValueError):
            self.invoke('bind','--owner','fixture','--reviewed',self.initial['review'])
        self.assertEqual(vs.load(self.home/sa.FILE)['approval'],self.approval)
        self.invoke('bind','--owner','fixture','--reviewed',drift['review'])
        self.assertFalse(self.invoke('scan')['gaps'])
        self.assertEqual(vs.load(next(self.home.glob('authority-*.json')))['approval'],self.approval)

    def test_entry_must_be_loaded_not_just_a_declared_dependency(self):
        for p in self.plan['pages']:
            p['dependencies']=['site/style.css']
            (self.root/p['file']).write_text('<h1>Orders</h1>')
        (self.root/'plan.json').write_text(json.dumps(self.plan))
        self.setup('codex')
        row=self.invoke('scan')
        self.assertIsNone(row['review'])
        self.assertTrue(any('Missing shared entry' in gap for gap in row['gaps']))

    def test_bad_root_token_inputs_do_not_start_capture(self):
        data=self.info()
        for value in ['#12345','#1234567','#12','#abcdx','10px','0','5em']:
            with self.subTest(value=value),self.assertRaises(ValueError):
                styles.proposal(data,'--shade',value)
        with self.assertRaises(ValueError):
            styles.proposal(data,'--pad','#abc')

    def test_select_and_link_a_literal_to_an_existing_approved_token(self):
        matches=self.invoke('suggest','--name=padding','--value=16px')
        self.assertEqual(matches['tokens'],['--pad'])
        self.assertEqual(matches['counts']['pages'],4)
        item=next(d for d in matches['definitions'] if d['selector']=='.item')
        before=self.css.read_bytes()
        with patch.object(styles,'capture',self.simulated()):
            p=self.invoke('preview','--reuse=--pad','--only',item['id'])
            self.assertEqual(p['scopes'],['consolidate','shared'])
            self.assertEqual(self.css.read_bytes(),before)
            self.assertEqual(p['counts'],dict(pages=4,selectors=1,declarations=1,files=1))
            with self.assertRaises(ValueError):
                self.invoke('apply','--scope','consolidate','--reviewed',p['review'],'--owner','fixture')
            self.assertEqual(self.css.read_bytes(),before)
            r=self.invoke('apply','--scope','consolidate','--scope','shared','--reviewed',p['review'],'--owner','fixture')
        self.assertTrue(r['passed'])
        self.assertEqual(self.css.read_bytes(),before.replace(b'.item{padding:16px}',b'.item{padding:var(--pad)}'))
        self.assertEqual(self.invoke('explain','--name=--pad')['counts']['declarations'],2)
        self.assertFalse(self.invoke('scan')['gaps'])

    def test_no_semantic_guess_or_unscoped_replacement(self):
        info=self.info()
        key=next(d['id'] for d in info['declarations'] if d['selector']=='.muted')
        for opts in [('--reuse=--pad',),('--reuse=--pad','--only',key),('--only','unknown'),
                     ('--reuse=--shade','--only',key,'--token=--shade','--value=#ccc')]:
            with self.subTest(opts=opts),self.assertRaises(ValueError):
                self.invoke('preview',*opts)

    def test_no_binding_or_preview_for_unreviewed_shared_authority(self):
        self.css.write_text(self.css.read_text()+':root{--shade:#fff}')
        scan=self.invoke('scan')
        self.assertIsNone(scan['review'])
        self.assertIn('competing-authority',{f['kind'] for f in vs.load(self.home/scan['inventory'])['findings']})

    def test_malformed_plan_setting_rejected(self):
        for settings in (True,{'entry':'site/style.css','sanitizedStatic':'yes'},
                         {'entry':'site/style.css','automatic':True},{'entry':'../evil.css'}):
            with self.subTest(options=settings),self.assertRaises(ValueError):
                (self.root/'plan.json').write_text(json.dumps(dict(self.plan,styleAuthority=settings)))
                vs.read_plan(self.root,'plan.json')

    def test_interrupted_batches_cannot_give_a_verification_receipt(self):
        with patch.object(styles,'capture',self.simulated()):
            p=self.invoke('preview')
            with patch.object(styles.preserve,'compare',side_effect=[{'passed':True},KeyboardInterrupt()]):
                with self.assertRaises(KeyboardInterrupt):
                    self.invoke('apply','--scope','consolidate','--owner','fixture','--reviewed',p['review'])
            self.call('run','--full',code=3)
            self.assertEqual(self.invoke('recover')[0]['status'],'rolledBack')
            self.assertEqual(self.css.read_text().count('padding:16px'),3)

    def test_one_time_permission_must_be_revocable(self):
        before=self.css.read_bytes()
        with patch.object(styles,'capture',self.simulated()):
            p=self.invoke('preview')
            self.invoke('apply','--scope','consolidate','--owner','fixture','--reviewed',p['review'],'--repeat-once')
            self.assertEqual(self.invoke('revoke')['status'],'Disabled')
            self.css.write_bytes(before)
            self.hook('PostToolUse')
            self.hook('Stop')
            self.assertEqual(self.css.read_bytes(),before)

    def test_incomplete_cascade_observations_do_not_count_as_verified(self):
        report=self.info()
        sa.finish(self.home,report,[dict(page='orders',checks=[dict(outcome='Match')])],
                  {'orders':[dict(property='padding')]},{'affected':['orders']})
        latest=style_health.read(self.home)['current']['metrics']
        self.assertEqual(latest['verifiedPages'],0)
        self.assertNotIn('conflicts',latest)

    def test_malformed_cascade_indices_do_not_receive_credit(self):
        report=self.info()
        query={'property':'padding','expected':'16px','selector':'th','candidates':[report['declarations'][2]]}
        for index in (-1,True,7):
            obs=dict(incomplete=False,sheets=1,shadows=0,runtime=0,
                     findings=[dict(winner=index,matches=[dict(index=index,rank=[0,0,0,1,0])],value='16px')])
            with self.subTest(index=index):
                row=deepcopy(report)
                sa.resolve(row,[query],obs,'orders')
                self.assertTrue(row['gaps'])
                self.assertFalse(row.get('proof'))

    def test_scoped_tolerance_and_exception_details_reach_the_report(self):
        from datetime import datetime,timezone,timedelta
        from governance_decisions import bindings
        plan,current,model,_=styles.state(self.root,self.home)
        standard=model['style']['rules'][0]
        standard['tolerance']={'font-size':0.25}
        registry=bindings(plan,model)
        active=registry['orders'][standard['id']]
        now=datetime.now(timezone.utc)
        record=dict(page='orders',rule=standard['id'],reason='Training exception',id='example',
                    context=active['context'],conditions=active['conditions'],version=active['version'],
                    decision=active['decision'],at=(now-timedelta(days=1)).isoformat(),
                    expires=(now+timedelta(days=45)).isoformat(),revoked=None)
        model['governance']=dict(rules=registry,exceptions=[record])
        report=sa.inspect(self.root,self.home,plan,current,model,full=True)
        exception,=report['exceptions']
        self.assertEqual(exception['status'],'Active')
        self.assertEqual(exception['approval'],active['decision'])
        self.assertEqual(exception['condition']['theme'],'light')
        self.assertEqual(exception['standard'],{'font-size':'16px'})
        query,=sa.probes(report,plan,model,'orders')
        query['candidates']=[dict(path='a.css',line=1,id='a'),dict(path='b.css',line=2,id='b')]
        obs=dict(incomplete=False,sheets=2,shadows=0,runtime=0,findings=[dict(winner=1,
            matches=[dict(index=1,rank=[0,1,0,0,1]),dict(index=0,rank=[0,0,0,1,0])],value='16.2px')])
        sa.resolve(report,[query],obs,'orders')
        self.assertFalse(any(f['kind']=='confirmed-conflict' for f in report['findings']))
        obs['findings'][0]['value']='14px'
        sa.resolve(report,[query],obs,'orders')
        issue=report['findings'][-1]
        self.assertEqual(issue['kind'],'confirmed-conflict')
        self.assertEqual(issue['proof']['winner']['path'],'b.css')
        self.assertEqual(issue['proof']['exceptions'],['example'])
        self.assertEqual(issue['proof']['rule'],standard['id'])
        self.assertEqual(issue['proof']['approval'],active['decision'])
        self.assertEqual(len(issue['proof']['contenders']),2)

    def test_restricted_rule_is_not_probed_outside_its_scope(self):
        plan,current,model,_=styles.state(self.root,self.home)
        data=self.info()
        model['style']['rules'][0]['pages']=['/orders.html']
        self.assertEqual(len(sa.probes(data,plan,model,'orders')),1)
        self.assertEqual(sa.probes(data,plan,model,'returns'),[])
        model['style']['rules'][0]['rule']['controlColorScope']={'state':'disabled'}
        self.assertEqual(sa.probes(data,plan,model,'orders'),[])

    def test_consumer_coverage_requires_every_page_for_the_same_declaration(self):
        sample=self.info()
        d=dict(sample['declarations'][2],consumers=['orders','returns'])
        other=dict(sample['declarations'][3],consumers=['returns'])
        sample.update(declarations=[d,other],findings=[],pages={'orders':[], 'returns':[]},gaps=[])
        pages=[]
        queries={}
        for key,winner in [('orders',d),('returns',other)]:
            queries[key]=[dict(property='padding',selector='th',expected='16px',candidates=[winner])]
            observation=dict(sheets=1,runtime=0,shadows=0,incomplete=False,
                             findings=[dict(value='16px',winner=0,matches=[dict(index=0,rank=[0,0,0,1,0])])])
            pages.append(dict(page=key,styleObservation=observation,checks=[dict(outcome='Match')]))
        sa.finish(self.home,sample,pages,queries,dict(affected=list(queries)))
        self.assertFalse(sample['complete'])
        self.assertNotIn('compliance',style_health.read(self.home)['current']['metrics'])

    def test_css_bound_only_through_an_external_root_requires_resolution(self):
        for p in self.plan['pages']:
            path=self.root/p['file']
            path.write_text('<link rel="stylesheet" href="other.css">'+path.read_text())
        (self.root/'site/other.css').write_text(':root{--other:20px}')
        row=self.invoke('scan')
        self.assertIsNone(row['review'])
        self.assertTrue(row['gaps'])
