"""V6 correction accounting, using sanitized stand-ins for validated runs."""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
import correction_metrics as cm


class Accounting(unittest.TestCase):
    def test_batched_history_retains_invalid_runs_and_rejects_cross_edit_ownership(self):
        from unittest.mock import patch
        rows=[dict(edit=str(i),original=str(i),corrected=str(i+50),restored=None) for i in range(20)]
        def read(home,rid,owner,branch):
            return None if rid=='51' else (rid,owner)
        with patch.object(cm,'run_evidence',side_effect=read) as reader:
            runs=cm.read_runs(None,rows,'fixture')
            self.assertEqual(reader.call_count,40)
            self.assertEqual(len(runs),40)
            self.assertIsNone(runs['51'])
            self.assertEqual(runs['69'],('69','19'))
            with self.assertRaises(ValueError):
                cm.read_runs(None,rows+[dict(rows[0],edit='other')],'fixture')

    def setUp(self):
        self.original='a'*32
        self.corrected='b'*32
        self.event=dict(id='c'*32, edit='d'*32, mode='automatic', rule='DOC-02', cause='one',
                        file='site/cards.css', affected=['documents','recent'], original=self.original,
                        corrected=self.corrected, restored=None, at='2026-01-01T00:00:00Z',
                        status='verified', eligible=True, attempted=True, interrupted=False,
                        reason='Restored', changes=[], patch='PRIVATE', patchMs=12, recheckMs=121)
        check=dict(rule='DOC-02',component='Card',expected={'font-size':'16px'},
                   measured=True, fit='Confirmed',context={'state':'saved'},reference='reference.png')
        self.before=[dict(check,page=page,status='Adjust',observed={'font-size':'13px'},differences=['font-size'],
                          current='original.png') for page in self.event['affected']]
        self.after=[dict(check,page=page,status='Match',observed=check['expected'],current='after.png')
                    for page in self.event['affected']]
        self.runs={self.original:dict(checks=self.before,outcome='Needs adjustment',internal=90),
                   self.corrected:dict(checks=self.after,outcome='Verified',internal=120)}

    def summary(self, *events):
        return cm.summarize(events,self.runs)

    def test_rates_count_causes_and_include_eligible_rejections(self):
        rejected=dict(self.event,cause='two',id='e'*32,status='rejected',attempted=False,
                      corrected=None,reason='Changed before applying')
        skipped=dict(rejected,cause='three',id='f'*32,eligible=False,reason='Unknown consumers')
        result=self.summary(self.event,rejected,skipped)
        self.assertNotIn('PRIVATE',str(result))
        m=result['metrics']
        self.assertEqual([m[k] for k in ('eligible','attempted','verified','rate','rejected')],[2,1,1,50,2])
        self.assertEqual(m['skipped'],{'Unknown consumers':1})
        self.assertEqual(result['latest']['status'],'rejected')
        self.assertEqual(len(result['events'][0]['views']),2)
        self.assertEqual(m['typography']['match'],2)
        self.assertEqual(m['typography']['required'],2)

    def test_failed_restoration_with_a_ledger_is_still_a_gap(self):
        event=dict(self.event,status='rolledBack',restored=self.original,restorationVerified=False)
        m=self.summary(event)['metrics']
        self.assertEqual((m['verified'],m['evidenceGaps']),(0,1))

    def test_preview_reports_unchanged_typography_independently_of_size(self):
        for view in self.before:
            view['expected']=dict(view['expected'],**{'font-weight':'700'})
            view['observed']=dict(view['observed'],**{'font-weight':'700'})
        preview=dict(self.event,status='preview',mode='preview',corrected=None,attempted=False)
        t=self.summary(preview)['metrics']['typography']
        self.assertEqual((t['match'],t['required']),(2,4))
        self.before[0]['reference']=None
        self.assertEqual(self.summary(preview)['metrics']['typography']['match'],1)

    def test_restoration_does_not_replace_a_missing_attempt_ledger(self):
        restored='f'*32
        self.runs[restored]=self.runs[self.original]
        event=dict(self.event,status='rolledBack',restored=restored,restorationVerified=True)
        self.assertEqual(self.summary(event)['metrics']['rate'],0)
        self.runs[self.corrected]=None
        result=self.summary(event)
        self.assertEqual(result['metrics']['evidenceGaps'],1)
        self.assertIsNone(result['metrics']['rate'])
        self.assertEqual(result['latest']['evidence'],[self.original,restored])
        self.assertEqual(result['metrics']['rollbacks'],1)

    def test_missing_or_incompatible_proof_never_earns_credit(self):
        for damage in ('missing','partial','different state','no current image','duplicate'):
            with self.subTest(damage=damage):
                self.setUp()
                if damage=='missing':
                    del self.runs[self.corrected]
                elif damage=='partial':
                    self.after.pop()
                elif damage=='different state':
                    self.after[0]['context']={'state':'other'}
                elif damage=='no current image':
                    self.after[0]['current']=None
                else:
                    self.after.append(self.after[0])
                m=self.summary(self.event)['metrics']
                self.assertEqual((m['verified'],m['evidenceGaps']),(0,1))
                self.assertIsNone(m['rate'])

    def test_previews_and_empty_history_are_not_automatic_attempts(self):
        for events in [[],[dict(self.event,status='preview',mode='preview',corrected=None,attempted=False)]]:
            m=self.summary(*events)['metrics']
            self.assertEqual(m['attempted'],0)
            self.assertIsNone(m['rate'])
            self.assertIsNone(m['unauthorizedWrites'])
            self.assertIsNone(m['ownerRequestsAvoided'])

    def test_multi_field_cause_and_unrelated_adjustment(self):
        self.before.append(dict(self.before[0],rule='DOC-03'))
        self.after.append(dict(self.after[0],rule='DOC-03'))
        self.runs[self.original]['groups']={'one':[('documents','DOC-02'),('documents','DOC-03'),('recent','DOC-02')]}
        self.runs[self.corrected]['outcome']='Needs adjustment'
        self.before.append(dict(self.before[0],rule='OTHER'))
        self.after.append(dict(self.before[-1]))
        m=self.summary(self.event)['metrics']
        self.assertEqual(m['verified'],1)
        self.assertEqual(m['typography']['required'],3)
        self.after[-1]['observed']={'font-size':'11px'}
        self.assertEqual(self.summary(self.event)['metrics']['verified'],0)

    def test_other_properties_do_not_return_when_only_size_recurs(self):
        for view in self.before+self.after:
            view['expected']=dict(view['expected'],color='black',**{'font-weight':'700'})
            view['observed']=dict(view['observed'],color='black',**{'font-weight':'700'})
        for view in self.before:
            view['differences']=['font-size']
        middle='c'*32
        changed=[dict(v,observed=dict(v['expected'],color='blue'),differences=['color']) for v in self.before]
        self.runs[middle]=dict(self.runs[self.original],checks=changed)
        other=dict(self.event,edit='e'*32,original=middle)
        again=dict(self.event,edit='f'*32)
        t=self.summary(self.event,other,again)['metrics']['typography']
        self.assertEqual(t['recurrences'],2)
        self.assertEqual((t['match'],t['required']),(12,12))

    def test_previous_fix_can_recur_on_another_edit(self):
        again=dict(self.event,edit='e'*32,id='f'*32)
        m=self.summary(self.event,again)['metrics']
        self.assertEqual(m['typography']['recurrences'],2)
        self.assertEqual(m['duplicateRepairs'],0)

    def test_related_adjusts_can_improve_only_with_measured_confirmation(self):
        self.before.append(dict(self.before[0],rule='Cancel'))
        self.after.append(dict(self.after[0],rule='Cancel'))
        m=self.summary(self.event)['metrics']
        self.assertEqual(m['verified'],1)
        self.after[-1]['current']=None
        self.assertEqual(self.summary(self.event)['metrics']['verified'],0)


class Publication(unittest.TestCase):
    def test_summary_and_lookup_agree_then_lose_credit_on_damage(self):
        from correction_pipeline_test import Pipeline, SCRIPTS, vs
        import runpy
        from unittest.mock import patch
        fixture = Pipeline('test_shared_cause_one_receipt')
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        verified = fixture.check('automatic')
        home = fixture.home
        saved = vs.read_json(home/'dashboard-summary.v3.json')['corrections']
        lookup = runpy.run_path(str(SCRIPTS/'local-result.py'))['current_result']
        with patch.object(vs,'lock',side_effect=AssertionError('Lookup requested a lock')):
            current = lookup(fixture.root,home)
        self.assertEqual(current['corrections'],saved)
        self.assertEqual(saved['status'],'Current')
        self.assertEqual(saved['metrics']['rate'],100)
        self.assertEqual(saved['metrics']['newRegressions'],0)
        self.assertEqual(saved['metrics']['typography']['required'],3)
        event = saved['latest']
        self.assertEqual(len(event['evidence']),2)
        for view in event['views']:
            for key in ('original','reference','corrected'):
                self.assertTrue((home/view[key]).is_file())
        run = home/'runs'/event['corrected']
        ledger = run/'page-verification.json'
        obs = run/'observation.v3.json'
        import json
        record = dict(schema='observation/3',scope='single-edit',runId=event['corrected'],
                      ledgerSha256=vs.file_hash(ledger),receipt=1240)
        obs.write_text(json.dumps(record))
        self.assertEqual(lookup(fixture.root,home)['corrections']['metrics']['endToEndMs'],1240)
        obs.write_text(json.dumps(dict(record,ledgerSha256='b'*64)))
        self.assertIsNone(lookup(fixture.root,home)['corrections']['metrics']['endToEndMs'])
        audit = home/'correction-audit.v6.json'
        proof = home/'correction-audit.v6.txt'
        proof.write_text('Fictional observer report for integrity testing only.')
        record = dict(schema='correction-audit/6',revision=current['revision'],
                      journalSha256=vs.file_hash(home/'corrections.v6.json'),proofSha256=vs.file_hash(proof),
                      agents=2,edits=[dict(edit=event['edit'],runId=event['corrected'],
                                          ledgerSha256=vs.file_hash(ledger),unauthorizedWrites=1,falsePasses=0)])
        audit.write_text(json.dumps(record))
        def counts():
            return lookup(fixture.root,home)['corrections']['metrics']
        self.assertEqual(counts()['unauthorizedWrites'],1)
        self.assertEqual(counts()['falsePasses'],0)
        self.assertIsNone(counts()['ownerRequestsAvoided'])
        proof.write_text('Different evidence')
        self.assertIsNone(counts()['falsePasses'])
        audit.write_text(json.dumps(dict(record,revision='c'*64,proofSha256=vs.file_hash(proof))))
        self.assertIsNone(counts()['agents'])
        audit.write_text('{')
        self.assertEqual(counts()['verified'],1)
        (home/'runs'/event['original']/'page-verification.json').write_text('{}')
        damaged = lookup(fixture.root,home)
        self.assertEqual(damaged['runId'],verified['runId'])
        self.assertIsNone(damaged['corrections']['metrics']['rate'])
        self.assertEqual(damaged['corrections']['metrics']['verified'],0)
