"""Independent expected governance classifications on isolated fictional inputs."""
import unittest
from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from enterprise_evaluation import evaluate

NOW = '2026-01-03T00:00:00Z'
AT = '2026-01-02T00:00:00Z'
AFTER = '2026-01-04T00:00:00Z'


def item(component='orders',status='Match',mandatory=True):
    scope = dict(rule='TABLE-01',version='v2',policy='table',component=component,platform='web')
    return dict(**scope,decision='adoption',mandatory=mandatory,
                evidence=dict(**scope,id='r1',current=True,status=status,at=AT,
                              app='a',revision='revision',checkout='checkout'))


def app(*items):
    return dict(id='a',revision='revision',checkout='checkout',obligations=list(items))


def waiver():
    return dict(app='a',adoption='adoption',condition='orders',decision='w',risk='layout',
                mitigation='test',reason='transition',platform='web',rule='TABLE-01',
                version='v2',policy='table',expiry=AFTER,evidence='r1',status='active')


class Evaluation(unittest.TestCase):
    def check(self,project,expected,now=NOW):
        original=deepcopy(project)
        result=evaluate([project],now)
        self.assertEqual(original,project)
        self.assertEqual(result['apps'][0]['outcome'],expected)
        return result['kpis']

    def test_priority_and_coexisting_findings(self):
        a=app(item(status='Adjust'),item('returns','Unverified'),item('extra','Adjust',False))
        a['decisions']=[dict(due=AT)]
        k=self.check(a,'Blocked')
        for key in ('blockers','gaps','pending','advisories','overdue','failures'):
            self.assertEqual(k[key],1)
        a['obligations'].pop(0)
        self.check(a,'Incomplete')
        a['obligations'].pop(0)
        self.check(a,'Decision pending')
        a['decisions']=[]
        self.check(a,'Meets policy')
        self.check(app(),'Outside scope')
        self.check(dict(app(item()),incomplete=True),'Incomplete')

    def test_exact_scope_utc_expiry_and_revocation(self):
        a=dict(app(item(status='Adjust')),exceptions=[waiver()])
        k=self.check(a,'Meets policy with exceptions')
        self.assertEqual([k['exceptions'],k['expiring'],k['failures'],k['conformance']['rate']],[1,1,1,0])
        for at in (AFTER,'2026-01-04T00:00:01Z'):
            self.assertEqual(self.check(a,'Blocked',at)['expired'],1)
        for field in ('app','platform','condition','evidence','adoption','version','rule','policy'):
            self.check(dict(a,exceptions=[dict(waiver(),**{field:'other'})]),'Blocked')
        self.check(dict(a,exceptions=[dict(waiver(),status='revoked')]),'Blocked')
        a['obligations'][0]['accessibility']=True
        self.check(a,'Blocked')
        a['obligations'][0]['evidence']=None
        self.check(a,'Incomplete')

    def test_reject_foreign_conflicted_or_unverified_mobile_proof(self):
        for key in ('app','checkout','revision','rule','version','component','platform','policy'):
            o=item()
            o['evidence'][key]='wrong'
            self.check(app(o),'Incomplete')
        self.check(app(dict(item(),conflict=True)),'Incomplete')
        self.check(app(dict(item(),at=NOW)),'Incomplete')
        o=item()
        o['platform']=o['evidence']['platform']='ios'
        self.check(app(o),'Incomplete')
        o['evidence']['native']=True
        self.check(app(o),'Meets policy')

    def test_recurrence_and_resolution(self):
        o=item(status='Adjust')
        o['history']=[dict(status='Adjust',at='2025-12-01T00:00:00Z'),dict(status='Match',at='2025-12-02T00:00:00Z')]
        k=self.check(app(o),'Blocked')
        self.assertEqual((k['recurring'],k['oldestDays']),(1,1))
        o['history'].pop()
        o['evidence']['status']='Match'
        self.assertTrue(evaluate([app(o)],NOW)['apps'][0]['obligations'][0]['resolved'])

    def test_combined_counts_and_exclusions(self):
        a=dict(app(item(),item('returns'),item('about','Unverified')),invited=True,adopted=True)
        b=dict(app(item(status='Adjust')),id='b',invited=True,adopted=False)
        b['obligations'][0]['evidence']['app']='b'
        k=evaluate([a,b],NOW)['kpis']
        for key,value in dict(adoption=50,coverage=75,traceability=75,conformance=66.67).items():
            self.assertEqual(k[key]['rate'],value)
        self.assertEqual(evaluate([app()],NOW)['kpis']['coverage']['rate'],'N/A')
        self.assertEqual(evaluate([dict(app(),unavailable=True)],NOW)['kpis']['coverage']['rate'],'Unknown')
        with self.assertRaises(ValueError):
            evaluate([a,a],NOW)

    def test_shared_cause_and_no_transfer(self):
        a=app(dict(item(status='Adjust'),cause='shared-header'))
        b=deepcopy(a)
        b['id']='b'
        b['obligations'][0]['evidence']['app']='b'
        k=evaluate([a,b],NOW)['kpis']
        self.assertEqual(k['blockerApps'],2)
        self.assertEqual(k['sharedCauses'],[dict(rule='TABLE-01',applications=2,obligations=2)])

    def test_unknown_scope_never_turns_into_partial_credit(self):
        k=self.check(dict(app(item()),incomplete=True),'Incomplete')
        self.assertEqual(k['coverage']['rate'],'Unknown')
        self.assertEqual(k['traceability']['rate'],'Unknown')
        o=item()
        o['evidence']['current']=False
        self.assertIsNone(evaluate([app(o)],NOW)['apps'][0]['obligations'][0]['evidence'])

    def test_median_automation_and_age(self):
        a=dict(app(item()),timings=dict(lookup=[10,30,11]),automation=dict(misses=0),
               decisionDurationsMs=[30,10])
        k=self.check(a,'Meets policy')
        self.assertEqual(k['timings']['lookup'],11)
        self.assertEqual(k['medianDecisionMs'],20)
        self.assertIsNone(k['automation']['eligible'])
        self.assertEqual(k['automation']['misses'],0)

    def test_unsupported_evidence(self):
        self.check(app(dict(item(),requirements=['retinal-scan'])),'Incomplete')
        self.check(app(dict(item(),supported=False)),'Incomplete')
