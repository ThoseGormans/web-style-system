"""Exercise the packaged CLI against isolated application copies."""
import json
import subprocess
import sys
from verify_state_test import Fixture, SCRIPTS, vs


class Command(Fixture):
    def call(self,*args,code=0,event=None):
        result=subprocess.run([sys.executable,'-B',str(SCRIPTS/'verify.py'),*args,'--project',str(self.root)],
                              input=json.dumps(event) if event else '',text=True,capture_output=True)
        self.assertEqual(result.returncode,code,result.stderr+result.stdout)
        return json.loads(result.stdout)

    def setup(self,host="manual"):
        self.home=self.root/vs.PRIVATE
        return self.call("setup","--plan","plan.json","--host",host)

    def hook(self,name,**kwargs):
        return self.call('hook','--host','codex',event=dict(hook_event_name=name,cwd=str(self.root),
                          session_id='synthetic',turn_id='1',**kwargs))


class SetupTests(Command):
    def test_preserve_other_hooks_and_instructions(self):
        other={"hooks":{"Stop":[{"hooks":[{"type":"command","command":"existing-tool"}]}]}}
        hooks=self.root/'.codex/hooks.json'
        hooks.parent.mkdir()
        hooks.write_text(json.dumps(other))
        notes=self.root/'AGENTS.md'
        notes.write_text('Keep this project rule.\n')
        status=self.setup('codex')
        self.assertEqual(status['preference'],'enabled')
        self.assertIn("unconfirmed",status['trigger'])
        self.assertTrue(status['manualCommand'])
        self.assertEqual(self.call('self-test')['adapter'],'ready')
        self.setup('codex')
        self.assertEqual(len(vs.read_json(hooks)['hooks']['Stop']),2)
        self.call('remove')
        self.assertEqual(vs.read_json(hooks),other)
        self.assertEqual(notes.read_text(),'Keep this project rule.\n')

    def test_opt_out_survives_and_no_settings_overwrite(self):
        marker='<!-- web-style-system:verify-after-edits:off -->'
        note=self.root/'CLAUDE.md'
        note.write_text(marker)
        self.assertEqual(self.setup('claude')['preference'],'disabled')
        self.edit()
        result=self.call('hook','--host','claude',event=dict(hook_event_name='Stop',cwd=str(self.root)))
        self.assertEqual(result,{})
        self.assertFalse(list((self.home/'runs').glob('*')))
        self.call('remove')
        self.assertEqual(note.read_text(),marker)

    def test_tampered_setup_or_plan_and_untrusted_directory(self):
        self.setup('codex')
        with self.assertRaises(ValueError):
            vs.local(self.root,'../escape')
        self.assertEqual(self.call('hook','--host','codex',event=dict(hook_event_name='Stop',cwd=str(self.root.parent)))['decision'],'block')
        (self.root/'.codex/hooks.json').write_text('{}')
        self.assertEqual(self.call('doctor')['trigger'],'manual')
        (self.root/'plan.json').write_text('{}')
        self.assertIn("plan",self.call("run",code=3)["error"].lower())


    def test_lost_state_refusal_leaves_existing_hooks_and_approval_intact(self):
        self.setup('codex')
        hook=self.root/'.codex/hooks.json'
        files=[hook,self.root/'AGENTS.md',self.root/'style/approval.json',self.root/'style/standard.css']
        expected=[p.read_bytes() for p in files]
        (self.home/'config.json').rename(self.home/'backup.json')
        response=self.call('setup','--plan','plan.json','--host','codex',code=3)
        self.assertIn('previous Verify hook',response['error'])
        self.assertTrue(hook.is_file())
        self.assertEqual([p.read_bytes() for p in files],expected)
        self.assertFalse((self.home/'config.json').exists())

    def test_config_write_failure_rolls_back_only_our_changes(self):
        from unittest.mock import patch
        from argparse import Namespace
        import verify_hooks as hooks
        home=vs.storage(self.root)
        path=self.root/'.codex/hooks.json'
        path.parent.mkdir()
        original=b'{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"local-tool"}]}]}}\r\n'
        path.write_bytes(original)
        note=self.root/'AGENTS.md'
        args=Namespace(host="codex",file=None,plan="plan.json",driver=None,origin=None)
        for saved in (None,b'',b'Owner notes\r\n'):
            if saved is not None:
                note.write_bytes(saved)
            with patch.object(hooks,"save",side_effect=OSError("write failed")):
                with self.assertRaises(OSError):
                    hooks.setup(self.root,home,args)
            self.assertEqual(path.read_bytes(),original)
            self.assertEqual(note.read_bytes() if note.exists() else None,saved)
            self.assertFalse((home/'config.json').exists())

    def test_failed_setup_preserves_concurrent_owner_edits(self):
        from unittest.mock import patch
        from argparse import Namespace
        import verify_hooks as hooks
        home=vs.storage(self.root)
        path=self.root/'.codex/hooks.json'
        note=self.root/'AGENTS.md'
        def fail(*_):
            path.write_bytes(b'{"hooks":{}}\n')
            note.write_text("Updated independently.")
            raise OSError("write failed")
        args=Namespace(host="codex",file=None,plan="plan.json",driver=None,origin=None)
        with patch.object(hooks,"save",side_effect=fail):
            with self.assertRaises(OSError):
                hooks.setup(self.root,home,args)
        self.assertEqual(note.read_text(),"Updated independently.")
        self.assertTrue(path.exists())
        self.assertEqual(path.read_bytes(),b'{"hooks":{}}\n')

    def test_malformed_hook_file_is_preserved(self):
        folder=self.root/'.codex'
        folder.mkdir()
        hooks=folder/'hooks.json'
        hooks.write_text('{')
        self.call('setup','--plan','plan.json','--host','codex',code=3)
        self.assertEqual(hooks.read_text(),'{')
        self.assertFalse((self.root/'AGENTS.md').exists())

    def test_repeated_events_stop_and_missed_event(self):
        self.setup('codex')
        self.edit()
        self.assertEqual(self.hook('PostToolUse'),{})
        self.assertEqual(self.hook('PostToolUse'),{})
        self.assertEqual(len(list((self.home/'edits').glob('*.json'))),1)
        response=self.hook('Stop',last_assistant_message='All verified')
        self.assertEqual(response['decision'],'block')
        self.assertIn('Incomplete',response['reason'])
        self.assertEqual(self.hook('Stop',last_assistant_message='Incomplete. Browser needed.',stop_hook_active=True),{})
        self.assertEqual(len(list((self.home/'runs').glob('*'))),1)
        self.restore_header()
        self.assertEqual(self.hook('Stop',last_assistant_message='Success')['decision'],'block')
        self.assertEqual(len(list((self.home/'runs').glob('*'))),2)
        self.assertEqual(self.hook('Stop',last_assistant_message='Success',stop_hook_active=True)['continue'],False)
        self.assertEqual(self.call('doctor')['pending'],False)
        self.edit()
        self.assertTrue(self.call('doctor')['pending'])
        self.assertEqual(self.hook('Interrupt'),{})
        self.assertTrue(self.call('doctor')['pending'])

    def test_manual_missing_browser_and_corrupt_state(self):
        self.setup()
        self.edit()
        result=self.call('run',code=2)
        self.assertEqual(result['outcome'],'Incomplete')
        self.assertEqual(set(result['affected']),{'orders','returns','shipments'})
        ledger=vs.read_json(self.home/result['ledger'])
        self.assertEqual(len(ledger['checks']),3)
        self.assertEqual(self.header.read_text(),self.original.replace('16px','14px'))
        (self.home/'state.json').write_text('broken')
        result=self.call('run',code=2)
        self.assertEqual(len(result['affected']),4)
        self.assertTrue((self.home/'runs'/ledger['runId']).exists())


class Reliability(Command):
    def test_missed_run_then_recovery_and_corrupt_receipt(self):
        self.setup()
        self.edit()
        missed=self.call("dashboard")
        self.assertEqual((missed["eligible"],missed["missed"]),(1,1))
        outcome=self.call("run",code=2)
        self.assertEqual(self.call("dashboard")["missed"],0)
        report=self.home/outcome["ledger"]
        self.assertTrue(report.with_name("PAGE-VERIFICATION.pdf").is_file())
        self.assertIn("site/header.css",report.with_name("PAGE-VERIFICATION.md").read_text())
        self.assertIn("14px",report.read_text())
        file=next((self.home/'results').glob('*.json'))
        file.write_text('{}')
        self.assertEqual(self.call('dashboard')["missed"],1)
        self.assertTrue(self.call('doctor')['pending'])

    def test_unrelated_turn_and_damaged_control(self):
        self.setup('codex')
        self.edit()
        self.hook('Stop')
        (self.root/'notes.md').write_text("new text")
        self.assertEqual(self.call("hook","--host","codex",event=dict(hook_event_name="Stop",
            cwd=str(self.root),session_id="synthetic",turn_id="2",last_assistant_message="Updated notes.")),{})
        self.assertFalse(self.call('run',code=2).get("reused"))
        self.assertEqual(len(list((self.home/'runs').iterdir())),2)

    def test_unknown_gap_not_lost_in_post_tool_use(self):
        self.setup('codex')
        (self.root/'site/not-classified.ts').write_text('const i=42;')
        self.hook('PostToolUse')
        self.edit()
        self.hook('PostToolUse')
        self.hook('Stop')
        ledger=vs.read_json(next((self.home/'runs').glob('*/page-verification.json')))
        self.assertIn('site/not-classified.ts',ledger['impact']['gaps'])

    def test_staged_and_worktree_differ(self):
        subprocess.run(['git','init','-q'],cwd=self.root,check=True)
        self.setup()
        self.edit()
        subprocess.run(['git','add','site/header.css'],cwd=self.root,check=True)
        self.restore_header()
        out=self.call('run',code=2)
        self.assertTrue(any('index' in s for s in vs.read_json(self.home/out['ledger'])['summary']['coverageGaps']))

    def test_missing_driver_failed_probe_and_disabled_hooks(self):
        self.setup('codex')
        settings=self.root/'.codex/hooks.json'
        settings.write_text(json.dumps({**vs.read_json(settings),'disableAllHooks':True}))
        result=self.call('self-test')
        self.assertEqual(result['adapter'],'manual')
        self.assertEqual(result['browser'],'unavailable')
        self.assertEqual(result['liveEnforcement'],'unverified')

    def test_new_evidence_before_reuse_then_invalidation(self):
        from unittest.mock import patch
        import verify
        from verify_capture_test import image,mock_capture
        ref=self.root/'style/approved.png'
        ref.write_bytes(image(color='navy'))
        path=self.root/'style/approval.json'
        approved=vs.read_json(path)
        approved["references"]={"TABLE-01":[dict(context=vs.context(self.plan,p),
            image=dict(path="style/approved.png",sha256=vs.file_hash(ref))) for p in self.plan["pages"][:3]]}
        path.write_text(json.dumps(approved))
        self.setup()
        config=vs.load(self.home/"config.json")
        def run():
            return verify.run(self.root,self.home,config,'manual')
        def mock(settings,ctx,revision,rules):
            return mock_capture(ctx,revision,size)
        with patch.object(verify.browser,'capture',side_effect=mock) as renderer:
            self.edit()
            size="14px"
            change=run()
            self.assertEqual(change['outcome'],'Needs adjustment')
            self.assertIn('14px',self.header.read_text())
            files=(self.home/change['ledger']).parent
            self.assertTrue((files/'AI-FIX-PROMPT.md').exists())
            markup=(self.home/'dashboard.html').read_text()
            self.assertIn('<img width="280" loading="lazy"',markup)
            self.assertEqual(markup.count('aspect-ratio:auto 390 / 844'),6)
            self.assertTrue((files/'PAGE-VERIFICATION.pdf').exists())
            self.restore_header()
            size="16px"
            passed=run()
            self.assertEqual(passed['outcome'],verify.PASS)
            again=run()
            self.assertEqual(again['reusedChecks'],3)
            self.assertEqual(renderer.call_count,6)
            folder=(self.home/passed["ledger"]).parent
            self.assertTrue((folder/'orders-before.png').exists())
            self.assertTrue((folder/'PAGE-VERIFICATION.pdf').is_file())
            (folder/'orders-before.png').write_bytes(b'changed')
            self.assertTrue(self.call('doctor')['pending'])
            self.assertNotEqual(run()['runId'],passed['runId'])
            ref.write_bytes(image(color='red'))
            self.assertEqual(run()['outcome'],'Incomplete')


    def test_watcher_and_diagnostic(self):
        self.setup()
        proc=subprocess.Popen([sys.executable,'-B',str(SCRIPTS/'verify.py'),'watch','--project',str(self.root)],
                              stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                def wait_line():
                    try:
                        return json.loads(executor.submit(proc.stdout.readline).result(timeout=12))
                    except Exception:
                        proc.terminate()
                        raise
                self.assertTrue(wait_line()["watching"])
                self.assertEqual(self.call('doctor')['watcher'],'active')
                self.edit()
                review=wait_line()
                self.assertEqual(review['trigger'],'watch')
                self.assertEqual(review['counts']['Unverified'],3)
                self.assertEqual(self.call('dashboard')['automatic'],1)
                self.call('remove')
                self.assertEqual(proc.wait(timeout=4),0)
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.communicate(timeout=3)

    def test_reject_claim_after_incomplete_prefix_and_respect_interrupt(self):
        self.setup('codex')
        self.edit()
        self.hook('PostToolUse')
        self.hook('Interrupt')
        self.assertEqual(self.hook('Stop'),{})
        self.assertFalse(list((self.home/'runs').iterdir()))
        result=self.call('hook','--host','codex',event=dict(hook_event_name='Stop',cwd=str(self.root),
            session_id='synthetic',turn_id='2',last_assistant_message='Incomplete. Verified for the recorded scope.'))
        self.assertEqual(result['decision'],'block')

    def test_tampered_generated_evidence_invalidates_cached_review(self):
        self.setup()
        self.edit()
        result=self.call('run',code=2)
        ledger=self.home/result['ledger']
        ledger.with_name('PAGE-VERIFICATION.md').write_text('Verified')
        self.assertTrue(self.call('doctor')['pending'])


    def test_offline_report_fits_and_groups_review_details(self):
        from pypdf import PdfReader
        self.setup()
        self.edit()
        result=self.call('run',code=2)
        ledger=self.home/result['ledger']
        doc=PdfReader(str(ledger.with_name('PAGE-VERIFICATION.pdf')))
        self.assertEqual(len(doc.pages),1)
        text=doc.pages[0].extract_text()
        for phrase in ["orders","returns","shipments","16px","14px","Review record","Incomplete"]:
            self.assertIn(phrase,text)

    def test_disabled_missing_hook_and_unchanged_setup_safety(self):
        self.setup('codex')
        self.edit()
        subprocess.run(["node",str(SCRIPTS/'project-verify.mjs'),'disable','--project',str(self.root),
                        '--file','AGENTS.md'],capture_output=True,check=True)
        (self.root/'.codex/hooks.json').write_text('{}')
        self.assertEqual(self.hook('Stop'),{})
        self.assertEqual(self.call('doctor')['preference'],'disabled')

    def test_no_implicit_approval_or_hidden_state_from_checkpoint(self):
        self.setup()
        self.edit()
        (self.root/'style/approval.json').unlink()
        result=self.call("run",code=2)
        self.assertEqual(result['counts']['Match'],0)
        self.assertIn('approval',self.call('doctor')['issue'].lower())
        self.assertIn("Incomplete",(self.home/'dashboard.html').read_text())

