"""Fictional decision records and a controlled UTC clock. No browser credit."""
from verify_state_test import Fixture, vs
import verify_governance as gov

STAMP='2026-12-12T13:00:00Z'
RULE='TABLE-01'


class Drift(Fixture):
    def test_independent_timings_require_comparable_distinct_receipts(self):
        samples=[]
        for i in range(5):
            self.observe('Match')
            row=self.rows[-1]
            row.update(full=True,conditions='phone',engine='151')
            samples.append(dict(run=row['run'],source=row['source'],baseline=str(i),v4Ms=100,lookupMs=200+i))
        data=dict(schema='performance/5',revision='test',identity='approved',conditions='phone',
                  engine='151',base='1f3801c',pairs=samples)
        home=self.root
        path=home/'performance.v5.json'
        def read(**changes):
            vs.save(path,dict(data,**changes))
            return gov.timings(home,self.rows,'approved','test')
        self.assertEqual(read(),dict(lookupMs=202,lookupCount=5,overheadPercent=20,pairedCount=5))
        for change in (dict(revision='old'),dict(identity='other'),dict(engine='bad'),dict(pairs=samples[:4]),
                       dict(pairs=samples+[samples[0]]),dict(pairs=[dict(s,lookupMs=True) for s in samples])):
            self.assertFalse(read(**change))
        for field,value in [('source','old'),('duplicates',1),('full',False)]:
            old=self.rows[-1][field]
            self.rows[-1][field]=value
            self.assertFalse(read())
            self.rows[-1][field]=old
        self.assertFalse(read(pairs=[dict(s,v4Ms=1e-308) for s in samples]))
        path.write_text('broken')
        self.assertFalse(gov.timings(home,self.rows,'approved','test'))

    def setUp(self):
        super().setUp()
        self.ctx={p['id']:vs.context(self.plan,p) for p in self.plan['pages']}
        self.registry=dict(identity='approved',rules={p:{RULE:dict(status='active',version='v1',
            context=vs.digest(ctx),decision='A',expected={'font-size':'16px'})}
            for p,ctx in self.ctx.items() if p!='about'},exceptions=[],deferred=[])
        self.rows=[]

    def observe(self,status='Adjust',source='site/header.css',pages=('orders','returns','shipments')):
        checks=[]
        for page in pages:
            checks.append(dict(rule=RULE,page=page,context=self.ctx[page],measured=status!='Unverified',
                status=status,expected={'font-size':'16px'},observed={'font-size':'16px' if status=='Match' else '14px'},
                differences=['font-size'] if status=='Adjust' else [],reference='ref.png',current='current.png',
                binding=dict(version='v1',decision='A',source=source),reason='fixture'))
        seq=len(self.rows)+1
        self.rows.append(dict(id=str(seq),sequence=seq,run=str(seq),origin='Stop',at=STAMP,eligible=True,
            source='test',duplicates=0,checks=checks,gaps=[],governanceId='approved',internal=120,
            validArtifacts=3,requiredArtifacts=3,outcome='Verified' if status=='Match' else 'Needs adjustment'))

    def report(self,at=STAMP):
        return gov.evaluate(self.plan,self.registry,self.rows,at,'test',[])

    def test_one_cause_repeated_then_resolved_then_recurring(self):
        self.observe()
        self.observe()
        data=self.report()
        self.assertEqual(len(data['causes']),1)
        self.assertFalse(data['owner'])
        self.assertEqual(data['metrics']['affectedPages'],3)
        self.assertEqual(data['metrics']['adjust'],3)
        self.assertEqual(data['metrics']['required'],4)
        self.assertIn('about',' '.join(data['gaps']))
        self.observe('Unverified')
        self.assertEqual(self.report()['metrics']['open'],1)
        self.observe('Match',pages=('orders',))
        self.assertEqual(self.report()['metrics']['open'],1)
        self.observe('Match')
        self.assertEqual(self.report()['metrics']['resolved'],1)
        self.observe()
        self.assertEqual(self.report()['metrics']['recurring'],1)

    def test_exact_scope_expiry_and_revocation(self):
        self.observe()
        e=dict(id='E',rule=RULE,page='orders',version='v1',decision='A',context=vs.digest(self.ctx['orders']),
               expires='2026-12-12T14:00:00Z',at=STAMP,reason='fictional',revoked=None)
        self.registry['exceptions'].append(e)
        for at,n in [('13:59:59.999',2),('14:00:00',3),('14:00:01',3)]:
            d=self.report('2026-12-12T'+at+'Z')
            self.assertEqual(d['metrics']['activeViews'],n)
            self.assertEqual(d['metrics']['adjust'],3)
        e['revoked']=STAMP
        self.assertEqual(self.report()['metrics']['activeViews'],3)
        e['revoked']=None
        self.rows[0]['checks'][0]['access']=[dict(status='Unverified')]
        self.assertEqual(self.report()['metrics']['activeViews'],3)

    def test_unrelated_sources_separate_and_uncertain_evidence_never_closes(self):
        self.observe(pages=('orders',))
        self.observe(source='site/other.css',pages=('returns',))
        self.assertEqual(self.report()['metrics']['open'],2)
        self.observe('Match')
        self.rows[-1]['validArtifacts']=1
        self.assertEqual(self.report()['metrics']['open'],2)
        self.assertEqual(self.report()['status'],'Unknown')

    def test_uncertain_source_does_not_abort_measurement(self):
        self.edit()
        item=dict(differences=['font-size'],observed={'font-size':'14px'},declarations={'font-size':'th'})
        self.assertIsNone(gov.literal_source(self.root,['site/header.css','site/future.css'],item))

    def test_partial_measurement_retains_confirmed_difference(self):
        self.observe()
        self.rows[-1]['checks'][1].update(status='Unverified',measured=False,reference=None)
        self.rows[-1]['validArtifacts']-=1
        result=self.report()
        self.assertEqual(result['metrics']['activeViews'],2)
        self.assertEqual(result['metrics']['adjust'],2)

    def test_first_observation_and_latest_deferral_win(self):
        self.observe()
        self.rows[0]['at']='2026-12-01T13:00:00Z'
        self.observe()
        rule=self.registry['rules']['orders'][RULE]
        rule['status']='conflict'
        deferred=dict(scope=vs.digest({'orders':rule}),rule=RULE,pages=['orders'],due=None)
        self.registry['deferred']=[deferred,dict(deferred,due=STAMP)]
        data=self.report()['metrics']
        self.assertEqual(data['oldestDays'],11)
        self.assertEqual(data['pending'],1)

    def test_scoped_conflict_and_no_stale_clearance(self):
        self.observe('Match')
        for p in ('orders','returns'):
            self.registry['rules'][p][RULE]['status']='conflict'
        data=self.report()
        self.assertEqual(len(data['owner']),1)
        self.assertEqual(data['metrics']['unverified'],3)
        self.assertEqual(data['metrics']['match'],1)
        self.assertEqual(data['status'],'Unknown')
        self.assertEqual(data['metrics']['duplicates'],0)
