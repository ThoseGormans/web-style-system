"""Start, resume and finish a private review with synthetic receipts. No delivery."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import guided_test as fixtures
import phase2_review_test as audit
import phase4_review_test as delivery
import guided


class GuidedFlow(unittest.TestCase):
    def begin(self, new=True):
        f = fixtures.GuidedTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        if new:
            f.path = f.root / "private" / "run.json"
            fixtures.historical_checkpoint(f.path, f.root, "Fictional owner", simple=True)
            guided.start(f.path, f.root, "Fictional owner")
        self.f = f
        return f

    def check(self, phase, action, count=0):
        f = self.f
        files = {p:p.read_bytes() for p in f.root.rglob("*") if p.is_file()}
        view = guided.next_step(f.path)
        self.assertEqual((view["phase"],view["action"],view["openDecisions"]), (phase, action, count), view)
        self.assertEqual(view["revision"], f.state()["revision"])
        self.assertEqual(view["step"], guided.summary(f.state())["step"])
        self.assertTrue(view["nextAction"])
        self.assertNotRegex(json.dumps(view), r"Fictional owner|sha256|\.pdf|\.png|approval[s]?\x22:|~~~")
        self.assertEqual(files, {p:p.read_bytes() for p in f.root.rglob("*") if p.is_file()})
        return view

    def test_cli_start_creates_once_and_respects_owner_project_and_stop(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / "private" / "state.json"
            def run(action, *args):
                return json.loads(subprocess.check_output([sys.executable, "-B", guided.__file__, action, path, *args]))
            args = ("--root", root, "--owner", "Example owner")
            first = run("start", *args)
            self.assertEqual((first["phase"], first["revision"], first["action"]), (1, 0, "prepare"))
            self.assertEqual(run("next"), first)
            original = path.read_bytes()
            self.assertEqual(run("start", *args), first)
            for project,owner in [(root,"Other owner"), (path.parent,"Example owner")]:
                with self.assertRaises(ValueError):
                    guided.start(path, project, owner)
            self.assertEqual(path.read_bytes(),original)
            guided.steering(path,"stop","Pause")
            paused = path.read_bytes()
            self.assertEqual(run("start", *args)["action"], "stopped")
            self.assertEqual(path.read_bytes(), paused)
            guided.steering(path,"resume","Continue")
            self.assertEqual(run("next")["action"], "prepare")

    def test_open_phase_one_only_and_no_repeat_on_resume(self):
        f = self.begin()
        f.apply("operation-start", id="scan", description="Check pages")
        self.check(1, "monitor")
        f.apply("operation-end", id="scan", outcome="done")
        f.present()
        self.assertEqual(self.check(1,"compare",2)["display"],["body","label"])
        f.show("body")
        self.check(1,"wait",2)
        f.choose("body")
        self.assertEqual(self.check(1,"compare",1)["display"],["label"])
        f.show("label")
        f.choose("label","defer","Defer label")
        self.check(1,"rebuild")
        f.final()
        self.check(1,"owner",1)
        prompt = guided.owner_message(f.path).split("~~~")[1].strip()
        self.assertLessEqual(len(prompt.split()), 10)
        self.check(1,"wait",1)
        self.assertFalse(guided.owner_message(f.path))
        f.approve(["body"],reply=prompt)
        self.check(2,"audit")
        before = f.path.read_bytes()
        self.assertEqual(guided.start(f.path,f.root,"Fictional owner")["action"],"audit")
        self.assertEqual(before, f.path.read_bytes())
        history = f.state()["approvals"]["1"]["bundle"]["decisionHistory"]["items"]
        self.assertEqual([i["choice"] for i in history],["approved","deferred"])
        (f.root / "final1/brief.pdf").write_text("changed")
        self.check(2,"recover")

    def audit(self, clarify=False):
        f = self.begin()
        f.to_audit()
        data = audit.ReviewTests()
        data.setUp()
        data.finding["ruleId"] = data.audit["style"]["rules"][0]["id"] = "body"
        desc = f.package("summary", ["one"], coverage=data.counts)
        bundle = f.bundles["summary"]
        bundle.pop("fixes")
        report = f.root / "summary/audit.json"
        report.write_text(json.dumps(data.audit))
        bundle["artifacts"]["audit"] = dict(path="summary/audit.json",sha256=guided.file_hash(report))
        questions = [dict(question="Is this an order page?", members=["one"])] if clarify else []
        f.apply("present", bundle=desc,questions=questions)
        return f

    def test_single_audit_decision_and_no_repeated_or_empty_question(self):
        f = self.audit(True)
        self.check(2,"owner",1)
        self.assertIn("order page?",guided.owner_message(f.path))
        self.check(2,"wait",1)
        f.apply("clarify",reply="No",messageRef="clarified")
        self.check(2,"owner")
        self.assertNotIn("?",guided.owner_message(f.path))
        self.check(2,"done")
        self.assertEqual(list(f.state()["approvals"]),["1"])

    def test_new_phase_two_short_approval_stays_bound_to_exact_scope(self):
        f = self.audit()
        self.check(2,"owner",1)
        with self.assertRaises(ValueError):
            f.apply("approve",advance=True,reply="Approve Phase 3.",messageRef="early")
        body = guided.owner_message(f.path)
        self.assertEqual(body.count("?"),1)
        request = body.split("~~~")[1].strip()
        self.assertLessEqual(len(request.split()), 6)
        self.check(2,"wait",1)
        f.apply("approve",advance=True,reply=request,messageRef="scoped")
        self.check(3,"implement")
        self.assertEqual(f.state()["approvals"]["2"]["ids"],["one"])

    def test_changed_audit_keeps_owner_on_hold(self):
        f = self.audit()
        state = f.state()
        state["auditReview"]["fixes"].clear()
        guided.store(f.path,state)
        self.check(2,"recover")
        with self.assertRaises(ValueError):
            guided.owner_message(f.path)

    def test_local_review_then_separate_preparation_and_instruction_decisions(self):
        f = self.begin()
        f.to_implementation()
        self.check(3,"implement")
        f.apply("ask",questions=[dict(question="Which view shows the receipt?")])
        self.check(3,"owner",1)
        self.assertIn("receipt",guided.owner_message(f.path))
        self.check(3,"wait",1)
        f.apply("clarify",reply="The guest view.",messageRef="answer")
        desc = f.report("approved")
        desc.update(environment="Production")
        notes = f.root / "AGENTS.md"
        prior = "Use blue for primary buttons.\nUse red for all primary buttons."
        notes.write_text(prior)
        f.apply("finish",bundle=desc)
        self.check(3,"owner",1)
        local = guided.owner_message(f.path).split("~~~")[1].strip()
        self.assertLessEqual(len(local.split()), 7)
        self.check(3,"wait",1)
        f.apply("accept",reply=local,messageRef="local")
        self.check(4,"owner",1)
        permission = guided.owner_message(f.path).split("~~~")[1].strip()
        self.assertIn("preparation only",permission)
        self.check(4,"wait",1)
        with self.assertRaises(ValueError):
            f.apply("start-phase4",reply="Yes",messageRef="vague")
        before = f.state()["approvals"]
        preview = f.apply("start-phase4",reply=permission,messageRef="prepare")["instructionReview"]
        self.assertIn("Current | Proposed",preview["ownerReply"])
        self.assertIn("different",preview["ownerReply"])
        self.assertEqual(len(preview["groups"]),1)
        self.check(4,"wait",2)
        self.assertFalse(guided.owner_message(f.path))
        notes.write_text("Use teal for buttons.")
        self.check(4,"instructions",1)
        with self.assertRaises(ValueError):
            f.apply("protect",reviewed=preview["digest"],reply="Yes",messageRef="stale",
                    decisions={rule["id"]:"replace" for rule in preview["rules"]})
        fresh = guided.instruction_review(f.path)
        f.apply("protect",reviewed=fresh["digest"],reply="No",messageRef="keep",
                decisions={fresh["rules"][0]["id"]:"keep"})
        self.check(4,"record")
        self.assertEqual(notes.read_text(),"Use teal for buttons.")
        self.assertNotIn("phase4Grant",f.state())
        self.assertEqual(f.state()["approvals"],before)
        with self.assertRaises(ValueError):
            f.apply("release-report",path="approved/brief.pdf",outcome="delivered")

    def test_scope_target_and_instruction_consent_are_explicit(self):
        f = self.begin()
        f.to_implementation()
        f.apply("finish",bundle=f.report("test-2"))
        f.accept_review()
        body = guided.owner_message(f.path)
        request = body.split("~~~")[1].strip()
        for value in ("Fictional test environment", "Fictional caption fix", "test-2", "reports", "emails"):
            self.assertIn(value,body)
        self.assertIn("instructions",request)
        self.assertLessEqual(len(request.split()), 25)
        with self.assertRaises(ValueError):
            f.apply("start-phase4",reply=request.replace("instructions","files"),messageRef="changed")
        f.apply("start-phase4",reply=request,messageRef="valid")
        self.assertIn("phase4Grant",f.state())
        self.check(4,"record")
        self.assertIn("design-protection:begin",(f.root/"AGENTS.md").read_text())
        self.assertNotIn("releaseReport",f.state())

    def test_a_second_adjustment_still_needs_a_revision(self):
        f = self.begin()
        f.present(("title","caption"),dependent=True)
        self.assertEqual(self.check(1,"compare",2)["display"],["title"])
        f.show("title")
        f.choose("title","adjust","Increase the title size.",amendment="Use 18px")
        self.check(1,"revise",2)
        rule = f.state()["decisions"]["title"]["expected"]
        f.apply("revise",id="title",expected=rule,tokens={"--ordinary":"18px"},scope="Heading",terms="18px")
        f.show("title",bundle=f.package("revision",["title","caption"],size="18px"))
        f.choose("title","adjust","Decrease the title size.",amendment="Use 17px")
        self.check(1,"revise",2)

    def test_independent_instruction_review_before_any_delivery_permission(self):
        f = self.begin()
        f.to_implementation()
        notes = f.root/"AGENTS.md"
        prior = "Use red for buttons.\nUse navy for headings."
        notes.write_text(prior)
        f.apply("finish", bundle=f.report("local"))
        f.accept_review()
        preview = guided.instruction_review(f.path)
        self.check(4,"wait",2)
        f.apply("protect",reviewed=preview["digest"],reply="Decide later",messageRef="later",
                decisions={r["id"]:"defer" for r in preview["rules"]})
        self.check(4,"owner",1)
        self.assertEqual(notes.read_text(),prior)
        self.assertNotIn("phase4Grant",f.state())
        self.assertNotIn("phase4Preparation",f.state())

    def test_existing_approval_and_release_do_not_reopen(self):
        case = delivery.CompletionTests()
        self.addCleanup(case.doCleanups)
        self.f = f = case.start()
        self.assertNotIn("ownerFlow",f.state())
        frozen = f.path.read_bytes()
        self.assertEqual(guided.start(f.path,f.root,"Fictional owner")["action"],"wait")
        self.assertEqual(f.path.read_bytes(),frozen)
        self.assertFalse(guided.owner_message(f.path))
        case.record()
        self.check(4,"owner")
        self.assertIn("ready",case.owner())
        self.check(4,"done")
        self.assertEqual(f.state()["approvals"],case.before)
        with self.assertRaises(ValueError):
            case.record()

    def test_settled_instructions_do_not_repeat_and_new_rules_get_fresh_consent(self):
        f = self.begin()
        f.to_implementation()
        notes = f.root / "AGENTS.md"
        notes.write_text("Use blue for links.")
        f.apply("finish",bundle=f.report("phase4"))
        f.accept_review()
        prompt = guided.owner_message(f.path).split("~~~")[1].strip()
        first = f.apply("start-phase4",reply=prompt,messageRef="start")["instructionReview"]
        f.apply("protect",reviewed=first["digest"],reply="Yes",messageRef="replace",
                decisions={first["rules"][0]["id"]:"replace"})
        before = f.path.read_bytes()
        after = notes.read_text()
        self.assertIn("approved shared color for links",after)
        for line in ("", "\nKeep this note."):
            notes.write_text(after + line)
            self.assertFalse(guided.instruction_review(f.path)["ownerReply"])
            self.check(4,"record")
            self.assertEqual(f.path.read_bytes(),before)
        notes.write_text(after + "\nUse 14px for headings.")
        self.check(4,"instructions",1)
        second = guided.instruction_review(f.path)
        self.assertIn("14px",second["ownerReply"])
        self.assertNotIn("blue for links",second["ownerReply"])
        self.assertNotIn("add the design instructions",second["ownerReply"])
        self.assertNotEqual(first["digest"],second["digest"])
        f.apply("protect",reviewed=second["digest"],reply="No",messageRef="keep-again",
                decisions={second["rules"][0]["id"]:"keep"})
        before = f.path.read_bytes()
        self.assertFalse(guided.instruction_review(f.path)["ownerReply"])
        self.assertEqual(f.path.read_bytes(),before)
        self.check(4,"record")
        opened = guided.instruction_review(f.path,reopen=True)
        self.assertIn("14px",opened["ownerReply"])
        self.check(4,"wait",1)
        self.assertEqual(notes.read_text(),after + "\nUse 14px for headings.")

    def test_hold_and_verification_gaps_offer_no_new_authority(self):
        f = self.begin(new=False)
        f.present()
        f.select(["body","label"])
        f.final()
        f.approve(["body"],advance=False)
        self.check(1,"owner",1)
        self.assertTrue(guided.owner_message(f.path))
        self.check(1,"wait",1)
        f.apply("proceed",reply="Proceed to Phase 2",messageRef="audit")
        self.check(2,"audit")
        f = self.begin()
        f.to_implementation()
        f.apply("finish",bundle=f.report("blocked",verified=False))
        self.check(3,"recheck")
        self.assertNotIn("acceptedImplementation",f.state())
