"""Read-only source discovery and conservative cleanup proposals."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from verify_state_test import SCRIPTS
from style_scan import scan


class Discovery(unittest.TestCase):
    def test_safe_font_shorthand(self):
        self.write("main.css","button{font:16px/1.4 'DejaVu Sans',sans-serif}")
        self.assertEqual(self.inspect()["gaps"],[])

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.page = dict(id='one', file='site/one.html')
        self.write('one.html', '<link href="main.css" rel="stylesheet"><button class="go">Submit</button>')

    def write(self, name, text):
        p = self.root/'site'/name
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(text.encode())

    def inspect(self, *more):
        return scan(self.root, ['site'], [self.page,*more])

    def test_dependencies_and_literal_token_identity(self):
        self.write('main.css', '@import "colors.css"; .go { color: var(--action) }')
        self.write('colors.css', ':root { --brand: red; --action: var(--brand); --alert: red }')
        self.write('second.html', '<link rel=stylesheet href="main.css">')
        data = self.inspect(dict(id='two',file='site/second.html'))
        self.assertEqual(data['gaps'],[])
        self.assertEqual(data['edges']['site/main.css'],['site/colors.css'])
        self.assertEqual(data['tokens']['--brand']['consumers'],['one','two'])
        self.assertEqual(data['tokens']['--action']['dependencies'],['--brand'])
        self.assertEqual(data['tokens']['--alert']['references'],[])
        self.assertEqual(data['metrics']['stylesheets'],2)
        self.assertEqual(len(data['tokens']),3)
        self.assertFalse(data['edits'])

    def test_duplicate_offsets_keep_crlf_and_comments(self):
        css = '/* emoji 🧹 */\r\n.go { color: red; color: red; }'
        self.write('main.css',css)
        data = self.inspect()
        edit, = data['edits']
        self.assertEqual(css[edit['start']:edit['end']], edit['before'])
        self.assertEqual(css[:edit['start']]+edit['after']+css[edit['end']:],css.replace('color: red;', '',1))
        self.assertEqual(data['declarations'][0]['line'],2)
        self.assertEqual(data, self.inspect())
        self.write('main.css', css.replace('red', 'blue'))
        self.assertEqual(self.inspect()['findings'][0]['id'], data['findings'][0]['id'])

    def test_no_fallback_or_conditional_deletion(self):
        self.write('main.css', '''.go{display:block;display:grid;color:red!important;color:red}
            @media print{.go{color:red}} @layer ui{@container (width > 4px){.go{color:blue}}}
            @keyframes wave{ from{opacity:0}to{opacity:1} }''')
        data=self.inspect()
        self.assertFalse(data['edits'])
        self.assertTrue(any('@container' in d['context'] for d in data['declarations']))
        kinds={f['kind'] for f in data['findings']}
        self.assertTrue({'important','competing-values','unused-animation'} <= kinds)

    def test_missing_and_cycles(self):
        self.write('main.css','''@import "b.css";:root{--A:var(--b);--b:var(--A)}
            .go{color:var(--missing); background:var(--fallback,red)}''')
        self.write('b.css','@import "main.css";')
        data=self.inspect()
        self.assertTrue(data['gaps'])
        kinds=[s['kind'] for s in data['findings']]
        self.assertEqual(kinds.count('undefined-token'),1)
        self.assertIn('circular-token',kinds)

    def test_discover_inline_and_dynamic_without_exporting_markup(self):
        self.write('one.html','''<style>.go { color: red }</style><button style="color: navy">private text</button>
             <script>document.body.attachShadow({mode:'closed'});</script>''')
        self.write('app.tsx','import "./edit.module.css"; const X = styled.div`color: blue`;')
        self.write('edit.module.css','.go{color:blue}')
        self.write('tailwind.config.js','export default {theme:{}}')
        self.write('global.scss','@use "colors";')
        self.write('other.sass','.x\n    color: red')
        self.write('page.less','@x: red;')
        data=self.inspect()
        self.assertNotIn('private text',json.dumps(data))
        self.assertTrue(data['gaps'])
        self.assertEqual(len(data['sources']),7)
        self.assertIn('site/edit.module.css',data['edges']['site/app.tsx'])
        self.assertIn('inline-style',[f['kind'] for f in data['findings']])

    def test_exclusions_and_protected_candidates(self):
        self.write('main.css','@import "https://invalid.example/demo.css";')
        self.write('generated/chunk.min.css','.go{color:red;color:red}')
        self.write('vendor/base.css','.go{color:red;color:red}')
        self.write('orphan.css','.missing{margin:2px;margin:2px}')
        self.write('.env','example')
        data=self.inspect()
        self.assertTrue(data['gaps'])
        self.assertFalse(data['edits'])
        self.assertNotIn('invalid.example',json.dumps(data))
        self.assertEqual({s['ownership'] for s in data['sources']},
                         {'application-owned','generated','third-party'})
        self.assertIn('orphaned-stylesheet',[x['kind'] for x in data['findings']])

    def test_malformed_or_sensitive_cannot_grant_cleanup(self):
        self.write('main.css','''.go { color: red; color: red;
            content: "private-label"; background-image:url("private-link"); ''')
        data=self.inspect()
        self.assertTrue(data['gaps'])
        self.assertFalse(data['edits'])
        self.assertNotIn('private-',json.dumps(data))

    def test_refuse_external_sources(self):
        with self.assertRaises(ValueError):
            scan(self.root,['../'],[self.page])
        from directory_link import directory_link
        with directory_link(self.root/'site'/'link', self.root/'site'):
            with self.assertRaises(ValueError):
                self.inspect()

    def test_incremental_reuse_and_changed_sources(self):
        from unittest.mock import patch
        import style_scan
        from hashlib import sha256
        self.write('main.css','.go{color:red}')
        self.write('unused.css','.absent{padding:1px}')
        cache={}
        first=scan(self.root,['site'],[self.page],cache)
        self.assertEqual(first,scan(self.root,['site'],[self.page],json.loads(json.dumps(cache))))
        self.write('main.css','.go{color:blue}')
        (self.root/'site/unused.css').unlink()
        old=style_scan._File.parse
        with patch.object(style_scan._File,'parse',autospec=True,side_effect=old) as parse:
            last=scan(self.root,['site'],[self.page],cache)
        self.assertEqual(parse.call_count,1)
        self.assertEqual(last,self.inspect())
        self.assertNotIn('site/unused.css',cache)
        self.assertEqual(cache['site/main.css']['sha256'],sha256(b'.go{color:blue}').hexdigest())
        self.assertNotEqual(first['revision'],last['revision'])

    def test_mark_conditions_for_rendered_review(self):
        self.write('main.css','''.go{padding:1em} .go{padding:16px}
            @media print{.go{padding:4px}}
            @layer theme{.go{padding:5px}}
            .go{margin:2px} @import "late.css";''')
        self.write('late.css','html{color:black}')
        data=self.inspect()
        kinds={f['kind'] for f in data['findings']}
        self.assertTrue({'duplicate-selector','mixed-units','conditional-override','late-import'} <= kinds)
        self.assertTrue(all(f.get('classification')!='confirmed' for f in data['findings']))

    def test_restricted_sources_are_not_exported(self):
        self.write('main.css','''a[data-name="private-selector"]{color:red}
              .go{--secret: private-data; content:'very private data';}
              .go{--theme:url(https://example.invalid/secret)}''')
        data=self.inspect()
        self.assertTrue(data['gaps'])
        self.assertNotIn('private-selector',json.dumps(data))
        self.assertNotIn('private-data',json.dumps(data))
        self.assertNotIn('example.invalid',json.dumps(data))

    def test_color_aliases_order_and_framework_signals(self):
        self.write('main.css','@import "colors.css"; @import "colors.css"; .go{color:navy; color:var(--brand)}')
        self.write('colors.css',':root{--brand: #00f}')
        self.write('view.jsx','export const Panel = <main className="bg-blue-300"/>;')
        data=self.inspect()
        self.assertIn('duplicate-import',[f['kind'] for f in data['findings']])
        self.assertIn('hardcoded-value',[f['kind'] for f in data['findings']])
        self.assertIn('runtime',[s['kind'] for s in data['sources']])
        self.assertEqual(data['pages']['one'],['site/colors.css','site/main.css','site/one.html'])

    def test_no_embedded_or_unresolved_file_edits(self):
        self.write('main.css','@import "missing.css";.go{color:red;color:red}')
        self.write('one.html','<link href="main.css" rel="stylesheet"><style>.go{color:red;color:red}</style>')
        data=self.inspect()
        self.assertTrue(data['gaps'])
        self.assertFalse(data['edits'])

    def test_selector_scope_and_no_false_variable_warnings(self):
        self.write('main.css','@media (prefers-color-scheme: dark) { .go { color: var(--unknown, blue) } }')
        data=self.inspect()
        self.assertFalse([f for f in data['findings'] if f['kind']=='undefined-token'])
        self.assertEqual(data['metrics']['tokens'],0)
        self.assertEqual(data['sources'][0]['signals'],['responsive','theme'])

    def test_non_css_spaces_and_non_ascii_case_are_not_duplicates(self):
        for first,second in [('color:red','color:red\u00a0'),('color:red','\u00a0color:red'),
                             ('background:red','bac\u212aground:red')]:
            with self.subTest(second=second):
                self.write('main.css','.go{'+first+';'+second+'}')
                data=self.inspect()
                self.assertFalse(data['edits'])
                self.assertEqual(data['metrics']['duplicates'],0)
        self.write('main.css','.go{COLOR:\tred; color:red\f}')
        self.assertEqual(self.inspect()['metrics']['candidates'],1)

    def test_token_resolution_requires_the_sheet_on_the_consuming_page(self):
        self.write('main.css','.go{color:var(--paint)}')
        self.write('theme.css',':root{--paint:red}')
        self.write('second.html','<link rel=stylesheet href="main.css"><link rel=stylesheet href="theme.css">')
        data=self.inspect(dict(id='two',file='site/second.html'))
        issue,=[f for f in data['findings'] if f['kind']=='undefined-token']
        self.assertEqual(issue['consumers'],['one'])
        self.assertEqual(data['tokens']['--paint']['consumers'],['one','two'])

    def test_strings_are_not_var_references_and_empty_fallback_is_review_only(self):
        self.write('main.css',""".go{font-family:'var(--lookalike)',sans-serif;
                   color:var(--paint, var(--spare, )); background:var(--bg, red)}""")
        data=self.inspect()
        self.assertEqual(set(data['tokens']),{'--paint','--spare','--bg'})
        kinds=[f['kind'] for f in data['findings']]
        self.assertNotIn('undefined-token',kinds)
        self.assertEqual(kinds.count('empty-fallback'),1)

    def test_conditional_imports_are_mapped_but_not_assumed_active(self):
        self.write('print.css','.go{color:red;color:red}')
        for link in ('"print.css" print', 'url( print.css ) layer(ink)', "url('print.css') supports(display:grid)"):
            with self.subTest(link=link):
                self.write('main.css','@import '+link+';')
                data=self.inspect()
                self.assertIn('site/print.css',data['pages']['one'])
                self.assertIn('site/main.css conditional stylesheet import',data['gaps'])
                self.assertFalse(data['edits'])
        self.write('main.css','@import url("print.css");')
        self.assertEqual(self.inspect()['metrics']['candidates'],1)

    def test_prefetch_cannot_authorize_removing_a_duplicate(self):
        self.write('main.css','.go{color:red;color:red}')
        self.write('one.html','<link href="main.css" rel="preload" as="style">')
        data=self.inspect()
        self.assertNotIn('site/main.css',data['pages']['one'])
        self.assertIn('orphaned-stylesheet',[f['kind'] for f in data['findings']])
        self.assertFalse(data['edits'])

    def test_css_import_requires_a_supported_stylesheet(self):
        self.write('bad.js','const x = 42;')
        self.write('main.css','@import "bad.js";.go{color:red;color:red}')
        data=self.inspect()
        self.assertTrue(data['gaps'])
        self.assertFalse(data['edits'])

    def test_ambiguous_and_inert_stylesheet_links_block_cleanup(self):
        self.write('main.css','.go{color:red;color:red}')
        self.write('bad.js','const marker=42')
        for attributes in ['href="main"', 'href="main.css" type="text/plain"',
                           'href="missing.css" href="main.css"', 'href="bad.js"']:
            with self.subTest(attributes=attributes):
                self.write('one.html','<link rel="stylesheet" '+attributes+'>')
                data=self.inspect()
                self.assertTrue(data['gaps'])
                self.assertFalse(data['edits'])
        self.write('one.html','<link rel="stylesheet" href="main.css?v=7" type="text/css">')
        self.assertEqual(self.inspect()['metrics']['candidates'],1)

    def test_ambiguous_root_relative_sheet_is_not_bound_to_the_first_source(self):
        self.write('main.css','.go{color:red;color:red}')
        self.write('one.html','<link rel="stylesheet" href="/main.css">')
        (self.root/'other').mkdir()
        (self.root/'other/main.css').write_text('.go{color:blue}')
        data=scan(self.root,['site','other'],[self.page])
        self.assertTrue(data['gaps'])
        self.assertFalse(data['edits'])

    def test_generated_and_module_detection_handles_file_name_case(self):
        for name in ('base.MIN.css','base.MODULE.CSS'):
            self.write(name,'.go{color:red;color:red}')
        self.write('one.html','<link rel="stylesheet" href="base.MIN.css"><link rel="stylesheet" href="base.MODULE.CSS">')
        data=self.inspect()
        self.assertEqual({s['ownership'] for s in data['sources'] if s['sheet']},{'generated','component-specific'})
        self.assertFalse(data['edits'])

    def test_runtime_mutations_need_rendered_coverage(self):
        self.write('main.css','.go{color:red;color:red}')
        for code in ['node.setAttribute("style",value)',"document.createElement('style')",
                     'document.styleSheets[0].deleteRule(0)']:
            with self.subTest(code=code):
                self.write('one.html','<link rel=stylesheet href="main.css"><script>'+code+'</script>')
                data=self.inspect()
                self.assertIn('site/one.html runtime styles need browser coverage',data['gaps'])
                self.assertFalse(data['edits'])

    def test_import_line_reports_the_directive_after_blank_lines(self):
        self.write('first.css','.go{color:red}')
        self.write('main.css','@import "first.css";\n\n  /* opening */\n @import "first.css";')
        issue,=[f for f in self.inspect()['findings'] if f['kind']=='duplicate-import']
        self.assertEqual(issue['line'],4)

    def test_stylesheet_paths_never_infer_an_extra_extension(self):
        self.write('main.css.css','.go{color:red;color:red}')
        data=self.inspect()
        self.assertTrue(data['gaps'])
        self.assertNotIn('site/main.css.css',data['pages']['one'])
        self.assertFalse(data['edits'])

    def test_compact_quoted_import_and_unterminated_script(self):
        self.write('main.css','@import"theme.css";.go{color:red;color:red}')
        self.write('theme.css',':root{--paint:red}')
        self.assertIn('site/theme.css',self.inspect()['pages']['one'])
        self.write('one.html','<link rel=stylesheet href="main.css"><script>node.style.color="green"')
        data=self.inspect()
        self.assertIn('site/one.html unterminated script tag',data['gaps'])
        self.assertFalse(data['edits'])
