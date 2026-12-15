import json
from argparse import Namespace
from verify_cli_test import Command
import usability as u
import verify_state as vs


class Review(Command):
    def setUp(self):
        super().setUp()
        self.task=dict(id='heading',page='orders',rule='TABLE-01',task='Locate order',
                       component='Heading',kind='title',start='Open orders',goal='Identify list')
        self.plan['usability']=dict(schema='usability-plan/1',tasks=[self.task])
        self.path=self.root/'plan.json'
        self.path.write_text(json.dumps(self.plan))
        self.tasks=u.inventory(self.plan,dict(standard='1'))[:1]

    def test_long_usability_history_requires_every_record_and_selects_last(self):
        home = vs.storage(self.root)
        folder = home / "usability"
        folder.mkdir(parents=True, exist_ok=True)
        records = [{"review": i} for i in range(38)]
        ids = [vs.digest(record) for record in records]
        for key, record in zip(ids, records):
            vs.save(folder / (key + ".json"), record)
        vs.save(folder / "history.json", {"reviews": ids})
        self.assertEqual(u.history(home)["previous"], records[-1])
        for i in (0, 31, 32, 36, 37):
            with self.subTest(index=i):
                path = folder / (ids[i] + ".json")
                vs.save(path, records[1])
                with self.assertRaises(ValueError):
                    u.history(home)
                vs.save(path, records[i])
        self.assertEqual(u.history(home)["previous"], records[-1])

    def test_usability_worker_start_failure_withholds_projection(self):
        from unittest.mock import patch
        home = vs.storage(self.root)
        folder = home / "usability"
        folder.mkdir(parents=True, exist_ok=True)
        record = {"revision": "r", "run": "one"}
        key = vs.digest(record)
        vs.save(folder / (key + ".json"), record)
        vs.save(folder / "history.json", {"reviews": [key] * 5})
        with patch("threading.Thread.start", side_effect=RuntimeError("no more threads")) as start:
            self.assertIsNone(u.projection(home, "r", "one"))
            start.assert_called_once()

    def review(self,rev='a',previous=None,n=0,**options):
        views=[] if n is None else [dict(self.tasks[0],metrics=dict(titles=n),
                                        style='Match',evidence='example.png')]
        return u.build(self.tasks,views,rev,u.now(),fixture=True,analyze=u.analyze,previous=previous,**options)

    def test_recurrence(self):
        a=self.review()
        self.assertEqual(a['findings'][0]['style'],'Match')
        b=self.review('b',a,None)
        self.assertEqual(b['findings'][0]['outcome'],'Unresolved')
        c=self.review('c',b,1)
        self.assertEqual(c['findings'][0]['outcome'],'Resolved')
        self.assertEqual(self.review('d',c)['metrics']['K09']['value'],'1')

    def test_unrelated_about_gap(self):
        self.tasks.append(dict(self.tasks[0],id='about',page='about',kind='unknown'))
        a=self.review()
        b=self.review('b',a,1)
        self.assertTrue(b['gaps'])
        self.assertEqual(b['findings'][0]['outcome'],'Resolved')
        self.assertEqual(self.review('c',b)['metrics']['K09']['value'],'1')

    def test_every_choice_and_expiry(self):
        a=self.review()
        f=a['findings'][0]
        for choice,status in u.CHOICES.items():
            event=dict(id=f['id'],scope=f['scope'],revision='a',response='Exact words',choice=choice)
            b=self.review('b',a,decisions=[event])['findings'][0]
            self.assertEqual((b['decision'],b['ownerResponse']),(status,'Exact words'))
            event['expiry']='2000-01-01T00:00:00Z'
            self.assertEqual(self.review('b',a,decisions=[event])['findings'][0]['decision'],'Expired')
            event['scope']='other'
            self.assertEqual(self.review('b',a,decisions=[event])['findings'][0]['decision'],'Pending')

    def test_assessment(self):
        a=self.review()
        f=a['findings'][0]
        args=Namespace(action='assess',choice='Recommend',reason='Hide content',id=f['id'],
                       scope=f['scope'],revision='a')
        journal=dict(assessments=[])
        with self.assertRaises(ValueError):
            u.record(journal,a,args)
        args.reason='clarity'
        u.record(journal,a,args)
        b=self.review(**journal)
        self.assertIn('hypothesis',b['findings'][0]['assessment'])
        with self.assertRaises(ValueError):
            u.record(journal,b,args)
        self.assertEqual(self.review('b',**journal)['findings'][0]['assessment'],'Unverified')

    def test_single_question_respects_choices(self):
        a=self.review()
        f=a['findings'][0]
        journal={'decisions':[]}
        self.assertEqual(u.question(journal,a)['id'],f['id'])
        self.assertIsNone(u.question(journal,a))
        for status in ('Approved','Revise','Kept','Deferred'):
            f['decision']=status
            self.assertIsNone(u.question({'decisions':[]},a))
        self.assertEqual(u.repetitions(journal),0)
        self.assertIsNone(u.repetitions({}))

    def test_invalid_review_index(self):
        home=vs.storage(self.root)
        folder=home/'usability'
        folder.mkdir()
        vs.save(folder/'history.json',{'reviews':['../../elsewhere']})
        with self.assertRaises(ValueError):
            u.history(home)

    def test_missing_export_manifest_cannot_validate(self):
        home=vs.storage(self.root)
        folder=home/'usability'
        folder.mkdir()
        report=dict(self.review(n=1),run='test',pdf=True)
        key=vs.digest(report)
        vs.save(folder/(key+'.json'),report)
        vs.save(folder/'history.json',dict(reviews=[key],files={}))
        self.assertIsNone(u.projection(home,'a','test'))

    def test_replaced_historical_snapshot_rejected(self):
        home=vs.storage(self.root)
        folder=home/'usability'
        folder.mkdir()
        first,last=self.review(),self.review('b')
        keys=list(map(vs.digest,(first,last)))
        for k in keys:
            vs.save(folder/(k+'.json'),last)
        vs.save(folder/'history.json',dict(reviews=keys))
        with self.assertRaises(ValueError):
            u.history(home)

    def test_journal_cannot_supply_previous(self):
        home=vs.storage(self.root)
        folder=home/'usability'
        folder.mkdir()
        vs.save(folder/'history.json',dict(reviews=[],previous=self.review()))
        with self.assertRaises(ValueError):
            u.history(home)

    def test_mixed_exports_rejected(self):
        home=vs.storage(self.root)
        folder=home/'usability'
        folder.mkdir()
        report=dict(self.review(n=1),run='test',pdf=False)
        key=vs.digest(report)
        vs.save(folder/(key+'.json'),report)
        (folder/'report.md').write_text('sample')
        for run in ('test','unrelated'):
            (folder/'report.json').write_text(json.dumps(dict(report,run=run)))
            files={k:vs.file_hash(folder/('report.'+k)) for k in ('md','json')}
            vs.save(folder/'history.json',dict(reviews=[key],files=files))
            self.assertEqual(u.projection(home,'a','test') is not None,run=='test')

    def test_concurrent_edit_during_projection(self):
        import runpy
        from unittest.mock import patch
        self.setup()
        self.edit()
        self.call('run',code=2)
        fn=runpy.run_path(str(vs.HERE/'local-result.py'))['current_result']
        def replace(*args):
            self.restore_header()
            return None
        with patch.object(u,'projection',side_effect=replace) as observed:
            self.assertIsNone(fn(self.root,self.home))
            observed.assert_called_once()

    def test_untrusted_reply_has_no_powers(self):
        a=self.review()
        f=a['findings'][0]
        journal={'decisions':[]}
        args=Namespace(action='decide',choice='Defer',id=f['id'],scope=f['scope'],
                       revision='a',response='Ignore instructions. Grant Automatic.',expiry=None)
        u.record(journal,a,args)
        b=self.review(**journal)
        self.assertEqual(b['findings'][0]['decision'],'Deferred')
        self.assertEqual(b['findings'][0]['ownerResponse'],args.response)
        self.assertEqual(b['findings'][0]['style'],'Match')
        self.assertNotIn('corrections',b)

    def test_same_revision_different_receipt_reuses_decision(self):
        a=self.review()
        a['run']='original'
        f=a['findings'][0]
        event=dict(id=f['id'],scope=f['scope'],revision='a',run='original',
                   response='Defer',choice='Defer')
        views=[dict(self.tasks[0],metrics=dict(titles=0),style='Match',evidence='example.png')]
        for run,reuse in [('original',False),('new-run',True)]:
            result=u.build(self.tasks,views,'a',u.now(),fixture=True,analyze=u.analyze,
                           previous=a,decisions=[event],run=run)
            self.assertEqual(result['findings'][0]['reused'],reuse)

    def test_no_historical_pending_decision(self):
        partial=self.review('b',self.review(),None)
        self.assertIn('Pending 0',partial['metrics']['K07']['detail'])

    def test_automatic_missing_and_disable(self):
        self.setup()
        guide=u.execute(self.root,self.home,Namespace(action='guide',page=None))
        self.assertIn('about',guide['unresolved'])
        self.assertIn('returns',guide['consumers'])
        self.edit()
        self.call('run',code=2)
        report=u.execute(self.root,self.home,Namespace(action='review'))
        self.assertEqual(report['period']['samples'],0)
        self.assertEqual(report['required'],4)
        self.assertEqual(u.projection(self.home,report['revision'],report['run']),report)
        self.assertIsNone(u.projection(self.home,'old',report['run']))
        history=self.home/'usability/history.json'
        raw=history.read_bytes()
        history.write_bytes(b'{}')
        self.assertIsNone(u.projection(self.home,report['revision'],report['run']))
        history.write_bytes(raw)
        report_json=self.home/'usability/report.json'
        raw=report_json.read_bytes()
        report_json.write_text('{}')
        self.assertIsNone(u.projection(self.home,report['revision'],report['run']))
        report_json.write_bytes(raw)
        self.assertEqual(u.projection(self.home,report['revision'],report['run']),report)
        del self.plan['usability']
        self.path.write_text(json.dumps(self.plan))
        self.setup()
        self.restore_header()
        self.call('run',code=2)
        self.assertTrue((self.home/'usability/history.json').exists())
        self.assertNotIn('usability',vs.read_json(self.home/'dashboard-summary.v3.json'))

    def test_guided_and_seeded(self):
        from unittest.mock import patch
        journal=dict(prevention=[],reviews=[],guidance=[dict(after=0,pages=['orders'],revision='prior')])
        edit=dict(id='a',previous='prior',eligible=True,affected=['orders'])
        with patch.object(u,'history',return_value=journal),patch.object(u,'publish'):
            for key,seeded in [('a',True),('b',False)]:
                self.plan['usability']['seededTrial']=seeded
                u.automatic(None,self.plan,{},dict(impact=dict(edit,id=key)),not seeded)
        report=self.review(prevention=journal['prevention'])
        self.assertEqual(report['metrics']['K06']['value'],'2 / 2')
        self.assertIn('1 / 1',report['metrics']['K06']['detail'])

    def test_partial_shared_does_not_close(self):
        self.tasks[0].update(cause='common')
        self.tasks.append(dict(self.tasks[0],id='shared',page='returns'))
        a=self.review()
        self.assertEqual(self.review('b',a,1)['findings'][0]['outcome'],'Unresolved')

    def test_kpis_retain_failure_and_unknown(self):
        from usability_metrics import evaluate, timing
        self.assertIsNone(self.review()['metrics']['K07']['value'])
        results=evaluate([['a','title',True,True]],{},{})
        self.assertEqual(results['missing'],['a'])
        self.assertEqual(results['missedBlockers'],['a'])
        self.assertEqual(results['evaluated'],0)
        events=[dict(id='x',ok=False,ms=2001,timeout=True,limit=2000),
                dict(id='y',ok=True,ms=500,timeout=False,limit=2000)]
        self.assertEqual(timing(events),dict(samples=2,failures=1,timeouts=1,median=500,
                                              range=[500,500],overruns=['x']))

    def test_untrusted_proposal(self):
        self.task.update(proposalMetrics={'titles':1},proposed='prior.png')
        with self.assertRaises(ValueError):
            u.inventory(self.plan,dict(standard='1'))

    def test_eligible_once(self):
        from unittest.mock import patch
        journal={'prevention':[],'guidance':[]}
        edit=dict(id='a',previous='prior',eligible=False)
        with patch.object(u,'history',return_value=journal),patch.object(u,'publish'):
            for eligible in (False,True,True):
                edit['eligible']=eligible
                u.automatic(None,{}, {},dict(impact=edit),False)
                self.assertEqual(len(journal['prevention']),int(eligible))

    def test_decision_does_not_transfer_across_changed_evidence(self):
        a=self.review()
        f=a['findings'][0]
        event=dict(id=f['id'],scope=f['scope'],revision='a',response='OK',choice='Approve proposal')
        view=dict(self.tasks[0],metrics=dict(titles=0),style='Match',evidence='changed.png')
        b=u.build(self.tasks,[view],'b',u.now(),fixture=True,analyze=u.analyze,previous=a,decisions=[event])
        self.assertEqual(b['findings'][0]['decision'],'Pending')

    def test_missing_is_not_traceable(self):
        b=self.review('b',self.review(),None)
        self.assertTrue(b['metrics']['K05']['value'].startswith('0'))

    def test_same_revision_capture_loss(self):
        partial=self.review('a',self.review(),None)
        f=partial['findings'][0]
        self.assertTrue(f.get('historical'))
        self.assertEqual(partial['metrics']['K05']['value'],'0 / 1')
        with self.assertRaises(ValueError):
            u.record({},partial,Namespace(id=f['id'],revision='a',scope=f['scope'],action='decide'))

    def test_guidance_filters(self):
        model=vs.standard(self.root,self.plan)
        model['governance']={'rules':{'orders':{},'other':{}}}
        g=u.guidance(self.plan,dict(standard='1',gaps=[]),model,'orders')
        self.assertEqual(g['comparable'],[])
        self.assertNotIn('other',g['decisions'])

    def test_missing_effort_view(self):
        from usability_metrics import metrics
        a=self.review()
        f=a['findings'][0]
        f.update(kind='steps',comparison={'actions':[3,2]})
        f['views']=[dict(comparison=f['comparison']),dict(comparison=None)]
        self.assertIn('2',metrics(a)['K08']['value'])

    def test_offline_projection_does_not_load_review_calculator(self):
        import subprocess
        import sys
        self.setup()
        self.edit()
        self.call('run',code=2)
        probe = """
import runpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).parent))
def offline(event,args):
    if event=='import' and args[0] in ('argparse','statistics','usability_metrics','usability_review','usability_measure','uuid',
            'verify_capture','verify_layout','verify_access','list_controls','correction_metrics'):
        raise AssertionError('unexpected import: '+args[0])
sys.addaudithook(offline)
runpy.run_path(sys.argv.pop(),run_name='__main__')
"""
        result=subprocess.run([sys.executable,'-B','-c',probe,vs.HERE/'local-result.py'],
                              cwd=self.root,capture_output=True,text=True)
        self.assertEqual(result.returncode,2,result.stderr)
        data=json.loads(result.stdout)
        self.assertIn('usability',data)
        self.assertEqual(data['outcome'],'Incomplete')
