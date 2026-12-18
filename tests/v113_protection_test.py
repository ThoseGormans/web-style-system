"""Run real local watchers and synthetic protocol events in disposable applications."""
import concurrent.futures
import json
import subprocess
import sys
from verify_cli_test import Command
from verify_state_test import SCRIPTS, vs


class Protection(Command):
    def state(self):
        return self.call("doctor")["protection"]

    def test_setup_host_pair_unmeasured_results_and_permission(self):
        self.assertEqual(self.state()["status"],"Manual")
        self.assertEqual(self.setup("codex")["protection"]["status"],"Configured")
        self.edit()
        self.hook("PostToolUse")
        self.assertEqual(self.state()["status"],"Attention required")
        self.hook("Stop")
        result=self.state()
        self.assertEqual(result["status"],"Attention required")
        self.assertTrue(result["observed"])
        self.assertEqual(result["source"],"Codex")
        self.assertFalse(result["complete"])
        self.assertNotIn("synthetic",json.dumps(result))
        self.assertFalse(self.setup("codex")["protection"]["observed"])
        self.call("run","--full",code=2)
        self.assertFalse(self.state()["observed"])
        (self.root/".codex/hooks.json").write_text("{}")
        self.assertEqual(self.state()["status"],"Attention required")
        self.call("remove")
        (self.root/"AGENTS.md").write_text("<!-- web-style-system:verify-after-edits:off -->")
        self.assertEqual(self.setup("codex")["protection"]["status"],"Disabled")

    def test_other_session_and_changed_installation_are_unproven(self):
        self.setup("claude")
        self.edit()
        def event(kind,session):
            self.call("hook","--host","claude",event=dict(cwd=str(self.root),
                      hook_event_name=kind,session_id=session))
        event("PostToolUse","first")
        event("Stop","second")
        self.assertFalse(self.state()["observed"])
        self.restore_header()
        event("PostToolUse","second")
        event("Stop","second")
        self.assertTrue(self.state()["observed"])
        event("PostToolUse","third")
        self.assertFalse(self.state()["observed"])
        path=self.home/"config.json"
        vs.save(path,dict(vs.load(path),installation="obsolete"))
        self.assertEqual(self.state()["status"],"Attention required")

    def test_restart_requires_a_new_watcher_receipt(self):
        self.setup()
        for change in (self.edit,self.restore_header):
            proc=subprocess.Popen([sys.executable,"-B",str(SCRIPTS/"verify.py"),"watch","--project",str(self.root)],
                                  stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            try:
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                    def line():
                        try:
                            return json.loads(executor.submit(proc.stdout.readline).result(timeout=12))
                        except Exception:
                            proc.terminate()
                            raise
                    self.assertTrue(line()["watching"])
                    self.assertEqual(self.state()["status"],"Configured")
                    self.assertFalse(self.state()["observed"])
                    change()
                    self.assertEqual(line()["trigger"],"watch")
                    result=self.state()
                    self.assertEqual(result["source"],"Watcher")
                    self.assertTrue(result["observed"])
                    self.assertEqual(result["status"],"Attention required")
                    self.assertFalse(result["complete"])
            finally:
                proc.terminate()
                proc.communicate(timeout=3)
            self.assertEqual(self.state()["status"],"Manual")
        self.assertEqual(len(list((self.home/"results").glob("*.json"))),2)

    def test_evidence_requires_the_current_session_revision_installation_and_real_measurements(self):
        import verify_protection as guard
        self.setup("codex")
        config=vs.load(self.home/"config.json")
        config["driver"]="local"
        self.edit()
        self.hook("PostToolUse")
        self.hook("Stop")
        info=self.call("doctor")
        ledger=self.home/info["lastResult"]["ledger"]
        run=vs.read_json(ledger)
        # Pure classification fixture. This does not run a browser.
        run.update(fictional=False)
        run["summary"].update(outcome="Verified for the recorded scope",coverageGaps=[],
                              counts=dict(Match=3,Adjust=0,Unverified=0))
        for page in run["pages"]:
            page.update(images=["test.png"],engineVersion="fixture")
        for check in run["checks"]:
            check.update(outcome="Match")
        def evaluate():
            return guard.classify(self.home,config,info,run)["status"]
        self.assertEqual(evaluate(),"Active")
        run["summary"]["coverageGaps"]=["missing approval"]
        self.assertEqual(evaluate(),"Attention required")
        run["summary"]["coverageGaps"]=[]
        run["fictional"]=True
        self.assertEqual(evaluate(),"Configured")
        run["fictional"]=False
        info["pending"]=True
        self.assertEqual(evaluate(),"Attention required")
        info["pending"]=False
        info["hostCheck"]={"status":"not loaded"}
        self.assertEqual(evaluate(),"Attention required")
        info.pop("hostCheck")
        vs.atomic(ledger,b"{}")
        self.assertEqual(self.state()["status"],"Attention required")
