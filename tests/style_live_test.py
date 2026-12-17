"""Exercise the browser acceptance fixture offline. These checks do not render a page."""
from pathlib import Path
import tempfile
import unittest

import style_live as live
from verify_state_test import vs
import style_render
import styles


class LiveFixture(unittest.TestCase):
    def setUp(self):
        self.root=Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()

    def test_all_routes_have_six_registered_conditions_and_a_single_shared_source(self):
        plan=live.setup(self.root)
        self.assertTrue(plan['fictional'])
        self.assertEqual(len(plan['pages']),6)
        self.assertEqual({p['route'] for p in plan['pages']},{'/orders.html','/returns.html'})
        for route in ('/orders.html','/returns.html'):
            self.assertEqual({vs.context(plan,p)['viewport']['width'] for p in plan['pages']
                              if p['route']==route},{320,768,1280})
        snapshot=vs.snapshot(self.root,plan)
        self.assertEqual(snapshot['gaps'],[])
        targets=vs.read_json(self.root/'targets.json')
        self.assertEqual(set(targets),set(snapshot['pages']))
        for p in plan['pages']:
            resources=style_render._resources(self.root,p,snapshot,vs.digest(snapshot),{})
            self.assertEqual(set(resources),{p['route'],'/actions.css'})
            self.assertEqual(resources['/actions.css'],live.ORIGINAL)
            self.assertEqual(p['styleButtons'],['#primary','#cancel'])
            self.assertEqual(targets[p['id']],{'e2':{'background-color':'rgb(123, 33, 85)'}})

    def test_scan_and_bind_are_read_only_and_preview_requires_a_real_driver(self):
        plan=live.setup(self.root)
        tracked=live.protected(self.root)
        ids=live.bind(self.root)
        self.assertEqual(ids,{p['id'] for p in plan['pages']})
        self.assertTrue(live.command(self.root,'scan')['bound'])
        data=vs.load(self.root/vs.PRIVATE/live.command(self.root,'scan')['inventory'])
        edit,=styles.proposal(data,None,None)
        self.assertEqual(edit['kind'],'duplicate-declaration')
        source=live.ORIGINAL.decode()
        self.assertEqual((source[:edit['start']]+source[edit['end']:]).encode(),live.CLEAN)
        update,=styles.proposal(data,'--action','#7b2155')
        self.assertEqual(update['before'],'#154b78')
        with self.assertRaises(ValueError):
            live.command(self.root,'preview')
        self.assertEqual((self.root/'site/actions.css').read_bytes(),live.ORIGINAL)
        self.assertEqual(live.protected(self.root),tracked)

    def test_refuse_existing_project_and_nonlocal_driver(self):
        (self.root/'plan.json').write_text('untouched')
        with self.assertRaises(ValueError):
            live.setup(self.root)
        self.assertEqual(list(self.root.iterdir()),[self.root/'plan.json'])
        with self.assertRaises(ValueError):
            live.trial('https://example.invalid')

    def test_output_must_be_new(self):
        path=self.root/'result.json'
        path.write_text('existing')
        with self.assertRaises(FileExistsError):
            live.write_report(path,{'cases':6})
        self.assertEqual(path.read_text(),'existing')

    def test_comparisons_preserve_exact_checked_bytes(self):
        source=self.root/'capture.png'
        source.write_bytes(b'fixture')
        output=self.root/'comparisons'
        row=dict(case='orders-320',preview='capture.png',sha256=vs.file_hash(source))
        live.save_comparisons(output,[('consolidate',self.root,[row]),('shared',self.root,[row])])
        for phase in ('consolidate','shared'):
            picture=output/(phase+'-orders-320.png')
            self.assertEqual(vs.file_hash(picture),row['sha256'])
        with self.assertRaises(FileExistsError):
            live.save_comparisons(output,[('shared',self.root,[row])])
        source.write_bytes(b'changed')
        with self.assertRaises(ValueError):
            live.save_comparisons(self.root/'second',[('shared',self.root,[row])])
        self.assertFalse((self.root/'second/shared-orders-320.png').exists())

    def test_refuse_unknown_case_names(self):
        source=self.root/'capture.png'
        source.write_bytes(b'fixture')
        row=dict(case='../unlisted',preview='capture.png',sha256=vs.file_hash(source))
        with self.assertRaises(ValueError):
            live.save_comparisons(self.root/'comparisons',[('shared',self.root,[row])])


class ExistingApprovals(unittest.TestCase):
    def setUp(self):
        self.root=Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.plan=live.setup(self.root,'http://127.0.0.1:9515','http://127.0.0.1:8080')
        self.home=self.root/vs.PRIVATE
        self.current=styles.state(self.root,self.home)[1]

    def test_overlay_cannot_override_existing_minimum(self):
        from unittest.mock import patch
        from button_standard_test import facts
        def stop(*args):
            raise AssertionError('An unapproved value reached full-page capture')
        for index,result in enumerate([None,{},dict(visible=True,fit=True,values={'min-height':'44px'},buttonFacts=facts()),
                                        dict(visible=True,fit=True,values={'min-height':'48px'},buttonFacts=facts())]):
            def browser(settings,ctx,rev,rules):
                return settings['_styleCapture'](None,None,None,None,dict(findings=[result]))
            with self.subTest(index=index),patch.object(style_render.browser,'_capture',side_effect=browser), \
                    patch.object(style_render,'_full',side_effect=stop),self.assertRaises(ValueError):
                style_render.render(self.root,self.plan,vs.digest(self.current),self.current['standard'],
                                    self.home/('test-'+str(index)),overlay={'site/actions.css':live.CLEAN.replace(b'48px',b'44px')})

    def test_pass_only_current_scoped_rules_to_browser(self):
        from unittest.mock import patch
        class Observed(Exception):
            pass
        def inspect(settings,ctx,rev,rules):
            self.assertEqual([(r['id'],r['expected']) for r in rules],[('ACTION-01',{'min-height':'48px'})])
            raise Observed()
        with patch.object(style_render.browser,'_capture',side_effect=inspect),self.assertRaises(Observed):
            style_render.render(self.root,self.plan,vs.digest(self.current),self.current['standard'],self.home/'test')

    def test_confirm_accepts_matching_geometry_and_tolerance_only(self):
        from button_standard_test import facts
        rules=[dict(expected={'min-height':'48px'},tolerance={'min-height':0.25},rule=dict(buttonGeometry={}))]
        sample=dict(visible=True,fit=True,values={'min-height':'48.1px'},buttonFacts=facts(height=48))
        style_render._confirm(rules,dict(findings=[sample]))
        for row in [dict(sample,values={'min-height':'47.7px'}),dict(sample,visible=False),dict(sample,fit=False)]:
            with self.assertRaises(ValueError):
                style_render._confirm(rules,dict(findings=[row]))

    def test_unmapped_pages_cannot_be_used_for_batch_writes(self):
        import json
        self.plan['pages'][1]['rules']=[]
        (self.root/'plan.json').write_text(json.dumps(self.plan))
        import subprocess,sys
        subprocess.run([sys.executable,'-B',live.SCRIPTS/'verify.py','setup','--plan','plan.json',
                             '--host','manual','--project',str(self.root),'--driver','http://127.0.0.1:9515',
                             '--origin','http://127.0.0.1:8080'],cwd=self.root,check=True,stdout=subprocess.DEVNULL)
        current=styles.state(self.root,self.home)[1]
        with self.assertRaisesRegex(ValueError,'Map approved rules'):
            style_render._snapshot(self.root,self.plan,vs.digest(current),current['standard'])
