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
