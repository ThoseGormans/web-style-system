"""Integration tests. The render callback here simulates the browser boundary."""
import json
from unittest.mock import patch
from verify_cli_test import Command,vs
import style_preserve_test
import style_authority as sa
import styles


class Authority(Command):
    def setUp(self):
        super().setUp()
        self.css=self.root/'site/style.css'
        self.css.write_text(':root{--accent:#123456;}th{color:var(--accent);font-size:16px;font-size:16px;}')
        for p in self.plan['pages']:
            (self.root/p['file']).write_text('<link rel="stylesheet" href="style.css"><table><tr><th>A</th></tr></table>')
        self.plan['styleAuthority']={'entry':'site/style.css'}
        (self.root/'plan.json').write_text(json.dumps(self.plan))
        self.setup('codex')
        self.initial=self.invoke('scan')
        self.assertFalse(self.initial['gaps'])
        self.invoke('bind','--owner','fixture','--reviewed',self.initial['review'])

    def invoke(self,*args):
        return styles.run(styles.parse([*args,'--project',str(self.root)]))

    def test_duplicates_and_important_invalidate_approval(self):
        for change in ['16px!important;','16px;font-size:16px;']:
            with self.subTest(change=change):
                original=self.css.read_text()
                self.css.write_text(original.replace('16px;',change,1))
                data=vs.load(self.home/self.invoke('scan')['inventory'])
                self.assertIn('authority-drift',[f['kind'] for f in data['findings']])
                self.css.write_text(original)

    def test_trace_and_drift(self):
        result=self.invoke('explain','--name=--accent')
        self.assertEqual(len(result['pages']),4)
        self.assertIn('th',result['selectors'])
        self.css.write_text(self.css.read_text().replace('16px','11px'))
        with self.assertRaises(ValueError):
            self.invoke('preview')
        with self.assertRaises(ValueError):
            self.invoke('bind','--owner','fixture','--reviewed',self.initial['review'])

    def simulated(self):
        test=style_preserve_test.Preservation()
        test.setUp()
        self.addCleanup(test.doCleanups)
        def render(root,plan,revision,standard,folder,overlay=None):
            keys=[p['id'] for p in plan['pages']]
            return dict(revision=revision,approval=standard,required=keys,**({'preview':vs.digest('test')} if overlay else {}),
                        captures=[dict(test.case,id=k,page='/'+k+'.html') for k in keys])
        return render

    def test_transaction_and_rebinding(self):
        frozen=(self.root/'style/approval.json').read_bytes()
        with patch.object(styles,'capture',self.simulated()):
            p=self.invoke('preview')
            self.assertEqual(p['scopes'],['consolidate'])
            result=self.invoke('apply','--scope','consolidate','--reviewed',p['review'],'--owner','fixture')
            self.assertTrue(result['passed'],result)
            self.assertEqual(self.css.read_text().count('font-size'),1)
            self.assertTrue(self.invoke('scan')['bound'])
            self.assertEqual(frozen,(self.root/'style/approval.json').read_bytes())
            self.assertEqual(len(list(self.home.glob('authority-*.json'))),1)

    def test_rollback(self):
        render=self.simulated()
        before=self.css.read_bytes()
        def broken(*args):
            bundle=render(*args)
            if self.css.read_bytes()!=before:
                bundle['captures'][0]['flows']={'submit':False}
            return bundle
        with patch.object(styles,'capture',broken):
            p=self.invoke('preview')
            result=self.invoke('apply','--scope','consolidate','--reviewed',p['review'],'--owner','fixture')
            self.assertEqual(result['status'],'rolledBack')
            self.assertTrue(result['restorationVerified'])
            self.assertEqual(before,self.css.read_bytes())

    def test_verify_real_cli_detects_a_new_override_without_browser(self):
        import style_health
        self.css.write_text(self.css.read_text()+'th{font-size:10px}')
        row=self.call('run','--full',code=2)
        audit=style_health.read(self.home)['current']
        self.assertIn('authority-drift',[f['kind'] for f in audit['findings']])
        self.assertFalse(audit['complete'])
        self.assertNotEqual(row['outcome'],'Verified for the recorded scope')

    def test_emulated_codex_event_rejects_false_success(self):
        import style_health
        self.css.write_text(self.css.read_text()+'th{font-size:10px}')
        self.hook('PostToolUse')
        self.assertEqual(self.hook('Stop',last_assistant_message='All verified')['decision'],'block')
        report=style_health.read(self.home)['current']
        self.assertIn('authority-drift',[f['kind'] for f in report['findings']])
        self.assertFalse(report['complete'])

    def test_authorized_recurrence_is_limited_to_one_exact_restoration(self):
        import verify
        before=self.css.read_bytes()
        config=vs.load(self.home/'config.json')
        def event(kind):
            return verify.perform(self.root,self.home,type('Args',(),dict(host='codex',action='hook'))(),
                                  dict(hook_event_name=kind,cwd=str(self.root),session_id='fixture',turn_id='42'))
        with patch.object(styles,'capture',self.simulated()):
            p=self.invoke('preview')
            self.invoke('apply','--scope','consolidate','--reviewed',p['review'],'--owner','fixture','--repeat-once')
            restored=self.css.read_bytes()
            self.assertNotEqual(before,restored)
            verify.run(self.root,self.home,config,'manual',full=True)
            self.css.write_bytes(before)
            event('PostToolUse')
            event('Stop')
            self.assertEqual(self.css.read_bytes(),restored)
            self.css.write_bytes(before)
            event('PostToolUse')
            event('Stop')
            self.assertEqual(self.css.read_bytes(),before)

    def test_swapped_declarations_are_not_silently_accepted(self):
        self.css.write_text(self.css.read_text().replace('color:var(--accent);font-size:16px;',
                                                        'font-size:16px;color:var(--accent);'))
        self.assertIn('Review changed declaration or stylesheet order',self.invoke('scan')['gaps'])

    def test_unexpected_page_does_not_receive_preview_credit(self):
        render=self.simulated()
        def wrong(*args):
            data=render(*args)
            data['captures'][0]['page']='other'
            return data
        with patch.object(styles,'capture',wrong),self.assertRaises(ValueError):
            self.invoke('preview')
