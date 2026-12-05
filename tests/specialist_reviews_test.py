"""Fictional receipts for a project that explicitly requires ordered reviews."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/web-style-system/scripts"))
from specialist_reviews import review_specialists


class SpecialistReviewsTests(unittest.TestCase):
    def test_order_checkpoint_and_incomplete_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            digest = "b" * 64
            roles = ["Implementation", "Visual", "QA"]
            reviews = []
            for hour, role in enumerate(roles, 1):
                file = role + ".txt"
                (root / file).write_text("Fictional review " + role)
                reviews.append(dict(role=role, reviewer=role+" reviewer", sourceSha256=digest, evidence=file,
                                    startedAt=f"2026-05-11T0{hour}:00:00Z",
                                    finishedAt=f"2026-05-11T0{hour}:50:00Z", status="passed"))
            ledger = dict(specialistReviews=reviews, findings=[dict(status="verified")])
            self.assertEqual(review_specialists(root, roles, ledger, digest), [r + ".txt" for r in roles])
            with self.assertRaisesRegex(ValueError, "final source"):
                review_specialists(root, roles, ledger, "a" * 64)
            reviews[2]["startedAt"] = reviews[1]["startedAt"]
            with self.assertRaisesRegex(ValueError, "sequentially"):
                review_specialists(root, roles, ledger, digest)
            reviews[2] = dict(role="QA", status="blocked", reason="Fictional reviewer unavailable.")
            with self.assertRaisesRegex(ValueError, "incomplete"):
                review_specialists(root, roles, ledger, digest)
            ledger["findings"][0]["status"] = "implemented-unverified"
            self.assertEqual(len(review_specialists(root, roles, ledger, digest)), 2)
            ledger["findings"][0]["checks"] = {"one-consumer": "verified"}
            with self.assertRaisesRegex(ValueError, "incomplete"):
                review_specialists(root, roles, ledger, digest)

    def test_project_without_a_required_sequence(self):
        self.assertEqual(review_specialists(Path("."), [], {}, "a" * 64), [])
