"""Verify owner messages and local receipts. Never open a site or publish a change."""
import json
import unittest
from copy import deepcopy

import guided_test as fixture
import guided

URL = "https://preview.example.invalid/app/review"


class CompletionTests(unittest.TestCase):
    def flow(self):
        self.f = f = fixture.GuidedTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.to_implementation()
        state = f.state()
        state["approvals"]["2"]["selection"]["caption"]["finding"]["object"] = "Button colors"
        guided.store(f.path, state)
        return f

    def write(self, path, data):
        target = self.f.root / path
        target.write_text(json.dumps(data), encoding="utf-8")
        return dict(path=path, sha256=guided.file_hash(target))

    def start(self, destination="Preview", **opts):
        f = self.flow()
        d = f.report("v3-private")
        d.update(environment=destination, releaseScope="Button colors", reviewUrl=URL, requiredReviewChecks=["mobile"])
        d.update(opts)
        f.apply("finish", bundle=d)
        self.before = f.state()["approvals"]
        card = f.accept_review()["continuation"]
        self.invite = guided.owner_message(f.path)
        self.permission = dict(reply=card["shortReply"], messageRef="separate-owner-decision")
        report = f.root / "result.pdf"
        report.write_bytes(b"%PDF-illustrative")
        self.proof = dict(sourceSha256=f.state()["final"]["sourceSha256"], version="v3-private",
                          releaseScope=d["releaseScope"], environment=destination, url=URL,
                          reportSha256=guided.file_hash(report), checks={})
        for name in ("availability", "identity", "mobile"):
            self.observe(name)
        return f

    def observe(self, name, status="passed", **changes):
        row = dict(id=name, status=status, url=URL, sourceSha256=self.proof["sourceSha256"])
        if status in ("passed", "unchanged", "changed", "failed"):
            row["evidence"] = self.write(name + "-" + status + "-result.json", {"sample":name,"result":status})
        if name == "availability" and status == "passed":
            row["observedUrl"] = URL
        if name == "identity" and status == "passed":
            row["observedSourceSha256"] = self.proof["sourceSha256"]
        row.update(changes)
        self.proof["checks"][name] = self.write(name + "-" + status + ".json", row)

    def record(self):
        self.write("observations.json", self.proof)
        return self.f.apply("release-report", path="result.pdf", outcome="delivered",
                            verification="observations.json", **self.permission)

    def owner(self):
        return guided.owner_message(self.f.path)

    def test_only_confirmed_result_has_link_checklist_and_no_more_requests(self):
        f = self.start()
        self.observe("customerSite", "unchanged")
        result = self.record()
        body = self.owner()
        self.assertTrue(body.startswith("✅ Your updates are ready!"))
        for words in ("Button colors", "preview", "[Open your updated application](" + URL + ")",
                      "What to check", "Buttons and colors", "Text size and spacing", "Navigation and page controls",
                      "phone", "computer", "What’s next", "screenshot", "you’re done",
                      "Your live customer website has not been changed."):
            self.assertIn(words, body)
        self.assertEqual(body.count(URL), 1)
        self.assertIn("**Final results**", body)
        self.assertIn("Design dashboard", body)
        if result["finalResults"]["overviewPdf"]:
            self.assertIn("One-page overview", body)
            self.assertIn("Detailed report", body)
        for technical in ("~~~", "next prompt", "commit", "deploy", "qa", "v3-private", "receipt",
                          "sha256", ".json", "release", "maintenance"):
            self.assertNotIn(technical, body.lower())
        for key in ("continuation", "question", "recoveryPrompt"):
            self.assertNotIn(key, result)
        self.assertTrue(result["ready"])
        self.assertEqual(f.state()["approvals"], self.before)
        self.assertEqual(self.owner(), "")
        guided.steering(f.path, "stop", "Pause")
        guided.steering(f.path, "resume", "Resume")
        self.assertEqual(self.owner(), "")
        with self.assertRaises(ValueError):
            self.record()

    def test_different_testing_destination_no_invented_customer_claim(self):
        self.start("QA")
        self.record()
        body = self.owner()
        self.assertIn("test copy", body)
        self.assertNotIn("QA", body)
        self.assertNotIn("has not been changed", body)
        self.assertNotIn("preview is ready", body)

    def test_open_checks_hold_completion_then_accept_only_the_remaining_proof(self):
        f = self.start()
        self.observe("mobile", "pending")
        self.assertFalse(self.record()["ready"])
        body = self.owner()
        self.assertIn(URL, body)
        self.assertIn("phone", body)
        self.assertNotIn("✅", body)
        self.assertNotIn("you’re done", body)
        self.assertNotIn("~~~", body)
        self.observe("mobile")
        self.write("later.json", self.proof)
        view = f.apply("release-checks", verification="later.json")
        self.assertTrue(view["ready"])
        self.assertIn("✅", self.owner())
        self.assertEqual(f.state()["approvals"], self.before)
        self.assertEqual(sum(x["event"]["type"] == "release-report" for x in f.state()["journal"]), 1)
        with self.assertRaises(ValueError):
            f.apply("release-checks", verification="later.json")

    def test_missing_or_failed_identity_never_links_to_a_different_version(self):
        self.start()
        self.observe("identity", "failed")
        self.assertFalse(self.record()["ready"])
        body = self.owner()
        self.assertNotIn(URL, body)
        self.assertNotIn("✅", body)
        self.assertIn("cannot confirm", body)

    def test_omitted_project_check_or_failed_check_cannot_become_a_success(self):
        self.start()
        self.proof["checks"].pop("mobile")
        self.assertFalse(self.record()["ready"])
        self.assertNotIn("✅", self.owner())
        self.observe("mobile", "failed")
        self.write("failed.json", self.proof)
        self.assertFalse(self.f.apply("release-checks", verification="failed.json")["ready"])
        self.assertIn("problem", self.owner())

    def test_unexpected_customer_change_is_a_warning(self):
        self.start()
        self.observe("customerSite", "changed")
        self.assertFalse(self.record()["ready"])
        body = self.owner()
        self.assertIn("customer website", body)
        self.assertNotIn("✅", body)
        self.assertNotIn("you’re done", body)

    def test_tamper_with_each_record_suppresses_old_success(self):
        f = self.start()
        self.record()
        self.assertIn("✅", self.owner())
        for name in ("availability-passed.json", "identity-passed-result.json", "observations.json", "result.pdf", "v3-private/caption-implemented.png"):
            with self.subTest(name=name):
                target = f.root / name
                data = target.read_bytes()
                target.write_bytes(data + b"x")
                self.assertIn("evidenceIssue", guided.status(f.path))
                body = self.owner()
                self.assertIn("cannot confirm", body)
                self.assertNotIn(URL, body)
                self.assertNotIn("✅", body)
                self.assertFalse(self.owner())
                target.write_bytes(data)
                self.assertTrue(guided.status(f.path)["ready"])
                self.owner()

    def test_no_permission_no_claim_no_redirect_and_no_wrong_source(self):
        f = self.start()
        original = deepcopy(self.proof)
        with self.assertRaises(ValueError):
            f.apply("release-report", path="result.pdf", outcome="delivered", verification="observations.json")
        for key in ("url", "version", "sourceSha256", "reportSha256", "releaseScope", "environment"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.proof = {**original, key:"https://other.example.invalid/"}
                self.record()
        self.proof = original
        for changes in (dict(url="https://other.example.invalid/"), dict(id="identity"),
                        dict(sourceSha256="a"*64), dict(status="yes")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.observe("availability", **changes)
                self.record()
        self.proof["checks"]["availability"]["path"] = "../outside.json"
        with self.assertRaises(ValueError):
            self.record()
        self.assertNotIn("releaseReport", f.state())

    def test_unsafe_links_never_enter_an_invitation(self):
        f = self.flow()
        d = f.report("v3")
        for url in ("javascript:void", "http://example.invalid", URL + "?key=1", URL + "#top",
                    "https://user@example.invalid/", URL + "\n", URL + "](bad)", URL + "/%2e%2e",
                    "https://example.invalid\\@another.invalid", URL + "/../elsewhere", "https://example..invalid"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                d.update(reviewUrl=url, requiredReviewChecks=[])
                f.apply("finish", bundle=d)
        self.assertEqual(f.state()["step"], "implement")

    def test_report_without_observations_is_not_proof(self):
        f = self.start()
        view = f.apply("release-report", path="result.pdf", outcome="delivered", **self.permission)
        self.assertFalse(view["ready"])
        body = self.owner()
        self.assertIn("cannot confirm", body)
        self.assertNotIn(URL, body)
        self.assertNotIn("✅", body)
        self.assertNotIn("you’re done", body)
        self.assertEqual(self.owner(), "")

    def test_unavailable_results_do_not_ask_for_another_step(self):
        for outcome, expected in (("blocked","could not finish"), ("not authorized","on hold"),
                                  ("simulated","practice run")):
            with self.subTest(outcome=outcome):
                f = self.start()
                self.write("only.json", self.proof)
                with self.assertRaises(ValueError):
                    f.apply("release-report", path="result.pdf", outcome=outcome, verification="only.json")
                view = f.apply("release-report", path="result.pdf", outcome=outcome)
                self.assertFalse(view["ready"])
                self.assertNotIn("continuation", view)
                body = self.owner()
                self.assertIn(expected, body)
                self.assertNotIn("~~~", body)
                self.assertNotIn("✅", body)
                self.assertNotIn(URL, body)
                self.assertFalse(self.owner())
                with self.assertRaises(ValueError):
                    f.apply("release-checks", verification="only.json")
                f.doCleanups()

    def test_new_observations_cannot_drop_a_failed_check_or_hide_a_customer_change(self):
        f = self.start()
        self.observe("desktop", "failed")
        self.observe("customerSite", "changed")
        self.record()
        for key in ("desktop", "customerSite"):
            saved = self.proof["checks"].pop(key)
            self.write("later.json", self.proof)
            with self.subTest(key=key), self.assertRaises(ValueError):
                f.apply("release-checks", verification="later.json")
            self.proof["checks"][key] = saved
        self.assertFalse(guided.status(f.path)["ready"])

    def test_plain_approval_still_identifies_the_exact_destination(self):
        self.start()
        self.assertIn(URL, self.invite)
        self.assertIn(URL, self.permission["reply"])
        self.assertNotRegex(self.invite.lower(), r"\b(commit|push|deploy|merge|production)\b")

    def test_missing_required_receipt_no_trust_in_a_bare_status(self):
        self.start()
        del self.proof["checks"]["availability"]
        self.assertFalse(self.record()["ready"])
        self.assertNotIn(URL,self.owner())

    def test_accepted_older_work_remains_accepted_without_new_questions(self):
        f = self.flow()
        f.apply("finish", bundle=f.report("prior"))
        state = f.state()
        state.pop("plainReview", None)
        guided.store(f.path, state)
        legacy_body = self.owner()
        legacy_reply = legacy_body.split("~~~")[1].strip()
        f.apply("accept",reply=legacy_reply, messageRef="prior-review")
        accepted = f.state()
        accepted.pop("plainReview", None)
        guided.store(f.path,accepted)
        original_reply = self.owner().split("~~~")[1].strip()
        guided.steering(f.path,"pause","Pause")
        guided.steering(f.path,"resume","Resume")
        self.assertEqual(self.owner(),"")
        view = f.apply("release-report",path="prior/brief.pdf",outcome="delivered",
                       reply=original_reply,messageRef="earlier-permission")
        self.assertFalse(view["ready"])
        self.assertEqual(accepted["acceptedImplementation"], f.state()["acceptedImplementation"])
        self.assertNotIn("~~~",self.owner())

    def test_no_success_for_an_unconfirmed_redirect_or_unobserved_result(self):
        self.start()
        for key, changes in [("identity", {"observedSourceSha256": "f"*64}),
                             ("availability", {"observedUrl": "https://other.example.invalid/"}),
                             ("mobile", {"evidence":None})]:
            self.observe(key, **changes)
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.record()
            self.observe(key)

    def test_needed_owner_check_is_explicit_and_never_looks_complete(self):
        self.start(requiredReviewChecks=["mobile", "ownerReview"])
        self.assertFalse(self.record()["ready"])
        body = self.owner()
        self.assertIn("Please try", body)
        self.assertIn("screenshot", body)
        self.assertNotIn("don’t need to do anything", body)
        self.assertNotIn("✅", body)

    def test_descriptions_cannot_expose_internal_names(self):
        f = self.start()
        # Use the same plain-label filter as the actual owner message.
        state = f.state()
        import phase4_review
        for term in ("commit abc1234", "branch 48fe9e0", "73ac9e7826502fde", "Notes 42.pdf", "QA reports"):
            state["approvals"]["2"]["selection"]["caption"]["finding"]["object"] = term
            with self.subTest(term=term):
                self.assertNotIn(term, phase4_review.changes(state))
