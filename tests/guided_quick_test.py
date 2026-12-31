"""Exercise the checklist against synthetic, measured V12 evidence."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import guided
import guided_quick
import quick_design
import implementation_visual_test
import owner_results_test
from verify_state import digest
from visual_audit_test import save


class GuidedCheck(unittest.TestCase):
    def setUp(self):
        f = self.fixture = implementation_visual_test.Verification()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.path = f.root / "checkpoint.json"
        self.state = guided.init(self.path, f.root, "Example owner")
        record = dict(f.base.record, kind="button")
        self.design = dict(designGuide=dict(visualStandards=dict(records=[record])))

    def phase(self, number, step):
        self.state.update(phase=number, step=step)
        if number > 1:
            self.state["approvals"]["1"] = dict(bundle=self.design, standardsSha256="a"*64)
        self.view = dict(phase=number, revision=self.state["revision"])

    def current(self):
        return guided_quick.build(self.path, self.state, self.view)

    def submit(self, report):
        coverage = dict(visualAudit=report) if self.state["phase"] == 2 else dict(implementationVisual=report)
        path = self.fixture.root / "submission.json"
        data = coverage if self.state["phase"] == 2 else dict(coverage=coverage)
        name = "audit" if self.state["phase"] == 2 else "build"
        receipt = dict(path=path.name, sha256=save(path, data))
        self.state["final"] = dict(coverage=coverage, artifacts={name:receipt}, sourceSha256=report.get("sourceSha256"))

    def test_proposals_and_draft_counts_never_credit_a_match(self):
        self.phase(1, "review")
        self.state["initial"] = self.design
        checks = self.current()
        self.assertEqual({c["category"] for c in checks}, {"vertical", "horizontal", "type", "buttons"})
        self.assertEqual({c["status"] for c in checks}, {"Unverified"})
        self.phase(2, "audit")
        self.view["auditBatch"] = dict(draftCurrent=True, reusableCaptures=["phone"])
        self.assertEqual(self.current(), [])
        self.view["auditBatch"]["draftCurrent"] = False
        self.assertTrue(guided_quick.stale(self.state, self.view))

    def test_audit_tracks_both_axes_and_rejects_changed_report_or_approval(self):
        self.phase(2, "review")
        report = self.fixture.audit["visualAudit"]
        self.submit(report)
        before = deepcopy(self.state)
        checks = self.current()
        self.assertEqual(self.state, before)
        self.assertEqual([(c["category"], c["expected"], c["actual"]) for c in checks if c["status"] == "Adjust"],
                         [("type", "16px", "14px"), ("vertical", "7px", "5px")])
        self.assertIn(("horizontal", "Match"), [(c["category"], c["status"]) for c in checks])
        self.assertIn("Unverified", {c["status"] for c in checks})
        self.assertNotIn("phone.png", str(checks))
        self.assertNotIn("nth-of-type", str(checks))
        self.state["approvals"]["1"]["standardsSha256"] = "b"*64
        self.assertEqual(self.current(), [])
        self.state["approvals"]["1"]["standardsSha256"] = "a"*64
        report["results"][0]["measures"][0]["status"] = "match"
        self.assertEqual(self.current(), [])

    def test_local_verification_keeps_unselected_drift_and_pending_checks(self):
        self.phase(3, "implement")
        report = self.fixture.assess()
        source = self.fixture.source
        attempt = dict(revision=0, source=source, report=report, cases=[], receipts={},
                       signature=digest([source,report,[],{}]))
        self.state["implementationAttempts"] = [attempt]
        self.view["implementationBatch"] = dict(progress="4 checks", next="prepare")
        checks = self.current()
        self.assertIn(("type", "Match"), [(c["category"], c["status"]) for c in checks])
        self.assertEqual([c["rule"] for c in checks if c["status"] == "Adjust"], ["gap-below"])
        self.view["implementationBatch"]["progress"] = None
        self.assertEqual(self.current(), [])
        self.view["implementationBatch"]["progress"] = "4 checks"
        attempt["signature"] = "changed"
        self.assertEqual(self.current(), [])
        self.phase(3, "implementation-review")
        self.submit(report)
        self.assertEqual(self.current(), checks)
        self.state["final"]["sourceSha256"] = "other source"
        self.assertEqual(self.current(), [])

    def test_deviation_from_exception_and_unsafe_values(self):
        self.phase(2, "review")
        report = self.fixture.audit["visualAudit"]
        row = report["results"][0]
        row["decision"] = "approved-exception"
        report["checks"]["phone"]["pageId"] = "https://example.invalid/private"
        row["measures"][0]["actual"] = "url(private)"
        self.submit(report)
        result = self.current()[0]
        self.assertEqual((result["category"], result["status"]), ("exceptions", "Adjust"))
        self.assertNotIn("private", str(self.current()))
        self.assertNotIn("actual", result)
        for key, changed in (("revision", 2), ("phase", 1), ("evidenceIssue", "missing capture")):
            self.assertEqual(guided_quick.build(self.path, self.state, {**self.view, key:changed}), [])
        for item in (dict(stopped=True), dict(operations={"op":"working"})):
            self.assertEqual(guided_quick.build(self.path, {**self.state, **item}, self.view), [])


class IndependentCheck(unittest.TestCase):
    def setUp(self):
        f = self.fixture = owner_results_test.OwnerReleaseDashboard()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.path = f.path

    def current(self):
        return guided_quick.build(self.path, guided.load(self.path), guided.status(self.path))

    def test_retained_choices_and_blind_next_step_never_replay_old_measurements(self):
        state = guided.load(self.path)
        state["approvals"]["1"].update(retainedExceptionIds=["R1"], keepCurrentIds=["R2"])
        guided.store(self.path, state)
        with patch("guided_quick.build", side_effect=AssertionError("Do not read first-pass results")):
            for decision, text in (("start", "Prepare"), ("capture", "Resume"), ("reconcile", "Freeze"),
                                   ("hold", "Show the current owner message")):
                view = dict(phase=4, revision=state["revision"], step=state["step"],
                            crossValidation=dict(nextAction=decision))
                result = quick_design.guided_check(state, self.path, view)
                self.assertTrue(result["next"].startswith(text), result["next"])
        self.assertEqual(result["exceptions"], 1)
        self.assertEqual(result["protected"], ["R1", "R2"])
        self.assertEqual(result["outcome"], "Unverified")
        self.assertIn("independent brief", result["next"])

    def test_no_first_pass_in_blind_review_then_show_new_drift(self):
        self.assertEqual(self.current(), [])
        self.fixture.fixture.fixture.sample["componentInventory"]["components"][-1]["styles"]["font-size"] = "13px"
        self.fixture.seal()
        checks = self.current()
        self.assertEqual([c["actual"] for c in checks if c["status"] == "Adjust"], ["13px"])
        self.assertEqual([c["status"] for c in checks if c["category"] == "exceptions"], ["Match", "Match"])

    def test_release_uses_replayed_receipt_and_rejects_changed_capture(self):
        report = self.fixture.seal()
        self.fixture.fixture.submit("independent-complete", session="session-1", sha256=report["sha256"])
        before = self.path.read_bytes()
        checks = self.current()
        self.assertEqual(len(checks), 6)
        self.assertEqual({c["status"] for c in checks}, {"Match"})
        self.assertEqual(before, self.path.read_bytes())
        (self.fixture.fixture.fixture.folder / "review.png").write_bytes(b"changed")
        self.assertEqual(self.current(), [])
