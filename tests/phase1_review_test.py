"""Application-independent bulk review fixtures."""
import unittest
from copy import deepcopy

from guided_test import guided
import phase1_review as review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.data = dict(worksheet=dict(rules=[], coverage=dict(rows=[]), proposalReview={}), sheets=[])
        ws = self.data["worksheet"]
        self.plans = ws["proposalReview"]
        self.rows = ws["coverage"]["rows"]
        self.specs = []
        for n, key in enumerate(("wide", "narrow", "remove")):
            self.specs.append(dict(id=f"R{n+1}", scope="library", terms="16px labels", name=key, members=[key]))
            ws["rules"].append(dict(id=key, interaction="actionable", styles={"font-size":"16px"}))
            self.plans[key] = dict(family="toolbar", purpose="destructive" if n==2 else "primary",
                basis="Synthetic local action", components=[key], occurrences={})
            for i in range(200):
                cid = f"{key}-{i}"
                self.rows.append(dict(id=cid, component=key, page="/"+cid, sheet=cid,
                    disposition="reviewed", assessment="proposed",viewport={"width":(320,1280)[n%2]}))
                self.data["sheets"].append(dict(id=cid, reference={"image":"current.png"}, callouts=[dict(ruleId=key)]))
                target = {m:0 for m in review.METRICS}
                target.update(width=120,height=44,lines=1,padding=[8,12,8,12],icons=["star"],
                              clipped=False, overflowX=False,overflowY=False,keyboardFocus=True,contrast=4.5)
                self.plans[key]["occurrences"][cid]=dict(sheet=cid,actual=deepcopy(target),target=target,notApplicable={})
        self.bundle = dict(phase=1,inventory=self.rows,tokens=[],itemIds=list(self.plans),
                           items={r["id"]:r for r in ws["rules"]},proposalReview=self.plans)

    def test_responsive_grouping_and_600_pages(self):
        review.validate(self.data)
        register = guided.review_items(self.specs,self.bundle)
        self.assertEqual(list(register),["R1","R3"])
        self.assertEqual(register["R1"]["members"],["wide","narrow"])
        q = guided.decision_queue(dict(decisions=register,current="R1",shown=None,initial=self.bundle,
                                      reviewFormat="batch",groupSize=100),dict(discoveryComplete=True))
        self.assertEqual((q["total"],len(q["comparisonBatches"])),(2,24))
        self.assertTrue(all(len(g)==25 for g in q["comparisonBatches"]))
        self.plans["narrow"]["variant"]="different compact behavior"
        self.assertEqual(len(guided.review_items(self.specs,self.bundle)),3)

    def test_quality_blocks_each_defect(self):
        row = self.plans["wide"]["occurrences"]["wide-0"]
        for metric in review.METRICS:
            with self.subTest(metric=metric):
                row["actual"][metric] = None
                with self.assertRaisesRegex(ValueError,metric):
                    review.validate(self.data)
                row["actual"][metric] = row["target"][metric]

    def test_preserve_exception_and_detect_conflict(self):
        plan = self.plans["wide"]
        plan["occurrences"]["wide-0"] = dict(exception="approved-banner", reason="preserve header")
        self.rows[0]["assessment"]="exception"
        review.validate(self.data)
        self.assertNotIn("wide-0", review.applicable(plan))
        state=dict(initial=deepcopy(self.bundle))
        review.final_check(state,self.bundle)
        plan["occurrences"]["wide-1"]["conflict"]="overlap"
        with self.assertRaisesRegex(ValueError,"conflicting"):
            review.final_check(state,self.bundle)
        del plan["occurrences"]["wide-1"]
        with self.assertRaisesRegex(ValueError,"responsive consumer"):
            review.validate(self.data)

    def test_semantics_and_prior_scope(self):
        self.plans["remove"]["purpose"]="non-action"
        with self.assertRaisesRegex(ValueError,"semantic"):
            review.validate(self.data)
        self.plans["remove"]["purpose"]="brand-exception"
        with self.assertRaisesRegex(ValueError,"approved exception"):
            review.validate(self.data)
        self.plans["remove"]["approval"]="decision-88"
        review.validate(self.data)
        self.specs[1]["scope"]="restricted"
        self.assertEqual(len(guided.review_items(self.specs,self.bundle)),3)

    def test_thousands_and_saved_partial_selection(self):
        register = {f"R{i}":dict(choice="approved" if i<=1900 else "pending",dependsOn=[])
                    for i in range(1,2308)}
        state=dict(decisions=register, current="R1901", shown=None, reviewFormat="batch", groupSize=100)
        q=guided.decision_queue(state,dict(discoveryComplete=True))
        self.assertEqual((q["total"],q["approved"],q["remaining"]),(2307,1900,407))
        self.assertIn("R1901–R2000",q["summary"])
        self.assertEqual(len(q["display"]),100)

    def test_rejection_does_not_enter_candidate_css(self):
        from stage1_test import Stage1Tests
        fixture = Stage1Tests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        data=fixture.data
        ws=data["worksheet"]
        rule=ws["rules"][0]
        self.assertIn(rule["selector"],guided.stage1.build_stylesheet(data))
        ws["decisionHistory"]=dict(schemaVersion="guided-decisions/2",
            items=[dict(choice="rejected",members=[rule["id"]])])
        self.assertNotIn(rule["selector"],guided.stage1.build_stylesheet(data))
