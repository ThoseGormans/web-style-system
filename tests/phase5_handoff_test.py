"""Exercise V12 handoff and replay without contacting a destination."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import guided_test
import guided
import independent_cycle
import owner_workflow as workflow
import phase4_review
import phase3_review


URL = "https://review.example.org/design"


class Phase5Handoff(unittest.TestCase):
    def setUp(self):
        self.f = fixture = guided_test.GuidedTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.notes = fixture.root / "AGENTS.md"
        self.notes.write_text("# Project guidance\n\nDo not publish.\n", encoding="utf-8")

        def mock_start(root,state,event,at):
            self.assertEqual(event["type"],"independent-complete")
            state["independentReview"] = {"completion":{"session":event["session"],"sha256":event["sha256"]}}
            workflow.after_cross_validation(state)

        # The separate independent cycle tests run real measurement replay. Use its
        # verifier seam here to exercise the full handoff controller with fixtures.
        self.mock(independent_cycle,"process",side_effect=mock_start)
        self.gate = self.mock(independent_cycle,"verify_completed",return_value={"ready":True})
        self.mock(guided.design,"refresh",return_value={"available":False})
        self.mock(guided.design,"registered",return_value=False)
        self.mock(guided.design,"available",return_value={"available":False})
        self.mock(guided.final_results,"present")

    def mock(self, target, name, **kw):
        mock = patch.object(target,name,**kw)
        started = mock.start()
        self.addCleanup(mock.stop)
        return started

    def begin(self, destination=URL, *, owner_review=False):
        f = self.f
        f.to_implementation()
        desc = f.report("local-result")
        desc.update(environment="Testing",releaseScope="Caption spacing")
        if destination:
            desc.update(reviewUrl=destination,requiredReviewChecks=["mobile"] + (["ownerReview"] if owner_review else []))
        f.apply("finish",bundle=desc)
        state = f.state()
        workflow.initialize(state)
        guided.store(f.path,state)
        f.accept_review()
        f.apply("independent-complete",session="synthetic-independent",sha256="a"*64)
        guided.owner_message(f.path)
        return desc

    def reply(self):
        return phase3_review.handoff(self.f.state(),root=self.f.root)[1]

    def save(self, name, data):
        path = self.f.root / name
        path.write_text(json.dumps(data),encoding="utf-8")
        return dict(path=name,sha256=guided.file_hash(path))

    def proof(self, report, observation="proof.json", *, status="passed", address=URL, owner_passed=False):
        final = self.f.state()["final"]
        desc = final["descriptor"]
        source = final["sourceSha256"]
        checks = {}
        prefix = observation.removesuffix(".json")+"-"
        keys = ["availability","identity","mobile"] + (["ownerReview"] if owner_passed else [])
        for key in keys:
            output = self.save(prefix+key+"-output.json",dict(result="Fixture receipt",check=key,status=status))
            row = dict(id=key,url=address,sourceSha256=source,status=status,evidence=output)
            if key == "availability":
                row["observedUrl"] = address
            if key == "identity":
                row["observedSourceSha256"] = source
            checks[key] = self.save(prefix+key+".json",row)
        record = dict(version=final["version"],sourceSha256=source,environment=desc["environment"],
                      releaseScope=desc["releaseScope"],url=desc["reviewUrl"],reportSha256=guided.file_hash(report),
                      checks=checks)
        return self.save(observation,record)["path"]

    def report(self):
        path = self.f.root / "delivery.pdf"
        path.write_bytes(b"%PDF-1.7\nsynthetic delivery receipt for local tests")
        return path

    def test_test_copy_release_replays_permission_and_sealed_receipts(self):
        self.begin()
        f = self.f
        original_instructions = self.notes.read_bytes()
        recorded = f.state()
        self.assertEqual(recorded["phase"],5)
        self.assertNotIn("phase5Grant",recorded)
        self.assertEqual(recorded["protection"]["status"],"ready")
        self.assertNotIn("Add the shared design instructions",self.reply())
        with self.assertRaises(ValueError):
            f.apply("start-phase5",reply="Yes",messageRef="wrong-decision")
        with self.assertRaises(ValueError):
            f.apply("release-report",outcome="delivered",path=self.report().name)
        start = f.apply("start-phase5",reply=self.reply(),messageRef="actual-delivery-decision")
        self.assertIn("instructionReview",start)
        self.assertEqual(self.notes.read_bytes(),original_instructions)
        denied = start["instructionReview"]
        f.apply("protect",reply="No",messageRef="separate-instruction-decision",reviewed=denied["digest"],decisions={})
        self.assertEqual(self.notes.read_bytes(),original_instructions)
        self.assertIn("phase5Grant",f.state())

        pdf = self.report()
        with self.assertRaises(ValueError):
            f.apply("release-report",outcome="delivered",path=pdf.name,
                    verification=self.proof(pdf,address="https://another.example.org/design"))
        received = f.apply("release-report",outcome="delivered",path=pdf.name,verification=self.proof(pdf))
        self.assertTrue(received["ready"])
        current = f.state()
        receipt = current["releaseReport"]
        self.assertEqual(current["journal"][-1]["event"]["reportSha256"],receipt["sha256"])
        self.assertEqual(current["journal"][-1]["event"]["verificationReceipt"],receipt["verification"])
        self.assertEqual(current["approvals"],recorded["approvals"])

        for key, value in (("outcome","simulated"),("path","other.pdf")):
            altered = deepcopy(current)
            altered["releaseReport"][key] = value
            with self.assertRaises(ValueError):
                phase4_review.outcome(f.root,altered)
        # Simulate swapping both the PDF and its projected checksum.
        pdf.write_bytes(b"%PDF-1.7\nmodified report")
        current["releaseReport"]["sha256"] = guided.file_hash(pdf)
        with self.assertRaisesRegex(ValueError,"Restore the saved release report"):
            phase4_review.verify_recorded_result(f.root,current)

    def test_preparation_and_simulation_never_create_a_delivery_grant(self):
        self.begin(destination=None)
        f = self.f
        self.assertFalse(phase3_review.release_allowed(f.state(),root=f.root))
        self.assertIn("preparation only",self.reply())
        prepared = f.apply("start-phase5",reply=self.reply(),messageRef="prepare-only")
        self.assertIn("instructionReview",prepared)
        self.assertIn("phase5Preparation",f.state())
        self.assertNotIn("phase5Grant",f.state())
        report = self.report()
        for options in (dict(outcome="delivered"),dict(outcome="simulated",verification=self.proof_simulated(report))):
            with self.assertRaises(ValueError):
                f.apply("release-report",path=report.name,**options)
        view = f.apply("release-report",path=report.name,outcome="simulated")
        self.assertFalse(view["ready"])
        self.assertIn("practice run",view["ownerReply"])
        self.assertNotIn("Open your updated application",view["ownerReply"])

    def proof_simulated(self, report):
        return self.save("simulation.json",dict(report=report.name,outcome="simulated"))["path"]

    def test_explicit_instruction_change_stays_separate_from_release(self):
        self.begin()
        f = self.f
        comparison = guided.instruction_review(f.path)
        self.assertIn("Copy to continue",comparison["ownerReply"])
        self.assertNotIn("design-protection:begin",self.notes.read_text())
        state = f.state()
        # A cached preview field cannot authorize an undisplayed instruction decision.
        state["journal"].pop()
        guided.store(f.path,state)
        consent = dict(reply="Yes",messageRef="owner-instructions",reviewed=comparison["digest"],decisions={})
        with self.assertRaisesRegex(ValueError,"current instruction preview"):
            f.apply("protect",**consent)
        state.pop("instructionPreview")
        guided.store(f.path,state)
        guided.instruction_review(f.path)
        self.gate.side_effect = ValueError("The independent capture changed.")
        with self.assertRaisesRegex(ValueError,"independent capture changed"):
            f.apply("protect",**consent)
        self.gate.side_effect = None
        f.apply("protect",**consent)
        self.assertIn("design-protection:begin",self.notes.read_text())
        self.assertNotIn("phase5Grant",f.state())
        self.assertNotIn("phase5Preparation",f.state())
        self.assertNotIn("releaseReport",f.state())

    def test_recovery_routes_missing_destination_proof_to_checks_only(self):
        self.begin()
        f = self.f
        receipt = self.report()
        result = f.apply("release-report",path=receipt.name,outcome="delivered",reply=self.reply(),
                         messageRef="separate-direct-delivery")
        self.assertFalse(result["ready"])
        self.assertEqual(result["releaseNext"],"release-checks")
        guided.owner_message(f.path)
        self.assertEqual(guided.next_step(f.path)["action"],"release-checks")
        partial = self.proof(receipt,observation="partial.json",status="pending")
        self.assertFalse(f.apply("release-checks",verification=partial)["ready"])
        reviewed = f.apply("release-checks",verification=self.proof(receipt))
        self.assertTrue(reviewed["ready"])
        state = f.state()
        self.assertEqual(sum(row["event"]["type"] == "release-report" for row in state["journal"]),1)
        self.assertEqual([e["path"] for e in state["releaseReport"]["previous"]],[partial])
        state["releaseReport"].pop("previous")
        with self.assertRaisesRegex(ValueError,"earlier destination receipts"):
            phase4_review.verify_recorded_result(f.root,state)
        with self.assertRaises(ValueError):
            f.apply("release-checks",verification="proof.json")

    def test_owner_review_requires_displayed_test_copy_and_separate_reply(self):
        self.begin(owner_review=True)
        f = self.f
        pdf = self.report()
        old = self.proof(pdf,observation="initial.json")
        claimed = self.proof(pdf,observation="claimed.json",owner_passed=True)
        authorize = dict(reply=self.reply(),messageRef="initial-release-permission")
        with self.assertRaisesRegex(ValueError,"separate owner review"):
            f.apply("release-report",outcome="delivered",path=pdf.name,verification=claimed,**authorize)
        first = f.apply("release-report",outcome="delivered",path=pdf.name,verification=old,**authorize)
        self.assertFalse(first["ready"])
        self.assertEqual(first["releaseNext"],"owner-review")
        answer = dict(reply=phase4_review.OWNER_REVIEW_REPLY,messageRef="final-owner-acceptance")
        with self.assertRaisesRegex(ValueError,"visual and usability reply"):
            f.apply("release-checks",verification=claimed,**answer)
        self.assertIn(answer["reply"],guided.owner_message(f.path))
        self.assertEqual(guided.next_step(f.path)["action"],"wait")
        for invalid in ({},dict(answer,reply="Yes"),dict(answer,messageRef=authorize["messageRef"])):
            with self.subTest(invalid=invalid),self.assertRaises(ValueError):
                f.apply("release-checks",verification=claimed,**invalid)
        self.assertTrue(f.apply("release-checks",verification=claimed,**answer)["ready"])
        guided.owner_message(f.path)
        state = f.state()
        self.assertTrue(phase4_review.outcome(f.root,state)[0])
        decision = next(row["event"] for row in state["journal"] if row["event"]["type"] == "release-checks")
        decision["ownerReviewView"] = "substituted-view"
        self.assertFalse(phase4_review.outcome(f.root,state)[0])
