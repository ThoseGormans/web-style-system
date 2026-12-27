"""Exercise owner dashboard registration and replay on disposable projects."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import guided
import independent_cycle as cycle
import independent_cycle_test as fixtures
import owner_results
import verify_phase4 as dashboard
import verify_state as vs


class DashboardFixture(unittest.TestCase):
    def project(self, root, path):
        self.root, self.path = root, path
        self.home = root/vs.PRIVATE

    def refresh(self):
        state = guided.load(self.path)
        self.assertTrue(dashboard.refresh(self.path,state,self.root)["available"])
        summary = vs.read_json(self.home/dashboard.SUMMARY)
        html = (self.home/dashboard.PAGE).read_text(encoding="utf-8")
        self.assertEqual(json.loads(html.split('id="snapshot">')[1].split('</script>')[0]),summary)
        return summary["ownerReview"]


class OwnerDashboard(DashboardFixture):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.project(root,root/"review.json")
        guided.init(self.path,self.root,"Fictional owner")

    def test_first_phase_has_live_private_dashboard_without_setup(self):
        state = guided.load(self.path)
        details = self.refresh()
        self.assertEqual(details["phase"],1)
        self.assertEqual([p["phase"] for p in details["milestones"]],list(range(1,6)))
        self.assertIsNotNone(details["timing"]["phase1"])
        self.assertIsNone(details["timing"]["phase5"])
        self.assertIsNone(details["candidate"])
        self.assertIsNone(details["choices"]["exceptions"])
        self.assertEqual(details["release"]["permission"],"none")
        self.assertFalse(details["release"]["eligible"])
        self.assertEqual(guided.load(self.path),state)
        self.assertEqual((self.home/".gitignore").read_text().strip(),"*")
        self.assertFalse((self.home/"config.json").exists())
        self.assertFalse((self.root/"AGENTS.md").exists())
        raw = (self.home/dashboard.PAGE).read_text(encoding="utf-8")
        self.assertNotIn(str(self.root),raw)
        self.assertNotIn(state["owner"],raw)

    def test_paused_review_and_moved_index_fail_closed(self):
        self.refresh()
        guided.steering(self.path,"pause","Pause for today.")
        paused = guided.load(self.path)
        report = self.refresh()
        self.assertEqual(report["milestones"][0]["status"],"paused")
        self.assertFalse(report["release"]["eligible"])
        index = dashboard.read_index(self.home)
        index["root"] = "0"*64
        vs.save(self.home/dashboard.INDEX,index)
        self.assertFalse(dashboard.available(self.root,paused)["available"])
        with self.assertRaises(ValueError):
            dashboard.refresh(self.path,paused,self.root)

    def test_unknown_totals_and_safe_findings(self):
        result = owner_results.section(dict(coverage={"views":{"checked":3,"known":3,"total":None}},
            results=[dict(rowId="one",label="<script>private</script>")],
            discrepancies=[dict(rowId="one",kind="incorrect-original-pass",expected="private observation")],
            limits=["/home/secret/path"],ready=False),independent=True)
        self.assertEqual(result["coverage"],{"views":{"checked":3,"total":None}})
        self.assertEqual(result["findings"],[dict(label="Visual object",note="Difference missed earlier")])
        self.assertNotIn("secret",str(result))

    def test_missing_historical_timing_still_allows_a_read_only_review(self):
        state = guided.load(self.path)
        state["tracking"].pop("starts")
        guided.store(self.path,state)
        details = self.refresh()
        self.assertIsNone(details["timing"]["total"])
        self.assertEqual(details["phase"],1)


class OwnerReleaseDashboard(DashboardFixture):
    def setUp(self):
        f = self.fixture = fixtures.IndependentCycle()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.project(f.root,f.path)
        # This fixture replays the actual independent records. Earlier PDF checks have their own fixtures.
        state = guided.load(self.path)
        state["approvals"]["1"].update(ids=["action"],scope="Invoice",retainedExceptionIds=[])
        state["approvals"]["1"]["bundle"]["version"] = "styles"
        state["approvals"]["2"].update(scope="Invoice",retainedExceptionIds=[])
        state["approvals"]["2"]["bundle"]["version"] = "audit"
        original = state["final"]["coverage"]["implementationVisual"]
        original["checks"]["phone"]["image"] = "private/phone.png"
        state["final"]["coverage"]["evidenceMode"] = "fictional"
        from phase3_review import candidate
        state["acceptedImplementation"]["candidate"] = state["crossValidation"]["candidate"] = candidate(state)
        guided.store(self.path,state)
        for name,value in (("verify_frozen",{}),("verify_evidence",None),("recover_test_counts",None)):
            replacement = patch.object(guided,name,return_value=value)
            replacement.start()
            self.addCleanup(replacement.stop)
        blockers = patch.object(guided,"qa_blockers",side_effect=lambda *_:[])
        blockers.start()
        self.addCleanup(blockers.stop)

    def seal(self):
        f = self.fixture
        f.start()
        f.batch()
        f.submit("independent-seal",session="session-1")
        return cycle.export(self.path)

    def test_sealed_candidate_and_tamper_show_current_results_only(self):
        pending = self.refresh()
        self.assertEqual(pending["phase"],4)
        self.assertFalse(pending["release"]["eligible"])
        report = self.seal()
        before = self.refresh()
        self.assertEqual(before["independent"]["coverage"]["measurements"],dict(checked=6,total=6))
        self.assertFalse(before["release"]["eligible"])
        self.assertEqual(before["candidate"],report["report"]["candidate"])
        html = self.home/before["links"]["comparison"]
        original = html.read_bytes()
        html.unlink()
        restored = self.refresh()
        self.assertEqual(restored["links"]["comparison"],before["links"]["comparison"])
        self.assertEqual(html.read_bytes(),original)
        html.write_text("Changed report",encoding="utf-8")
        receipt_path = html.parent/"visual-receipt.json"
        receipt = vs.load(receipt_path)
        receipt["files"]["comparison.html"] = vs.file_hash(html)
        vs.save(receipt_path,receipt)
        self.assertFalse(dashboard.available(self.root,guided.load(self.path))["available"])
        after = self.refresh()
        self.assertNotIn("comparison",after["links"])
        self.assertEqual(html.read_text(encoding="utf-8"),"Changed report")
        html.write_bytes(original)
        (self.fixture.fixture.folder/"review.png").write_bytes(b"changed receipt")
        self.assertFalse(dashboard.available(self.root,guided.load(self.path))["available"])
        reopened = self.refresh()
        self.assertIsNone(reopened["candidate"])
        self.assertEqual(reopened["independent"]["coverage"],{})
        self.assertEqual(reopened["links"],{})

    def test_eligible_candidate_waits_for_separate_permission(self):
        report = self.seal()
        self.fixture.submit("independent-complete",session="session-1",sha256=report["sha256"])
        actual = self.refresh()
        self.assertEqual(actual["phase"],5)
        self.assertTrue(actual["release"]["eligible"])
        self.assertEqual(actual["release"]["permission"],"none")
        self.assertTrue(actual["links"]["visualPdf"].endswith(".pdf"))
        self.assertEqual(actual["candidate"],report["report"]["candidate"])
        self.assertEqual(actual["source"],self.fixture.fixture.source["sha256"])
        self.assertFalse(actual["release"]["deliveryEligible"])
        self.assertFalse((self.root/"AGENTS.md").exists())
        self.assertNotIn("phase5Grant",guided.load(self.path))

    def test_late_staleness_cannot_keep_earlier_delivery_success(self):
        report = self.seal()
        self.fixture.submit("independent-complete",session="session-1",sha256=report["sha256"])
        state = guided.load(self.path)
        with patch.object(guided,"status",return_value={"evidenceIssue":"Changed source"}):
            projected,sealed = owner_results.projection(self.root,self.path,state,{"result":"verified"})
        self.assertIsNone(sealed)
        self.assertFalse(projected["release"]["eligible"])
        self.assertEqual(projected["release"]["permission"],"none")
        self.assertNotIn("passed",projected["release"]["outcome"])
