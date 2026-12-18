"""One explicit owner decision per scope. The test never delivers an application."""
import json
import unittest

import phase4_review_test as fixtures
import guided
import verify_state as vs


class Protection(unittest.TestCase):
    def setup(self, text=None, restrictions=None):
        self.flow=case=fixtures.CompletionTests()
        self.addCleanup(case.doCleanups)
        original=case.flow
        def prepare():
            f=original()
            if text:
                (f.root/"AGENTS.md").write_text(text)
            if restrictions:
                f.apply("checkpoint",handoffContext=dict(project="Demo",restrictions=restrictions),
                        completed=[], remaining=[])
            return f
        case.flow=prepare
        self.f=case.start()
        self.notes=self.f.root/"AGENTS.md"
        return self.f

    def summary(self):
        return json.loads((self.f.root/vs.PRIVATE/"dashboard-summary.v3.json").read_text())["phase4"]

    def test_new_permission_starts_protection_without_recording_a_release(self):
        f=self.setup("# Project\n\nDo not publish.\n")
        self.assertIn("reports",self.flow.invite)
        self.assertIn("emails",self.flow.permission["reply"])
        self.assertNotIn("design-protection:begin",self.notes.read_text())
        with self.assertRaises(ValueError):
            f.apply("start-phase4",reply="Yes",messageRef="unrelated")
        f.apply("start-phase4",**self.flow.permission)
        self.assertNotIn("releaseReport",f.state())
        self.assertEqual(guided.owner_message(f.path),"")
        self.assertEqual(self.summary()["instructions"]["status"],"installed")
        text=self.notes.read_text()
        self.assertIn("design-protection:begin",text)
        self.assertIn("brief.pdf",text)
        self.assertTrue(text.endswith("Do not publish.\n"))
        with self.assertRaises(ValueError):
            f.apply("start-phase4",**self.flow.permission)
        self.flow.write("checks.json",self.flow.proof)
        self.assertTrue(f.apply("release-report",path="result.pdf",outcome="delivered",verification="checks.json")["ready"])
        self.assertEqual(self.notes.read_text(),text)
        self.assertEqual(f.state()["approvals"],self.flow.before)

    def test_matching_handoff_alone_installs_on_recorded_delivery_not_on_restart(self):
        f=self.setup()
        self.flow.record()
        self.assertEqual(self.notes.read_text().count("design-protection:begin"),1)
        self.notes.write_text("Keep my edits.\n")
        guided.refresh_dashboard(f.path)
        self.assertEqual(self.summary()["instructions"]["status"],"changed")
        self.assertEqual(self.notes.read_text(),"Keep my edits.\n")
        self.assertEqual(self.summary()["sets"],1)

    def test_existing_style_requires_owner_review_and_matching_replacement(self):
        prior="# Project\n\nUse blue for all primary buttons.\nRetain release controls.\n"
        f=self.setup(prior)
        self.flow.record()
        self.assertEqual(self.notes.read_text(),prior)
        self.assertEqual(self.summary()["instructions"]["counts"]["pending"],1)
        preview=guided.instruction_review(f.path)
        self.assertIn("Use blue for all primary buttons.",preview["ownerReply"])
        self.assertIn("approved shared color",preview["ownerReply"])
        self.assertIn("AGENTS.md",preview["ownerReply"])
        decision=preview["rules"][0]["id"]
        consent=dict(reviewed=preview["digest"],messageRef="specific-reply",decisions={decision:"replace"})
        for reply in ("Maybe","Approve the release","No","Yes?","Approve and publish"):
            with self.subTest(reply=reply),self.assertRaises(ValueError):
                f.apply("protect",reply=reply,**consent)
        self.assertEqual(self.notes.read_text(),prior)
        f.apply("protect",reply="Yes",**consent)
        self.assertIn("Use the approved shared color",self.notes.read_text())
        self.assertNotIn("Use blue",self.notes.read_text())
        self.assertIn("Retain release controls.",self.notes.read_text())
        self.assertEqual(self.summary()["instructions"]["counts"]["replaced"],1)
        with self.assertRaises(ValueError):
            f.apply("protect",reply="Yes",**consent)
        self.assertEqual(f.state()["approvals"],self.flow.before)

    def test_new_conflicts_after_invitation_never_inherit_permission(self):
        self.setup()
        self.notes.write_text("Use green for primary buttons.")
        self.flow.record()
        self.assertEqual(self.summary()["instructions"]["status"],"changed")
        self.assertEqual(self.notes.read_text(),"Use green for primary buttons.")

    def test_no_or_defer_preserves_files_and_never_grants_release(self):
        for choice,reply in (("keep","No"),("defer","Decide later")):
            f=self.setup("Use red for buttons.\n")
            preview=guided.instruction_review(f.path)
            f.apply("protect",reply=reply,reviewed=preview["digest"],messageRef="owner-choice",
                    decisions={preview["rules"][0]["id"]:choice})
            self.assertEqual(self.notes.read_text(),"Use red for buttons.\n")
            self.assertEqual(self.summary()["instructions"]["status"],"held")
            self.assertNotIn("releaseReport",f.state())
            self.assertNotIn("phase4Grant",f.state())

    def test_stale_preview_mixed_rules_and_restricted_project(self):
        f=self.setup("Use red for buttons.\n")
        review=guided.instruction_review(f.path)
        self.notes.write_text("Use green for buttons.\n")
        with self.assertRaises(ValueError):
            f.apply("protect",reply="Yes",reviewed=review["digest"],messageRef="changed",
                    decisions={review["rules"][0]["id"]:"replace"})
        self.assertEqual(self.notes.read_text(),"Use green for buttons.\n")
        f=self.setup(restrictions=["Do not change project instructions."])
        with self.assertRaises(ValueError):
            guided.instruction_review(f.path)
        self.flow.record()
        self.assertFalse(self.notes.exists())
        self.assertEqual(self.summary()["instructions"]["status"],"restricted")

    def test_emergency_holds_instruction_writes(self):
        f=self.setup()
        self.flow.observe("customerSite","changed")
        self.assertFalse(self.flow.record()["ready"])
        self.assertFalse(self.notes.exists())
        self.assertEqual(self.summary()["delivery"]["result"],"alert")
        with self.assertRaises(ValueError):
            guided.instruction_review(f.path)

    def test_start_returns_a_single_combined_review_before_any_replacement(self):
        f=self.setup("Use blue for all primary buttons.\n")
        result=f.apply("start-phase4",**self.flow.permission)
        preview=result["instructionReview"]
        self.assertEqual(f.state()["revision"],result["revision"])
        self.assertIn("Use blue for all primary buttons.",preview["ownerReply"])
        self.assertNotIn("instructionReview",guided.status(f.path))
        self.assertNotIn("Use blue",json.dumps(self.summary()))
        self.assertEqual(self.notes.read_text(),"Use blue for all primary buttons.\n")
        f.apply("protect",reviewed=preview["digest"],reply="Yes",messageRef="separate-approval",
                decisions={preview["rules"][0]["id"]:"replace"})
        self.assertIn("Use the approved shared color",self.notes.read_text())
        self.flow.write("checks.json",self.flow.proof)
        self.assertTrue(f.apply("release-report",path="result.pdf",outcome="delivered",verification="checks.json")["ready"])

    def test_mixed_decisions_apply_only_to_selected_independent_files(self):
        f=self.setup("Use blue for buttons.\n")
        other=f.root/"CLAUDE.md"
        prior="Use 18px for headings.\n"
        other.write_text(prior)
        plan=guided.instruction_review(f.path)
        first,second=plan["rules"]
        event=dict(reviewed=plan["digest"],messageRef="mixed",
                   decisions={first["id"]:"replace",second["id"]:"keep"})
        with self.assertRaises(ValueError):
            f.apply("protect",reply="Yes",**event)
        f.apply("protect",reply="1 replace, 2 keep",**event)
        self.assertIn("Use the approved shared color",self.notes.read_text())
        self.assertEqual(other.read_text(),prior)
        self.assertEqual(self.summary()["instructions"]["counts"]["kept"],1)
        self.assertEqual(self.summary()["instructions"]["counts"]["replaced"],1)

    def test_explicit_no_before_start_blocks_all_instruction_writes(self):
        f=self.setup()
        plan=guided.instruction_review(f.path)
        f.apply("protect",reviewed=plan["digest"],reply="No",messageRef="no-instructions",decisions={})
        f.apply("start-phase4",**self.flow.permission)
        self.assertFalse(self.notes.exists())
        self.assertEqual(self.summary()["instructions"]["status"],"held")
        self.assertEqual(self.summary()["delivery"]["result"],"authorized")
        self.assertNotIn("releaseReport",f.state())

    def test_local_phase4_preparation_still_protects_design_without_qa_permission(self):
        self.flow=case=fixtures.CompletionTests()
        self.addCleanup(case.doCleanups)
        self.f=f=case.start(destination="Production")
        self.assertIn("preparation only",case.permission["reply"])
        self.assertIn("instructions",case.permission["reply"])
        view=f.apply("start-phase4",**case.permission)
        self.assertFalse(view["qa"]["eligible"])
        self.assertNotIn("phase4Grant",f.state())
        self.assertEqual(self.summary()["delivery"]["result"],"prepared")
        self.assertEqual(self.summary()["instructions"]["status"],"installed")
        self.assertTrue((f.root/"AGENTS.md").exists())
        self.assertEqual(guided.owner_message(f.path),"")
        with self.assertRaises(ValueError):
            f.apply("release-report",path="result.pdf",outcome="delivered")
        with self.assertRaises(ValueError):
            f.apply("start-phase4",reply=case.permission["reply"],messageRef="retry")
        self.assertFalse(f.apply("release-report",path="result.pdf",outcome="not authorized")["ready"])
