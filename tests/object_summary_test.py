"""Synthetic Phase 3 object counts and inert technical details in owner messages."""
from copy import deepcopy
import unittest

import guided_test as fixtures
import phase3_review


class ObjectSummaryTests(unittest.TestCase):
    def setUp(self):
        f = fixtures.GuidedTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.to_implementation()
        f.apply("finish", bundle=f.report("review"))
        self.root = f.root
        self.state = f.state()
        self.sample = dict(total=8,verified=3,open=2,kept=2,exceptions=1,buttons=4,
                           buttonsVerified=2,buttonsOpen=2,scopeKnown=True,
                           examples=[dict(page="Orders",objectId="pay",styleId="primary",
                                          state="disabled",status="unverified")])

    def render(self, review, blockers=()):
        state = deepcopy(self.state)
        state["final"]["coverage"]["objectReview"] = review
        before = deepcopy(state)
        result = phase3_review.summary(self.root,state,blockers)
        self.assertEqual(state,before)
        return result

    def test_counts_do_not_change_previous_permission_or_repeat_the_question(self):
        prior = phase3_review.summary(self.root,self.state,[])
        self.assertNotIn("buttons verified",prior[0])
        body,reply = self.render(self.sample)
        self.assertEqual(reply,prior[1])
        self.assertEqual(body.count("?"),prior[0].count("?"))
        self.assertIn("2 of 4 buttons verified",body)
        self.assertIn("2 buttons unverified",body)
        self.assertIn("3 of 8 objects verified",body)
        self.assertIn("2 open",body)
        self.assertIn("Kept current style · 2",body)
        self.assertIn("Approved exceptions · 1",body)
        self.assertNotIn("None found in the tested changes",body)
        detail = body.split("<details>")[1].split("</details>")[0]
        for word in ("Object and style IDs","Orders","pay","primary","disabled","unverified"):
            self.assertIn(word,detail)
        self.assertEqual(phase3_review.summary(self.root,self.state,[]),prior)

    def test_partial_screens_and_escaped_examples_cannot_claim_whole_site_success(self):
        rows = [dict(page="</details><script>sample()</script>",objectId=f"object-{i}",
                     styleId="a&b",state='"><img src=x>',status="verified") for i in range(5)]
        body,_ = self.render(dict(self.sample,scopeKnown=False,open=0,buttonsOpen=0,buttonsVerified=4,
                                  verified=8,kept=0,exceptions=0,examples=rows))
        self.assertIn("4 of 4 buttons verified",body)
        self.assertIn("Page coverage still needs evidence",body)
        self.assertNotIn("None found in the tested changes",body)
        self.assertEqual(body.count("</details>"),1)
        self.assertNotRegex(body,r"<script|<img|object-3|100%")
        self.assertIn("&lt;script&gt;",body)
        self.assertIn("a&amp;b",body)
        self.assertIn("object-2",body)

    def test_missing_invalid_or_zero_counts_never_imply_success(self):
        for review in (None,{},dict(self.sample,buttonsVerified=9),dict(self.sample,open=-1),
                       dict(self.sample,open=False),dict(self.sample,total=1)):
            with self.subTest(review=review):
                body,_ = self.render(review)
                self.assertIn("Object and button counts are unverified",body)
                self.assertNotIn("buttons verified",body)
                self.assertNotIn("None found in the tested changes",body)
        empty,_ = self.render(dict(self.sample,buttons=0,buttonsVerified=0,buttonsOpen=0,examples=[]))
        self.assertIn("No buttons recorded",empty)
        self.assertNotIn("0 of 0",empty)
        self.assertNotIn("<details>",empty)

    def test_open_objects_stay_visible_during_recheck(self):
        body,reply = self.render(self.sample,["Missing object comparisons"])
        self.assertIn("2 buttons unverified",body)
        self.assertIn("Some checks are incomplete",body)
        self.assertNotIn("approve",reply.lower().replace("approved",""))
