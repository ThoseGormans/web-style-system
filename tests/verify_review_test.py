"""Synthetic matched renders only. No email, customer site or live client."""
import json
import re
import shutil
import subprocess
import sys
from unittest.mock import patch

from verify_cli_test import Command, SCRIPTS, vs
from verify_capture_test import image, mock_capture
from verify_state_test import Fixture
import verify


class OwnerReview(Command):
    def reviewed(self, size='14px', reference=True, button=False):
        approval = self.root/'style/approval.json'
        model = vs.read_json(approval)
        rule = model['style']['rules'][0]
        rule['component'] = 'Table heading'
        if reference:
            sample = self.root/'style/reference.png'
            sample.write_bytes(image(color='navy'))
            model['references'][rule['id']] = [dict(context=vs.context(self.plan, page),
                image=dict(path='style/reference.png', sha256=vs.file_hash(sample)))
                for page in self.plan['pages'][:3]]
        approval.write_text(json.dumps(model))
        self.setup()
        config = vs.load(self.home/'config.json')

        def capture(_, ctx, revision, rules):
            render = mock_capture(ctx, revision, size)
            if button:
                render['findings'][0]['buttonFacts'] = dict(
                    width=110, height=48, padding=[16,16,10,10], clear=[18,30,10,10], gap=None,
                    iconOffset=None, lines=1, avoidable=False, clipped=False, overflow=False)
            return render

        with patch.object(verify.browser, 'capture', side_effect=capture):
            result = verify.run(self.root, self.home, config, 'manual', full=True)
        self.run_dir = self.home / 'runs' / result['runId']
        self.run_data = verify.receipt(self.home, vs.load(self.home/'state.json')['last'])
        self.assertIsNotNone(self.run_data)
        return (self.run_dir/'PAGE-VERIFICATION.md').read_text(encoding='utf8')

    def test_each_measured_difference_has_its_own_explanation_and_actual_pair(self):
        report = self.reviewed()
        self.assertIn('Web Style System found', report)
        self.assertLess(report.index('Approved design | Current page'), report.index('Trigger:'))
        for key in ['Orders', 'Returns', 'Shipments']:
            self.assertIn(key+' · Table heading', report)
        self.assertEqual(report.count('Approved design | Current page'), 3)
        for term in ('16px', '14px', 'smaller', 'shared stylesheet'):
            self.assertIn(term, report.split('Trigger:')[0])
        pairs = re.findall(r'!\[Approved design\]\(([^)]+)\) \| !\[Current page\]\(([^)]+)\)', report)
        self.assertEqual(len(pairs), 3)
        for ref, now in pairs:
            self.assertEqual((self.run_dir/ref).read_bytes(), image(color='navy'))
            self.assertEqual((self.run_dir/now).read_bytes(), image())
        self.assertIn('PAGE-VERIFICATION.md', self.run_data['artifacts'])

    def test_measurements_without_reference_do_not_invent_an_approved_image(self):
        report = self.reviewed(reference=False)
        self.assertIn('Approved image unavailable', report)
        self.assertIn('![Current page]', report)
        self.assertNotIn('![Approved design]', report)
        self.assertIn('14px', report)

    def test_empty_measurements_and_raw_markup_never_become_an_owner_claim(self):
        from verify_review import explain
        check = dict(ruleId='x', selector='[bad](https://invalid.example)', expected={'font-size':'16px'},
                     observed=None, differences=['font-size'])
        title, description = explain({}, {'page':'safe'}, check)
        self.assertNotIn('https', title)
        self.assertIn('unavailable', description)
        check.update(observed={'font-size':'<img onerror=x>'}, button={'status':'Adjust','problems':['<bad>']})
        title, description = explain({}, {'page':'safe'}, check)
        self.assertNotIn('<',title+description)
        self.assertNotIn('smaller',description)

    def test_active_exception_keeps_the_decision_and_accessibility_open(self):
        from verify_review import explain
        exception = dict(rule='TABLE-01',pages=['orders'],status='Active')
        data = dict(governance=dict(exceptions=[exception]))
        check = dict(ruleId='TABLE-01',differences=['font-size'],observed={'font-size':'14px'},
                     expected={'font-size':'16px'})
        _, text = explain(data, {'page':'orders'}, check)
        self.assertIn('approved exception',text)
        self.assertIn('accessibility',text)
        self.assertNotIn('shared stylesheet',text)
        _, other = explain(data, {'page':'returns'}, check)
        self.assertNotIn('approved exception',other)

    def test_matching_checks_do_not_issue_a_false_alarm(self):
        report = self.reviewed(size='16px')
        self.assertNotIn('Web Style System found', report)
        self.assertNotIn('AI-FIX-PROMPT.md',self.run_data['artifacts'])

    def test_markdown_never_loads_markup_from_a_measurement(self):
        report = self.reviewed(size='<img src=x> ![link](https://example.invalid)')
        for body in (report, (self.run_dir/'AI-FIX-PROMPT.md').read_text()):
            self.assertNotIn('<img', body)
            self.assertNotIn('![link]', body)

    def test_visual_geometry_and_scroll_evidence_have_specific_explanations(self):
        from verify_review import owner_review
        tile = dict(current=dict(path='scroll-1.png'), reference=dict(path='scroll-ref-1.png'),
                    offset=380, exceeds=True)
        check = dict(id='orders:TITLE-01', outcome='Adjust', ruleId='TITLE-01', selector='h1',
                     visual=dict(status='Adjust',changed=3,tiles=[tile],expected=[0,0,150,32],
                                 bounds=[5,0,150,32],delta=[5,0,0,0],policy={'geometry':1}))
        text = '\n'.join(owner_review(dict(pages=[dict(page='orders',comparisons=[],checks=[check])])))
        for expected in ['3 changed pixels', '5px', 'right', 'Scroll position 380 px',
                         '(scroll-ref-1.png)', '(scroll-1.png)']:
            self.assertIn(expected,text)

    def test_button_geometry_cannot_suppress_the_side_by_side_pdf(self):
        from pypdf import PdfReader
        report = self.reviewed(size='16px', button=True)
        self.assertIn('PAGE-VERIFICATION.pdf', self.run_data['artifacts'])
        self.assertIn('off center', report)
        text = [page.extract_text() for page in PdfReader(self.run_dir/'PAGE-VERIFICATION.pdf').pages]
        self.assertEqual(sum('After this edit' in t and 'Approved reference' in t for t in text), 3)
        self.assertIn('off center', ' '.join(text))
        self.assertTrue(all('off center' in t for t in text if 'After this edit' in t))


class OutputReview(Fixture):
    def prepare(self, system='email', reference=True):
        self.home = self.root/vs.PRIVATE
        self.model = vs.read_json(self.root/'style/approval.json')
        self.model['references'] = {}
        self.context = dict(**vs.context(self.plan,self.plan['pages'][0]),system=system,renderer='sample-1')
        if reference:
            (self.root/'style/preview.png').write_bytes(image(color='navy'))
            self.model['references']['TABLE-01'] = [dict(context=self.context, image=self.ref('style/preview.png'))]
        (self.root/'style/approval.json').write_text(json.dumps(self.model))
        (self.root/'current.png').write_bytes(image())
        return dict(standard=self.plan['standard'], fictional=True, label='Order confirmation', rule='TABLE-01',
                    context=self.context, sources=[self.ref('site/orders.html'), self.ref('site/header.css')],
                    current=self.ref('current.png'))

    def ref(self,path):
        return dict(path=path,sha256=vs.file_hash(self.root/path))

    def invoke(self, record, expected=0):
        (self.root/'receipt.json').write_text(json.dumps(record))
        p = subprocess.run([sys.executable,'-B',str(SCRIPTS/'verify_review.py'),'--project',str(self.root),
                           '--input','receipt.json'],capture_output=True,text=True)
        self.assertEqual(p.returncode,expected,p.stderr)
        if not expected:
            return json.loads(p.stdout)
        self.assertNotIn(str(self.root),p.stderr)
        self.assertNotIn('Traceback',p.stderr)
        self.assertIn('Output unverified.', p.stderr)

    def test_deduplication_and_mapped_reports(self):
        from verify_review import surface_summary
        for system in ['email','print','generated-pdf']:
            with self.subTest(system=system):
                request = self.prepare(system)
                row = self.invoke(request)
                self.assertEqual(row['outcome'],'Adjust')
                self.assertTrue(row['fictional'])
                self.assertIn('16px',row['description'])
                self.assertEqual(row['changed'],390*844)
                self.assertEqual(row['kind'],'email' if system=='email' else 'report')
                self.assertEqual(row,self.invoke(request))
                page = self.home/row['path']
                self.assertTrue(page.is_file())
                body = page.read_text(encoding='utf8')
                self.assertIn('Approved design | Current',body)
                self.assertIn('Order confirmation',body)
                for uri in re.findall(r'\]\(([^)]+)\)',body):
                    self.assertTrue((page.parent/uri).is_file())
                self.assertEqual((self.home/row['current']).read_bytes(),image())
                self.assertEqual((self.home/row['reference']).read_bytes(),image(color='navy'))
                self.assertIn(row,surface_summary(self.home))

    def test_duplicate_render_path_cannot_inflate_metrics(self):
        from verify_review import surface_summary
        req = self.prepare()
        first = self.invoke(req)
        (self.root/'duplicate.png').write_bytes((self.root/'current.png').read_bytes())
        req['current'] = self.ref('duplicate.png')
        self.assertEqual(first, self.invoke(req))
        self.assertEqual(len(surface_summary(self.home)),1)

    def test_ambiguous_approval_never_becomes_a_pair(self):
        req = self.prepare()
        refs = self.model['references']['TABLE-01']
        refs.append(dict(refs[0]))
        (self.root/'style/approval.json').write_text(json.dumps(self.model))
        row = self.invoke(req)
        self.assertEqual(row['outcome'],'Unverified')
        self.assertIsNone(row['reference'])

    def test_pdf_uses_approved_raster_dimensions_and_capture_bounds(self):
        req = self.prepare('generated-pdf')
        req['context'].pop('scale')
        req['context'].update(origin='fictional-render',coordinateUnits='pdf-pt',
                              imageCssBounds=dict(x=20,y=200,width=195,height=422))
        (self.root/'style/approval.json').write_text(json.dumps(self.model))
        row = self.invoke(req)
        self.assertEqual(row['outcome'],'Adjust')
        self.assertEqual(row['changed'],390*844)
        req['context']['imageCssBounds']['x'] += 10
        self.assertEqual(self.invoke(req)['outcome'],'Unverified')
        req = self.prepare('generated-pdf')
        req['context'].pop('scale')
        req['context'].update(origin='fictional-render',coordinateUnits='pdf-pt',
                              viewport=dict(width=195,height=422),imageCssBounds=dict(x=0,y=0,width=195,height=422))
        (self.root/'style/approval.json').write_text(json.dumps(self.model))
        self.assertEqual(self.invoke(req)['changed'],390*844)

    def test_phase4_receives_one_private_review_without_hooks(self):
        import phase4_review_test
        phase = phase4_review_test.CompletionTests()
        self.addCleanup(phase.doCleanups)
        project = phase.start()
        shutil.copytree(self.root,project.root,dirs_exist_ok=True)
        self.root = project.root
        req = self.prepare()
        row = self.invoke(req)
        self.assertEqual(self.invoke(req),row)
        summary = vs.read_json(self.home/'dashboard-summary.v3.json')
        self.assertEqual(summary['phase4']['outputs'],[row])
        self.assertEqual(summary['phase4']['edits'],0)
        self.assertFalse((self.home/'config.json').exists())
        self.assertNotIn('site/header.css',(self.home/'dashboard.html').read_text())

    def test_matching_pixels_stale_source_and_tamper(self):
        from verify_review import surface_summary
        request = self.prepare()
        (self.root/'current.png').write_bytes(image(color='navy'))
        request['current'] = self.ref('current.png')
        row = self.invoke(request)
        self.assertEqual(row['outcome'],'Match')
        self.assertEqual(row['changed'],0)
        self.edit()
        self.assertEqual(surface_summary(self.home)[0]['outcome'],'Unverified')
        self.restore_header()
        (self.home/row['reference']).write_bytes(image())
        result = surface_summary(self.home)[0]
        self.assertEqual(result['outcome'],'Unverified')
        self.assertIsNone(result['path'])
        self.assertIsNone(result['reference'])

    def test_missing_image_and_different_conditions_are_unverified(self):
        for case in ['current','reference','renderer','system','theme','scroll']:
            with self.subTest(case=case):
                request = self.prepare(reference=case!='reference')
                if case=='current':
                    request['current'] = None
                elif case!='reference':
                    request['context'][case] = {'x':0,'y':7} if case=='scroll' else (
                        'generated-pdf' if case=='system' else 'different')
                row = self.invoke(request)
                self.assertEqual(row['outcome'],'Unverified')
                self.assertIsNone(row['changed'])
                self.assertIsNone(row['current' if case=='current' else 'reference'])

    def test_reject_unsafe_or_stale_observations(self):
        for case in ['label','current','sources','approved','traversal','copied','channel','rule','unexpected',
                     'origin','source-link','not-png','standard-kind']:
            with self.subTest(case=case):
                req = self.prepare()
                if case=='label':
                    req['label']='x](https://example.invalid) <img>'
                elif case=='current':
                    req['current']['sha256']='a'*64
                elif case=='sources':
                    self.edit()
                elif case=='approved':
                    (self.root/'style/preview.png').write_bytes(image())
                elif case=='traversal':
                    req['current']['path']='../current.png'
                elif case=='copied':
                    req['current']=self.ref('style/preview.png')
                elif case=='channel':
                    req['context']['system']='public'
                elif case=='rule':
                    req['rule']='UNKNOWN'
                elif case=='origin':
                    req['context']['origin']='application-render'
                    (self.root/'style/approval.json').write_text(json.dumps(self.model))
                elif case=='source-link':
                    (self.root/'linked.png').symlink_to(self.root/'current.png')
                    req['current']=self.ref('linked.png')
                elif case=='not-png':
                    (self.root/'current.png').write_bytes(b'not a raster')
                    req['current']=self.ref('current.png')
                elif case=='standard-kind':
                    req['standard']=dict(self.plan['standard'],kind='other')
                else:
                    req['ownerEmail']='owner@example.invalid'
                self.invoke(req,expected=2)
                self.restore_header()

    def test_dashboard_refresh_when_configured(self):
        from verify_review import review
        request = self.prepare()
        home = vs.storage(self.root)
        vs.save(home/'phase4.json',{'example':True})
        with patch('verify_reports.dashboard') as refresh:
            review(self.root,request)
            refresh.assert_called_once_with(home)

    def test_unreadable_review_does_not_hide_other_results_or_keep_a_match(self):
        from verify_review import surface_summary
        request = self.prepare()
        (self.root/'current.png').write_bytes(image(color='navy'))
        request['current']=self.ref('current.png')
        item=self.invoke(request)
        self.assertEqual(item['outcome'],'Match')
        other=self.invoke(dict(request,label='Other email'))
        receipt=(self.home/item['path']).parent/'review.json'
        receipt.write_text('{}')
        rows=surface_summary(self.home)
        self.assertEqual(len(rows),2)
        self.assertIn(other,rows)
        bad=next(r for r in rows if r['id']==item['id'])
        self.assertEqual(bad['outcome'],'Unverified')
        self.assertIsNone(bad['path'])
        self.assertIsNone(bad['current'])
