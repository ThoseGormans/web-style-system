"""The private guided audit has one owner-facing decision. Use only disposable evidence."""
from copy import deepcopy
import subprocess
import sys
import unittest

import guided_packages_test as fixture
from worksheet_evidence_test import SCRIPTS
import guided
import guided_packages as packages
import phase2_review as review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        rule = dict(id="titles", description="Page headings", expected={"font-size":"24px"}, rule={})
        self.style = dict(ids=["titles"], scope="Public pages", decisionScopes={"titles":"Page titles"},
                          retainedExceptionIds=[], selection={"titles":{}})
        self.finding = dict(id="one", ruleId="titles", classification="confirmed", checkIds=["c"],
                            pageIds=["home"], expected=dict(styles=rule["expected"]), priority="high",
                            recommendation="Restore title size", comparison={"reference":"ref.png","current":"now.png"})
        self.audit = dict(run=dict(status="complete",kind="audit-results"), style=dict(rules=[rule]),
                          scope=dict(discoveryComplete=True,discoverySources=[dict(status="reviewed")]),
                          pages=[dict(id="home",name="Home",checks=[dict(id="c",disposition="reviewed")])],
                          findings=[self.finding])
        self.counts = dict(reviewedChecks=1,expectedChecks=1,uninspectedChecks=0,discoveryComplete=True)

    def build(self, **options):
        return review.prepare(self.audit, self.counts, self.style, **options)

    def test_numbered_choices_distinguish_scroll_and_scaling_and_bind_order(self):
        ctx = dict(viewport=dict(width=390,height=844),viewId="Details",scroll=dict(x=0,y=0))
        self.finding["object"]="Save"
        self.audit["findings"].append(dict(self.finding,id="two",checkIds=["second"]))
        self.audit["pages"][0]["checks"].append(dict(id="second",disposition="reviewed"))
        self.counts["visualAudit"]=dict(limits=[],findings=[],
            coverage=dict(measurements=dict(checked=2,total=2)),
            checks=dict(c=dict(context=ctx),second=dict(context=dict(ctx,scroll=dict(x=0,y=700)))))
        result=self.build()
        self.assertNotEqual(result["locations"]["one"],result["locations"]["two"])
        self.assertIn("Scroll position 0 × 700",review.message(result))
        state=dict(step="audit-summary",approvals={"1":self.style},initial={},decisions={},auditReview=result)
        original=guided.review_digest(state)
        result["fixes"]=dict(reversed(list(result["fixes"].items())))
        self.assertNotEqual(original,guided.review_digest(state))
        ctx["visualContext"]={"zoom":125,"textScale":150}
        body=review.message(self.build())
        self.assertIn("Zoom 125%",body)
        self.assertIn("Text size 150%",body)

    def test_complete_and_private(self):
        result = self.build()
        self.assertEqual(list(result["fixes"]), ["one"])
        body = review.message(result)
        self.assertIn("Page headings", body)
        self.assertIn("24", body)
        self.assertIn("Priority",body)
        self.assertIn("text size",body.split("**Concerns**")[1])
        self.assertIn("shared stylesheet", body)
        self.assertIn("one place", body)
        self.assertNotRegex(body.lower(),r"\b(commit|push|deploy|merge|production)\b")
        self.assertEqual(body.count("?"), 1)
        self.assertTrue(body.endswith("?"))
        self.assertNotIn("ref.png", body)
        self.assertNotIn("Restore title size", body)
        self.assertNotIn("font-size", body)

    def test_no_premature_questions(self):
        for field, value in [("uninspectedChecks",1), ("uninspectedPages",1)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                review.prepare(self.audit, dict(self.counts, **{field:value}), self.style)
        self.audit["run"]["status"] = "in-progress"
        with self.assertRaises(ValueError):
            self.build()
        self.audit["run"]["status"] = "complete-with-gaps"
        self.audit["scope"]["discoverySources"][0]["status"] = "not-inspected"
        with self.assertRaises(ValueError):
            self.build()

    def test_exceptions_and_earlier_decisions_take_priority(self):
        self.audit["style"]["rules"][0]["rule"]["exception"] = "Compact"
        self.assertFalse(self.build()["fixes"])
        self.audit["style"]["rules"][0]["rule"] = {}
        prior = [dict(choice="deferred",members=["one"]),dict(choice="pending",members=["one"])]
        self.assertFalse(self.build(previous=prior)["fixes"])
        self.finding.update(recommendationStatus="accepted",recommendationDecision=dict(scope="Home"))
        self.assertIn("Home",self.build()["fixes"]["one"]["scope"])
        with self.assertRaises(ValueError):
            self.build(questions=[dict(members=["one"],question="Is this a public title?")])

    def test_short_summary_honors_limits_and_does_not_offer_implementation_for_partial_evidence(self):
        self.audit["run"]["status"] = "complete-with-gaps"
        self.counts.update(partialChecks=1, reviewedChecks=0)
        self.audit["pages"][0]["checks"][0]["coverage"] = {"text":{"status":"partial"}}
        result = self.build()
        self.assertFalse(result["fixes"])
        self.assertIn("Page headings",review.message(result).split("**Concerns**")[1])
        self.assertNotIn("?",review.message(result))

    def test_no_empty_work_or_change_to_a_settled_decision(self):
        original = deepcopy(self.finding)
        for change in [dict(classification="exception"),dict(classification="candidate"),
                       dict(classification="unverified"),dict(comparison={"gap":"No evidence"}),
                       dict(recommendationStatus="deferred"),dict(recommendationStatus="rejected"),
                       dict(recommendationStatus="retained"),dict(ruleId="out-of-scope")]:
            self.audit["findings"] = [{**original, **change}]
            with self.subTest(change=change):
                self.assertFalse(self.build()["fixes"])
                self.assertNotIn("?", review.message(self.build()))
                with self.assertRaises(ValueError):
                    self.build(questions=[dict(members=["one"],question="Is this a public title?")])
        self.audit["findings"] = [original]
        self.style["retainedExceptionIds"] = ["titles"]
        self.assertFalse(self.build()["fixes"])
        self.style["retainedExceptionIds"] = []
        self.assertFalse(self.build(previous=[dict(members=["one"],choice="deferred")])["fixes"])
        self.audit["findings"] = []
        self.assertNotIn("approve Phase 3", review.message(self.build()))

    def test_one_clarification_only_with_scoped_answers(self):
        self.audit["findings"].append({**self.finding, "id":"two"})
        questions = [dict(members=["one"],question="Is this a public page?",example="Guest view → Public"),
                     dict(members=["two"],question="Does this title appear on receipts?")]
        review1 = self.build(questions=questions)
        first = review.message(review1)
        self.assertIn("Guest view", first)
        self.assertIn("2.", first)
        self.assertNotIn("approve Phase 3", first)
        self.assertNotIn("Audit status", first)
        for bad in [questions * 2, [dict(questions[0],members=["bogus"])]]:
            with self.assertRaises(ValueError):
                self.build(questions=bad)
        review.answer(review1, "1 yes, 2 no")
        self.assertEqual(list(review1["fixes"]), ["one"])
        self.assertEqual(review.message(review1).count("?"),1)
        with self.assertRaises(ValueError):
            review.answer(review1, "2 yes")
        unanswered = self.build(questions=questions)
        review.answer(unanswered, "I am unsure")
        self.assertFalse(unanswered["fixes"])

    def test_standard_names_readable_colors_and_no_duplicate_question(self):
        self.audit["style"]["rules"][0]["expected"]["color"] = "#000000"
        result = self.build()
        self.assertIn("black text",review.message(result))
        self.assertNotIn("#000000",review.message(result))
        q = dict(members=["one"],question="Is this the guest title?")
        self.audit["findings"].append(dict(self.finding,id="two"))
        with self.assertRaises(ValueError):
            self.build(questions=[q,dict(q,members=["two"],question="IS THIS THE GUEST TITLE?")])

    def test_access_limits_and_safe_short_table(self):
        self.audit["pages"][0]["name"] = "Billing"
        self.audit["pages"][0]["checks"][0]["disposition"] = "blocked"
        self.audit["run"]["status"] = "complete-with-gaps"
        self.counts.update(blockedChecks=1, reviewedChecks=0)
        self.audit["style"]["rules"][0]["description"] = "<script>[link](https://host)|\n# injection"
        result = self.build()
        body = review.message(result)
        self.assertIn("Billing",body)
        self.assertNotIn("<script>",body)
        self.assertNotIn("https://",body)
        self.assertNotIn("approve Phase 3",body)
        self.assertFalse(result["fixes"])


class RealAuditTests(unittest.TestCase):
    def setUp(self):
        example = fixture.PackageTests()
        example.setUp()
        self.addCleanup(example.doCleanups)
        self.root = example.root
        self.path = self.root / "private" / "state.json"
        self.style = example.style
        self.desc = example.audit_pack(pending=True)
        state = guided.init(self.path, self.root, self.style["by"])
        state.update(phase=2,step="audit",approvals={"1":self.style})
        guided.store(self.path,state)
        self.start = self.path.read_bytes()

    def event(self, kind, **values):
        return guided.apply(self.path,dict(type=kind,atRevision=guided.load(self.path)["revision"],**values))

    def owner(self):
        return subprocess.check_output([sys.executable,str(SCRIPTS/"guided.py"),"owner",str(self.path)],
                                       text=True,encoding="utf-8").strip()

    def test_private_audit_and_explicit_approval_of_exact_frozen_work(self):
        before = {p:p.read_bytes() for p in self.root.rglob("*") if p.is_file() and self.path.parent not in p.parents}
        self.assertFalse(self.owner())
        self.assertFalse(guided.status(self.path)["continuation"]["ownerReply"])
        self.event("operation-start",id="inspect",description="Inspect views")
        with self.assertRaises(ValueError):
            self.event("present",bundle=self.desc)
        self.event("operation-end",id="inspect",outcome="done")
        view = self.event("present",bundle=self.desc,specialistSequence=["Design","Testing"])
        self.assertEqual(view["step"],"audit-summary")
        self.assertNotIn("question",view)
        self.assertNotIn("continuation",view)
        with self.assertRaises(ValueError):
            self.event("approve",reply="Approve Phase 3",messageRef="early",advance=True)
        body = self.owner()
        self.assertIn("Primary action", body)
        self.assertIn("16",body)
        self.assertIn("could not",body.lower())
        self.assertNotIn("f1",body)
        self.assertEqual(body.count("?"),1)
        self.assertEqual(self.owner(),"")
        for text in ("Next","Proceed","Approved for audit only","Approve Phase 3?","Maybe","OK"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.event("approve",reply=text,messageRef="wrong",advance=True)
        with self.assertRaises(ValueError):
            self.event("approve",reply="Approve Phase 3",ids=["f1","extra"],messageRef="extra",advance=True)
        with self.assertRaises(ValueError):
            guided.active_approval(self.path,2)
        self.assertEqual(list(self.path.parent.glob("PLAN-*")),[])
        self.assertEqual(before,{p:p.read_bytes() for p in self.root.rglob("*") if p.is_file() and self.path.parent not in p.parents})
        saved = guided.load(self.path)
        self.assertEqual(saved["approvals"],{"1":self.style})
        self.assertNotIn("2",saved["approvals"])
        prompt = body.split("~~~")[1].strip()
        current = self.root/"audit-v2/actual.png"
        current.write_bytes(before[current]+b"x")
        with self.assertRaises(ValueError):
            self.event("approve",reply=prompt,messageRef="stale",advance=True)
        current.write_bytes(before[current])
        self.assertEqual(self.event("approve",reply=prompt,messageRef="owner",advance=True)["phase"],3)
        root, approved = guided.active_approval(self.path,2)
        self.assertEqual(list(packages.implementation_seed(root,approved)["fixes"]),["f1"])
        self.assertEqual(approved["bundle"]["items"]["f1"]["recommendationStatus"],"pending")
        self.assertEqual(guided.load(self.path)["approvals"]["1"],self.style)
        self.assertTrue(approved["summarySha256"])
        self.assertEqual(packages.implementation_seed(root,approved)["specialistSequence"], ["Design","Testing"])
        self.assertEqual(approved["selection"]["f1"]["fix"]["checkIds"],["c1"])
        with self.assertRaises(ValueError):
            self.event("approve", reply=prompt,messageRef="owner",advance=True)

    def test_previously_displayed_prompt_still_binds_the_existing_audit(self):
        self.event("present",bundle=self.desc)
        state = guided.load(self.path)
        state["auditReview"].pop("plainLanguage", None)
        state["preparedView"] = guided.review_digest(state)
        guided.store(self.path,state)
        words = self.owner().split("~~~")[1].strip()
        self.assertEqual(words,review.PROMPT)
        self.assertEqual(self.owner(),"")
        self.event("approve", reply=words, messageRef="saved-choice", advance=True)
        self.assertEqual(guided.load(self.path)["approvals"]["1"],self.style)
        self.assertEqual(guided.load(self.path)["approvals"]["2"]["reply"],words)

    def test_existing_review_continues_without_reopening_prior_decisions(self):
        state = guided.load(self.path)
        saved = packages.inspect_bundle(self.root,2,self.desc,self.style)
        # A presentation from a prior renderer is already bound to these exact bytes.
        file = self.root / saved["artifacts"]["handoff"]["path"]
        file.write_text("Earlier private handoff",encoding="utf-8")
        file.with_name("CODEX-HANDOFF.md").write_bytes(file.read_bytes())
        saved["artifacts"]["handoff"] = packages.artifact(self.root,file)
        state.update(initial=saved,step="review",current="label",
                     decisions={"label":dict(id="label",members=["f1"],scope="Exhibit",choice="deferred")})
        guided.store(self.path,state)
        self.event("summarize")
        body = self.owner()
        self.assertIn("No confirmed changes",body)
        self.assertNotIn("~~~",body)
        with self.assertRaises(ValueError):
            self.event("approve",reply="Approve Phase 3",messageRef="invalid",advance=True)
        self.assertEqual(guided.load(self.path)["decisions"],state["decisions"])

    def test_modified_proposal_or_stopped_work_never_reaches_owner(self):
        self.event("present",bundle=self.desc)
        guided.steering(self.path,"stop","Stop")
        self.assertEqual(self.owner(),"")
        guided.steering(self.path,"resume","Resume")
        state = guided.load(self.path)
        state["auditReview"]["fixes"]["f1"]["scope"] = "Every page"
        guided.store(self.path,state)
        with self.assertRaises(ValueError):
            guided.owner_message(self.path)

    def test_clarification_never_authorizes_and_audit_only_holds(self):
        with self.assertRaises(ValueError):
            self.event("operation-start",id="work",description="Fix",ids=["f1"])
        view = self.event("present",bundle=self.desc,questions=[
            dict(question="Is the exhibit open to guests?",members=["f1"])])
        self.assertEqual(view["step"],"clarify")
        clarification = self.owner()
        self.assertIn("exhibit open", clarification)
        self.assertIn("1 [yes or no]", clarification)
        with self.assertRaises(ValueError):
            self.event("clarify", reply=clarification.split("~~~")[1], messageRef="missing")
        with self.assertRaises(ValueError):
            self.event("approve",reply="Approve Phase 3",messageRef="early",advance=True)
        self.event("clarify",reply="Yes",messageRef="answer")
        self.assertNotIn("2",guided.load(self.path)["approvals"])
        self.assertEqual(self.owner().count("?"),1)
        with self.assertRaises(ValueError):
            self.event("approve",reply="Yes",messageRef="answer",advance=True)
        self.path.write_bytes(self.start)
        self.event("checkpoint",handoffContext=dict(project="Test",restrictions=["Audit only"],auditOnly=True),
                   completed=[],remaining=[])
        self.event("present",bundle=self.desc)
        body = self.owner()
        self.assertNotIn("approve Phase 3",body)
        self.assertNotIn("~~~",body)
        with self.assertRaises(ValueError):
            self.event("approve",reply="Approve Phase 3",messageRef="owner",advance=True)
