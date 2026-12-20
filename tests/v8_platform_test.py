"""Fictional reader tests. Generated pixels never count as native evidence."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"skills/web-style-system/scripts"), str(ROOT/"examples/verify-v8")]
from prepare import mapping
from platform_evidence import ingest, journal, artifact, PLATFORMS
from platform_mapping import decide, impact
from platform_compare import project, projection
from verify_state import storage, digest

CTX = dict(os="Test", runtime="Reader", model="Synthetic", orientation="portrait", width=390, height=844,
           density=1, fontScale=1, display="normal", locale="en", theme="light", keyboard=False, scroll=0,
           safeArea="0 0 0 0")
DEV = dict(web="browser", ios="simulator", android="emulator")


def pixels(color="blue"):
    stream = BytesIO()
    Image.new("RGB",(390,844),color).save(stream, format="PNG")
    return stream.getvalue()


class Reader(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = storage(self.root)
        self.plan = mapping(sha256(b"sample").hexdigest())
        self.plan["tasks"] = self.plan["tasks"][:1]
        self.task = self.plan["tasks"][0]
        web = self.task["targets"]["web"]
        web["files"] = ["example.html"]
        (self.root/"example.html").write_bytes(b"sample")
        for p, target in self.task["targets"].items():
            target["reference"] = dict(sha256=sha256(pixels()).hexdigest(), decision=p+"-control",
                                       version="v1", device=DEV[p], context=CTX.copy())
        self.folder = self.root/"bundle"
        self.folder.mkdir()
        self.time = datetime.now(timezone.utc)-timedelta(minutes=1)

    def bundle(self, p, color="blue", **changes):
        self.time += timedelta(milliseconds=1)
        png = pixels(color)
        (self.folder/"screen.png").write_bytes(png)
        view = dict(task="request", state="invalid", file="screen.png", sha256=sha256(png).hexdigest(),
                    actions=dict(self.task["outcomes"], **changes), accessibility={"focus":"title"},
                    measurements=dict(overflow=False,source=sha256(b"sample").hexdigest()))
        return dict(schema="platform-evidence/1", platform=p, fixture="maintenance-1", build=p+"-1",
                    revision="r1", device=DEV[p], captured=self.time.isoformat(), context=CTX.copy(), views=[view])

    def submit(self, data):
        (self.folder/"manifest.json").write_text(json.dumps(data),encoding="utf-8")
        return ingest(self.home,self.plan,self.folder)

    def row(self):
        return project(self.home,self.plan)["rows"][0]

    def test_H_I_impact_is_scoped_and_read_only(self):
        prior = digest(self.plan)
        shared = impact(self.plan,"request","web",True)
        self.assertEqual([r["platform"] for r in shared[1:]],["ios","android"])
        self.assertEqual([r["platform"] for r in impact(self.plan,"request","ios",False)],["ios"])
        self.assertEqual(prior,digest(self.plan))

    def test_J_clean_then_missing_android(self):
        for p in PLATFORMS:
            self.submit(self.bundle(p))
        self.assertEqual(self.row()["status"],"Match")
        self.task["targets"]["android"]["revision"]="new"
        row = self.row()
        self.assertEqual([row[p]["status"] for p in PLATFORMS],["Match","Match","Unverified"])
        self.assertEqual(row["outcome"],"Unverified")
        self.assertEqual(project(self.home,self.plan)["metrics"][1]["denominator"],17)

    def test_K_reject_stale_build_and_retain_history(self):
        data = self.bundle("ios")
        self.submit(data)
        before = journal(self.home)
        self.task["targets"]["ios"]["build"]="next"
        with self.assertRaises(ValueError):
            self.submit(data)
        self.assertEqual(journal(self.home),before)
        self.assertEqual(self.row()["ios"]["status"],"Unverified")

    def test_L_refuse_damaged_mixed_unsafe_and_interrupted(self):
        self.submit(self.bundle("web"))
        before = journal(self.home)
        data = self.bundle("android","red")
        for patchset in ({"fixture":"old"},{"schema":"other"},{"device":"browser"},{"views":data["views"]*2},
                         {"context":{}},{"captured":"no date"},{"revision":"unknown"}):
            with self.subTest(fields=list(patchset)),self.assertRaises(ValueError):
                self.submit(dict(data,**patchset))
        for patchset in ({"file":"../a.png"},{"sha256":"0"*64},{"state":"other"},{"actions":[]},{"task":"other"}):
            with self.assertRaises(ValueError):
                self.submit(dict(data,views=[dict(data["views"][0],**patchset)]))
        with patch("platform_evidence.save",side_effect=OSError("interrupted")), self.assertRaises(OSError):
            self.submit(data)
        self.assertEqual(self.row()["android"]["status"],"Unverified")
        (self.folder/"screen.png").unlink()
        with self.assertRaisesRegex(ValueError, "Unexpected bundle contents"):
            self.submit(data)
        self.assertEqual(journal(self.home),before)
        self.submit(self.bundle("android","red"))
        self.assertEqual(self.row()["android"]["status"],"Adjust")

    def test_M_variation_expiry_and_withdrawal(self):
        self.submit(self.bundle("web"))
        self.submit(self.bundle("ios","red"))
        self.submit(self.bundle("android","red"))
        expiry = (datetime.now(timezone.utc)+timedelta(hours=1)).isoformat()
        decide(self.home,self.plan,"request","ios","Approve variation","Icon only",expiry)
        row = self.row()
        self.assertEqual(row["ios"]["status"],"Match")
        self.assertEqual(row["android"]["status"],"Adjust")
        later = project(self.home,self.plan,datetime.now(timezone.utc)+timedelta(hours=2))
        self.assertEqual(later["rows"][0]["ios"]["status"],"Adjust")
        decide(self.home,self.plan,"request","ios","Withdraw","Owner withdrew")
        self.assertEqual(self.row()["ios"]["status"],"Adjust")
        self.assertEqual(len(self.row()["ios"]["decisions"]),2)

    def test_O_repeat_is_immutable(self):
        record = self.bundle("web")
        self.submit(record)
        before = {p:p.stat().st_mtime_ns for p in self.home.rglob("*")}
        self.submit(record)
        self.assertEqual(self.row(),self.row())
        self.assertEqual(before,{p:p.stat().st_mtime_ns for p in self.home.rglob("*")})
        self.assertEqual(len(journal(self.home)["imports"]),1)

    def test_all_twelve_seeded_outcomes_remain_visible(self):
        for p in PLATFORMS:
            for name in ("invalid","saved","lost","duplicates"):
                with self.subTest(platform=p,check=name):
                    self.submit(self.bundle(p,**{name:2}))
                    row = self.row()
                    self.assertEqual(row["outcome"],"Adjust")
                    self.assertEqual(row[p]["checks"]["outcomes."+name],"Adjust")
                    self.assertEqual(row[p]["findings"][0]["priority"],"High")

    def test_source_and_capture_loss_never_pass(self):
        self.submit(self.bundle("web"))
        source = self.root/"example.html"
        source.write_text("changed")
        self.assertEqual(self.row()["web"]["status"],"Unverified")
        source.write_bytes(b"sample")
        (self.home/self.row()["web"]["actual"]).write_bytes(b"bad")
        self.assertEqual(self.row()["web"]["status"],"Unverified")
        (self.home/"platforms/journal.json").write_text("{}")
        self.assertIsNone(projection(self.home,self.plan))


    def test_identical_targets_cannot_borrow_another_platforms_approval(self):
        self.task["targets"]["android"] = deepcopy(self.task["targets"]["ios"])
        self.submit(self.bundle("ios","red"))
        with self.assertRaises(ValueError):
            decide(self.home,self.plan,"request","android","Approve variation","Not inspected")

    def test_damage_prevents_approval_but_never_blocks_withdrawal(self):
        self.submit(self.bundle("web"))
        self.submit(self.bundle("ios","red"))
        decide(self.home,self.plan,"request","ios","Approve variation","Icon only")
        (self.home/self.row()["ios"]["actual"]).write_bytes(b"bad")
        decide(self.home,self.plan,"request","ios","Withdraw","Remove grant")
        with self.assertRaises(ValueError):
            decide(self.home,self.plan,"request","ios","Approve variation","Not inspected")

    def test_expired_exclusion_returns_to_impact(self):
        self.task["targets"]["ios"] = dict(availability="excluded",decision="D1",reason="Temporary",
            expiry="2000-01-01T00:00:00Z",owner="Test")
        self.assertIn("ios",[r["platform"] for r in impact(self.plan,"request","web",True)])

    def test_scoped_approval_cannot_revive_an_expired_grant_after_newer_capture(self):
        self.submit(self.bundle("web"))
        self.submit(self.bundle("ios","red"))
        decide(self.home,self.plan,"request","ios","Approve variation","Scoped icon")
        self.submit(self.bundle("ios","green"))
        self.assertEqual(self.row()["ios"]["status"],"Adjust")


    def test_missing_claim_not_counted_and_recurrence_uses_observed_recovery(self):
        self.submit(self.bundle("web",lost=1))
        self.submit(self.bundle("web"))
        self.submit(self.bundle("web",lost=1))
        self.assertEqual(self.row()["web"]["findings"][0]["recurrence"],1)
        stale = self.bundle("web")
        del stale["views"][0]["actions"]["lost"]
        self.submit(stale)
        self.assertEqual(self.row()["web"]["checks"]["outcomes.lost"],"Unverified")
        self.assertEqual(self.row()["web"]["findings"][0]["recurrence"],None)

    def test_reject_nonfinite_and_zero_size_even_in_nested_observations(self):
        bad = self.bundle("ios")
        bad["views"][0]["measurements"]["width"] = 0
        with self.assertRaises(ValueError):
            self.submit(bad)

    def test_unmapped_target_cannot_reduce_evidence_denominator(self):
        del self.task["targets"]["android"]
        self.assertEqual(project(self.home,self.plan)["metrics"][1]["denominator"],17)

    def test_history_repeat_cannot_resurrect_a_previously_verified_record(self):
        first = self.bundle("web")
        self.submit(first)
        self.submit(self.bundle("web",saved=2))
        with self.assertRaises(ValueError):
            self.submit(first)
        self.assertEqual(self.row()["web"]["status"],"Adjust")


    def test_source_pin_rejects_moved_file_boundaries(self):
        web = self.task["targets"]["web"]
        web["files"].append("extra.html")
        (self.root/"example.html").write_bytes(b"s")
        (self.root/"extra.html").write_bytes(b"ample")
        self.submit(self.bundle("web"))
        self.assertEqual(self.row()["web"]["status"],"Unverified")

    def test_no_disappearing_defect_after_incomplete_or_different_profile(self):
        previous = self.submit(self.bundle("web",saved=2))
        partial = self.bundle("web")
        del partial["views"][0]["actions"]["saved"]
        self.submit(partial)
        current = self.row()["web"]
        self.assertEqual(current["checks"]["outcomes.saved"],"Unverified")
        self.assertTrue(any(f["priority"]=="High" and f["evidence"]==previous for f in current["findings"]))
        other = self.bundle("web")
        other["context"]["theme"] = "dark"
        self.submit(other)
        self.assertEqual(self.row()["outcome"],"Adjust")
        self.submit(self.bundle("web"))
        self.assertEqual(self.row()["web"]["status"],"Match")

    def test_resaved_decision_with_stale_identity_is_refused(self):
        from platform_evidence import publish
        self.submit(self.bundle("web"))
        self.submit(self.bundle("ios","red"))
        decide(self.home,self.plan,"request","ios","Defer","Pending")
        data = journal(self.home)
        data["decisions"][0]["choice"] = "Approve variation"
        publish(self.home,data)
        self.assertIsNone(projection(self.home,self.plan))

    def test_other_theme_cannot_establish_recovery(self):
        self.submit(self.bundle("web", lost=1))
        other = self.bundle("web")
        other["context"]["theme"] = "dark"
        self.submit(other)
        self.submit(self.bundle("web", lost=1))
        finding = self.row()["web"]["findings"][0]
        self.assertEqual(finding["recurrence"], 0)
        self.assertFalse(finding["introduced"])

    def test_one_prior_capture_read_for_multiple_differences(self):
        self.submit(self.bundle("web", "red"))
        self.submit(self.bundle("web", lost=1, saved=2))
        import platform_compare
        with patch.object(platform_compare, "image", wraps=platform_compare.image) as reader:
            current = self.row()["web"]
        self.assertEqual(current["outcome"], "Adjust")
        red = sha256(pixels("red")).hexdigest()
        self.assertEqual(sum(c.args[1] == red for c in reader.call_args_list), 1)

    def test_recovery_image_is_revalidated_on_each_projection(self):
        self.submit(self.bundle("web", lost=1))
        self.submit(self.bundle("web", "red"))
        self.submit(self.bundle("web", lost=1))
        self.assertEqual(self.row()["web"]["findings"][0]["recurrence"], 1)
        (self.home / artifact(sha256(pixels("red")).hexdigest())).write_bytes(b"damaged")
        self.assertEqual(self.row()["web"]["findings"][0]["recurrence"], 0)

    def test_open_profiles_have_distinct_stable_ids_and_handoff_evidence(self):
        first = self.submit(self.bundle("web", lost=1))
        other = self.bundle("web", lost=1)
        other["context"]["theme"] = "dark"
        second = self.submit(other)
        current = self.row()["web"]
        ids = {f["evidence"]: f["id"] for f in current["findings"] if f["cause"] == "outcomes.lost"}
        self.assertNotEqual(ids[first], ids[second])
        self.assertIn(first, current["handoff"])
        self.submit(self.bundle("web", lost=1))
        latest = self.row()["web"]
        self.assertIn(second, latest["handoff"])
        self.assertEqual({f["id"] for f in latest["findings"] if f["cause"] == "outcomes.lost"}, set(ids.values()))

    def test_identical_historical_bytes_read_once_and_rechecked_next_projection(self):
        self.submit(self.bundle("web", "red"))
        self.submit(self.bundle("web", "red", lost=1))
        self.submit(self.bundle("web", lost=1))
        import platform_compare
        red = sha256(pixels("red")).hexdigest()
        with patch.object(platform_compare, "image", wraps=platform_compare.image) as reader:
            self.row()
            self.row()
        self.assertEqual(sum(c.args[1] == red for c in reader.call_args_list), 2)

    def test_carried_finding_retains_its_own_age_and_recurrence(self):
        self.time -= timedelta(days=4)
        self.submit(self.bundle("web", lost=1))
        self.submit(self.bundle("web"))
        last = self.submit(self.bundle("web", lost=1))
        self.time += timedelta(days=4)
        dark = self.bundle("web")
        dark["context"]["theme"] = "dark"
        self.submit(dark)
        cell = self.row()["web"]
        self.assertEqual(cell["age"], "0d")
        finding, = [f for f in cell["findings"] if f["evidence"] == last]
        self.assertEqual((finding["age"], finding["recurrence"]), ("4d", 1))

    def test_carried_finding_does_not_credit_damaged_recovery(self):
        self.submit(self.bundle("web", lost=1))
        self.submit(self.bundle("web", "red"))
        last = self.submit(self.bundle("web", lost=1))
        partial = self.bundle("web")
        del partial["views"][0]["actions"]["lost"]
        self.submit(partial)
        def carried():
            return next(f for f in self.row()["web"]["findings"] if f["evidence"] == last)
        self.assertEqual(carried()["recurrence"], 1)
        (self.home / artifact(sha256(pixels("red")).hexdigest())).write_bytes(b"missing")
        self.assertEqual(carried()["recurrence"], 0)

    def test_damaged_last_difference_cannot_borrow_a_recurrence_count(self):
        self.submit(self.bundle("web", lost=1))
        self.submit(self.bundle("web"))
        last = self.submit(self.bundle("web", "red", lost=1))
        dark = self.bundle("web")
        dark["context"]["theme"] = "dark"
        self.submit(dark)
        (self.home / artifact(sha256(pixels("red")).hexdigest())).write_bytes(b"missing")
        cell = self.row()["web"]
        self.assertEqual(cell["outcome"], "Adjust")
        finding, = [f for f in cell["findings"] if f["cause"] == "outcomes.lost"]
        self.assertEqual(finding["evidence"], last)
        self.assertIsNone(finding["recurrence"])

    def test_visual_difference_survives_other_profile_until_verified_recovery(self):
        self.submit(self.bundle("web"))
        first = self.submit(self.bundle("web", "red"))
        original, = self.row()["web"]["findings"]
        self.assertEqual(original["cause"], "visual")
        dark = self.bundle("web")
        dark["context"]["theme"] = "dark"
        self.submit(dark)
        cell = self.row()["web"]
        self.assertEqual(cell["status"], "Adjust")
        self.assertEqual(cell["checks"]["visual"], "Unverified")
        finding, = [f for f in cell["findings"] if f["cause"] == "visual"]
        self.assertEqual((finding["id"], finding["evidence"]), (original["id"], first))
        self.submit(self.bundle("web"))
        self.assertEqual(self.row()["web"]["status"], "Match")

    def test_visual_recurrence_requires_verified_comparable_recovery(self):
        self.submit(self.bundle("web", "red"))
        self.submit(self.bundle("web", "red"))
        prior = self.submit(self.bundle("web"))
        self.submit(self.bundle("web", "red"))
        finding, = self.row()["web"]["findings"]
        self.assertEqual(finding["recurrence"], 1)
        self.assertEqual(finding["prior"], prior)
        self.assertTrue(finding["introduced"])

    def test_approved_visual_history_stays_scoped_across_profile_changes(self):
        self.submit(self.bundle("web"))
        red = self.submit(self.bundle("web", "red"))
        expiry = (datetime.now(timezone.utc)+timedelta(hours=1)).isoformat()
        decide(self.home,self.plan,"request","web","Approve variation","Scoped icon",expiry)
        dark = self.bundle("web")
        dark["context"]["theme"] = "dark"
        self.submit(dark)
        self.assertEqual(self.row()["web"]["status"], "Unverified")
        later = project(self.home,self.plan,datetime.now(timezone.utc)+timedelta(hours=2))
        cell = later["rows"][0]["web"]
        finding, = [f for f in cell["findings"] if f["cause"] == "visual"]
        self.assertEqual(finding["evidence"], red)
        self.assertEqual(cell["status"], "Adjust")

    def test_equivalent_numeric_visual_context_stays_comparable(self):
        self.submit(self.bundle("web"))
        changed = self.bundle("web", "red")
        changed["context"]["density"] = 1.0
        first = self.submit(changed)
        self.assertEqual(self.row()["web"]["checks"]["visual"], "Adjust")
        dark = self.bundle("web")
        dark["context"]["theme"] = "dark"
        self.submit(dark)
        self.assertEqual(self.row()["web"]["status"], "Adjust")
        self.assertTrue(any(f["evidence"] == first for f in self.row()["web"]["findings"]))

    def test_active_variation_is_not_a_visual_defect_episode(self):
        self.submit(self.bundle("web"))
        self.submit(self.bundle("web", "red"))
        expiry = (datetime.now(timezone.utc)+timedelta(hours=1)).isoformat()
        decide(self.home,self.plan,"request","web","Approve variation","Scoped icon",expiry)
        self.submit(self.bundle("web"))
        self.submit(self.bundle("web", "green"))
        finding, = self.row()["web"]["findings"]
        self.assertEqual(finding["recurrence"], 0)
        later = project(self.home,self.plan,datetime.now(timezone.utc)+timedelta(hours=2))
        finding, = later["rows"][0]["web"]["findings"]
        self.assertEqual(finding["recurrence"], 1)
