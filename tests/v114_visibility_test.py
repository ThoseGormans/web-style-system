"""Exercise the public review using private, synthetic worksheet evidence."""
from copy import deepcopy
import time
import unittest
from unittest.mock import patch

import object_review_test
import verify_capture_test
import phase3_review
import verify
import verify_capture
import verify_metrics
import verify_review
import verify_state


def review():
    rows = [dict(page="orders", objectId=f"button-{i}", styleId="action", state="ready",
                 status="style changed") for i in range(4)]
    return dict(total=4, verified=0, open=4, kept=1, exceptions=1, buttons=4, buttonsVerified=0,
                buttonsOpen=4, scopeKnown=True, examples=rows[:3], openRows=rows)


class VisibilityTests(unittest.TestCase):
    def test_phase_three_shows_all_open_rows_in_one_inert_disclosure(self):
        sheet = review()
        sheet["openRows"].append(dict(sheet["openRows"][-1], styleId="size", objectId="</td><script>"))
        body, open_items = phase3_review.object_summary(sheet)
        text = "\n".join(body)
        self.assertTrue(open_items)
        self.assertIn("4 open", text)
        self.assertEqual(text.count("<details>"), 1)
        self.assertIn("button-3", text)
        self.assertIn("&lt;script&gt;", text)
        self.assertNotIn("<script>", text)
        self.assertIn("size", text)

    def test_owner_gets_every_object_and_property_even_beyond_three(self):
        summary = review()
        rows = [dict(r, differences={}) for r in summary["openRows"]]
        rows[-1]["differences"] = {
            "color": dict(expected="#333", actual="#111"),
            "padding": dict(expected="8px", actual="10px"),
            "width": dict(expected="120px", actual="140px"),
            "font-size": dict(expected="16px", actual="14px"),
            "buttonGeometry": dict(expected="approved button geometry", actual="icon alignment, clipping"),
        }
        rows[1].update(objectId="</script>", styleId="../private")
        page = dict(page="orders", context={"state":"ready"}, objectReview=summary,
                    objectResults=rows, comparisons=[], checks=[])
        before = deepcopy(page)
        body = "\n".join(verify_review.owner_review(dict(pages=[page])))
        for needle in ("button-0", "button-2", "button-3", "Style ID", "action", "orders", "ready",
                       "16px", "14px", "icon alignment", "clipping", "approved exceptions"):
            self.assertIn(needle, body)
        self.assertNotIn("</script>", body)
        self.assertNotIn("../private", body)
        self.assertNotIn("![Approved design]", body)
        self.assertEqual(page, before)

    def test_missing_kept_button_requests_evidence_without_proposing_an_edit(self):
        row = dict(objectId="print", styleId="primary", decision="keep-current", status="missing", differences={})
        page = dict(page="orders", objectResults=[row], comparisons=[], checks=[])
        body = "\n".join(verify_review.owner_review(dict(pages=[page])))
        self.assertIn("Keep current", body)
        self.assertIn("missing", body)
        self.assertIn("evidence", body)
        self.assertNotIn("found a design difference", body)
        self.assertNotIn("approving a correction", body)

    def test_kept_difference_overrides_the_page_match_without_creating_an_edit(self):
        f = verify_capture_test.CaptureTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        objects = object_review_test.ObjectReviewTests()
        objects.setUp()
        objects.sample.update(viewport=f.ctx["viewport"], scroll=f.ctx["scroll"])
        for obj in objects.sheet["rows"]:
            obj.update(f.ctx)
            obj.pop("system", None)
            if obj["styleId"] == "action":
                obj["styleId"] = "TABLE-01"
        condition = dict(f.ctx, id="c", pageId="orders", enumerated=True, disposition="reviewed")
        f.model["objectWorksheet"] = dict(objects.sheet, conditions=[condition], sha256="b"*64)
        objects.controls[2]["styles"]["color"] = "#fff"
        home = verify_state.storage(f.root)
        (home/"runs").mkdir()
        current = dict(branch="test-case", files={"site/orders.html":"x"})
        revision = verify_state.digest(current)
        edit = dict(id="d"*32, affected={"orders":[]}, excluded=[], changes={"site/orders.html":"edited"},
                    gaps=[], indexChanges=[], eligible=True, source=revision)
        capture = dict(verify_capture_test.mock_capture(f.ctx, revision, "16px"), objectSample=objects.sample)
        with patch.object(verify_capture, "capture", return_value=capture), \
                patch.object(verify, "snapshot", return_value=(f.plan, current, f.model, None)):
            run, _ = verify.measure(f.root, home, {}, "manual", False, time.monotonic(),
                                    f.plan, current, f.model, None, edit, None)
        self.assertEqual(run["summary"]["outcome"], "Incomplete")
        self.assertNotIn("AI-FIX-PROMPT.md", run["artifacts"])
        row = dict(verify_metrics.evidence(home, edit, run), id=edit["id"], affected=["orders"], excluded=[])
        result = verify_metrics.inventory(dict(f.plan, pages=[f.page]), current, [row])[0]
        self.assertEqual(result["status"], "Unverified")
        self.assertEqual(result["objectOpen"], 1)
        self.assertEqual(f.header.read_text(), f.original)

        # Older receipts still contain the complete private per-object results.
        previous = deepcopy(run)
        previous["pages"][0]["objectReview"].pop("openRows", None)
        previous["pages"][0]["objectReview"]["examples"] = []
        original = deepcopy(previous)
        display = verify_metrics.evidence(home, edit, previous)["objectReview"]["openRows"]
        self.assertEqual([item["objectId"] for item in display], ["old"])
        self.assertEqual(set(display[0]), {"page","objectId","styleId","state","status"})
        self.assertEqual(previous, original)

    def test_page_scope_is_local_and_never_hides_an_adjustment_or_stale_source(self):
        f = verify_capture_test.CaptureTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        pages = f.plan["pages"][:2]
        current = dict(files={p["file"]:"x" for p in pages})
        row = dict(id="test", affected=[p["id"] for p in pages], origin="manual", excluded=[],
                   outcome="Incomplete", checks=[dict(page=p["id"], status="Match", measured=False) for p in pages],
                   objectPages=[dict(page=p["id"], open=0, scopeKnown=(i==0)) for i,p in enumerate(pages)])

        def statuses():
            return [p["status"] for p in verify_metrics.inventory(dict(f.plan,pages=pages),current,[row])]
        self.assertEqual(statuses(), ["Match", "Unverified"])
        row["checks"][1]["status"] = "Adjust"
        self.assertEqual(statuses(), ["Match", "Adjust"])
        del current["files"][pages[1]["file"]]
        self.assertEqual(statuses(), ["Match", "Stale"])

    def test_aggregate_only_open_objects_cannot_support_a_page_match(self):
        f = verify_capture_test.CaptureTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        row = dict(id="test", affected=[f.page["id"]], origin="manual", excluded=[], outcome="Incomplete",
                   checks=[dict(page=f.page["id"], status="Match", measured=False)], objectReview=review())
        current = dict(files={f.page["file"]:"x"})
        result = verify_metrics.inventory(dict(f.plan,pages=[f.page]),current,[row])[0]
        self.assertEqual(result["status"], "Unverified")
        self.assertEqual(result["objectOpen"], 4)
