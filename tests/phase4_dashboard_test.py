"""Verify dashboard startup and updates on disposable projects. No release or client tools."""
import json
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

import phase4_review_test as fixtures
import guided
import verify_state as vs
from verify_cli_test import Command


class Dashboard(unittest.TestCase):
    def start(self, **opts):
        self.flow = f = fixtures.CompletionTests()
        self.addCleanup(f.doCleanups)
        self.f = f.start(**opts)
        self.home = self.f.root / vs.PRIVATE
        self.file = self.home / "dashboard.html"
        return self.f

    def dashboard(self):
        page = self.file.read_text(encoding="utf8")
        data = json.loads((self.home / "dashboard-summary.v3.json").read_text(encoding="utf8"))
        self.assertEqual(json.loads(page.split('id="snapshot">')[1].split('</script>')[0]), data)
        return data

    def test_starts_at_handoff_without_setting_up_hooks_or_instruction_writes(self):
        f = self.start()
        self.assertTrue(self.file.is_file())
        self.assertIn("[Open design dashboard]("+vs.PRIVATE+"/dashboard.html)",self.flow.invite)
        for name in ("AGENTS.md","CLAUDE.md",".codex/hooks.json",".claude/settings.local.json"):
            self.assertFalse((f.root / name).exists())
        self.assertFalse((self.home/"config.json").exists())
        data = self.dashboard()
        self.assertEqual(data["all"]["eligible"],0)
        self.assertIsNone(data["phase4"]["coverage"])
        self.assertFalse(data["phase4"]["configured"])
        self.assertEqual(data["phase4"]["protection"]["status"], "Manual")
        self.assertIsNone(data["phase4"]["metrics"]["compliance"])
        self.assertIsNone(data["phase4"]["metrics"]["medianMs"])
        self.assertEqual(data["phase4"]["delivery"]["result"],"prepared")
        self.assertEqual(data["phase4"]["delivery"]["approvedChanges"],1)
        self.assertEqual((self.home/".gitignore").read_text().strip(),"*")
        raw=self.file.read_text(encoding="utf8")
        for private in (str(f.root), "Fictional owner",fixtures.URL,"observations.json"):
            self.assertNotIn(private,raw)

    def test_count_a_set_once_and_add_checks_without_repeating_delivery(self):
        f = self.start()
        self.flow.observe("mobile","pending")
        self.flow.observe("ownerReview","pending")
        self.flow.observe("customerSite","unchanged")
        self.flow.record()
        initial=self.dashboard()["phase4"]
        self.assertEqual(initial["sets"],1)
        self.assertEqual(initial["delivery"]["open"],2)
        self.assertTrue(initial["delivery"]["available"])
        self.assertTrue(initial["delivery"]["ownerPending"])
        for key in ("mobile","ownerReview"): self.flow.observe(key)
        self.flow.write("later.json",self.flow.proof)
        self.assertTrue(f.apply("release-checks",verification="later.json")["ready"])
        for turn in range(2):
            view=guided.refresh_dashboard(f.path)
            self.assertTrue(view["dashboard"]["available"])
            info=self.dashboard()["phase4"]
            self.assertEqual(info["sets"],1)
            self.assertEqual(info["delivery"]["open"],0)
            self.assertFalse(info["delivery"]["ownerPending"])
            self.assertEqual(info["delivery"]["result"],"verified")
            self.assertEqual(info["delivery"]["customer"],"unchanged")
            self.assertEqual(info["startedAt"],initial["startedAt"])
        self.assertEqual(sum(r["event"]["type"]=="release-report" for r in f.state()["journal"]),1)

    def test_v12_cannot_reuse_an_accepted_legacy_handoff_or_publish_a_forged_pass(self):
        import owner_workflow
        import verify_phase4
        f = self.start()
        previous = self.file.read_bytes()
        state = f.state()
        original = verify_phase4.identity(state)
        owner_workflow.initialize(state)
        state.update(phase=4, crossValidation={"status":"pending"})
        pending = verify_phase4.checkpoint(state)
        state.update(phase=5, crossValidation={"status":"passed"})
        self.assertNotEqual(verify_phase4.checkpoint(state), pending)
        self.assertNotEqual(verify_phase4.identity(state), original)
        self.assertFalse(verify_phase4.available(f.root, state)["available"])
        with self.assertRaisesRegex(ValueError, "Independent"):
            verify_phase4.delivery(f.root, state)
        with self.assertRaisesRegex(ValueError, "Independent"):
            verify_phase4.refresh(f.path, state, f.root)
        self.assertEqual(self.file.read_bytes(), previous)

    def test_tampered_verification_or_dashboard_cannot_retain_current_success(self):
        f=self.start()
        self.flow.record()
        self.file.write_bytes(self.file.read_bytes()+b"\nmodified")
        self.assertFalse(guided.status(f.path)["dashboard"]["available"])
        (f.root/"identity-passed-result.json").write_text("{}")
        self.assertFalse(guided.refresh_dashboard(f.path)["ready"])
        result=self.dashboard()["phase4"]["delivery"]
        self.assertEqual(result["result"],"unverified")
        self.assertIsNone(result["available"])
        self.assertIsNone(result["open"])

    def test_local_record_is_never_a_delivery(self):
        f=self.start()
        f.apply("release-report",path="result.pdf",outcome="simulated")
        self.assertEqual(self.dashboard()["phase4"]["delivery"]["result"],"simulated")
        self.assertFalse((f.root/"AGENTS.md").exists())
        with self.assertRaises(ValueError):
            self.flow.record()
        guided.steering(f.path,"stop","Pause")
        with self.assertRaises(ValueError):
            guided.refresh_dashboard(f.path)

    def test_real_verify_refresh_keeps_history_and_tracks_only_new_edits(self):
        f=self.start()
        command=Command()
        command.root=f.root
        source=Path(__file__).resolve().parents[1]/"examples"/"verify-v2"
        shutil.copytree(source,f.root,dirs_exist_ok=True)
        command.header=f.root/"site/header.css"
        command.original=command.header.read_text()
        command.setup()
        command.edit()
        command.call("run",code=2)
        data=self.dashboard()
        self.assertTrue(data["phase4"]["configured"])
        self.assertEqual(data["phase4"]["edits"],1)
        self.assertEqual(data["phase4"]["manual"],1)
        self.assertEqual(data["phase4"]["automatic"],0)
        self.assertGreater(data["phase4"]["unverified"],0)
        self.assertEqual(data["phase4"]["affected"],3)
        self.assertEqual(data["phase4"]["recorded"],1)
        self.assertEqual(data["phase4"]["coverage"],0)
        self.assertEqual(data["phase4"]["metrics"]["checked"],0)
        self.assertEqual(data["phase4"]["metrics"]["automaticCoverage"],0)
        # Setup created AGENTS.md after the handoff. Flag this change independently of manual mode.
        self.assertEqual(data["phase4"]["instructions"]["status"],"changed")
        self.assertEqual(data["phase4"]["protection"]["status"],"Attention required")
        self.assertEqual(data["all"]["eligible"],1)
        command.call("dashboard")
        self.assertEqual(self.dashboard()["phase4"]["edits"],1)

    def test_projection_outage_cannot_lose_decisions_or_cause_another_release(self):
        f=self.start()
        with patch("verify_dashboard.publish",side_effect=OSError):
            view=self.flow.record()
        self.assertTrue(view["ready"])
        self.assertFalse(view["dashboard"]["available"])
        self.assertTrue(guided.refresh_dashboard(f.path)["dashboard"]["available"])
        with self.assertRaises(ValueError):
            self.flow.record()
        self.assertEqual(f.state()["approvals"],self.flow.before)

    def test_tampered_or_unrelated_local_settings_are_never_reset(self):
        f=self.start()
        for name in ("config.json","phase4.json"):
            path=self.home/name
            before=path.read_bytes() if path.exists() else None
            path.write_bytes(b"{}")
            self.assertFalse(guided.refresh_dashboard(f.path)["dashboard"]["available"])
            self.assertEqual(path.read_bytes(),b"{}")
            if before is None: path.unlink()
            else: path.write_bytes(before)
        self.assertTrue(guided.refresh_dashboard(f.path)["dashboard"]["available"])

    def test_summary_excludes_partial_checks_unmeasured_latency_and_failed_rollbacks(self):
        from verify_phase4 import executive
        check=dict(status="Match", measured=True, reference="ref.png", current="now.png")
        one=dict(id="a", origin="Stop", checks=[check], affected=["a"], receipt=2400,
                 outcome="Verified",kind="one page")
        mismatch=dict(one,id="b",checks=[dict(check,status="Adjust")],receipt=9200,outcome="Needs adjustment")
        edits=[one,mismatch,dict(one,id="c",estimated=True,receipt=100),
               dict(one,id="d",origin="manual"),dict(one,id="e",affected=["a","b"],kind="shared"),
               dict(one,id="f",checks=[dict(check,reference=None)]),dict(one,id="g",outcome="Incomplete"),
               dict(one,id="h",origin=None),dict(one,id="i",scopeUnknown=True)]
        events=[dict(edit="a",credited=True,status="verified"),
                dict(edit="b",status="rolledBack",evidenceGap=False),
                dict(edit="c",status="rolledBack",evidenceGap=True),
                dict(edit="other",credited=True,status="verified")]
        data=dict(warnings=[],corrections=dict(status="Current",events=events))
        report=executive(edits,data)
        self.assertEqual(report["checked"],5)
        self.assertEqual(report["automaticCoverage"],44.4)
        self.assertEqual(report["medianMs"],5800)
        self.assertEqual(report["p95Ms"],9200)
        self.assertEqual(report["samples"],2)
        self.assertEqual(report["verifiedFixes"],1)
        self.assertEqual(report["rollbacks"],2)
        self.assertEqual(report["restored"],1)
        self.assertEqual(report["compliance"],80)
        data["warnings"]=["gap"]
        report=executive(edits,data)
        for key in ("coverage","automaticCoverage","compliance","medianMs","p95Ms"):
            self.assertIsNone(report[key])
        data["corrections"]["status"]="Unknown"
        self.assertIsNone(executive(edits,data)["verifiedFixes"])
