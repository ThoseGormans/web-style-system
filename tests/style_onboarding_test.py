"""Start before there is a plan. Keep token proposals separate from write permission."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch

import style_workflow_test as workflow
from verify_state_test import vs
import styles
import style_transaction as tx


class Discovery(unittest.TestCase):
    def setUp(self):
        self.root=Path(self.enterContext(TemporaryDirectory())).resolve()
        self.site=self.root/'app'
        self.site.mkdir()

    def discover(self):
        return styles.run(styles.parse(['discover','--project',str(self.root),'--source','app']))

    def test_new_project_never_creates_a_standard_or_hooks(self):
        result=self.discover()
        self.assertEqual(result['status'],'Proposed')
        self.assertEqual(result['proposedEntry'],'app/styles.css')
        self.assertEqual(result['metrics']['stylesheets'],0)
        self.assertEqual(list(self.root.rglob('*')),[self.site])

    def test_existing_app_suggests_entry_above_imported_tokens(self):
        for name in ('index','help'):
            (self.site/(name+'.html')).write_text('<link rel="stylesheet" href="main.css">')
        (self.site/'main.css').write_text('@import "theme.css"; .button{color:var(--brand)}')
        (self.site/'theme.css').write_text(':root{--brand:#123456}')
        result=self.discover()
        self.assertEqual(result['proposedEntry'],'app/main.css')
        self.assertEqual(len(result['pages']),2)
        self.assertEqual(result['metrics']['tokens'],1)
        self.assertFalse((self.root/'.local').exists())
        self.assertNotIn('review',result)
        self.assertNotIn('edits',result)
        self.assertEqual(result['sources'][0]['path'],'app/help.html')

    def test_unknown_and_competing_entries_have_no_automatic_choice(self):
        (self.site/'index.html').write_text('<link rel="stylesheet" href="a.css"><link rel="stylesheet" href="b.css">')
        for name in ('a','b'):
            (self.site/(name+'.css')).write_text('button{color:red}')
        result=self.discover()
        self.assertIsNone(result['proposedEntry'])
        self.assertEqual(result['choices'],['app/a.css','app/b.css'])
        (self.site/'app.ts').write_text('document.body.classList.add("blue")')
        self.assertTrue(self.discover()['gaps'])

    def test_unsupported_tree_does_not_look_new(self):
        (self.site/'screen.vue').write_text('<template><button>Go</button></template>')
        self.assertIsNone(self.discover()['proposedEntry'])
        with self.assertRaises(ValueError):
            styles.run(styles.parse(['discover','--project',str(self.root),'--source','../']))


class Token(workflow.fixtures.Command):
    invoke=workflow.Owner.invoke
    simulated=workflow.Owner.simulated
    info=workflow.Owner.info

    def setUp(self):
        super().setUp()
        self.css=self.root/'site/style.css'
        self.original_css=b'.primary{padding-left:18px;padding-right:18px}\r\n.cancel{padding-left:18px}'
        self.css.write_bytes(self.original_css)
        for p in self.plan['pages']:
            (self.root/p['file']).write_text('<link rel="stylesheet" href="style.css"><button class="primary">OK</button>')
        self.plan['styleAuthority']={'entry':'site/style.css'}
        (self.root/'plan.json').write_text(json.dumps(self.plan))
        self.setup('codex')
        initial=self.invoke('scan')
        self.invoke('bind','--owner','fixture','--reviewed',initial['review'])
        self.left,self.right=[d['id'] for d in self.info()['declarations'] if d['selector']=='.primary']
        self.args=['preview','--introduce=--primary-inset','--only',self.left,'--only',self.right]

    def test_new_token_is_exact_and_other_equal_values_are_preserved(self):
        approval=vs.file_hash(self.root/'style/approval.json')
        with patch.object(styles,'capture',self.simulated()):
            review=self.invoke(*self.args)
            self.assertEqual(review['scopes'],['consolidate','shared'])
            self.assertEqual(self.css.read_bytes(),self.original_css)
            self.assertEqual(len(review['edits']),3)
            self.assertEqual(review['counts']['selectors'],1)
            with self.assertRaises(ValueError):
                self.invoke('apply','--reviewed',review['review'],'--owner','fixture','--scope','shared')
            result=self.invoke('apply','--reviewed',review['review'],'--owner','fixture',
                               '--scope','shared','--scope','consolidate')
        self.assertTrue(result['passed'])
        self.assertEqual(self.css.read_bytes(),self.original_css.replace(b'18px',b'var(--primary-inset)',2)
                         +b'\r\n:root{--primary-inset:18px;}\r\n')
        self.assertEqual(vs.file_hash(self.root/'style/approval.json'),approval)
        data=self.info()
        self.assertEqual(len(data['tokens']['--primary-inset']['references']),2)
        self.assertEqual(styles.proposal(data,'--primary-inset','20px')[0]['before'],'18px')
        with self.assertRaises(ValueError):
            self.invoke(*self.args)

    def test_invalid_introduction_refused_before_capture(self):
        with patch.object(styles,'capture',side_effect=AssertionError):
            for opts in (['--introduce=--pad'],['--introduce=invalid','--only',self.left],
                         ['--introduce=--x','--only',self.left,'--only',self.left],
                         ['--introduce=--x','--only',self.left,'--value','20px'],
                         ['--introduce=--x','--only',self.left,'--reuse=--x']):
                with self.subTest(opts=opts),self.assertRaises(ValueError):
                    self.invoke('preview',*opts)
        self.assertEqual(self.css.read_bytes(),self.original_css)

    def test_unreviewed_insertion_is_never_allowed(self):
        for offset,after in ((1,'\n:root{--x:18px;}\n'),(len(self.original_css),'a{color:red}'),
                             (len(self.original_css),'\n:root{--x:18px;--y:18px;}\n')):
            edit=dict(id='proposal',path='site/style.css',kind='define-token',start=offset,end=offset,
                      before='',after=after)
            with self.subTest(offset=offset),self.assertRaises(ValueError):
                tx.prepare(self.root,self.home,[edit],'initial')

    def test_changed_preview_refuses_the_write(self):
        with patch.object(styles,'capture',self.simulated()):
            review=self.invoke(*self.args)
            comparison=review['comparison']
            (self.home/comparison['path']/comparison['artifacts'][0]['preview']).write_bytes(b'changed')
            with self.assertRaises(ValueError):
                self.invoke('apply','--reviewed',review['review'],'--owner','fixture',
                            '--scope','shared','--scope','consolidate')
        self.assertEqual(self.css.read_bytes(),self.original_css)

    def test_forged_local_scope_cannot_rewrite_shared_sheet(self):
        start=self.original_css.index(b'18px')
        edit=dict(id=self.left,path='site/style.css',kind='local-token',start=start,end=start+4,
                  before='18px',after='var(--unapproved)')
        with self.assertRaises(ValueError):
            tx.prepare(self.root,self.home,[edit],'initial')
