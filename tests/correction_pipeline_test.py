"""Synthetic measurements exercise orchestration, never credited as native trials."""
import json
import runpy
import subprocess
import sys
from unittest.mock import patch

from verify_cli_test import Command, SCRIPTS, vs
from verify_capture_test import image, mock_capture
import verify
import correction_policy as policy


class Pipeline(Command):
    def setUp(self):
        super().setUp()
        ref=self.root/'style/approved.png'
        ref.write_bytes(image())
        path=self.root/'style/approval.json'
        model=vs.read_json(path)
        model['references']={'TABLE-01':[dict(context=vs.context(self.plan,p),
            image=dict(path='style/approved.png',sha256=vs.file_hash(ref))) for p in self.plan['pages'][:3]]}
        path.write_text(json.dumps(model))
        self.setup()
        subprocess.run([sys.executable,'-B',SCRIPTS/'governance_decisions.py','enable'],
                       cwd=self.root,check=True,capture_output=True)
        self.config=vs.load(self.home/'config.json')
        self.calls=0
        if self._testMethodName!='test_initial_incomplete_scan_cannot_trigger_repair':
            with patch.object(verify.browser,'capture',side_effect=self.measure):
                baseline=verify.run(self.root,self.home,self.config,'manual',full=True)
            self.assertEqual(baseline['counts'],dict(Match=3,Adjust=0,Unverified=1))
            self.calls=0
        self.baseline=set((self.home/'results').glob('*.json'))
        self.edit()

    def test_initial_incomplete_scan_cannot_trigger_repair(self):
        result=self.check('automatic')
        self.assertEqual(result['counts'],dict(Match=0,Adjust=3,Unverified=1))
        self.assertIn('14px',self.header.read_text())
        from correction_transaction import history
        self.assertEqual(history(self.home)[0]['status'],'skipped')

    def measure(self,settings,ctx,rev,rules):
        self.calls+=1
        size='14px' if '14px' in self.header.read_text() else '16px'
        result=mock_capture(ctx,rev,size)
        from hashlib import sha256
        assembled=(self.root/'site/table.css').read_text()
        for part in ('base','header'):
            assembled=assembled.replace('@import "./'+part+'.css";',(self.root/'site'/(part+'.css')).read_text())
        result['findings'][0]['sheetHashes']={'font-size':sha256(assembled.encode()).hexdigest()}
        result['findings'][0]['declarations']={'font-size':'th'}
        return result

    def check(self,mode):
        policy.configure(self.root,self.home,mode,['TABLE-01'],['site/header.css'])
        verify.run(self.root,self.home,self.config,'PostToolUse',observe=True,turn='ordinary')
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            return verify.run(self.root,self.home,self.config,'Stop',turn='ordinary')

    def decide(self,**choice):
        proposal=self.root/'proposal.json'
        proposal.write_text(json.dumps(dict(choice,rule='TABLE-01',pages=['orders'],reason='Fixture variant')))
        def cli(*args):
            command=[sys.executable,'-B',SCRIPTS/'governance_decisions.py',*args,'--proposal',proposal.name]
            return json.loads(subprocess.check_output(command,cwd=self.root))
        review=cli('preview')
        cli('record','--reviewed',review['reviewed'],'--owner','Fictional owner','--fictional-consent')
        self.config=vs.load(self.home/'config.json')

    def test_expiry_boundary_controls_shared_patch(self):
        from datetime import datetime, timedelta, timezone
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            reviewed=verify.run(self.root,self.home,self.config,'manual')
        self.assertEqual(reviewed['counts']['Adjust'],3)
        end=datetime(2099,12,12,14,tzinfo=timezone.utc)
        self.decide(kind='exception',expires='2099-12-12T14:00:00Z')
        self.restore_header()
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            verify.run(self.root,self.home,self.config,'manual',full=True)
        with patch('correction_engine.datetime') as clock:
            for offset in (-1,0,1):
                with self.subTest(offset=offset):
                    clock.now.return_value=end+timedelta(seconds=offset)
                    self.edit()
                    result=self.check('automatic')
                    self.assertEqual(result['counts']['Adjust'],3 if offset<0 else 0)
                    self.assertIn('14px' if offset<0 else '16px',self.header.read_text())
                    if offset<0:
                        self.restore_header()
                        with patch.object(verify.browser,'capture',side_effect=self.measure):
                            verify.run(self.root,self.home,self.config,'manual')

    def test_changed_variant_requires_new_reference(self):
        self.restore_header()
        self.decide(kind='adopt',version='compact-v1',expected={'font-size':'14px'})
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            verify.run(self.root,self.home,self.config,'manual',full=True)
        self.edit()
        result=self.check('automatic')
        self.assertEqual(result['counts'],dict(Match=0,Adjust=2,Unverified=1))
        data=verify.correction_evidence(self.home,result['runId'])
        item=next(p for p in data['pages'] if p['page']=='orders')
        self.assertEqual(item['checks'][0]['expected'],{'font-size':'14px'})
        self.assertIsNone(item['comparisons'][0]['reference'])
        self.assertIn('14px',self.header.read_text())

    def test_shared_patch_refused_for_approved_variant(self):
        # Simulate an independently referenced compact variant for Orders.
        import governance_decisions as decisions
        select=decisions.for_page
        ref=self.root/'style/compact.png'
        ref.write_bytes(image(color='gray'))
        self.restore_header()
        self.decide(kind='adopt',version='compact-v1',expected={'font-size':'14px'})
        def with_reference(model,registry,page):
            scoped=select(model,registry,page)
            if page=='orders':
                context=vs.context(self.plan,next(p for p in self.plan['pages'] if p['id']==page))
                scoped['references']['TABLE-01']=[dict(context=context,
                    image=dict(path='style/compact.png',sha256=vs.file_hash(ref)))]
            return scoped
        with patch.object(decisions,'for_page',side_effect=with_reference):
            with patch.object(verify.browser,'capture',side_effect=self.measure):
                verify.run(self.root,self.home,self.config,'manual',full=True)
            self.edit()
            result=self.check('automatic')
        self.assertEqual(result['counts'],dict(Match=1,Adjust=2,Unverified=0))
        from correction_transaction import history
        event=history(self.home)[0]
        self.assertFalse(event['attempted'])
        self.assertIn('consumer',event['reason'])
        self.assertIn('14px',self.header.read_text())
        summary,=result['correctionSummary']
        self.assertEqual(summary['status'],'skipped')
        self.assertEqual(summary['changes'],[])
        self.assertIn('consumer',summary['reason'])

    def test_rollback_receipt_survives_publication_interruption(self):
        import correction_engine
        from correction_transaction import history
        process=correction_engine.process
        normal=self.measure
        def unreliable(*args):
            if '16px' in self.header.read_text():
                raise ValueError('Unavailable capture')
            return normal(*args)
        self.measure=unreliable
        def crash(*args):
            process(*args)
            raise KeyboardInterrupt
        with patch.object(correction_engine,'process',side_effect=crash), self.assertRaises(KeyboardInterrupt):
            self.check('automatic')
        event=history(self.home)[0]
        self.assertTrue(event['restorationVerified'])
        with patch.object(verify.browser,'capture',side_effect=normal):
            verify.run(self.root,self.home,self.config,'Stop',turn='ordinary')
        receipt=vs.load(self.home/'results'/(event['edit']+'.json'))
        self.assertEqual(receipt['runId'],event['restored'])
        self.assertEqual(len(history(self.home)),1)

    def test_restart_after_verified_patch_preserves_pending_identity(self):
        import correction_engine
        process=correction_engine.process
        def crash(*args):
            process(*args)
            raise KeyboardInterrupt
        with patch.object(correction_engine,'process',side_effect=crash), self.assertRaises(KeyboardInterrupt):
            self.check('automatic')
        pending=verify.read_state(self.home)['pending']['id']
        self.assertEqual(self.header.read_text(),self.original)
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            result=verify.run(self.root,self.home,self.config,'manual')
        self.assertEqual(result['counts']['Match'],3)
        self.assertEqual(verify.receipt(self.home,verify.read_state(self.home)['last'])['editId'],pending)
        lookup=runpy.run_path(str(SCRIPTS/'local-result.py'))['current_result']
        self.assertEqual(lookup(self.root,self.home)['corrections']['metrics']['verified'],1)
        self.assertEqual(len(set((self.home/'results').glob('*.json'))-self.baseline),1)

    def test_shared_cause_one_receipt(self):
        result=self.check('automatic')
        self.assertEqual(result['counts']['Match'],3)
        self.assertEqual(self.calls,6)
        self.assertEqual(self.header.read_text(),self.original)
        self.assertEqual(len(set((self.home/'results').glob('*.json'))-self.baseline),1)
        from correction_transaction import history
        events=history(self.home)
        self.assertEqual(len(events),1)
        first=verify.correction_evidence(self.home,events[0]['original'])
        self.assertEqual(first['summary']['counts']['Adjust'],3)
        self.assertEqual(events[0]['corrected'],result['runId'])
        summary,=result['correctionSummary']
        self.assertEqual(summary['status'],'verified')
        self.assertEqual(summary['affected'],['orders','returns','shipments'])
        lookup=runpy.run_path(str(SCRIPTS/'local-result.py'))['current_result']
        self.assertEqual(lookup(self.root,self.home)['runId'],result['runId'])
        before=self.header.stat().st_mtime_ns
        repeat=verify.run(self.root,self.home,self.config,'Stop',turn='ordinary')
        self.assertTrue(repeat['reused'])
        self.assertNotIn('correctionSummary',repeat)
        self.assertEqual(repeat['runId'],result['runId'])
        self.assertEqual(self.header.stat().st_mtime_ns,before)
        self.assertEqual(self.calls,6)
        self.assertEqual(len(set((self.home/'results').glob('*.json'))-self.baseline),1)
        self.assertEqual(len(history(self.home)),1)

    def test_lookup_retains_verified_history_after_governance_is_disabled(self):
        repaired=self.check('automatic')
        policy.configure(self.root,self.home,'verify')
        subprocess.run([sys.executable,'-B',SCRIPTS/'governance_decisions.py','disable'],
                       cwd=self.root,check=True,capture_output=True)
        config=vs.load(self.home/'config.json')
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            latest=verify.run(self.root,self.home,config,'manual',full=True)
        self.assertNotEqual(repaired['runId'],latest['runId'])
        dashboard=vs.read_json(self.home/'dashboard-summary.v3.json')['corrections']
        self.assertEqual(dashboard['metrics']['verified'],1)
        lookup=runpy.run_path(str(SCRIPTS/'local-result.py'))['current_result']
        result=lookup(self.root,self.home)
        self.assertNotIn('governance',result)
        self.assertEqual(result['runId'],latest['runId'])
        self.assertEqual(result['corrections']['metrics']['verified'],1)
        self.assertEqual(result['corrections'],dashboard)

    def test_matching_literal_in_different_sheet_never_authorizes_a_write(self):
        normal=self.measure
        def mismatched(*args):
            result=normal(*args)
            result['findings'][0]['sheetHashes']={'font-size':'0'*64}
            return result
        self.measure=mismatched
        result=self.check('automatic')
        self.assertEqual(result['counts']['Adjust'],3)
        self.assertIn('14px',self.header.read_text())

    def test_failed_unobserved_stop_cannot_authorize_its_retry(self):
        policy.configure(self.root,self.home,'automatic',['TABLE-01'],['site/header.css'])
        with patch.object(verify,'measure',side_effect=OSError), self.assertRaises(OSError):
            verify.run(self.root,self.home,self.config,'Stop',turn='unobserved')
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            result=verify.run(self.root,self.home,self.config,'Stop',turn='unobserved')
        self.assertEqual(result['counts']['Adjust'],3)
        self.assertIn('14px',self.header.read_text())

    def test_unowned_stop_cannot_repair(self):
        policy.configure(self.root,self.home,'automatic',['TABLE-01'],['site/header.css'])
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            result=verify.run(self.root,self.home,self.config,'Stop',turn='unrelated')
        self.assertEqual(result['counts']['Adjust'],3)
        self.assertNotIn('correctionSummary',result)
        self.assertIn('14px',self.header.read_text())

    def test_opt_out_during_automatic_recheck_restores_original(self):
        normal=self.measure
        def disable(*args):
            if self.calls==3:
                self.assertIn('16px',self.header.read_text())
                verify.hooks.pref(self.root,self.config['file'],'disable')
            return normal(*args)
        self.measure=disable
        result=self.check('automatic')
        self.assertEqual(verify.hooks.pref(self.root,self.config['file'])['status'],'disabled')
        self.assertIn('14px',self.header.read_text())
        self.assertEqual(result['counts']['Adjust'],3)
        summary,=result['correctionSummary']
        self.assertEqual(summary['status'],'rolledBack')
        self.assertTrue(summary['restorationVerified'])

    def test_read_only_and_disabled_do_not_write(self):
        policy.configure(self.root,self.home,'automatic',['TABLE-01'],['site/header.css'])
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            self.assertEqual(verify.run(self.root,self.home,self.config,'manual')['counts']['Adjust'],3)
        self.assertIn('14px',self.header.read_text())
        policy.configure(self.root,self.home,'verify')
        with patch.object(verify.browser,'capture',side_effect=self.measure):
            verify.run(self.root,self.home,self.config,'manual',allow_correction=True)
        self.assertIn('14px',self.header.read_text())

    def test_recover_after_interrupted_recheck(self):
        from correction_engine import recover
        from correction_transaction import history
        normal=self.measure
        def interrupt(*args):
            if '16px' in self.header.read_text():
                raise KeyboardInterrupt
            return normal(*args)
        self.measure=interrupt
        with self.assertRaises(KeyboardInterrupt):
            self.check('automatic')
        self.assertEqual(history(self.home)[0]['status'],'applied')
        with self.assertRaisesRegex(ValueError,'Interrupted correction'):
            verify.run(self.root,self.home,self.config,'PostToolUse',observe=True,turn='next')
        with patch.object(verify.browser,'capture',side_effect=normal):
            recover(self.root,self.home,self.config)
        self.assertIn('14px',self.header.read_text())
        event=history(self.home)[0]
        self.assertTrue(event['interrupted'])
        self.assertEqual(event['status'],'rolledBack')
        self.assertEqual(verify.correction_evidence(self.home,event['restored'])['summary']['counts']['Adjust'],3)
        self.assertEqual(len(set((self.home/'results').glob('*.json'))-self.baseline),1)

    def test_preview_retains_original(self):
        result=self.check('preview')
        self.assertEqual(result['counts']['Adjust'],3)
        self.assertIn('14px',self.header.read_text())
        from correction_transaction import history
        self.assertEqual(history(self.home)[0]['status'],'preview')
        summary,=result['correctionSummary']
        self.assertEqual(set(summary),{'status','affected','rules','reason','changes'})
        self.assertEqual(summary['status'],'preview')
        self.assertEqual(summary['rules'],['TABLE-01'])
        self.assertEqual(summary['affected'],['orders','returns','shipments'])
        self.assertEqual(summary['changes'],[{'property':'font-size','from':'14px','to':'16px'}])
        self.assertEqual(self.calls,3)

    def test_same_declaration_cannot_change_a_sibling_with_multiple_differences(self):
        from copy import deepcopy
        from correction_engine import groups, proposal
        result=self.check('preview')
        data=verify.correction_evidence(self.home,result['runId'])
        _,current,model,_=verify.snapshot(self.root,self.config)
        grant=policy.current(self.root,self.home)
        page=data['pages'][-1]
        sibling=deepcopy(page['checks'][0])
        sibling['id']='sibling'
        sibling['differences'].append('color')
        sibling['expected']['color']='rgb(0, 0, 0)'
        sibling['observed']['color']='rgb(1, 1, 1)'
        data['correctionSources']['sibling']={'font-size':'th'}
        page['checks'].append(sibling)
        page['comparisons'].append(dict(page['comparisons'][0],check='sibling'))
        data['checks'].append(sibling)
        key=('th','font-size')
        with self.assertRaisesRegex(ValueError,'sibling'):
            proposal(self.root,current,model,data,grant,key,groups(data)[key])

    def test_correct_value_from_another_sheet_is_rolled_back(self):
        normal=self.measure
        def substituted(*args):
            result=normal(*args)
            if '16px' in self.header.read_text():
                result['findings'][0]['sheetHashes']={'font-size':'0'*64}
            return result
        self.measure=substituted
        result=self.check('automatic')
        self.assertEqual(result['counts']['Adjust'],3)
        self.assertIn('14px',self.header.read_text())
        from correction_transaction import history
        self.assertEqual(history(self.home)[0]['status'],'rolledBack')

    def test_uncertain_driver_capacity_is_not_reused_for_rollback(self):
        normal = self.measure
        capture = verify.browser.capture
        def failed_start(settings, *args):
            if self.calls < 3:
                return normal(settings, *args)
            return capture(dict(settings, driver='http://127.0.0.1:9515', origin='http://127.0.0.1:8124'), *args)
        self.measure = failed_start
        with patch.object(verify.browser, 'request', side_effect=ValueError('Startup timed out')) as driver:
            result = self.check('automatic')
        self.assertEqual(driver.call_count, 1)
        self.assertIn('14px', self.header.read_text())
        from correction_transaction import history
        event = history(self.home)[0]
        self.assertEqual(event['status'], 'rolledBack')
        self.assertFalse(event['restorationVerified'])
        self.assertEqual(result['counts']['Unverified'], 3)
        self.assertFalse(result['correctionSummary'][0]['restorationVerified'])

    def test_failed_recheck_restores_original(self):
        normal=self.measure
        def unreliable(*args):
            if '16px' in self.header.read_text():
                raise ValueError('Offline')
            return normal(*args)
        self.measure=unreliable
        result=self.check('automatic')
        self.assertEqual(result['counts']['Adjust'],3)
        self.assertIn('14px',self.header.read_text())
        from correction_transaction import history
        event=history(self.home)[0]
        self.assertEqual(event['status'],'rolledBack')
        self.assertEqual(event['restored'],result['runId'])


class SiblingChecks(Command):
    def test_one_shared_preview_names_each_rule_once_and_ignores_prior_runs(self):
        from correction_engine import groups,describe
        data={'pages':[],'correctionSources':{}}
        for page,rule in [('one','title'),('two','title'),('three','subtitle')]:
            row=dict(id=page+':'+rule,ruleId=rule,differences=['font-size'],outcome='Adjust')
            data['pages'].append(dict(page=page,checks=[row]))
            data['correctionSources'][row['id']]={'font-size':'.heading'}
        targets,=groups(data).values()
        summary=[]
        event=dict(original='current',status='preview',reason='Preview only.',affected=['one','three','two'],
                   changes=[{'property':'font-size','from':'14px','to':'16px'}],
                   patch='private',permission='private',file='private')
        describe(summary,event,targets,'other')
        self.assertEqual(summary,[])
        describe(summary,event,targets,'current')
        self.assertEqual(summary[0]['rules'],['subtitle','title'])
        self.assertNotIn('private',json.dumps(summary))

    def test_approved_sibling_improvement_and_regression(self):
        from correction_engine import consistent
        first=dict(id='footer',context={},expected={'flex-direction':'row'},selector='footer',ruleId='Actions',outcome='Adjust',observed={'flex-direction':'column'})
        button=dict(id='cancel',context={},expected={'height':'46px'},selector='#cancel',ruleId='Cancel',outcome='Adjust',observed={'height':'80px'})
        corrected=dict(first,outcome='Match',observed={'flex-direction':'row'})
        fit=dict(button,outcome='Match',observed={'height':'46px'})
        self.assertTrue(consistent([first,button],[corrected,fit],{'footer'}))
        for bad in [dict(button,outcome='Unverified'),dict(button,observed={'height':'20px'})]:
            self.assertFalse(consistent([first,button],[corrected,bad],{'footer'}))
        self.assertFalse(consistent([first,fit],[corrected,button],{'footer'}))
        self.assertFalse(consistent([first,fit],[corrected],{'footer'}))
        self.assertFalse(consistent([first,fit],[corrected,fit,fit],{'footer'}))
