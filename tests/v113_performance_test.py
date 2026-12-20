"""Measure work counts in disposable projects. No clock thresholds or browser assumptions."""
import json
import os
from unittest.mock import patch

from verify_state_test import Fixture, vs


class AffectedViews(Fixture):
    def write(self,name,body):
        path=self.root/'site'/name
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_text(body,encoding='utf-8')
        return path

    def test_repeated_bytes_parse_once_and_resolve_from_each_directory(self):
        text='import "./shared.js";\n'*20
        self.write('a/entry.js',text)
        self.write('b/entry.js',text)
        a=self.write('a/shared.js','export default 1')
        self.write('b/shared.js','export default 1')
        self.write('orders.html','<script src="a/entry.js"></script>')
        self.write('about.html','<script src="b/entry.js"></script>')
        with patch.object(vs,'LINK',wraps=vs.LINK) as parser,patch.object(vs,'dependency',wraps=vs.dependency) as resolve:
            before=self.snapshot()
        self.assertEqual(sum(call.args[0]==text for call in parser.finditer.call_args_list),1)
        self.assertEqual(sum(call.args[1]=='./shared.js' for call in resolve.call_args_list),2)
        timestamp=a.stat().st_mtime_ns
        a.write_text('export default 2')
        os.utime(a,ns=(timestamp,timestamp))
        change=vs.impact(before,self.snapshot())
        self.assertEqual(change['affected'],{'orders':[['site/orders.html','site/a/entry.js','site/a/shared.js']]})
        self.assertEqual(change['gaps'],[])

    def test_shared_reference_hashed_once_but_each_approval_still_checked(self):
        ref=self.root/'style/approved.png'
        ref.write_bytes(b'fixture')
        approval=self.root/'style/approval.json'
        model=vs.read_json(approval)
        items=[dict(context=vs.context(self.plan,p),
                    image=dict(path='style/approved.png',sha256=vs.file_hash(ref)))
               for p in self.plan['pages'][:3]]
        model['references']={'TABLE-01':items}
        approval.write_text(json.dumps(model))
        with patch.object(vs,'file_hash',wraps=vs.file_hash) as hashed:
            self.assertEqual(vs.standard(self.root,self.plan),model)
        self.assertEqual(sum(call.args[0]==ref for call in hashed.call_args_list),1)
        ref.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'Reference digest'):
            vs.standard(self.root,self.plan)
        ref.write_bytes(b'fixture')
        items[-1]['image']['sha256']='0'*64
        approval.write_text(json.dumps(model))
        with self.assertRaisesRegex(ValueError,'Reference digest'):
            vs.standard(self.root,self.plan)

    def test_many_views_keep_separate_dependencies_and_shortest_chain_through_cycle(self):
        self.write('orders.html','<script src="entry.js"></script>')
        self.write('entry.js','import "./a.js"; import "./b.js"')
        self.write('a.js','import "./b.js"; import "./entry.js"')
        self.write('b.js','import "./a.js"')
        self.write('admin.js','export default 2')
        page=self.plan['pages'][0]
        self.plan['pages'].extend(dict(page,id='variant-'+str(i)) for i in range(25))
        self.plan['pages'].append(dict(page,id='admin',dependencies=['site/admin.js']))
        before=self.snapshot()
        self.write('b.js','import "./a.js"; export default 3')
        after=self.snapshot()
        change=vs.impact(before,after)
        self.assertEqual(len(change['affected']),27)
        for paths in change['affected'].values():
            self.assertEqual(paths,[['site/orders.html','site/entry.js','site/b.js']])
        self.write('admin.js','export default 4')
        self.assertEqual(vs.impact(after,self.snapshot())['affected'],{'admin':[['site/admin.js']]})
        after['pages']['orders']['site/b.js'].append('tamper')
        self.assertNotIn('tamper',after['pages']['variant-1']['site/b.js'])

    def test_ambiguous_module_and_root_paths_never_narrow_to_other_known_page(self):
        self.write('module.js','export default 1')
        self.write('module.ts','export default 2')
        self.write('orders.html','<script src="./module.ts"></script>')
        self.write('about.html','<script>import "./module"</script>')
        before=self.snapshot()
        self.write('module.ts','export default 3')
        change=vs.impact(before,self.snapshot())
        self.assertIn('site/about.html',change['gaps'])
        self.assertEqual(change['excluded'],[])
        self.write('about.html','<script src="/module.js"></script>')
        self.plan['source'].append('other')
        (self.root/'other').mkdir()
        (self.root/'other/module.js').write_text('export default 4')
        self.assertIn('site/about.html',self.snapshot()['gaps'])

    def test_sass_consumers_and_missing_inputs(self):
        self.write('orders.html','<link href="./orders.scss">')
        self.write('orders.scss','@use "./theme.scss";')
        self.write('theme.scss','@forward "./palette.scss";')
        palette=self.write('palette.scss','$accent: red;')
        before=self.snapshot()
        self.write('palette.scss','$accent: blue;')
        change=vs.impact(before,self.snapshot())
        self.assertEqual(change['gaps'],[])
        self.assertEqual(change['affected'],{'orders':[['site/orders.html','site/orders.scss',
                                                       'site/theme.scss','site/palette.scss']]})
        palette.unlink()
        change=vs.impact(before,self.snapshot())
        self.assertIn('site/theme.scss',change['gaps'])
        self.assertEqual(change['excluded'],[])

    def test_sass_partial_requires_a_unique_stylesheet(self):
        self.write('orders.html','<link href="./entry.scss">')
        self.write('entry.scss','@use "palette";')
        partial=self.write('_palette.scss','$accent: red;')
        current=self.snapshot()
        self.assertIn('site/_palette.scss',current['pages']['orders'])
        self.assertEqual(current['gaps'],[])
        other=self.write('palette.scss','$accent: blue;')
        self.assertIn('site/entry.scss',self.snapshot()['gaps'])
        partial.unlink()
        other.unlink()
        self.write('palette.js','export default 1')
        self.assertIn('site/entry.scss',self.snapshot()['gaps'])

    def test_query_string_does_not_hide_a_missing_stylesheet(self):
        self.write('about.html','<link href="skin.css?build=2#header">')
        self.assertIn('site/about.html',self.snapshot()['gaps'])

    def test_dynamic_import_with_a_string_prefix_prevents_narrowing(self):
        self.write('about.html','<script>import("widgets/" + name)</script>')
        before=self.snapshot()
        self.edit()
        change=vs.impact(before,self.snapshot())
        self.assertIn('site/about.html',change['gaps'])
        self.assertEqual(change['excluded'],[])

    def test_removed_dependency_keeps_previous_chain_for_deleted_source(self):
        self.write('orders.html','<script src="./remove.js"></script>')
        old=self.write('remove.js','export default 2')
        before=self.snapshot()
        old.unlink()
        self.write('orders.html','<p>Updated</p>')
        change=vs.impact(before,self.snapshot())
        self.assertEqual(change['gaps'],[])
        self.assertEqual(change['affected'],{'orders':[['site/orders.html'],['site/orders.html','site/remove.js']]})
