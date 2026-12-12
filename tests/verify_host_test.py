"""Completion regressions. Protocol inputs are synthetic unless noted in VALIDATION.md."""
import json
from unittest.mock import patch

from verify_cli_test import Command
from verify_state_test import vs
import verify
import verify_hooks as hooks


class CompletionTests(Command):
    def setUp(self):
        super().setUp()
        self.setup("codex")
        self.config=vs.load(self.home/"config.json")

    def stop(self,turn="1",message="All verified",active=False):
        return self.call("hook","--host","codex",event=dict(hook_event_name="Stop",cwd=str(self.root),
                         session_id="synthetic",turn_id=turn,last_assistant_message=message,stop_hook_active=active))

    def test_watcher_wins_race_with_stop_after_post_tool_use(self):
        self.edit()
        self.hook("PostToolUse")
        result=verify.run(self.root,self.home,self.config,"watch")
        self.assertEqual(result["outcome"],"Incomplete")
        self.assertEqual(self.stop().get("decision"),"block")
        self.assertEqual(self.stop(message="Incomplete. Supply the browser.",active=True),{})
        self.assertEqual(self.stop(turn="later",message="Edited notes."),{})
        self.assertEqual(len(list((self.home/"runs").iterdir())),1)

    def test_report_written_before_stop_does_not_erase_edit_obligation(self):
        self.edit()
        self.hook("PostToolUse")
        result=self.call("run",code=2)
        self.assertEqual(self.stop().get("decision"),"block")
        self.assertEqual(len(list((self.home/"runs").iterdir())),1)
        self.assertEqual(result["counts"]["Unverified"],3)
        self.assertEqual(self.call("dashboard")["automatic"],0)

    def test_continuation_with_new_turn_id_cannot_skip_completion_gate(self):
        self.edit()
        self.assertEqual(self.stop().get("decision"),"block")
        self.assertIs(self.stop("continuation",active=True).get("continue"),False)
        self.assertEqual(self.stop("next","Edited documentation."),{})

    def test_pending_exit_is_not_counted_as_a_completed_host_event(self):
        self.edit()
        self.hook("PostToolUse")
        status=self.call("doctor")
        self.assertTrue(status["pending"])
        self.assertFalse(status["completionObserved"])
        self.stop()
        self.assertTrue(self.call("doctor")["completionObserved"])
        self.assertNotIn("synthetic",json.dumps(vs.load(self.home/"state.json")))

    def test_duplicate_observations_preserve_multiple_dependency_chains(self):
        self.edit()
        self.hook("PostToolUse")
        page=self.root/"site/orders.html"
        page.write_text(page.read_text().replace("Maple","Acorn"))
        self.hook("PostToolUse")
        self.stop()
        ledger=vs.read_json(next((self.home/"runs").glob("*/page-verification.json")))
        self.assertCountEqual(ledger["impact"]["affected"]["orders"],
                              [["site/orders.html"],["site/orders.html","site/table.css","site/header.css"]])

    def test_pending_watcher_does_not_claim_manual_review_as_automatic(self):
        self.edit()
        self.hook("PostToolUse")
        self.call("run",code=2)
        self.assertEqual(self.call("dashboard")["automatic"],0)


    def test_other_session_cannot_consume_the_watcher_result(self):
        self.edit()
        self.hook("PostToolUse")
        verify.run(self.root,self.home,self.config,"watch")
        self.assertEqual(self.call("hook","--host","codex",event=dict(
            hook_event_name="Stop",cwd=str(self.root),session_id="unrelated",turn_id="2",
            last_assistant_message="Updated notes.")),{})
        self.assertEqual(self.stop().get("decision"),"block")

    def test_unconfirmed_installation_exposes_an_explicit_host_check(self):
        info=self.call("self-test")
        self.assertEqual(info["adapterScope"],"configuration only")
        self.assertEqual(info["hostCheck"]["status"],"not checked")
        self.assertEqual(info["liveEnforcement"],"unverified")

    def test_untrusted_missing_disabled_and_foreign_hooks_do_not_count(self):
        path=str(self.root/".codex/hooks.json")
        rows=[dict(sourcePath=path,eventName=event,enabled=True,handlerType="command",
                   command=self.config["hook"],trustStatus="trusted",source="project")
              for event in ("stop","interrupt","postToolUse")]
        def check(items):
            result={"data":[dict(cwd=str(self.root),hooks=items,errors=[],warnings=[])]}
            return hooks.host_status(self.root,self.config,result)
        self.assertEqual(check(rows)["status"],"loaded")
        for changed in [{"sourcePath":path+"-other"},{"enabled":False},{"trustStatus":"untrusted"},
                        {"trustStatus":"modified"},{"command":"unrelated"},{"async":True},
                        {"source":"user"},{"matcher":"Bash"}]:
            summary=check([{**rows[0],**changed},*rows[1:]])
            self.assertNotEqual(summary["status"],"loaded")
            self.assertNotIn(self.config["hook"],json.dumps(summary))
        self.assertEqual(check([])["status"],"not loaded")

    def test_probe_failure_falls_back_without_trusting_project(self):
        with patch.object(hooks,"codex_probe",return_value={"status":"unavailable"}):
            from argparse import Namespace
            info=verify.perform(self.root,self.home,Namespace(action="self-test",probe_codex=True),{})
        self.assertEqual(info["adapter"],"manual")
        self.assertEqual(info["trigger"],"manual")
        self.assertIn("run --project",info["manualCommand"])
        self.assertEqual(info["liveEnforcement"],"unverified")


    def probe(self,host="loaded"):
        from argparse import Namespace
        with patch.object(hooks,"codex_probe",return_value={"status":host}):
            return verify.perform(self.root,self.home,Namespace(action="self-test",probe_codex=True),{})

    def test_confirmed_trust_never_claims_delivery_or_asks_to_check_trust_again(self):
        info=self.probe()
        self.assertEqual(info["trigger"],"trusted, execution unconfirmed")
        self.assertNotIn("trust",info["nextAction"].lower())
        self.assertIn("driver",info["nextAction"].lower())
        self.assertFalse(info["completionObserved"])
        self.assertEqual(info["liveEnforcement"],"unverified")

    def test_explicit_opt_out_wins_over_loaded_or_missing_hooks(self):
        import subprocess
        from verify_state_test import SCRIPTS
        subprocess.run(["node",str(SCRIPTS/"project-verify.mjs"),"disable","--project",str(self.root),
                        "--file","AGENTS.md"],capture_output=True,check=True)
        for state in ["loaded","not loaded"]:
            info=self.probe(state)
            self.assertEqual(info["trigger"],"manual")
            self.assertIn("off",info["nextAction"].lower())
            self.assertNotIn("watcher",info["nextAction"].lower())

    def test_diagnostic_shows_edit_and_result_origins_separately(self):
        self.edit()
        self.hook("PostToolUse")
        self.stop()
        first=self.call("doctor")
        self.assertEqual(first["lastResult"]["observedBy"],"PostToolUse")
        self.assertEqual(first["lastResult"]["trigger"],"Stop")
        self.assertTrue(first["completionObserved"])
        self.assertEqual(self.probe()["liveEnforcement"],"unverified")
        self.header.write_text(self.original)
        self.hook("PostToolUse")
        self.call("run",code=2)
        self.stop()
        manual=self.call("doctor")
        self.assertEqual(manual["lastResult"]["observedBy"],"PostToolUse")
        self.assertEqual(manual["lastResult"]["trigger"],"manual")
        self.assertTrue(manual["completionObserved"])
        self.assertFalse(manual["pending"])

    def test_loaded_project_does_not_hide_a_pending_source_change(self):
        self.edit()
        info=self.probe()
        self.assertTrue(info["pending"])
        self.assertIn("Recheck",info["nextAction"])
        self.assertEqual(info["trigger"],"trusted, execution unconfirmed")


    def trial_probe(self,reply,extra=False,trust="trusted",check_session=True):
        from unittest.mock import MagicMock
        from io import BytesIO
        from pathlib import Path
        import sys
        items=[dict(sourcePath=str(self.root/".codex/hooks.json"),eventName=event,enabled=True,
                    handlerType="command",command=self.config["hook"],trustStatus=trust,source="project")
               for event in ("stop","interrupt","postToolUse")]
        if extra:
            items.append(dict(eventName="sessionStart",command="unrelated"))
        listing=dict(data=[dict(cwd=str(self.root),hooks=items,errors=[])])
        proc=MagicMock()
        proc.__enter__.return_value=proc
        proc.stdout=BytesIO(b"".join((json.dumps(obj)+"\n").encode() for obj in [
            dict(id=1,result={}),dict(id=2,result=listing),dict(id=3,**reply)]))
        with patch.object(hooks.shutil,"which",return_value=str(Path(sys.executable))), \
             patch.object(hooks.subprocess,"Popen",return_value=proc):
            options={"check_session":True} if check_session else {}
            info=hooks.codex_probe(self.root,self.config,**options)
        sent=[json.loads(c.args[0]) for c in proc.stdin.write.call_args_list]
        self.assertNotIn("turn/start",[item["method"] for item in sent])
        return info,sent

    def test_default_probe_starts_no_session(self):
        info,sent=self.trial_probe({},check_session=False)
        self.assertEqual(info["status"],"loaded")
        self.assertEqual([item["method"] for item in sent],["initialize","initialized","hooks/list"])

    def test_trial_only_starts_an_empty_sandbox_for_exactly_three_trusted_hooks(self):
        reply=dict(result={"thread":{"id":"temporary"}})
        info,sent=self.trial_probe(reply)
        self.assertEqual(info["session"],"started")
        self.assertEqual(sent[-1]["method"],"thread/start")
        self.assertEqual(sent[-1]["params"],dict(cwd=str(self.root),ephemeral=True,sandbox="workspace-write"))
        for opts in [dict(extra=True),dict(trust="untrusted")]:
            info,sent=self.trial_probe(reply,**opts)
            self.assertEqual(sent[-1]["method"],"hooks/list")
            self.assertNotEqual(info.get("session"),"started")

    def test_trial_separates_sandbox_failure_from_trust_and_redacts_details(self):
        for reply,state in [({"error":{"message":"fs sandbox helper failed: NETLINK_ROUTE private details"}},
                             "sandbox unavailable"),({"error":{"message":"private details"}},"unavailable"),
                            ({"result":{}},"unavailable")]:
            info,_=self.trial_probe(reply)
            self.assertEqual(info["status"],"loaded")
            self.assertEqual(info["session"],state)
            self.assertNotIn("private details",json.dumps(info))
