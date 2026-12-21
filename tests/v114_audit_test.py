"""Check a sealed worksheet against fictional Phase 2 measurements before choosing repairs."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
import json
import shutil
import subprocess
import sys
import unittest

import phase1_inventory_test as discovery
from guided_packages_test import approval, attest_for_fixture
from object_capture_test import control, sample
from worksheet_evidence_test import SCRIPTS
from worksheet_rules import build_stylesheet
import guided
import guided_packages as packages
import object_review
import results_tracking
import phase2_review as review
import stage1


class WorksheetAudit(unittest.TestCase):
    def setUp(self):
        case = discovery.Discovery()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.root = case.root
        case.bind()
        case.review(0)
        row = case.rows[0]
        row['pageId'] = 'exhibit'
        ctx = {k: row[k] for k in object_review.CONTEXT}
        controls = [control(i) for i in range(1, 5)]
        for i, entry in enumerate(controls):
            entry['styles'].update({'font-family':'sans-serif', 'font-weight':'600', 'text-align':'start',
                                    'display':'inline-flex', 'height':'44px', 'width':'44px', 'color':'#ffffff'})
            entry['bounds'] = dict(x=i*46, y=12, width=44, height=44)
        row['objects'] = [dict(objectId=key, styleIds=['action'], button=True, selector=c['selector'],
                               styles=c['styles'].copy()) for key,c in zip(
                                   ['save','save-copy','save-draft','save-return'],controls)]
        case.ws['decisionHistory'] = dict(schemaVersion='guided-decisions/2', phase=1, history=[], items=[
            dict(id='R1', choice='approved', members=['action'], scope='Fictional exhibit only', terms='16px label')])
        case.data['sheets'][0]['provenance']['cssSha256'] = sha256(build_stylesheet(case.data).encode()).hexdigest()
        case.f.save()
        with redirect_stdout(StringIO()):
            stage1.build(case.f.manifest, case.f.packs)
            stage1.render_pages(case.f.manifest, case.f.packs, case.f.images)
        attest_for_fixture(case.f.inspection)
        desc = dict(folder=case.f.pack.relative_to(self.root).as_posix(), manifest=case.f.manifest.name,
                    inspection=case.f.inspection.relative_to(self.root).as_posix())
        signed = approval(packages.inspect_bundle(self.root, 1, desc), ['action'])
        signed['conditions'] = {'action':[row['id']]}
        self.signed = signed
        self.seed = packages.audit_seed(self.root, signed)
        self.checkpoint = self.root/'state.json'
        state = guided.init(self.checkpoint, self.root, signed['by'])
        state.update(phase=2, step='audit', approvals={'1':signed})
        guided.store(self.checkpoint, state)
        self.folder = self.root/'private'
        self.folder.mkdir()
        self.path = self.folder/'draft.json'
        self.final = self.folder/'page-audit.json'
        ref = self.seed['references']['action'][0]
        self.current = self.folder/'actual.png'
        shutil.copy(self.root/'current.png', self.current)
        shutil.copy(self.root/ref['image']['path'], self.folder/'approved.png')
        receipt = dict(context=ref['context'], imageSha256=packages.file_hash(self.current), rasterScale=1)
        controls[1]['styles']['font-size'] = '14px'
        self.sample = dict(sample(*controls), viewport=ctx['viewport'], scroll=ctx['scroll'], scanned=4,
                           captured=4, truncated=False, imageSha256=receipt['imageSha256'])
        self.sample['components'] = [dict(tag='button',selector=c['selector'],styles=c['styles'],bounds=c['bounds'],
            buttonFacts=dict(width=44,height=44,padding=[16,16,10,10],clear=[16,16,10,10],gap=None,
                             iconOffset=None,lines=1,avoidable=False,clipped=False,overflow=False)) for c in controls]
        self.check = dict(ctx, id='observed', component=row['component'], consumer=row['consumer'], disposition='reviewed',
            coverage={k:dict(status='complete',inspected=n,discovered=n) for k,n in [('controls',4),('text',4),('scroll',1)]},
            evidence=[dict(path='sample.json', note='Fictional measurements'),
                      dict(path='actual.png', note='Fictional current view', capture=receipt),
                      dict(path='approved.png', note='Fictional approved reference')], findingIds=[])
        self.audit = dict(inventoryReconciliation=[dict(id=row['id'], checkIds=['observed'])],
            schemaVersion='page-audit/1.0', project=dict(name=case.data['project']['name'], url='http://localhost'),
            run=dict(id='audit', title='Fixture', createdAt=signed['at'], kind='audit-results', status='complete'),
            style=self.seed['style'], scope=dict(coverage='all-discovered-pages', allowedOrigins=['http://localhost'],
                roles=['guest'], viewports=[ctx['viewport']], discoveryComplete=True,
                discoverySources=[dict(kind='routes', status='reviewed', detail='Synthetic route')]),
            pages=[dict(id='exhibit', name='Exhibit', route=ctx['page'], pageType='fixture', roles=['guest'],
                        expectedStates=[ctx['state']], discoveryEvidence='Fixture', disposition='reviewed-no-change',
                        checks=[self.check])], findings=[])

    def save(self):
        (self.folder/'sample.json').write_text(json.dumps(self.sample))
        self.path.write_text(json.dumps(self.audit))

    def result(self, path=None):
        if not path:
            self.save()
        audit, counts = packages.validate_audit(self.root, path or self.path, self.seed, with_counts=True)
        coverage = packages.audit_coverage(counts, self.seed, audit)
        return coverage, review.prepare(audit, coverage, self.signed)

    def reconcile(self):
        return subprocess.run([sys.executable, '-B', str(SCRIPTS/'guided_packages.py'), 'reconcile',
                               self.checkpoint, self.path], capture_output=True, text=True)

    def test_empty_findings_cannot_clear_missed_button_even_without_pictures(self):
        self.check['evidence'] = self.check['evidence'][:1]
        coverage, plan = self.result()
        message = review.message(plan)
        self.assertNotIn('None found', message)
        self.assertIn('3 of 4', message)
        self.assertIn('1 still needs review', message)
        self.assertIn('14px', message)
        self.assertIn('16px', message)
        self.assertFalse(plan['fixes'])
        self.assertEqual(coverage['objectReview']['open'], 1)
        self.assertEqual(coverage['objectResults'][1]['objectId'], 'save-copy')
        self.assertFalse(coverage['objectReview']['scopeKnown'])

    def test_reconcile_creates_only_the_missing_fix_and_leaves_approval_unchanged(self):
        self.save()
        originals = {p:p.read_bytes() for p in [self.path, self.checkpoint,
                     self.root/self.signed['bundle']['artifacts']['objectWorksheet']['path']]}
        result = self.reconcile()
        self.assertEqual(result.returncode, 0, result.stderr)
        audit = packages.read_json(self.final)
        self.assertEqual(len(audit['findings']), 1)
        fix = audit['findings'][0]
        self.assertEqual((fix['object'], fix['ruleId'], fix['selector']),
                         ('save-copy', 'action', self.sample['components'][1]['selector']))
        self.assertEqual(fix['expected']['styles'], {'font-size':'16px'})
        self.assertEqual(fix['current']['styles'], {'font-size':'14px'})
        self.assertEqual(fix['recommendationStatus'], 'pending')
        coverage, plan = self.result(self.final)
        self.assertEqual(list(plan['fixes']), [fix['id']])
        self.assertEqual(review.message(plan).count('?'), 1)
        self.assertEqual(coverage['objectReview']['buttonsVerified'], 3)
        self.assertNotEqual(self.reconcile().returncode, 0)
        self.assertEqual(originals, {p:p.read_bytes() for p in originals})
        self.assertEqual(packages.read_json(self.final), audit)
        self.audit = audit
        self.audit['findings'][0].update(recommendationStatus='deferred',
                                         recommendationDecision=self.seed['style']['approval'])
        self.save()
        self.final.unlink()
        self.assertEqual(self.reconcile().returncode, 0)
        self.assertEqual(packages.read_json(self.final)['findings'], self.audit['findings'])
        self.assertFalse(self.result(self.final)[1]['fixes'])

    def test_clean_and_incomplete_views_are_distinct(self):
        self.sample['components'][1]['styles']['font-size'] = '16px'
        coverage, plan = self.result()
        self.assertTrue(coverage['objectReview']['scopeKnown'])
        self.assertEqual(coverage['objectReview']['verified'], 4)
        self.assertFalse(plan['fixes'])
        self.check['evidence'] = self.check['evidence'][1:]
        coverage, plan = self.result()
        self.assertFalse(coverage['objectReview']['scopeKnown'])
        self.assertNotIn('None found',review.message(plan))
        self.assertFalse(plan['fixes'])

    def test_wrong_image_or_observation_cannot_create_a_fix(self):
        for change in ({'imageSha256':'0'*64}, {'scroll':dict(x=0,y=1)}):
            self.sample.update(change)
            self.save()
            self.assertNotEqual(self.reconcile().returncode,0)
            self.assertFalse(self.final.exists())
            self.sample.update(imageSha256=packages.file_hash(self.current),scroll={'x':0,'y':0})
        self.check['evidence'][1]['capture']['context'] = dict(self.check['evidence'][1]['capture']['context'],role='member')
        self.save()
        self.assertNotEqual(self.reconcile().returncode,0)
        self.assertFalse(self.final.exists())

    def test_exception_is_open_but_never_a_repair_even_with_a_submitted_finding(self):
        self.save()
        result = self.reconcile()
        self.assertEqual(result.returncode, 0, result.stderr)
        row = self.seed['objectWorksheet']['rows'][1]
        for decision in ('exception','keep-current','unapproved'):
            row['decision'] = decision
            coverage, plan = self.result(self.final)
            self.assertFalse(plan['fixes'])
            self.assertTrue(coverage['objectHolds'])

    def test_overlap_with_a_protected_property_blocks_only_that_change(self):
        self.save()
        packages.reconcile_draft(self.checkpoint, self.path)
        rows = self.seed['objectWorksheet']['rows']
        protected = dict(rows[1], id='retained', styleId='local', target={'font-size':'14px'})
        rows.append(protected)
        for decision in ('keep-current', 'exception', 'approved'):
            protected['decision'] = decision
            with self.subTest(decision=decision):
                coverage, plan = self.result(self.final)
                self.assertFalse(plan['fixes'])
                self.assertTrue(coverage['objectHolds'])
                self.assertFalse(self.result()[0]['objectReview']['scopeKnown'])
        protected.update(decision='keep-current', target={'color':'#ffffff'})
        self.assertEqual(len(self.result(self.final)[1]['fixes']), 1)

    def test_no_reconciliation_during_pause(self):
        self.save()
        state = guided.load(self.checkpoint)
        state['stopped'] = True
        guided.store(self.checkpoint,state)
        self.assertNotEqual(self.reconcile().returncode, 0)
        self.assertFalse(self.final.exists())

    def test_one_step_from_reconciled_measurements_to_scoped_phase_three(self):
        self.sample['components'][3]['styles']['font-size'] = '15px'
        self.save()
        result = self.reconcile()
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in (['node', str(SCRIPTS/'page-audit.mjs'), 'render', str(self.final), '--out', str(self.folder)],
                        [sys.executable, '-B', str(SCRIPTS/'render-page-audit-pdf.py'), str(self.final),
                         '--out', str(self.folder/'PAGE-AUDIT.pdf')]):
            subprocess.run(command, capture_output=True, check=True)
        packages.render_inspection(self.folder/'PAGE-AUDIT.pdf', self.folder/'review')
        attest_for_fixture(self.folder/'review/inspection.json')
        desc = dict(version='audit',folder='private',inspection='private/review/inspection.json')
        def submit(event, **params):
            revision = guided.load(self.checkpoint)['revision']
            return guided.apply(self.checkpoint, dict(type=event,atRevision=revision,**params))
        submit('present', bundle=desc)
        worksheet = guided.objects(self.checkpoint)
        self.assertEqual(worksheet['reviewPhase'], 2)
        self.assertEqual(worksheet['review']['verified'], 2)
        self.assertFalse(worksheet['editAuthorized'])
        message = subprocess.check_output([sys.executable, '-B', str(SCRIPTS/'guided.py'), 'owner',
                                           str(self.checkpoint)],text=True,encoding='utf-8')
        self.assertEqual(message.count('?'), 1)
        self.assertIn('2 of 4', message)
        self.assertIn('1 shared style', message)
        self.assertNotIn('nth-of-type', message)
        with self.assertRaises(ValueError):
            submit('approve',reply='yes',advance=True,ids=['other'],messageRef='fake')
        submit('approve',reply='Approve Phase 3',advance=True,messageRef='test-only')
        root, approved = guided.active_approval(self.checkpoint, 2)
        plan = packages.implementation_seed(root, approved)
        self.assertEqual({entry['finding']['object'] for entry in plan['fixes'].values()}, {'save-copy','save-return'})
        self.assertEqual(guided.load(self.checkpoint)['approvals']['1'], self.signed)
        self.assertEqual(guided.objects(self.checkpoint),worksheet)
        self.check_implementation(approved,plan)
        self.assertEqual(guided.load(self.checkpoint)['approvals']['1'],self.signed)
        (self.folder/'sample.json').write_text('{}')
        with self.assertRaises(ValueError):
            guided.active_approval(self.checkpoint,2)

    def check_implementation(self, approved, plan):
        # Exercise the implementation ledger and the next edit with the very same sealed approval.
        evidence = packages.implementation
        source_file = self.root/'fixture.css'
        selectors = [entry['finding']['selector'] for entry in plan['fixes'].values()]
        source_file.write_text(''.join(s + ' {font-size: 16px;}\n' for s in selectors))
        source = evidence.source_checkpoint(self.root, [source_file.name])
        packages.write_json(self.root/'source.json',source)
        desc = dict(version='updated', environment='fictional fixture', releaseScope='2 labels',
                    sourceCheckpoint='source.json', ledger='ledger.json', testResults='tests.json',
                    testEvidence=['result.txt'], visualEvidence=['private/approved.png', 'corrected.png'])
        (self.root/'result.txt').write_text('Simulated button tests')
        shutil.copy(self.folder/'approved.png', self.root/'corrected.png')
        image = packages.artifact(self.root,self.root/'corrected.png')
        sample = deepcopy(self.sample)
        sample['imageSha256'] = image['sha256']
        for component in sample['components']:
            component['styles']['font-size'] = '16px'
        context = self.check['evidence'][1]['capture']['context']
        cases, ledger = [], []
        for n,(key,selector) in enumerate(zip(plan['fixes'],selectors),1):
            test = 'enabled-' + str(n)
            cases.append(dict(id=test,kind='automated',status='passed',result='1 simulated action',
                method='disposable-local-fixture', expected='1 action',fixture='sample-01',
                evidence=packages.artifact(self.root,self.root/'result.txt'), criterion='enabled',
                findingId=key, checkId='observed',
                appearance=dict(ruleId='action',selector=selector,styles={'font-size':'16px'})))
            matrix = {name:dict(status='not-applicable',reason='Single simulated state')
                      for name in evidence.CONTROL_CHECKS}
            matrix['enabled'] = dict(status='passed',caseId=test)
            name = f'measured-{n}.json'
            packages.write_json(self.root/name, dict(context=context, rasterScale=1, sourceSha256=source['sha256'],
                image=image,method='disposable-local-fixture',stateOrigin='application-flow',sample=sample,
                binding=dict(path=source_file.name,line=n,anchor=selector,selector=selector)))
            pair = dict(reference='private/approved.png',actual='corrected.png',context=context,
                        selector=selector,measurement=name)
            ledger.append(dict(id=key,status='verified',testStatus='passed',testResult='Simulated pass',
                testEvidence=desc['testEvidence'],visualEvidence=desc['visualEvidence'],
                comparison=pair,controlChecks={'observed':matrix}))
        packages.write_json(self.root/'ledger.json',dict(sourceSha256=source['sha256'],findings=ledger))
        packages.write_json(self.root/'tests.json',dict(sourceSha256=source['sha256'],cases=cases))
        observed = {}
        report, items = packages.implementation_inputs(self.root,desc,self.signed,approved,{},observed=observed)
        # The frozen baseline predates both changed audit observations. Check the actual ledger
        # separately from the findings and count only measured baseline differences.
        state = guided.load(self.checkpoint)
        track = state['tracking']
        track['baseline'] = results_tracking.first(self.root, state)
        track['audit'] = results_tracking.second(self.root, state, approved['bundle'])
        packages.write_json(self.root/'measured-report.json', report)
        state['final'] = dict(items=items, coverage=report['coverage'],
                              artifacts={'build':{'path':'measured-report.json'}})
        track['implementation'] = results_tracking.third(self.root, state, observed)
        metrics = results_tracking.summarize(state)['metrics']
        self.assertEqual((metrics['discovered'],metrics['inspected'],metrics['verified']), (4,4,4))
        self.assertEqual((metrics['findings'],metrics['resolved']), (2,2))
        self.assertEqual((metrics['complianceBefore'],metrics['complianceAfter']), (50,100))
        self.assertEqual(metrics['updated'], sum(r['baseline']['font-size']!='16px'
                                                  for r in self.seed['objectWorksheet']['rows']))
        self.assertEqual(report['coverage']['objectReview']['verified'],4)
        self.assertEqual(report['coverage']['states'],dict(verified=2,selected=2))
        sheet = self.seed['objectWorksheet']
        self.assertEqual(report['objectWorksheetSha256'],sheet['sha256'])
        sample['components'][0]['styles']['font-size'] = '14px'
        page = dict(context=context,page='exhibit',checks=[dict(ruleId='action',outcome='Match')])
        object_review.inspect_edit(sheet,page,sample)
        self.assertEqual(page['objectReview']['verified'],3)
        self.assertEqual(page['objectResults'][0]['objectId'],'save')
        self.assertEqual(page['checks'][0]['outcome'],'Unverified')

    def test_independent_inventory_supplies_visible_selector_beyond_preview(self):
        for obj,component in zip(self.sample['buttonInventory']['buttons'],self.sample['components']):
            obj['buttonFacts'] = component['buttonFacts']
        self.sample.update(captured=1, truncated=True, components=self.sample['components'][:1],
                           componentInventory=dict(schemaVersion='component-inventory/1',captured=0,scanned=0,
                                                   gaps=[],truncated=False,components=[]))
        self.save()
        result = self.reconcile()
        self.assertEqual(result.returncode,0,result.stderr)
        coverage, plan = self.result(self.final)
        self.assertEqual(coverage['objectReview']['buttonsVerified'],3)
        self.assertEqual(len(plan['fixes']),1)

    def test_partial_or_unmapped_controls_do_not_gain_authority(self):
        self.check['coverage']['controls'] = dict(status='partial', inspected=4, discovered=5, reason='More controls')
        self.audit['run']['status'] = 'complete-with-gaps'
        self.audit['pages'][0].update(disposition='partially-reviewed',reason='Partial controls')
        coverage, plan = self.result()
        self.assertFalse(coverage['objectReview']['scopeKnown'])
        self.assertFalse(plan['fixes'])

    def test_an_unexplained_check_is_held_and_a_duplicate_cannot_grant_an_extra_fix(self):
        self.save()
        packages.reconcile_draft(self.checkpoint, self.path)
        self.audit = packages.read_json(self.final)
        first = self.audit['findings'][0]
        other = deepcopy(first)
        other['id'] = 'duplicate'
        self.audit['findings'].append(other)
        self.audit['pages'][0]['checks'][0]['findingIds'].append(other['id'])
        coverage, plan = self.result()
        self.assertFalse(plan['fixes'])
        self.assertEqual(set(coverage['objectHolds']), {first['id'],other['id']})

    def test_unpaired_reference_cannot_hide_a_changed_kept_object(self):
        self.check['evidence'].pop()
        self.save()
        info = packages.reconcile_draft(self.checkpoint,self.path)
        self.assertFalse(info['editAuthorized'])
        self.assertEqual(info['added'], 0)
        self.assertEqual(info['objectReview']['open'], 1)
        self.assertEqual(packages.read_json(self.final)['run']['status'],'complete-with-gaps')
        self.assertFalse(self.result(self.final)[1]['fixes'])
