"""Offline controller tests. The separate package tests exercise real file generators and checks."""

import base64
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "web-style-system" / "scripts"))
import guided
import implementation_evidence as evidence


PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/aWQAAAAASUVORK5CYII=")


def historical_checkpoint(path, root, owner, *, simple=False):
    """Recreate the pre-V12 on-disk shape. No legacy creation switch in the skill."""
    state = guided.init(path, root, owner, simple=simple)
    state["schema"] = "guided/1"
    del state["workflowVersion"], state["tracking"]["workflowVersion"]
    guided.store(path, state)
    return state


class GuidedTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "review.json"
        self.bundles = {}
        historical_checkpoint(self.path, self.root, "Fictional owner")
        receipt_reader = patch.object(guided, "inspect_bundle", side_effect=lambda r, p, d, *a: deepcopy(self.bundles[d["folder"]]))
        receipt_reader.start()
        self.addCleanup(receipt_reader.stop)
        # File digests remain real here. Package-specific build and PDF inspection checks have their own tests.
        def verify(root, approval):
            for receipt in approval["bundle"]["artifacts"].values():
                if guided.file_hash(root / receipt["path"]) != receipt["sha256"]:
                    raise ValueError("Frozen file changed")
        checker = patch.object(guided, "verify_frozen", side_effect=verify)
        checker.start()
        self.addCleanup(checker.stop)
        pdf = patch.object(guided, "pdf_page_text", return_value="body label title caption link")
        self.pdf_text = pdf.start()
        self.addCleanup(pdf.stop)

    def state(self):
        return guided.load(self.path)

    def apply(self, event_type, **args):
        return guided.apply(self.path, dict(type=event_type, atRevision=self.state()["revision"], **args))

    def package(self, version, ids, size="16px", **extra):
        phase = self.state()["phase"]
        folder = self.root / version
        folder.mkdir()
        files = {}
        for name, body in {"page-1.png": PIXEL, "brief.pdf": version.encode(), "inspection.json": b"{}"}.items():
            path = folder / name
            path.write_bytes(body)
            key = {"brief.pdf": "pdf", "inspection.json": "inspection"}.get(name, name)
            files[key] = dict(path=version + "/" + name, sha256=guided.file_hash(path))
        descriptor = dict(folder=version, inspection=version + "/inspection.json")
        if phase == 1:
            (folder / "source.json").write_text(json.dumps({"sheets":[
                {"title":k, "callouts":[{"ruleId":k}], "image":"page-1.png"} for k in ids]}))
            descriptor["manifest"] = version + "/source.json"
        if phase == 2:
            descriptor["plan"] = version + "/plan.json"
        if phase == 3:
            descriptor["environment"] = "Fictional test environment"
            descriptor["releaseScope"] = "Fictional caption fix"
        items = {k: {"id": k, "styles": {"font-size":"var(--ordinary)"}, "evidence": [{"path":"page-1.png"}]} for k in ids}
        dec = self.state()["decisions"].values()
        fixes = {m: {"id":m} for d in dec if d["choice"] == "approved" for m in d["members"]}
        if phase == 2:
            for d in dec:
                for m in set(d["members"]).intersection(items):
                    status = {"approved":"accepted", "retained":"retained", "deferred":"deferred"}.get(d["choice"])
                    if status:
                        items[m].update(recommendationStatus=status,
                                        recommendationDecision={"scope":d["scope"], "by":"Fictional owner"})
        self.bundles[version] = dict(phase=phase, owner="Fictional owner", descriptor=descriptor,
            artifacts=files, version=version, itemIds=ids, items=items, pageCount=1, fixes=fixes,
            tokens=[{"name":"--ordinary","value":size}],
            decisionHistory=guided.decision_export(self.state()) if phase < 3 else [], **extra)
        return descriptor

    def present(self, ids=("body", "label"), dependent=False):
        rows = [dict(id=k, members=[k], name=k, scope="fictional exhibit", terms=k + " appearance",
                     dependsOn=[ids[0]] if dependent and i else []) for i, k in enumerate(ids)]
        desc = self.package("initial" + str(self.state()["phase"]), list(ids))
        self.apply("present", bundle=desc, items=rows)

    def show(self, key, **kwargs):
        desc = kwargs.get("bundle") or self.state()["initial"]["descriptor"]
        return self.apply("show", id=key, visual=desc["folder"] + "/page-1.png", pdfPage=1, **kwargs)

    def choose(self, key, choice="approve", reply="Yes", **kwargs):
        return self.apply("choose", id=key, choice=choice, reply=reply,
                          messageRef="message-" + str(self.state()["revision"]), **kwargs)

    def final(self, version=None, **kwargs):
        state = self.state()
        desc = self.package(version or "final" + str(state["phase"]), state["initial"]["itemIds"], **kwargs)
        return self.apply("final", bundle=desc)

    def approve(self, ids, advance=True, reply="Yes"):
        return self.apply("approve", ids=ids, scope="fictional exhibit", advance=advance, reply=reply,
                          messageRef="message-" + str(self.state()["revision"]))

    def select(self, keys):
        for key in keys:
            self.show(key)
            self.choose(key)

    def to_audit(self):
        self.present()
        self.select(["body","label"])
        self.final()
        self.approve(["body"])

    def report(self, name, verified=True, ids=("caption",), **extra):
        count = len(ids) if verified else 0
        coverage = dict(verified=count, total=len(ids), ownerAcceptance={"status":"pending"},
                        states=dict(verified=count, selected=len(ids)),
                        requiredChecks={"security":verified,"regression":verified},
                        tests=dict(passed=int(verified), failed=0, skipped=0, blocked=0))
        desc = self.package(name, list(ids), coverage=coverage, **extra)
        report = self.bundles[name]
        folder = self.root/name

        def save(key, filename, data):
            path = folder/filename
            path.write_bytes(data)
            file = name+"/"+filename
            report["artifacts"][key or "evidence:"+file] = dict(path=file,sha256=guided.file_hash(path))
            return file

        source = evidence.source_checkpoint(self.root, [name+"/brief.pdf"])
        desc["sourceCheckpoint"] = save(None,"source.json",json.dumps(source).encode())
        report["sourceSha256"] = source["sha256"]
        captions = []
        report["pdfComparisons"] = []
        for key in ids:
            item = report["items"][key]
            item.update(status="verified" if verified else "blocked", reason="Missing mobile capture")
            if verified:
                ref = save(None,key+"-approved.png",PIXEL)
                actual = save(None,key+"-implemented.png",PIXEL)
                item.update(visualEvidence=[ref,actual])
                captions.append(dict(findingId=key,checkId="phone",reference=ref,actual=actual))
                report["pdfComparisons"].append(dict(findingId=key,checkId="phone",page=1,method="matched embedded pair"))
        save("build","implementation-inputs.json",json.dumps(dict(captions=captions)).encode())
        return desc

    def accept_review(self):
        self.assertIn("Phase 3",guided.owner_message(self.path))
        return self.apply("accept",reply="I approve Phase 3.",messageRef="accept-"+str(self.state()["revision"]))

    def to_implementation(self):
        self.to_audit()
        self.present(("caption",))
        self.select(["caption"])
        self.final()
        self.approve(["caption"])

    def handoff(self, view, mode, phase, artifact):
        card = view["continuation"]
        self.assertEqual(card["mode"], mode)
        self.assertIn(phase, card["nextPhase"])
        self.assertIn(artifact, card["prompt"])
        for key in ("completed", "purpose", "deliverables", "recommendation"):
            self.assertTrue(card[key])
        self.assertEqual(card, guided.status(self.path)["continuation"])
        return card["prompt"]

    def four_choice_review(self):
        ids = ["body", "label", "title", "caption"]
        self.present(ids)
        self.select(ids)
        desc = self.package("standard-4", ids)
        draft = self.root/"standard-4/AI-AUDIT-PROMPT.md"
        draft.write_text("Frozen draft. Approval pending.")
        self.bundles["standard-4"]["artifacts"]["handoff"] = dict(
            path="standard-4/AI-AUDIT-PROMPT.md", sha256=guided.file_hash(draft))
        self.apply("final", bundle=desc)
        return ids, draft

    def test_four_choices_two_routes_one_scope(self):
        self.apply("checkpoint", completed=[], remaining=["Compare visitor pages"],
                   handoffContext={"project":"Harbor Museum", "branch":"exhibit",
                                   "auditOnly":True, "restrictions":["Local fixtures only"]})
        ids, draft = self.four_choice_review()
        digest = guided.file_hash(draft)
        held = self.approve(ids, False, "I approve this exact standard only")
        card = held["continuation"]
        reply = card["ownerReply"]
        self.assertEqual(card["shortReply"], "Proceed to Phase 2, audit only.")
        for phrase in ("Continue in this chat", "recommended", "Start a new chat or switch assistants",
                       "Proceed to Phase 2, audit only.", "Harbor Museum", "unchanged"):
            self.assertIn(phrase, reply)
        for phrase in ("standard-4", "PAGE-AUDIT.pdf", "mismatches"):
            self.assertNotIn(phrase,reply)
            self.assertIn(phrase,card["prompt"])
        self.assertEqual(len(held["approvals"]["1"]["ids"]),4)
        full = Path(card["handoffPath"])
        self.assertIn(full.as_uri(), reply)
        receipt = Path(card["approvalPath"])
        self.assertNotIn(receipt.as_uri(), reply)
        self.assertIn(receipt.name, full.read_text(encoding="utf-8"))
        self.assertIn(held["approvals"]["1"]["at"], receipt.read_text(encoding="utf-8"))
        body = full.read_text(encoding="utf-8")
        for value in (str(self.root), str(self.path), "exhibit", "standard-4", "Local fixtures only",
                      "Compare visitor pages", "Harbor Museum", "No application edits", "PAGE-AUDIT.pdf",
                      "standard-4/brief.pdf", "AI-AUDIT-PROMPT.md", digest, receipt.name, *ids):
            self.assertIn(value, body)
        self.assertEqual(guided.file_hash(draft), digest)
        self.assertEqual(guided.status(self.path)["continuation"], card)
        self.assertNotIn("continuation", self.apply("pause"))
        self.assertNotIn("continuation", guided.status(self.path))
        resumed = guided.steering(self.path, "resume", "Resume")
        self.assertEqual(resumed["continuation"]["shortReply"], card["shortReply"])
        self.assertEqual(full.read_text(encoding="utf-8"), body)
        with self.assertRaises(ValueError):
            self.apply("proceed", reply=body, messageRef="artifact")
        with self.assertRaises(ValueError):
            self.apply("proceed", reply="Proceed to Phase 2?", messageRef="maybe")
        started = self.apply("proceed", reply=card["shortReply"], messageRef="real-owner-message")
        self.assertEqual(started["step"], "audit")
        self.assertNotIn("shortReply", started["continuation"])
        self.assertNotIn("Continue in this chat", started["continuation"]["ownerReply"])
        self.assertEqual(guided.active_approval(self.path, 1)[1]["ids"], ids)
        self.present(("caption",))
        self.select(["caption"])
        self.assertNotIn("implementation?", self.final()["question"])
        with self.assertRaises(ValueError):
            self.approve(["caption"], True)
        plan = self.approve(["caption"], False, "I approve the plan only")
        self.assertIn("separately", plan["continuation"]["ownerReply"])
        self.assertNotIn("shortReply", plan["continuation"])
        self.assertNotIn("~~~", plan["continuation"]["ownerReply"])
        with self.assertRaises(ValueError):
            self.apply("proceed", reply="Proceed to Phase 3", messageRef="limited")

    def test_audit_only_reply_is_never_implementation_permission(self):
        self.to_audit()
        self.present(("caption",))
        self.select(["caption"])
        self.final()
        self.approve(["caption"], False, "I approve the plan only")
        with self.assertRaises(ValueError):
            self.apply("proceed", reply="Proceed to Phase 2, audit only.", messageRef="audit")
        self.assertEqual(self.state()["step"], "held")

    def test_partial_scope_corrupt_handoff_and_ambiguous_continuation(self):
        self.apply("checkpoint", completed=[], remaining=["Review"], handoffContext={
            "branch":"test-review", "project":"Sample", "restrictions":["Read only"], "auditOnly":True})
        ids, draft = self.four_choice_review()
        result = self.approve(ids[:2], False, "I approve the selected rules")
        card = result["continuation"]
        file = Path(card["handoffPath"])
        body = file.read_text(encoding="utf-8")
        self.assertIn("body appearance", body)
        self.assertNotIn("title appearance", body)
        self.assertEqual(result["approvals"]["1"]["ids"], ids[:2])
        self.assertIn("selected", card["ownerReply"])
        with self.assertRaises(ValueError):
            self.apply("proceed", reply="Proceed maybe", messageRef="ambiguous")
        file.write_text("changed", encoding="utf-8")
        retry = guided.status(self.path)["continuation"]
        self.assertNotIn("handoffPath", retry)
        self.assertIn("Restore", retry["handoffIssue"])
        self.assertEqual(file.read_text(), "changed")
        draft.write_text("changed frozen evidence")
        self.assertIn("evidenceIssue", guided.status(self.path))
        with self.assertRaises(ValueError):
            self.apply("proceed", reply=card["shortReply"], messageRef="stale")

    def test_standards_only_offer_read_only_audit_then_resume_without_duplicate_approval(self):
        self.apply("checkpoint", completed=[], remaining=["Review"], handoffContext={
            "project":"Harbor Museum", "restrictions":["Existing exhibit branch", "No publishing"]})
        self.present()
        self.select(["body"])
        self.choose("label", "defer", "Leave this for later", visualGap="Missing view")
        self.final("approved-sheet-7")
        held = self.approve(["body"], advance=False, reply="I approve the standard only")
        prompt = self.handoff(held, "request", "Phase 2", "PAGE-AUDIT.pdf")
        for value in ("Harbor Museum", "approved-sheet-7", "body", "label", "fictional exhibit",
                      "Existing exhibit branch", "No publishing", "No application edits"):
            self.assertIn(value, prompt)
        with self.assertRaises(ValueError):
            guided.active_approval(self.path, 1)
        self.assertNotIn("continuation", guided.steering(self.path, "stop", "stop"))
        self.assertNotIn("continuation", guided.status(self.path))
        resumed = guided.steering(self.path, "resume", "Resume")
        prompt = self.handoff(resumed, "request", "Phase 2", "AI-HANDOFF.md")
        started = self.apply("proceed", reply=prompt, messageRef="owner-audit")
        self.handoff(started, "continue", "Phase 2", "page-audit.json")
        self.assertEqual(guided.active_approval(self.path, 1)[1]["ids"], ["body"])
        self.assertNotIn("continuation", self.apply("operation-start", id="audit", description="Review"))
        self.apply("operation-end", id="audit", outcome="done")
        (self.root/"approved-sheet-7/brief.pdf").write_bytes(b"changed")
        invalid = guided.status(self.path)
        self.assertIn("evidenceIssue", invalid)
        self.assertNotIn("continuation", invalid)
        self.assertIn("Read only", invalid["recoveryPrompt"])

    def test_direct_approval_and_legacy_recovery_use_the_verified_project(self):
        self.present()
        self.select(["body", "label"])
        descriptor = self.package("gallery", ["body", "label"])
        manifest = self.root/descriptor["manifest"]
        document = json.loads(manifest.read_text())
        document["project"] = {"name":"Lantern Hall"}
        manifest.write_text(json.dumps(document))
        self.bundles["gallery"]["artifacts"]["manifest"] = dict(
            path=descriptor["manifest"], sha256=guided.file_hash(manifest))
        self.apply("final", bundle=descriptor)
        view = self.approve(["body"])
        prompt = self.handoff(view, "continue", "Phase 2", "PAGE-AUDIT.pdf")
        self.assertIn("Lantern Hall", prompt)
        self.assertIn("body appearance", prompt)
        self.assertNotIn("label appearance", prompt)
        self.assertNotIn("question", view)

    def test_plan_only_offer_and_selected_implementation(self):
        self.to_audit()
        self.present(("caption",))
        self.select(["caption"])
        self.final()
        prompt = self.handoff(self.approve(["caption"], False, "I approve the plan only"),
                              "request", "Phase 3", "IMPLEMENTATION-REVIEW.pdf")
        self.assertIn("caption", prompt)
        self.assertIn("final1", prompt)
        self.assertIn("final2", prompt)
        with self.assertRaises(ValueError):
            guided.active_approval(self.path, 2)
        self.handoff(self.apply("proceed", reply=prompt, messageRef="owner-fixes"),
                     "continue", "Phase 3", "AI-RELEASE-PROMPT.md")

    def test_release_report_recovers_without_repeating_release(self):
        self.to_implementation()
        review = self.apply("finish", bundle=self.report("delivery"))
        self.assertFalse(review["qa"]["eligible"])
        self.assertNotIn("deploy", review["question"].lower())
        report = self.accept_review()
        prompt = self.handoff(report, "release-review", "Phase 4", "RELEASE-HANDOFF.pdf")
        for text in ("Fictional test environment", "Fictional caption fix", "delivery", "Read only"):
            self.assertIn(text, prompt)
        self.assertIn("question", report)
        pdf = self.root/"RELEASE-HANDOFF.pdf"
        pdf.write_bytes(b"%PDF-fictional")
        end = self.apply("release-report", path=pdf.name, outcome="simulated")
        self.assertNotIn("question", end)
        self.assertFalse(end["qa"]["eligible"])
        self.assertNotIn("continuation",end)
        self.assertFalse(end["ready"])
        self.assertEqual(self.state()["releaseReport"]["sha256"],guided.file_hash(pdf))
        guided.steering(self.path, "stop", "stop")
        recovered = guided.steering(self.path, "resume", "Resume")
        self.assertEqual(self.state()["releaseReport"]["outcome"],"simulated")
        self.assertEqual(recovered["ownerReply"],end["ownerReply"])
        self.assertNotIn("continuation", recovered)
        self.assertNotIn("question", recovered)
        with self.assertRaises(ValueError):
            self.apply("deploy")
        pdf.write_bytes(b"changed")
        self.assertNotIn("continuation", guided.status(self.path))

    def test_operator_delivery_record_does_not_establish_availability(self):
        self.to_implementation()
        self.apply("finish", bundle=self.report("delivery"))
        review = self.accept_review()
        request = review["continuation"]["shortReply"]
        self.assertIn(request,guided.owner_message(self.path))
        permission = dict(reply=request,messageRef="later-release-authorization")
        with self.assertRaises(ValueError):
            self.apply("release-report", path="../outside.pdf", outcome="delivered", **permission)
        (self.root/"release.pdf").write_bytes(b"%PDF-test")
        with self.assertRaises(ValueError):
            self.apply("release-report", path="release.pdf", outcome="delivered")
        view = self.apply("release-report", path="release.pdf", outcome="delivered", **permission)
        self.assertNotIn("continuation", view)
        self.assertFalse(view["ready"])
        self.assertIn("cannot confirm",view["ownerReply"])
        self.assertEqual(self.state()["releaseReport"]["outcome"],"delivered")
        self.assertNotIn("question", view)

    def test_missing_verification_never_recommends_deployment(self):
        self.to_implementation()
        view = self.apply("finish", bundle=self.report("blocked", verified=False))
        self.handoff(view, "recover", "Phase 3", "recheck results")
        self.assertNotIn("question", view)
        with self.assertRaises(ValueError):
            self.apply("release-report", path="blocked/brief.pdf", outcome="delivered")

    def test_resume_reports_actual_decision_and_remaining_work(self):
        self.assertIsNone(guided.status(self.path)["progress"]["reviewedChecks"])
        self.assertIn("unknown", guided.status(self.path)["progress"]["summary"])
        self.to_audit()
        self.present(("caption", "link"))
        self.choose("caption", "defer", "Defer caption", visualGap="Missing the restricted view")
        stopped = guided.steering(self.path, "stop", "Stop")
        self.assertNotIn("question", stopped)
        self.apply("checkpoint", completed=["Caption"], remaining=["Link"])
        resumed = guided.steering(self.path, "resume", "Resume")
        self.assertEqual(resumed["phase"], 2)
        self.assertEqual(resumed["lastDecision"]["id"], "caption")
        self.assertEqual(resumed["lastDecision"]["choice"], "defer")
        self.assertEqual(resumed["progress"]["openDecisions"], 1)
        self.assertEqual(resumed["progress"]["inspectedPdfPages"], 1)
        self.assertIn("link", resumed["nextAction"])
        self.assertEqual(resumed["approvals"]["1"]["ids"], ["body"])
        self.assertIsNone(resumed["progress"]["tests"]["passed"])

    def test_blocked_report_is_available_and_reverified_in_a_new_version(self):
        self.to_implementation()
        desc = self.report("blocked", False)
        end = self.apply("finish", bundle=desc)
        self.assertNotIn("question", end)
        self.assertEqual(end["package"]["version"], "blocked")
        self.assertTrue(end["qa"]["reportComplete"])
        self.assertFalse(end["qa"]["eligible"])
        self.assertIn("Missing mobile capture", end["qa"]["blockers"][0])
        self.assertIn("recheck", end["nextAction"])
        self.assertEqual((end["progress"]["verifiedFixes"], end["progress"]["selectedFixes"]), (0, 1))
        self.assertEqual(end["progress"]["ownerAcceptance"], "pending")
        self.assertEqual(end["lastDecision"]["ids"], ["caption"])
        guided.steering(self.path, "stop", "Stop")
        with self.assertRaisesRegex(ValueError, "stopped"):
            self.apply("recheck", reason="Add mobile capture")
        self.assertNotIn("question", guided.steering(self.path, "resume", "Resume"))
        self.apply("recheck", reason="Add mobile capture")
        self.assertEqual(guided.active_approval(self.path, 2)[1]["ids"], ["caption"])
        with self.assertRaisesRegex(ValueError, "new version"):
            self.apply("finish", bundle=desc)
        done = self.apply("finish", bundle=self.report("verified"))
        self.assertFalse(done["qa"]["eligible"])
        self.assertEqual(done["step"],"implementation-review")
        done = self.accept_review()
        self.assertTrue(done["qa"]["eligible"])
        self.assertIn("verified", done["question"])
        self.assertTrue((self.root/"blocked"/"brief.pdf").is_file())

    def test_stale_evidence_suppresses_qa_question_on_status_and_resume(self):
        self.to_implementation()
        self.apply("finish", bundle=self.report("delivery"))
        (self.root/"delivery"/"brief.pdf").write_bytes(b"revised")
        status = guided.status(self.path)
        self.assertNotIn("question", status)
        self.assertFalse(status["qa"]["eligible"])
        self.assertIn("recheck", status["nextAction"])
        guided.steering(self.path, "stop", "Stop")
        self.assertNotIn("question", guided.steering(self.path, "resume", "Resume"))
        self.apply("recheck", reason="Refresh source evidence")
        self.assertEqual(self.state()["step"], "implement")

    def test_missing_coverage_cannot_trigger_a_deployment_question(self):
        self.to_implementation()
        result = self.apply("finish", bundle=self.package("old", ["caption"]))
        self.assertIsNone(result["progress"]["verifiedFixes"])
        self.assertNotIn("question", result)

    def test_target_rules_and_failed_tests_hold_even_verified_reports(self):
        self.to_implementation()
        desc = self.report("limited", qaBlockers=["Project requires approval before QA"])
        self.bundles["limited"]["coverage"]["tests"]["failed"] = 1
        result = self.apply("finish", bundle=desc)
        self.assertNotIn("question", result)
        self.assertIn("Project requires approval before QA", result["qa"]["blockers"])
        self.assertEqual(result["progress"]["tests"]["failed"], 1)
        self.assertFalse(result["qa"]["eligible"])

    def test_cannot_record_a_decision_on_stale_approval_or_missing_package_evidence(self):
        self.to_audit()
        self.present(("caption",))
        self.show("caption")
        receipt = self.root / "initial2" / "inspection.json"
        receipt.unlink()
        status = guided.status(self.path)
        self.assertIn("evidenceIssue", status)
        self.assertNotIn("shown", status)
        with self.assertRaises((ValueError, OSError)):
            self.choose("caption")
        receipt.write_bytes(b"{}")
        (self.root / "final1" / "brief.pdf").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Frozen"):
            self.choose("caption")
        self.assertEqual(guided.status(self.path)["current"], "caption")

    def test_old_checkpoints_can_recover_test_counts_without_rewriting_history(self):
        self.to_implementation()
        desc = self.report("legacy")
        (self.root / "fixture.css").write_text(".caption { color: navy }")
        source = evidence.source_checkpoint(self.root, ["fixture.css"])
        folder = self.root / "legacy"
        (folder / "source.json").write_text(json.dumps(source))
        (folder / "result.txt").write_text("Fictional check passed")
        output = dict(path="legacy/result.txt", sha256=guided.file_hash(folder / "result.txt"))
        cases = [dict(id="one", kind="automated", status="passed", result="Fictional check", evidence=output)]
        (folder / "tests.json").write_text(json.dumps(dict(cases=cases, sourceSha256=source["sha256"])))
        for filename in ("source.json", "tests.json", "result.txt"):
            name = "legacy/" + filename
            self.bundles["legacy"]["artifacts"]["evidence:" + name] = dict(
                path=name, sha256=guided.file_hash(folder / filename))
        desc.update(testResults="legacy/tests.json", testEvidence=[output["path"]], sourceCheckpoint="legacy/source.json")
        self.bundles["legacy"]["sourceSha256"] = source["sha256"]
        self.apply("finish", bundle=desc)
        checkpoint = self.state()
        checkpoint["final"]["coverage"].pop("tests")
        guided.store(self.path, checkpoint)
        result = guided.status(self.path)
        self.assertEqual(result["progress"]["tests"]["passed"], 1)
        # An old general pass cannot prove that security and regression checks ran.
        self.assertNotIn("question", result)
        self.assertFalse(result["qa"]["eligible"])
        self.assertIn("security"," ".join(result["qa"]["blockers"]))
        self.assertEqual(self.state(), checkpoint)
        (self.root / "fixture.css").write_text(".caption { color: blue }")
        self.assertNotIn("question", guided.status(self.path))
        self.assertEqual(self.state(), checkpoint)

    def test_eligible_report_does_not_grant_recheck_and_unverified_consumers_hold_qa(self):
        self.to_implementation()
        desc = self.report("mixed")
        self.bundles["mixed"]["coverage"]["states"] = dict(verified=2, selected=3)
        result = self.apply("finish", bundle=desc)
        self.assertNotIn("question", result)
        self.apply("recheck", reason="Verify every selected consumer")
        self.apply("finish", bundle=self.report("all"))
        self.accept_review()
        with self.assertRaisesRegex(ValueError, "deployment decision"):
            self.apply("recheck", reason="Ignore the approved limit")

    def test_guided_end_to_end_recovery_partial_and_deployment_boundary(self):
        self.to_audit()
        root, frozen = guided.active_approval(self.path, 1)
        self.assertEqual((root, frozen["ids"]), (self.root, ["body"]))
        self.assertEqual(frozen["decisionScopes"], {"body":"fictional exhibit"})
        self.present(("caption", "link"))
        self.select(["caption"])
        self.choose("link", "defer", "Defer the link", visualGap="Missing the restricted view")
        self.final()
        with self.assertRaisesRegex(ValueError, "individually approved"):
            self.approve(["link"])
        self.assertEqual(self.approve(["caption"])["step"], "implement")
        with self.assertRaisesRegex(ValueError, "selected findings"):
            self.apply("operation-start", id="edit", ids=["link"], description="Unselected")
        self.apply("operation-start", id="edit", ids=["caption"], description="Modify the fictional caption")
        self.apply("operation-end", id="edit", outcome="Completed and checked")
        desc = self.report("delivery")
        end = self.apply("finish", bundle=desc)
        self.assertEqual(end["step"],"implementation-review")
        self.assertFalse(end["qa"]["eligible"])
        end = self.accept_review()
        self.assertIn("Fictional test environment", end["question"])
        self.assertIn("delivery", end["question"])
        self.assertIn("Fictional caption fix", end["question"])
        self.assertEqual(end["step"], "deployment-question")
        with self.assertRaisesRegex(ValueError, "Deployment"):
            self.apply("deploy")

    def test_one_visual_one_decision_no_implicit_or_recycled_approvals(self):
        self.present()
        with self.assertRaisesRegex(ValueError, "working visual"):
            self.choose("body")
        with self.assertRaisesRegex(ValueError, "current decision"):
            self.show("label")
        self.show("body")
        with self.assertRaisesRegex(ValueError, "Questions"):
            self.choose("body", reply="Why is it larger?")
        with self.assertRaisesRegex(ValueError, "Next only"):
            self.choose("body", reply="Next")
        self.apply("visual-failed", id="body", reason="Image did not display")
        with self.assertRaisesRegex(ValueError, "working visual"):
            self.choose("body")
        self.show("body", nextMeansApprove=True)
        self.choose("body", reply="Next")
        with self.assertRaisesRegex(ValueError, "Individual decisions"):
            self.approve(["body"])
        self.select(["label"])
        self.final()
        for reply in ["Yes but don't start yet", "Yes, not now", "Looks good, but wait",
                      "Yes to the standard, no to Phase 2.", "Approved, but skip Phase 2.", "Yes to the standard.",
                      "When is this approved", "Next", "No thanks"]:
            with self.subTest(reply=reply), self.assertRaises(ValueError):
                self.approve(["body"], reply=reply)
        ref = next(r["event"]["messageRef"] for r in self.state()["journal"] if r["event"]["type"] == "choose")
        with self.assertRaisesRegex(ValueError, "already been used"):
            self.apply("approve", ids=["body"], scope="exhibit", advance=True, reply="Yes", messageRef=ref)
        held = self.approve(["body"], advance=False, reply="I approve the standard only")
        self.assertEqual(held["step"], "held")
        with self.assertRaisesRegex(ValueError, "not currently authorized"):
            guided.active_approval(self.path, 1)
        self.assertEqual(self.apply("proceed", reply="Please start Phase 2", messageRef="separate")["phase"], 2)

    def test_trailing_quit_outranks_a_final_approval(self):
        self.present(("body",))
        self.select(["body"])
        self.final()
        for reply in ("Yes, quit.", "Yes, stop.", "Looks good but please stop"):
            with self.subTest(reply=reply):
                self.assertTrue(self.approve(["body"], reply=reply)["stopped"])
                self.assertEqual(self.state()["approvals"], {})
                guided.steering(self.path, "resume", "Resume")

    def test_decision_visual_matches_pdf_page_and_rule_not_merely_sealed_bytes(self):
        self.present(("body", "caption"))
        unrelated = self.root / "initial1" / "unrelated.png"
        unrelated.write_bytes(PIXEL)
        with self.assertRaisesRegex(ValueError, "unrelated"):
            self.apply("show", id="body", visual="initial1/unrelated.png", pdfPage=1)
        state = self.state()
        state["initial"]["pageCount"] = 3
        guided.store(self.path, state)
        with self.assertRaisesRegex(ValueError, "page number disagree"):
            self.apply("show", id="body", visual="initial1/page-1.png", pdfPage=3)
        self.pdf_text.return_value = "caption only"
        with self.assertRaisesRegex(ValueError, "identifying this rule"):
            self.show("body")

    def test_reopen_revises_dependencies_and_compares_exact_token_values(self):
        self.present(("title", "caption"), dependent=True)
        self.select(["title", "caption"])
        self.apply("reopen", id="title", reason="Owner wants a larger title")
        self.assertEqual(self.state()["decisions"]["caption"]["choice"], "pending")
        self.show("title")
        request = "Yes but change the size to 18px"
        before = self.state()
        for reply in (request, "Approved, provided that the title is larger", "Yes, please make it larger"):
            with self.subTest(reply=reply), self.assertRaisesRegex(ValueError, "revision"):
                self.choose("title", reply=reply)
        self.assertEqual(before, self.state())
        self.choose("title", "adjust", request, amendment="Use 18px")
        rule = self.state()["decisions"]["title"]["expected"]
        self.apply("revise", id="title", expected=rule, tokens={"--ordinary":"18px"}, scope="Exhibit title", terms="18px title")
        with self.assertRaisesRegex(ValueError, "fresh working package"):
            self.show("title")
        rev = self.package("revision", ["title","caption"], size="18px")
        self.show("title", bundle=rev)
        self.choose("title")
        self.select(["caption"])
        with self.assertRaisesRegex(ValueError, "token's value changed"):
            self.final("stale-title")
        with self.assertRaisesRegex(ValueError, "caption"):
            self.final("stale-caption", size="18px")
        self.apply("reopen", id="caption", reason="It shares the title token")
        self.show("caption")
        self.choose("caption", "defer", "Defer it")
        self.assertEqual(self.final("reconciled", size="18px")["step"], "final")
        chosen = self.approve(["title"])["approvals"]["1"]
        self.assertEqual(chosen["decisionScopes"]["title"], "Exhibit title")
        history = chosen["bundle"]["decisionHistory"]["history"]
        self.assertTrue(any(row["event"]["type"] == "revise" for row in history))

    def test_deferred_owner_selection_and_no_fix_terminal(self):
        self.to_audit()
        self.present(("caption",))
        self.choose("caption", "defer", "Defer it", visualGap="Missing visual")
        self.assertEqual(self.final()["step"], "no-fixes")
        self.handoff(guided.status(self.path), "review", "Phase 2", "coverage")
        with self.assertRaises(ValueError):
            self.approve(["caption"])

    def test_no_rules_terminal(self):
        self.present(("body",))
        self.choose("body", "defer", "Defer", visualGap="No comparable view")
        self.assertEqual(self.final()["step"], "no-rules")
        self.handoff(guided.status(self.path), "review", "Phase 1", "coverage")

    def batch_cards(self, *ids):
        folder = self.state()["initial"]["descriptor"]["folder"]
        return [dict(id=key, visual=folder + "/page-1.png", pdfPage=1) for key in ids]

    def start_styles(self, count):
        ids = [f"R{i+1}" for i in range(count)]
        self.pdf_text.return_value = " ".join(ids)
        self.present(ids)
        return guided.status(self.path)["decisionQueue"]

    def test_hundred_and_switch_and_recover(self):
        q = self.start_styles(107)
        self.assertEqual(len(q["display"]),100)
        self.assertIn("R1–R100",q["summary"])
        self.apply("show-batch",cards=self.batch_cards(*q["display"]),nextMeansApprove=True)
        for reply in ("Not approved", "Approved except R7", "Maybe next", "Approved?"):
            with self.assertRaises(ValueError):
                self.apply("choose-batch",reply=reply,messageRef="unclear")
        q = self.apply("choose-batch",reply="Next",messageRef="100")["decisionQueue"]
        self.assertEqual((q["approved"], q["remaining"], q["display"][0]), (100,7,"R101"))
        self.apply("review-format",format="batch",reply="3 at a time",messageRef="3")
        self.apply("review-format",format="batch",reply="10 pages",messageRef="10")
        q = guided.status(self.path)["decisionQueue"]
        self.assertEqual((q["groupSize"],q["pageSize"]),(3,10))
        for i, words in enumerate(("Approved all","Aproved")):
            self.apply("show-batch",cards=self.batch_cards(*q["display"]))
            q = self.apply("choose-batch",reply=words,messageRef=str(i))["decisionQueue"]
        self.assertEqual(q["display"],["R107"])
        self.show("R107")
        self.assertEqual(self.choose("R107","reject","Reject R107")["step"],"rebuild")
        self.assertEqual(self.state()["decisions"]["R107"]["choice"],"rejected")
        self.assertFalse(self.state()["approvals"])

    def test_switch_with_approval_keeps_individual_records(self):
        q = self.start_styles(7)
        self.apply("review-format", format="batch", reply="3 at a time", messageRef="three")
        self.apply("show-batch",cards=self.batch_cards("R1","R2","R3"))
        view = self.apply("choose-batch",reply="Approved; 2 at a time",pace="2 at a time",messageRef="combined")
        self.assertEqual(view["decisionQueue"]["display"],["R4","R5"])
        self.assertEqual(len(self.state()["journal"][-1]["event"]["choices"]),3)

    def test_unannounced_next_cannot_approve_a_group(self):
        q = self.start_styles(5)
        self.apply("show-batch",cards=self.batch_cards(*q["display"]))
        with self.assertRaises(ValueError):
            self.apply("choose-batch",reply="Next",messageRef="no")
        q = self.apply("choose-batch",reply="Approved",messageRef="ok")["decisionQueue"]
        self.assertEqual((q["approved"],q["remaining"]),(5,0))

    def test_zero_skips_pace(self):
        queue = self.start_styles(0)
        self.assertEqual((queue["total"], queue["display"], queue["askPace"]), (0, [], False))
        self.assertEqual(self.state()["step"], "rebuild")

    def test_one_direct_and_late_discovery(self):
        queue = self.start_styles(1)
        self.assertEqual(queue["display"], ["R1"])
        self.assertFalse(queue["askPace"])
        self.show("R1")
        self.choose("R1", reply="Approve R1 at 16px")
        desc = self.package("expanded", ["R1", "R7"])
        items = [dict(id=k, members=[k], name=k, scope="fictional exhibit", terms=k+" appearance")
                 for k in ("R1", "R7")]
        with self.assertRaisesRegex(ValueError, "reviewed terms"):
            self.apply("extend-review", bundle=desc, items=[dict(items[0],scope="other"),items[1]])
        q = self.apply("extend-review", bundle=desc, items=items)["decisionQueue"]
        self.assertEqual((q["total"], q["remaining"], q["display"]), (2, 1, ["R7"]))
        self.assertIn("so far (R1, R7)", q["opening"])
        self.assertEqual(self.state()["decisions"]["R1"]["choice"], "approved")

    def test_five_pace_only_partial_switch_and_resume(self):
        q = self.start_styles(5)
        self.assertFalse(q["askPace"])
        self.assertEqual(q["groupSize"], 100)
        self.assertIn("R1–R5", q["opening"])
        self.show("R1")
        q = self.apply("review-format", format="batch", reply="Five at a time", messageRef="pace")["decisionQueue"]
        self.assertEqual(q["remaining"], 5)
        self.assertEqual(q["display"], ["R1","R2","R3","R4","R5"])
        self.apply("show-batch", cards=self.batch_cards(*q["display"]))
        answers = [dict(id="R1", choice="approve", quote="Approve R1"),
                   dict(id="R3", choice="defer", quote="Defer R3")]
        self.apply("choose-batch", choices=answers, reply="Approve R1; Defer R3; R2?", messageRef="mix")
        guided.steering(self.path,"stop","pause")
        self.assertNotIn("decisionQueue", guided.status(self.path))
        guided.steering(self.path,"resume","resume")
        q = guided.status(self.path)["decisionQueue"]
        self.assertEqual((q["remaining"],q["display"]), (3, ["R2","R4","R5"]))
        q = self.apply("review-format", format="single", reply="One at a time", messageRef="switch")["decisionQueue"]
        self.assertEqual(q["display"], ["R2"])

    def test_pace_and_wrong_ids_are_not_approval(self):
        self.start_styles(5)
        self.show("R1")
        for reply in ("Yes, five at a time", "Approve all five", "Approve R2"):
            with self.assertRaisesRegex(ValueError, "displayed decision"):
                self.choose("R1", reply=reply)
        with self.assertRaisesRegex(ValueError, "Pace alone"):
            self.choose("R1", reply="Five", pace="Five")
        self.assertEqual(guided.status(self.path)["decisionQueue"]["remaining"], 5)
        self.apply("review-format", format="single", reply="One", messageRef="single")
        self.assertEqual(self.choose("R1")["decisionQueue"]["display"], ["R2"])

    def test_seven_combined_pace_and_answer(self):
        self.start_styles(7)
        self.show("R1")
        q = self.choose("R1", reply="Five at a time; approve R1 at 16px", pace="Five at a time")["decisionQueue"]
        self.assertEqual(q["display"], ["R2","R3","R4","R5","R6"])
        self.apply("show-batch", cards=self.batch_cards(*q["display"]))
        choices = [dict(id=k, choice="approve") for k in q["display"]]
        q = self.apply("choose-batch", choices=choices, reply="Approve all five", messageRef="five")["decisionQueue"]
        self.assertEqual((q["remaining"],q["display"]), (1, ["R7"]))
        self.show("R7")
        self.assertEqual(self.choose("R7")["step"], "rebuild")

    def test_seven_explicit_single_and_short_last_group(self):
        self.start_styles(7)
        self.apply("review-format",format="single",reply="One at a time",messageRef="single")
        self.show("R1")
        q = self.choose("R1", reply="Approve R1")["decisionQueue"]
        self.assertEqual(q["display"], ["R2"])
        self.apply("review-format",format="batch",reply="Five",messageRef="pace")
        self.apply("show-batch",cards=self.batch_cards("R2","R3","R4","R5","R6"))
        choices = [dict(id=f"R{i}",choice="approve",quote=f"Approve R{i}") for i in range(2,6)]
        q = self.apply("choose-batch",choices=choices,reply="; ".join(c["quote"] for c in choices),
                       messageRef="partial")["decisionQueue"]
        self.assertEqual(q["display"], ["R6","R7"])
        self.apply("show-batch",cards=self.batch_cards("R6","R7"))
        with self.assertRaisesRegex(ValueError, "five displayed"):
            self.apply("choose-batch",choices=[dict(id=k,choice="approve") for k in q["display"]],
                       reply="Approve all five",messageRef="bad")

    def test_batch_requires_owner_request_and_individual_visuals(self):
        self.present(("body", "label"))
        cards = self.batch_cards("body", "label")
        self.apply("review-format", format="single", reply="One", messageRef="single")
        with self.assertRaisesRegex(ValueError, "Request batch"):
            self.apply("show-batch", cards=cards)
        with self.assertRaisesRegex(ValueError, "clear owner request"):
            self.apply("review-format", format="batch", reply="What is a batch?", messageRef="question")
        self.apply("review-format", format="batch", reply="Can we see two at a time?", messageRef="format")
        with self.assertRaisesRegex(ValueError, "real PDF page"):
            self.apply("show-batch", cards=[cards[0], {**cards[1], "pdfPage": 90}])
        self.apply("show-batch", cards=cards)
        self.apply("visual-failed", id="label", reason="Could not open the second comparison")
        with self.assertRaisesRegex(ValueError, "Present the requested batch"):
            self.apply("choose-batch", reply="Approve both", messageRef="attempt", choices=[])
        self.apply("show-batch", cards=cards)
        choices = [{"id": key, "choice": "approve"} for key in ("body", "label")]
        with self.assertRaisesRegex(ValueError, "clause"):
            self.apply("choose-batch", choices=choices, reply="Yes", messageRef="vague")
        with self.assertRaisesRegex(ValueError, "exactly the displayed"):
            self.apply("choose-batch", choices=choices[:1], reply="Approve both", messageRef="wrong-map")
        result = self.apply("choose-batch", choices=choices, reply="Approve both", messageRef="both")
        self.assertEqual(result["step"], "rebuild")
        self.assertEqual(result["approvals"], {})
        self.final()
        with self.assertRaisesRegex(ValueError, "already been used"):
            self.apply("approve", reply="Approve both", messageRef="both", scope="listing", advance=True, ids=["body","label"])

    def test_batch_preserves_quotes_adjustments_and_unanswered_items(self):
        self.present(("body", "label", "title"))
        self.apply("review-format", format="batch", reply="Please group the decisions.", messageRef="format")
        self.apply("show-batch", cards=self.batch_cards("body", "label", "title"))
        reply = "Body: approve; make label 18.5px"
        choices = [{"id":"body", "choice":"approve", "quote":"Body: approve"},
                   {"id":"label", "choice":"adjust", "quote":"make label 18.5px", "amendment":"Larger label"}]
        with self.assertRaisesRegex(ValueError, "its own decision"):
            self.apply("choose-batch", choices=[{**choices[0], "id":"title"}], reply=reply, messageRef="bad")
        self.apply("choose-batch", choices=choices, reply=reply, messageRef="mixed")
        state = self.state()
        self.assertEqual(state["current"], "label")
        self.assertEqual([row["choice"] for row in state["decisions"].values()], ["approved", "adjust", "pending"])
        self.assertEqual(guided.decision_export(state)["history"][-1]["event"]["reply"], reply)

    def test_batch_respects_prerequisites_and_stop(self):
        self.present(("body", "label"), dependent=True)
        self.apply("review-format", format="batch", reply="Review together", messageRef="format")
        with self.assertRaisesRegex(ValueError, "prerequisite"):
            self.apply("show-batch", cards=self.batch_cards("body", "label"))
        self.assertTrue(self.apply("choose-batch", reply="Approve body, but quit.", messageRef="stop")["stopped"])
        self.assertEqual(self.state()["decisions"]["body"]["choice"], "pending")

    def test_retained_exception_freezes_the_style_and_stays_out_of_fixes(self):
        rule = {"exception": {"name":"Captions", "reason":"Short captions"}, "approval":"Earlier owner decision",
                "status":"Approved"}
        def register(phase, member, extra):
            desc = self.package("retained" + str(phase), [member])
            self.bundles[desc["folder"]]["items"][member].update(extra)
            self.apply("present", bundle=desc, items=[dict(id=member, members=[member], name=member,
                       scope="caption", terms="Keep the compact caption")])
            self.show(member)
            self.choose(member, "retain", "Keep the caption exception")
            final = self.package("retained-final" + str(phase), [member])
            self.bundles[final["folder"]]["items"][member].update(extra)
            return self.apply("final", bundle=final)
        self.assertEqual(register(1, "caption", rule)["step"], "final")
        frozen = self.approve(["caption"])["approvals"]["1"]
        self.assertEqual(frozen["retainedExceptionIds"], ["caption"])
        self.assertIn('"exceptions":["caption"]', guided.status(self.path)["continuation"]["prompt"])
        self.assertEqual(frozen["bundle"]["decisionHistory"]["items"][0]["choice"], "retained")
        audit = {"classification":"exception", "exceptionApproval":{"by":"Fictional owner","scope":"caption","at":"today"}}
        self.assertEqual(register(2, "caption", audit)["step"], "no-fixes")
        with self.assertRaises(ValueError):
            self.approve(["caption"])

    def test_partial_final_approval_cannot_advance_broader_implementation(self):
        self.to_audit()
        self.present(("title", "caption"))
        self.show("title")
        with self.assertRaisesRegex(ValueError, "documented approved exception"):
            self.choose("title", "retain", "Keep the new exception")
        self.select(["title", "caption"])
        wrong = self.package("wrong-outcome", ["title", "caption"])
        self.bundles["wrong-outcome"]["items"]["caption"]["recommendationStatus"] = "deferred"
        with self.assertRaisesRegex(ValueError, "Reconcile finding caption"):
            self.apply("final", bundle=wrong)
        self.final()
        with self.assertRaisesRegex(ValueError, "explicitly named subset"):
            self.approve(["title", "caption"], reply="Approve only caption and proceed")
        with self.assertRaisesRegex(ValueError, "explicitly named subset"):
            self.approve(["title", "caption"], reply="Approve caption and proceed")
        with self.assertRaisesRegex(ValueError, "excluded decision"):
            self.approve(["title", "caption"], advance=False, reply="Approve the plan except title")
        for reply in ("Approve only the first one and proceed", "Approve the second and proceed",
                      "Approve all but the last fix and proceed"):
            with self.subTest(reply=reply), self.assertRaisesRegex(ValueError, "positional subset"):
                self.approve(["title", "caption"], reply=reply)
        self.assertEqual(self.state()["step"], "final")
        self.approve(["caption"], reply="Approve only caption and proceed")
        with self.assertRaisesRegex(ValueError, "selected findings"):
            self.apply("operation-start", id="edit", ids=["title"], description="Unapproved")

    def test_stop_quit_cancel_recovery_and_stale_writes(self):
        self.apply("checkpoint", completed=["Fixture prepared"], remaining=["Review styles"])
        self.apply("operation-start", id="look", description="Read fixture")
        state = self.state()
        # Even an obsolete generation and sensitive text cannot prevent a stop or enter the ledger.
        stopped = guided.apply(self.path, dict(type="choose", atRevision=0, reply="Please stop password=fictional"))
        self.assertTrue(stopped["stopped"])
        self.assertNotIn("fictional", stopped["stopMessage"])
        self.assertIn("look", stopped["operations"])
        with self.assertRaisesRegex(ValueError, "stopped"):
            self.apply("operation-start", id="bad", description="Extra work")
        self.assertTrue(self.apply("checkpoint", completed=["Fixture prepared"], remaining=["Review styles"])["stopped"])
        self.assertEqual(guided.summary(self.state())["nextAction"], "wait for an explicit resume")
        self.apply("operation-end", id="look", outcome="Cancelled")
        for msg in ("What is the status?", "Do not resume", "Can you continue?", "I wonder whether to resume",
                    "Resume later", "Resume only after I confirm", "Continue in a few hours"):
            with self.subTest(msg=msg), self.assertRaisesRegex(ValueError, "explicit"):
                guided.steering(self.path, "resume", msg)
            self.assertTrue(self.state()["stopped"])
        self.assertFalse(guided.steering(self.path, "resume", "Please resume")["stopped"])
        with self.assertRaisesRegex(ValueError, "Stale event"):
            guided.apply(self.path, dict(type="present", atRevision=state["revision"]))
        guided.steering(self.path, "quit", "Quit")
        self.assertEqual(self.state()["remaining"], ["Review styles"])

    def test_stop_arriving_during_validation_wins_atomic_update(self):
        package = self.package("slow", [])
        def inspect(*args):
            guided.steering(self.path, "stop", "Stop")
            return self.bundles["slow"]
        with patch.object(guided, "inspect_bundle", side_effect=inspect), self.assertRaisesRegex(ValueError, "changed during"):
            self.apply("present", bundle=package, items=[])
        self.assertTrue(self.state()["stopped"])
        self.assertIsNone(self.state()["initial"])

    def test_changed_frozen_file_blocks_audit_and_downstream_work(self):
        self.to_audit()
        (self.root / "final1" / "brief.pdf").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Frozen"):
            guided.active_approval(self.path, 1)
        with self.assertRaisesRegex(ValueError, "Frozen"):
            self.apply("operation-start", id="measure", description="Read exhibit")

    def test_limited_modes_never_initialize_or_replace_a_guided_run(self):
        for mode in ("verify", "phase-1", "phase-2", "phase-3"):
            with self.subTest(mode=mode), self.assertRaisesRegex(ValueError, "limited request"):
                guided.init(self.root / "other.json", self.root, "Example", mode)
        with self.assertRaisesRegex(ValueError, "already exists"):
            guided.init(self.path, self.root, "Example")
        self.assertFalse((self.root / "other.json").exists())


if __name__ == "__main__":
    unittest.main()
