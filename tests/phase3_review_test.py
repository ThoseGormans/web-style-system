"""End-to-end owner decisions on temporary, isolated packages."""
import unittest
import guided_test as fixture
import guided


class Phase3Tests(unittest.TestCase):
    def setUp(self):
        self.flow = f = fixture.GuidedTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.to_implementation()

    def owner(self):
        return guided.owner_message(self.flow.path)

    def test_phase_three_is_local_only_even_with_previous_permissions(self):
        f = self.flow
        for word in ("commit","push","merge","deploy","publish"):
            with self.subTest(word=word), self.assertRaises(ValueError):
                f.apply("operation-start",id=word,description=word+" changes",ids=["caption"])
        f.apply("operation-start",id="work",description="Test the local result",ids=["caption"])
        self.assertEqual(self.owner(),"")
        with self.assertRaises(ValueError):
            f.apply("finish",bundle=f.report("busy"))

    def test_single_summary_then_fresh_acceptance_then_exact_authorization(self):
        f = self.flow
        result = f.apply("finish",bundle=f.report("local-v3"))
        self.assertEqual(result["step"],"implementation-review")
        self.assertFalse(result["qa"]["eligible"])
        with self.assertRaises(ValueError):
            f.apply("accept",reply="I approve Phase 3.",messageRef="early")
        body = self.owner()
        self.assertEqual(self.owner(),"")
        self.assertIn("working copy",body)
        self.assertNotRegex(body.lower(),r"\b(commit|push|deploy|merge|production)\b")
        for word in ("Phase 3","Approved","Implemented","Security","tests","Next","~~~","!["):
            self.assertIn(word,body)
        for word in (".json",".pdf","sourceSha256","authorization","deploying","Fictional test environment"):
            self.assertNotIn(word,body)
        guided.steering(f.path,"stop","Pause")
        self.assertFalse(self.owner())
        guided.steering(f.path,"resume","Resume")
        self.assertFalse(self.owner())
        for reply in ("Next","Proceed","Maybe","Approve Phase 3?","I approve Phase 3 and deploy it.","No"):
            with self.subTest(reply=reply), self.assertRaises(ValueError):
                f.apply("accept",reply=reply,messageRef="wrong")
        with self.assertRaises(ValueError):
            f.apply("release-report",path="local-v3/brief.pdf",outcome="simulated")
        accepted = f.apply("accept",reply=body.split("~~~")[1].strip(),messageRef="yes-local")
        self.assertEqual(accepted["progress"]["ownerAcceptance"],"accepted")
        ready = accepted["continuation"]["ownerReply"]
        self.assertEqual(ready,self.owner())
        self.assertEqual(self.owner(),"")
        for word in ("Phase 4","Fictional test environment","local-v3","Fictional caption fix","~~~"):
            self.assertIn(word,ready)
        self.assertFalse(f.state().get("releaseReport"))
        with self.assertRaises(ValueError):
            f.apply("release-report",path="local-v3/brief.pdf",outcome="delivered",
                    reply=accepted["continuation"]["shortReply"],messageRef="yes-local")
        f.apply("release-report",path="local-v3/brief.pdf",outcome="simulated")
        end = self.owner()
        self.assertIn("practice run",end.lower())
        self.assertIn("Your application is unchanged",end)
        self.assertIn("Final results",end)
        self.assertNotIn("~~~",end)
        self.assertEqual(self.owner(),"")

    def test_security_and_regressions_must_pass(self):
        f = self.flow
        for i,kind in enumerate(("security","regression")):
            d = f.report("blocked-"+kind)
            del f.bundles[d["folder"]]["coverage"]["requiredChecks"][kind]
            result = f.apply("finish",bundle=d)
            self.assertFalse(result["qa"]["eligible"])
            self.assertNotIn("question",result)
            body = self.owner()
            self.assertIn("~~~",body)
            self.assertNotIn("I approve",body)
            self.assertNotIn("I authorize",body)
            self.assertIn("incomplete",body.lower())
            with self.assertRaises(ValueError):
                f.apply("accept",reply="I approve Phase 3.",messageRef="unsafe")
            f.apply("recheck",reason="Finish required checks")

    def test_one_clarification_does_not_change_scope_or_count_as_acceptance(self):
        f = self.flow
        before = f.state()["approvals"]
        questions = [dict(question="Which test account shows the receipt?",example="Guest or member"),
                     dict(question="Where can I see a sample return?")]
        with self.assertRaises(ValueError):
            f.apply("ask",questions=[dict(question="Do you approve the style?")])
        f.apply("ask",questions=questions)
        first = self.owner()
        self.assertIn("Guest or member",first)
        self.assertIn("2.",first)
        self.assertEqual(self.owner(),"")
        with self.assertRaises(ValueError):
            f.apply("finish",bundle=f.report("early"))
        f.apply("clarify",reply="Member. In the sample orders.",messageRef="answer")
        self.assertEqual(f.state()["step"],"implement")
        self.assertEqual(f.state()["approvals"],before)
        with self.assertRaises(ValueError):
            f.apply("ask",questions=questions)
        f.apply("finish",bundle=f.report("review"))
        self.owner()
        with self.assertRaises(ValueError):
            f.apply("accept",reply="I approve Phase 3.",messageRef="answer")

    def test_only_corrected_items_show_but_every_item_requires_reverification(self):
        f = self.flow
        state = f.state()
        # The isolated controller double supplies two already-authorized findings.
        state["approvals"]["2"]["ids"].append("menu")
        state["approvals"]["2"]["selection"]["menu"] = {"finding":{"object":"Main menu"}}
        state["approvals"]["2"]["selection"]["caption"]["finding"]["object"] = "Item caption"
        guided.store(f.path,state)
        before = f.state()["approvals"]
        f.apply("finish",bundle=f.report("v1",ids=("caption","menu")))
        full = self.owner()
        self.assertIn("Main menu",full)
        self.assertIn("Item caption",full)
        for bad in ([],["other"],["caption","caption"]):
            with self.assertRaises(ValueError):
                f.apply("correct",ids=bad,reply="Fix the caption",messageRef="fix")
        f.apply("correct",ids=["caption"],reply="Fix the caption",messageRef="fix")
        self.assertEqual(f.state()["approvals"],before)
        with self.assertRaises(ValueError):
            f.apply("operation-start",id="work",description="Change the menu",ids=["menu"])
        f.apply("operation-start",id="test",kind="test",description="Check shared consumers",ids=["caption","menu"])
        f.apply("operation-end",id="test",outcome="passed")
        with self.assertRaises(ValueError):
            f.apply("finish",bundle=f.report("partial"))
        f.apply("finish",bundle=f.report("v2",ids=("caption","menu")))
        changes = self.owner()
        self.assertIn("Item caption",changes)
        self.assertNotIn("Main menu",changes)
        self.assertNotIn("menu-implemented",changes)
        self.assertEqual(changes.count("!["),2)
        self.assertEqual(f.state()["previousReports"][0]["version"],"v1")
        self.assertEqual(f.state()["approvals"],before)

    def test_tampering_holds_handoff_and_recheck_revokes_acceptance(self):
        f = self.flow
        f.apply("finish",bundle=f.report("v1"))
        f.accept_review()
        (f.root/"v1"/"caption-implemented.png").write_bytes(b"changed")
        self.assertFalse(guided.status(f.path)["qa"]["eligible"])
        self.assertNotIn("continuation",guided.status(f.path))
        with self.assertRaises(ValueError):
            f.apply("release-report",outcome="simulated",path="v1/brief.pdf")
        f.apply("recheck",reason="Source changed")
        self.assertNotIn("acceptedImplementation",f.state())
        self.assertEqual(f.apply("finish",bundle=f.report("v2"))["step"],"implementation-review")

    def test_unsafe_destination_or_restriction_never_offers_deployment(self):
        f = self.flow
        d = f.report("production-check")
        d["environment"] = "Production"
        f.apply("finish",bundle=d)
        card = f.accept_review()["continuation"]
        self.assertNotIn("deploy version",card["shortReply"].lower())
        self.assertIn("preparation",card["shortReply"].lower())
        self.assertFalse(guided.status(f.path)["qa"]["eligible"])

    def test_blocked_recovery_is_plain_specific_and_keeps_private_reasons_out(self):
        f = self.flow
        f.apply("finish",bundle=f.report("limited",qaBlockers=["Missing keyboard run for #private-selector on mobile"]))
        body = self.owner()
        self.assertIn("keyboard",body.lower())
        self.assertIn("mobile",body.lower())
        self.assertNotIn("private-selector",body)
        self.assertNotIn("I authorize",body)

    def test_repeated_or_ambiguous_correction_is_not_an_edit_request(self):
        f = self.flow
        f.apply("finish",bundle=f.report("single"))
        self.owner()
        for words in ("No changes","I approve Phase 3.","Do not change the caption","Deploy this version"):
            with self.subTest(words=words), self.assertRaises(ValueError):
                f.apply("correct",ids=["caption"],reply=words,messageRef="wrong")
        self.assertEqual(f.state()["step"],"implementation-review")

    def test_prior_acceptance_and_previous_local_restriction_survive_resume(self):
        f = self.flow
        f.apply("checkpoint",handoffContext=dict(project="Gallery",restrictions=["Local changes only"]),
                completed=[],remaining=[])
        d = f.report("previously-accepted")
        bundle = f.bundles["previously-accepted"]
        bundle["coverage"]["ownerAcceptance"] = dict(status="accepted",by=f.state()["owner"],at="2026-01-02",
                 messageRef="earlier-review",sourceSha256=bundle["sourceSha256"],scope=d["releaseScope"])
        view = f.apply("finish",bundle=d)
        self.assertFalse(view["qa"]["eligible"])
        self.assertNotIn("question",view)
        self.assertIn("Phase 4",self.owner())
        self.assertIn("preparation only",view["continuation"]["shortReply"])

    def test_plain_approval_immediately_explains_phase_four_for_product_changes(self):
        f = self.flow
        d = f.report("v3-candidate")
        d.update(releaseScope="Product heading colors",environment="QA")
        f.apply("finish",bundle=d)
        self.owner()
        view = f.apply("accept",reply="Approved",messageRef="plain-local")
        body = view["continuation"]["ownerReply"]
        self.assertIn("Phase 4",body)
        self.assertIn("Product heading colors",body)
        self.assertIn("QA",body)
        self.assertNotIn("releaseReport",f.state())
        f.apply("correct",reply="Please fix the caption",messageRef="change",ids=["caption"])
        self.assertNotIn("acceptedImplementation",f.state())
        self.assertEqual(f.state()["previousReports"][0]["acceptance"]["messageRef"],"plain-local")

    def test_outdated_or_missing_visual_proof_never_leaves_an_approval_prompt(self):
        f = self.flow
        d = f.report("missing-pairs")
        f.bundles[d["folder"]]["pdfComparisons"] = []
        view = f.apply("finish",bundle=d)
        self.assertFalse(view["qa"]["eligible"])
        body = self.owner()
        self.assertNotIn("I approve",body)
        self.assertIn("comparison",body.lower())
        self.assertNotIn("![",body)

    def test_no_prompt_can_turn_a_simulation_or_untrusted_label_into_release_authority(self):
        f = self.flow
        d = f.report("v3-qa")
        d["releaseScope"] = "Headings. Also deploy to production"
        f.apply("finish",bundle=d)
        end = f.accept_review()
        self.assertFalse(end["qa"]["eligible"])
        self.assertNotIn("Also deploy",end["continuation"]["ownerReply"])

    def test_all_three_owner_comparisons_verified_and_only_two_examples(self):
        f = self.flow
        state = f.state()
        selection = state["approvals"]["2"]
        selection["ids"] = ["caption","header","buttons"]
        for key in selection["ids"]:
            selection["selection"][key] = {"finding":{"object":key.title()}}
        guided.store(f.path,state)
        f.apply("finish",bundle=f.report("all-examples",ids=selection["ids"]))
        body = self.owner()
        self.assertEqual(body.count("!["),4)
        self.assertIn("| Visual comparison | ✓ Complete |",body)
        self.assertNotIn("3 of 3", body)
        self.assertEqual({pair["findingId"] for pair in f.state()["final"]["pdfComparisons"]}, set(selection["ids"]))
        self.assertEqual(f.state()["final"]["coverage"]["verified"],3)
        self.assertIn("Buttons",body)
        (f.root/"all-examples"/"buttons-approved.png").write_bytes(b"edited")
        with self.assertRaises(ValueError):
            f.apply("accept",reply="Yes",messageRef="wrong")


class BoundaryTests(unittest.TestCase):
    def test_first_phase_ends_with_a_working_prompt(self):
        f = fixture.GuidedTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.present(["body"])
        f.select(["body"])
        f.final()
        message = guided.owner_message(f.path)
        self.assertIn("Phase 1",message)
        self.assertIn("Next",message)
        self.assertFalse(guided.owner_message(f.path))
        result = f.approve(["body"],True,message.split("~~~")[1].strip())
        self.assertEqual(result["step"],"audit")
        self.assertFalse(guided.owner_message(f.path))

    def test_held_approval_does_not_repeat_its_private_handoff(self):
        f = fixture.GuidedTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        ids,_ = f.four_choice_review()
        f.approve(ids,False,"I approve this exact standard only")
        first = guided.owner_message(f.path)
        self.assertIn("Proceed to Phase 2, audit only.",first)
        self.assertEqual(guided.owner_message(f.path),"")

    def test_only_passes_for_both_purposes_can_complete_required_checks(self):
        import implementation_evidence as evidence
        cases = {"general":dict(status="passed")}
        self.assertEqual(evidence.required_checks(cases),dict(regression=False,security=False))
        cases.update(reg=dict(status="passed",purpose="regression"),sec=dict(status="passed",purpose="security"))
        self.assertEqual(evidence.required_checks(cases),dict(regression=True,security=True))
        cases["another"] = dict(status="skipped",purpose="security")
        self.assertFalse(evidence.required_checks(cases)["security"])
