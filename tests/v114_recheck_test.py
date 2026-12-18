"""A new measurement can change the worksheet without creating a new edit."""
from contextlib import ExitStack
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from verify_cli_test import vs
import guided
import phase4_protection
import verify_phase4 as phase4


def counts(matched):
    opened = 4 - matched
    return dict(total=4, verified=matched, open=opened, kept=1, exceptions=1, buttons=4,
                buttonsVerified=matched, buttonsOpen=opened, scopeKnown=True, examples=[])


def observation(number, matched, *, edit=False):
    status = "Match" if matched == 4 else "Unverified"
    check = dict(status=status, measured=True, current="current.png", reference="reference.png")
    return dict(id=str(number), eligible=edit, at=f"2026-01-0{number}T00:00:00Z",
                source="same", full=not edit, affected=["orders"], checks=[check], origin="manual",
                outcome="Verified" if matched == 4 else "Incomplete",
                objectReview=dict(counts(matched), worksheetSha256="sheet", latestEdit=True))


class Rechecks(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        root = Path(stack.enter_context(TemporaryDirectory())).resolve()
        self.home = root / vs.PRIVATE
        self.home.mkdir(parents=True)
        (root / "state.json").write_text("{}")
        handoff = dict(firstSeen="2026-01-02T00:00:00Z", checkpoint="state.json", result="review")
        index = dict(startedAt="2026-01-01T00:00:00Z", active="set", sets={"set": handoff})
        self.accepted = counts(4)
        state = dict(final={"coverage": {"objectReview": self.accepted}}, approvals={"1": {}})
        frozen = {"artifacts": {"objectWorksheet": {"sha256": "sheet"}}}
        for module, name, value in (
                (phase4, "read_index", index), (guided, "load", state), (guided, "project", root),
                (phase4, "identity", "set"), (phase4, "checkpoint", "review"),
                (guided, "verify_frozen", frozen), (phase4, "delivery", {"result": "prepared"}),
                (phase4_protection, "public_status", {"status": "installed"})):
            stack.enter_context(patch.object(module, name, return_value=value))

    def snapshot(self, *rows, freshness="Current at refresh"):
        data = dict(freshness=freshness, revision="same", rows=list(rows), warnings=[], issues=[], gaps=[])
        original = deepcopy(data)
        report = phase4.snapshot(self.home, data)
        self.assertEqual(data, original)
        return report

    def test_full_recheck_changes_counts_in_both_directions_without_adding_an_edit(self):
        for previous, latest in ((4, 3), (3, 4)):
            with self.subTest(previous=previous, latest=latest):
                report = self.snapshot(observation(3, previous, edit=True), observation(4, latest))
                actual = report["objectReview"]
                self.assertEqual((actual["verified"], actual["buttonsVerified"]), (latest, latest))
                self.assertEqual((actual["open"], actual["buttonsOpen"]), (4-latest, 4-latest))
                self.assertEqual((actual["kept"], actual["exceptions"]), (1, 1))
                self.assertTrue(actual["latestRecheck"])
                self.assertTrue(actual["full"])
                self.assertFalse(actual["latestEdit"])
                self.assertEqual(actual["observationId"], "4")
                self.assertEqual((report["edits"], report["recorded"], report["manual"]), (1, 1, 1))
                self.assertEqual(report["metrics"]["checked"], int(previous == 4))
        self.assertEqual(self.accepted, counts(4))

    def test_no_edit_required_and_cached_repeat_cannot_replace_a_measurement(self):
        recheck = observation(3, 3)
        cached = dict(observation(4, 4), reused=1)
        report = self.snapshot(recheck, cached)
        self.assertEqual(report["objectReview"]["buttonsVerified"], 3)
        self.assertEqual(report["edits"], 0)
        self.assertIsNone(report["coverage"])
        self.assertEqual(self.snapshot(observation(1, 3), cached)["objectReview"], self.accepted)

    def test_partial_retry_has_its_own_scope_and_a_new_edit_supersedes_it(self):
        retry = dict(observation(4, 3), full=False, retryOf="3")
        edit = observation(5, 4, edit=True)
        result = self.snapshot(observation(3, 4, edit=True), retry)["objectReview"]
        self.assertEqual(result["buttonsVerified"], 3)
        self.assertFalse(result["full"])
        self.assertTrue(result["latestRecheck"])
        current = self.snapshot(retry, edit)["objectReview"]
        self.assertEqual(current["observationId"], "5")
        self.assertTrue(current["latestEdit"])
        self.assertFalse(current["latestRecheck"])

    def test_missing_or_mismatched_evidence_cannot_reinstate_old_counts(self):
        good = observation(3, 4, edit=True)
        bad = observation(4, 4)
        for update in ({"source": "other"}, {"objectReview": None}, {"scopeUnknown": True},
                       {"inventoryUnknown": True},
                       {"objectReview": dict(bad["objectReview"], worksheetSha256="other")}):
            with self.subTest(update=update):
                result = self.snapshot(good, dict(bad, **update))["objectReview"]
                self.assertEqual((result["verified"], result["buttonsOpen"], result["scopeKnown"]), (0, 4, False))
                self.assertNotIn("observationId", result)
        for freshness in ("Stale", "Unknown", "Pending"):
            with self.subTest(freshness=freshness):
                result = self.snapshot(freshness=freshness)["objectReview"]
                self.assertFalse(result["scopeKnown"])
                self.assertEqual(result["verified"], 0)

    def test_partial_worksheet_cannot_count_as_a_fully_checked_edit(self):
        edit = observation(3, 3, edit=True)
        edit["outcome"] = "Needs adjustment"
        edit["checks"][0]["status"] = "Adjust"
        edit["objectReview"]["scopeKnown"] = False
        report = self.snapshot(edit)
        self.assertEqual(report["coverage"], 0)
        self.assertIsNone(report["metrics"]["compliance"])
        self.assertEqual(report["objectReview"]["verified"], 3)
        self.assertFalse(report["objectReview"]["scopeKnown"])
        edit["objectReview"]["scopeKnown"] = True
        complete = self.snapshot(edit)
        self.assertEqual(complete["coverage"], 100)
        self.assertEqual(complete["metrics"]["compliance"], 0)

    def test_stale_counts_clear_previous_details_and_links(self):
        old = dict(counts(3), openRows=[{"objectId":"save"}], examples=[{"objectId":"save"}],
                   observationId="old", latestEdit=True)
        stale = phase4.object_status(old, True)
        self.assertFalse(stale["examples"])
        self.assertFalse(stale.get("openRows"))
        self.assertNotIn("observationId", stale)
        self.assertFalse(stale.get("latestEdit"))
        self.assertTrue(old["openRows"])
