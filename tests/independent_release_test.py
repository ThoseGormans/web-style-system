"""Test each release boundary against the independent evidence checker."""
from copy import deepcopy
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import guided_test
import final_results
import owner_workflow
import phase3_review
import phase4_protection
import phase4_review
import verify_phase4


class IndependentRelease(unittest.TestCase):
    def setUp(self):
        fixture = guided_test.GuidedTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.root = fixture.root
        fixture.to_implementation()
        descriptor = fixture.report("reviewed")
        descriptor.update(reviewUrl="https://test.example.org/design",requiredReviewChecks=[])
        fixture.apply("finish", bundle=descriptor)
        fixture.accept_review()
        self.legacy = fixture.state()
        self.pending = deepcopy(self.legacy)
        owner_workflow.initialize(self.pending)
        owner_workflow.after_acceptance(self.pending, phase3_review.candidate(self.pending))
        self.completed = deepcopy(self.pending)
        self.completed["independentReview"] = dict(completion={})
        owner_workflow.after_cross_validation(self.completed)
        self.verifier = Mock(side_effect=ValueError("Independent evidence changed."))
        self.mock_module = patch.dict(sys.modules, independent_cycle=SimpleNamespace(verify_completed=self.verifier))
        self.mock_module.start()
        self.addCleanup(self.mock_module.stop)

    def test_phase_five_requires_retained_independent_evidence(self):
        for state in (self.pending, self.completed):
            self.assertFalse(owner_workflow.release_ready(state))
            self.assertFalse(owner_workflow.release_ready(state, root=self.root))
        self.verifier.assert_called_once_with(self.root, self.completed)
        with self.assertRaises(ValueError):
            owner_workflow.validate(dict(self.completed, independentReview={}))
        with self.assertRaises(ValueError):
            owner_workflow.validate(dict(self.pending, step="deployment-question", phase=5))
        self.assertTrue(owner_workflow.release_ready(self.legacy))

    def test_stale_evidence_blocks_destination_report_and_instruction_entry_points(self):
        state = self.completed
        self.assertFalse(phase3_review.release_allowed(state, root=self.root))
        self.assertFalse(phase4_protection.allowed(self.root, state))
        self.assertFalse(verify_phase4.available(self.root, state)["available"])
        for operation in (
            lambda: phase3_review.handoff(state, root=self.root),
            lambda: phase4_protection.inspect(self.root, state, "install"),
            lambda: phase4_review.attach(self.root, state, "report.json"),
            lambda: phase4_review.outcome(self.root, state),
            lambda: verify_phase4.delivery(self.root, state),
            lambda: final_results.publish(self.root / ".private" / "verify" / "data", state, None, {}, {}),
        ):
            with self.assertRaisesRegex(ValueError, "Independent evidence changed"):
                operation()
        self.assertNotIn("releaseReport", state)

    def test_passing_gate_still_requires_a_separate_release_decision(self):
        self.verifier.side_effect = None
        state = self.completed
        with patch.object(phase3_review, "accepted", return_value=True):
            body, request = phase3_review.handoff(state, root=self.root)
            self.assertIn("Phase 4 independent checks are complete", body)
            self.assertIn("I approve Phase 5", request)
            self.assertNotIn(owner_workflow.grant_key(state), state)
            self.assertNotIn(owner_workflow.preparation_key(state), state)
            restricted = dict(state, handoffContext={"auditOnly": True})
            self.assertFalse(phase3_review.release_allowed(restricted, root=self.root))
            self.assertFalse(phase4_protection.allowed(self.root, restricted))
            self.assertIn("preparation only", phase3_review.handoff(restricted, root=self.root)[1])
        self.assertFalse(owner_workflow.release_ready(dict(state, stopped=True), root=self.root))
        self.assertFalse(owner_workflow.release_ready(dict(state, operations={"edit": {}}), root=self.root))

    def record_permission(self, state, *, preparation=False):
        completion = {"session":"second-look", "sha256":"a"*64}
        state["independentReview"]["completion"] = completion
        state["deliveredView"] = "current-view"
        key = owner_workflow.preparation_key(state) if preparation else owner_workflow.grant_key(state)
        state[key] = dict(view="current-view",messageRef="owner-choice")
        request = "Prepare only." if preparation else "Share in the test copy."
        state["journal"] = [
            dict(phase=4,revision=11,event=dict(type="independent-complete",**completion)),
            dict(phase=5,revision=12,event=dict(type="owner-view",view="deployment-question",digest="current-view")),
            dict(phase=5,revision=13,event=dict(type="start-phase5",reply=request,messageRef="owner-choice")),
        ]
        return key, request

    def test_permissions_replay_only_the_matching_separate_owner_decision(self):
        for preparation in (False,True):
            state = deepcopy(self.completed)
            key, request = self.record_permission(state,preparation=preparation)
            phase3_review.verify_permission(state,"current-view",request,preparation=preparation)
            for corruption in (
                lambda x:x[key].update(messageRef="other reply"),
                lambda x:x["journal"][-1]["event"].update(reply="Yes"),
                lambda x:x["journal"].pop(1),
                lambda x:x["journal"][0]["event"].update(sha256="b"*64),
                lambda x:x["journal"][-1].update(phase=4),
            ):
                with self.subTest(preparation=preparation,corruption=corruption):
                    changed = deepcopy(state)
                    corruption(changed)
                    with self.assertRaises(ValueError):
                        phase3_review.verify_permission(changed,"current-view",request,preparation=preparation)

    def test_dashboard_checks_the_saved_authorization_before_credit(self):
        self.verifier.side_effect = None
        state = self.completed
        _, request = self.record_permission(state)
        with patch("guided.verify_frozen"), patch("guided.verify_evidence"), \
                patch("guided.delivery_id",return_value="current-view"), \
                patch.object(phase3_review,"accepted",return_value=True), \
                patch.object(phase3_review,"handoff",return_value=("Review this result.",request)):
            self.assertEqual(verify_phase4.delivery(self.root,state)["result"],"authorized")
            state["journal"].pop()
            self.assertEqual(verify_phase4.delivery(self.root,state)["result"],"unverified")

    def test_recorded_delivery_replays_authorization_after_showing_final_result(self):
        self.verifier.side_effect = None
        state = self.completed
        key, request = self.record_permission(state)
        event = dict(type="release-report",outcome="delivered",path="reviewed/delivery.pdf")
        state.update(step="release-recorded", deliveredView="final-summary-view",
                     releaseReport=dict(outcome="delivered",path=event["path"]))
        state["journal"].append(dict(phase=5,revision=14,event=event))
        with patch("guided.delivery_id",return_value="current-view"), \
                patch.object(phase3_review,"accepted",return_value=True), \
                patch.object(phase4_review,"handoff",return_value=("Review this result.",request)):
            phase4_review.verify_recorded_permission(self.root,state)
            state.pop(key)
            with self.assertRaises(ValueError):
                phase4_review.verify_recorded_permission(self.root,state)
            event.update(reply=request,messageRef="direct-owner-decision")
            phase4_review.verify_recorded_permission(self.root,state)
            event.update(path="substitute.pdf")
            with self.assertRaises(ValueError):
                phase4_review.verify_recorded_permission(self.root,state)
