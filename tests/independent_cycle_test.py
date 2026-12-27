"""Guided Phase 4 evidence lifecycle with real independent measurement replay."""
from copy import deepcopy
from datetime import datetime, timezone
import unittest
from unittest.mock import patch

import independent_measure_test as fixtures
import guided
import guided_packages
import independent_cycle as cycle
import owner_workflow as workflow
import phase3_review
from verify_state import digest


class IndependentCycle(unittest.TestCase):
    def setUp(self):
        fixture = self.fixture = fixtures.IndependentMeasurements()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.root = fixture.root
        self.path = self.root/"state.json"
        guided.init(self.path,self.root,"Fictional Owner")
        state = guided.load(self.path)
        state["phase"], state["step"] = 3,"implementation-review"
        folder = fixture.app.folder
        original = dict(fixture.original, ready=True, sourceSha256=fixture.source["sha256"], edits=[
            dict(rowId="r",checkId="phone",property="font-size",findingId="f1",path="screen.css",
                 sourceSha256After=fixture.source["files"]["screen.css"])])
        self.original = original
        self.approvals = {"1":dict(bundle=dict(artifacts={})), "2":dict(ids=["f1"],
                           bundle=dict(artifacts=dict(audit=dict(path="private/draft.json"))))}
        self.final = dict(phase=3,version="v1",sourceSha256=fixture.source["sha256"],coverage=dict(implementationVisual=original),
                          descriptor=dict(sourceCheckpoint="version.json",folder="private",releaseScope="Invoice",
                                          environment="local"),items={"f1":dict(status="verified")},
                          artifacts=dict(pdf=dict(path="private/reference.pdf"),build=dict(path="private/versioned.json")))
        fixtures.fixtures.save(self.root/"version.json",fixture.source)
        fixtures.fixtures.save(folder/"draft.json",fixture.audit)
        fixture.app.seed.update(approvedPages=[],style={"rules":[]})
        state.update(approvals=self.approvals,final=self.final)
        state["acceptedImplementation"] = dict(candidate=phase3_review.candidate(state),by=state["owner"],at=guided.now(),
                                               sourceSha256=self.final["sourceSha256"],status="accepted",
                                               version="v1",scope="Invoice",messageRef="owner-message",reply="I accept.")
        guided.record(state,dict(type="accept",reply="I accept.",messageRef="owner-message"))
        workflow.after_acceptance(state,phase3_review.candidate(state))
        guided.store(self.path,state)
        for target,name,value in (
            (guided,"review_report",[]), (guided_packages,"audit_seed",fixture.app.seed),
        ):
            mock = patch.object(target,name,return_value=value)
            mock.start()
            self.addCleanup(mock.stop)

    def submit(self, action, **data):
        """Use guided's dispatcher and journal; generate only the phase-appropriate state."""
        state = guided.load(self.path)
        event = dict(type=action,atRevision=state["revision"],**data)
        guided.process(state,event,self.root,self.path)
        guided.record(state,event)
        workflow.validate(state)
        guided.store(self.path,state)
        return state

    def start(self, **changes):
        fields = dict(session="session-1",reviewer="Separate Reviewer",implementer="Local Implementer",
                      coordinator="Local Coordinator",method="separate-agent",role="Visual reviewer",blind=True)
        return self.submit("independent-start",**dict(fields,**changes))

    def batch(self):
        self.fixture.sample.setdefault("capturedAt",datetime.now(timezone.utc).isoformat())
        self.fixture.check["visualCapture"]["sha256"] = fixtures.fixtures.save(
            self.fixture.folder/"review.json",self.fixture.sample)
        state = guided.load(self.path)
        session = state["independentReview"]
        submission = {k:session[k] for k in ("session","candidate","reviewer","blind")}
        submission["observation"] = self.fixture.observation
        fixtures.fixtures.save(self.fixture.folder/"batch.json",submission)
        return self.submit("independent-batch",path="independent/batch.json")

    def test_blind_brief_and_verified_transition_grant_no_release_permission(self):
        self.start()
        data = cycle.brief(self.root,guided.load(self.path))
        self.assertIn("standards",data)
        self.assertNotIn("results",data)
        self.assertNotIn("implementation",data)
        with self.assertRaises(ValueError):
            cycle.export(self.path)
        self.batch()
        self.submit("independent-seal",session="session-1")
        with self.assertRaisesRegex(ValueError,"exact sealed"):
            self.submit("independent-complete",session="session-1",sha256="0"*64)
        report = cycle.export(self.path)
        self.assertTrue(report["report"]["ready"],report["report"]["blockers"])
        state = self.submit("independent-complete",session="session-1",sha256=report["sha256"])
        self.assertEqual(state["phase"],5)
        self.assertNotIn("phase5Grant",state)
        self.assertNotIn("phase5Preparation",state)
        self.assertNotIn("protection",state)
        workflow.require_release(state,root=self.root)
        with self.assertRaises(ValueError):
            workflow.require_release(state)
        self.assertEqual(state["approvals"],self.approvals)
        self.assertEqual(state["final"],self.final)
        self.assertEqual(state["crossValidation"]["results"],[])
        snapshot = deepcopy(state)
        snapshot["independentReview"]["completion"]["sha256"] = "0"*64
        with self.assertRaises(ValueError):
            workflow.require_release(snapshot,root=self.root)
        (self.fixture.folder/"review.png").write_bytes(b"expired")
        with self.assertRaises(ValueError):
            workflow.require_release(state,root=self.root)
        self.assertTrue(cycle.recover_review(self.root,state))
        self.assertEqual(state["phase"],4)
        self.assertEqual(state["acceptedImplementation"],snapshot["acceptedImplementation"])

    def test_independent_measurement_blocks_a_false_original_pass(self):
        self.start()
        self.fixture.sample["componentInventory"]["components"][-1]["styles"]["font-size"] = "13px"
        self.batch()
        self.submit("independent-seal",session="session-1")
        report = cycle.export(self.path)
        self.assertFalse(report["report"]["ready"])
        self.assertEqual(cycle.status(self.root,guided.load(self.path))["nextAction"],"correct")
        match = next(d for d in report["report"]["discrepancies"] if d["kind"] == "incorrect-original-pass")
        self.assertEqual((match["original"],match["independent"]),("16px","13px"))
        with self.assertRaises(ValueError):
            self.submit("independent-complete",session="session-1",sha256=report["sha256"])
        with self.assertRaises(ValueError):
            self.submit("start-phase5",reply="Yes",messageRef="unscoped")
        details = [dict(id=match["id"],whyMissed="The original check used a different text size.",
                        cause="The captured label inherited a smaller value.",regression="Measure the actual label.",
                        scope="project")]
        name = "independent/why.json"
        fixtures.fixtures.save(self.root/name,details)
        with patch("visual_records.worksheet",return_value={row["id"]:row for row in self.fixture.app.seed["objectWorksheet"]["rows"]}):
            state = self.submit("independent-return",session="session-1",sha256=report["sha256"],analysis=name)
        self.assertEqual((state["phase"],state["correctionIds"]),(3,["f1"]))
        self.assertEqual(state["previousReports"][-1]["acceptance"]["messageRef"],"owner-message")
        self.assertNotIn("acceptedImplementation",state)
        self.assertNotIn("independentReview",state)
        self.assertTrue(any(r["event"]["type"]=="missed-issue" for r in state["journal"]))
        self.assertEqual(state["journal"][-2]["event"]["ids"],["f1"])
        state["implementationAttempts"] = [dict(revision=0,next="prepare")]
        self.assertEqual(cycle.implementation_cycle.current_attempts(state),[])

    def test_invalid_independence_pause_and_tamper(self):
        with self.assertRaises(ValueError):
            self.start(reviewer="local implementer")
        with self.assertRaises(ValueError):
            self.start(blind=False)
        self.submit("independent-unavailable",reason="A separate reviewer is unavailable.")
        self.assertEqual(cycle.status(self.root,guided.load(self.path))["nextAction"],"hold")
        self.start()
        guided.steering(self.path,"pause","Pause the review.")
        with self.assertRaises(ValueError):
            self.batch()
        guided.steering(self.path,"resume","Please resume.")
        self.batch()
        before = guided.load(self.path)
        self.batch()
        self.assertEqual(len(guided.load(self.path)["independentReview"]["batches"]),1)
        self.assertEqual(before["independentReview"]["session"],"session-1")
        (self.fixture.folder/"review.json").write_text("altered")
        with self.assertRaises(ValueError):
            self.submit("independent-seal",session="session-1")

    def test_scope_cannot_expand_after_independent_findings(self):
        edits = self.final["coverage"]["implementationVisual"]["edits"]
        edit = edits[0]
        state = dict(final=self.final,approvals=self.approvals)
        item = dict(id="one",rowId=edit["rowId"],checkId=edit["checkId"],
                    metric="css."+edit["property"],kind="incorrect-original-pass", status="open")
        self.assertEqual(cycle.correction_ids(state,dict(discrepancies=[item])),{"one":"f1"})
        for key,value in (("checkId","other"),("rowId","another"),("metric","width"),
                          ("kind","missing-standard"),("status","recorded")):
            self.assertFalse(cycle.correction_ids(state,dict(discrepancies=[dict(item,**{key:value})])))
        state["correctionIds"] = []
        self.assertFalse(cycle.correction_ids(state,dict(discrepancies=[item])))

    def test_owner_is_asked_only_for_a_new_decision_after_eligible_corrections(self):
        state = dict(final=self.final,approvals=self.approvals,independentReview={"sealed":True})
        report = dict(ready=False,coverage=None,blockers=["Some checks remain open."],
                      checks={"phone":{"status":"measured"}},discrepancies=[])
        approved = dict(id="approved",rowId="r",checkId="phone",metric="css.font-size",
                        kind="incorrect-original-pass",status="open")
        beyond_scope = dict(approved,id="new",metric="gap-below",kind="confirmed-difference")
        with patch.object(cycle,"sealed_report",return_value=report):
            report["discrepancies"] = [approved,beyond_scope]
            current = cycle.status(self.root,state)
            self.assertEqual(current["nextAction"],"correct")
            self.assertFalse(current["ownerAdjustment"])
            report["discrepancies"] = [beyond_scope]
            self.assertTrue(cycle.status(self.root,state)["ownerAdjustment"])
            report["discrepancies"] = [dict(approved,kind="coverage-gap"),
                                       dict(beyond_scope,kind="approved-variation",status="recorded")]
            self.assertFalse(cycle.status(self.root,state)["ownerAdjustment"])
            report["discrepancies"] = [dict(beyond_scope,kind="missing-standard")]
            self.assertTrue(cycle.status(self.root,state)["ownerAdjustment"])
            report["checks"]["phone"]["status"] = "unverified"
            self.assertFalse(cycle.status(self.root,state)["ownerAdjustment"])

    def test_seal_order_and_saved_evidence_are_replayed(self):
        self.start()
        self.batch()
        self.submit("independent-seal",session="session-1")
        state = guided.load(self.path)
        self.assertTrue(cycle.sealed_report(self.root,state)["ready"])
        wrong = deepcopy(state)
        wrong["journal"][-1]["event"]["session"] = "prior-review"
        with self.assertRaises(ValueError):
            cycle.sealed_report(self.root,wrong)
        wrong = deepcopy(state)
        wrong["independentReview"]["batches"] = []
        with self.assertRaises(ValueError):
            cycle.sealed_report(self.root,wrong)
        wrong = deepcopy(state)
        wrong["handoffContext"] = dict(restrictions=["Changed limits"])
        self.assertTrue(cycle.recover_review(self.root,wrong))
        self.assertTrue(wrong["independentReview"]["stale"])
