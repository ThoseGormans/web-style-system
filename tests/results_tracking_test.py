"""Synthetic local observations, real CSS snapshots and guided completion, no release."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/web-style-system/scripts"))
import final_results
import owner_workflow
import results_objects as objects
import results_styles
import results_tracking as tracking
import verify_state as vs


def inventory():
    data, rows = [], []
    views = [("one", "page", "orders"), ("two", "page", "orders"), ("three", "page", "returns"),
             ("four", "dialog", "orders"), ("five", "generated-pdf", "orders")]
    for condition, surface, page in views:
        css = dict(color="#000", height="44px", **{"font-size":"1rem"})
        obj = dict(objectId="save", selector=".action", styles=css, button=surface=="page",
                   styleIds=["ink","size"], rootFontSizePx=16, objectType="label")
        if surface == "page":
            obj.update(componentId="save", componentSource={"path":"Save.tsx"},
                       sharedStyles={"color":{"path":"site.css", "selector":".action"}})
        context = dict(system="generated-pdf" if surface=="generated-pdf" else "signed-in",
                       id=condition, page=page, objects=[obj], disposition="reviewed")
        if surface == "dialog":
            context.update(viewId="confirmation",surfaceType="dialog")
        data.append(context)
        for rid, prop in zip(obj["styleIds"], ("color","font-size")):
            rows.append(dict(id=condition+rid, objectId="save", styleId=rid, conditionId=condition,
                             baseline=css, target={prop:css[prop]}, selector=".action", button=obj["button"],
                             decision="exception" if surface=="dialog" else "approved"))
    return data, dict(rows=rows, sha256="worksheet")


def scenario(root):
    data, sheet = inventory()
    base = objects.baseline(data,sheet)
    (root/"site.css").write_text(".action { color: black; }")
    (root/"Save.tsx").write_text("const save = 'before';")
    base["source"] = results_styles.snapshot(root, base["components"])
    (root/"site.css").write_text(".action { color: white; }")
    (root/"Save.tsx").write_text("const save = 'after';")
    updated = results_styles.snapshot(root, base["components"])
    base["components"] = [c["id"] for c in base["components"]]
    base["decisions"] = {row["id"]:row["decision"] for row in sheet["rows"]}
    links = [dict(id=r["id"],checkIds=[r["id"]]) for r in data]
    issues = [dict(id=k, checkIds=[k], priority="high", kind="fit" if k=="three" else "a11y",
                   classification="confirmed",ruleId="ink",selector=".action",recommendation="Align color")
              for k in ("one","two","three")]
    pairs = objects.finding_groups(base,sheet,dict(inventoryReconciliation=links,findings=issues))
    results = [dict(id=r["id"],status="style changed" if r["conditionId"] in ("one","two","three")
                    and r["styleId"]=="ink" else "verified") for r in sheet["rows"]]
    audit = dict(pairs, statuses=objects.statuses(base,results), linked=True, inaccessible=[], inventoryComplete=True)
    observed = {r["id"]:dict(styles={"color":"#000" if r["conditionId"]=="four" else "white",
                                    "font-size":"16px","height":"44px"}) for r in sheet["rows"]}
    delta = objects.changed(base, sheet, observed, data, results_styles.unambiguous_changes(base["source"],updated))
    after = dict(delta, source=updated, statuses={key:"compliant" for key in base["objects"]}, complete=True)
    return dict(tracking=dict(baseline=base, audit=audit, implementation=after,
                              starts={str(i):f"2026-06-01T10:0{i}:00Z" for i in range(1,5)},
                              completed="2026-06-01T10:05:00Z"),
                approvals={"1":dict(ids=["ink","size"],bundle=dict(artifacts={}, coverage=dict(siteWide=True))),
                           "2":dict(ids=["one","two","three"],bundle=dict(artifacts={},fixes={}))},
                final=dict(items={i:dict(status="verified") for i in ("one","two","three")},
                           coverage=dict(tests=dict(passed=3,blocked=1)), artifacts={}),
                handoffContext={"project":"Sample shop"}, journal=[])


class Tracking(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve()
        self.state = scenario(self.root)

    def test_live_times_count_return_visits_without_reclassifying_the_independent_check(self):
        state = self.state
        owner_workflow.initialize(state)
        track = state["tracking"]
        del track["completed"]
        self.assertEqual(tracking.elapsed(track, "2026-06-01T10:05:00Z"),
                         dict(phase1=60, phase2=60, phase3=60, phase4=60, phase5=None,
                              total=240, reviewAndImplementation=180))
        state.update(journal=[dict(at="2026-06-01T10:05:00Z")], phase=3, step="implement")
        tracking.advance(self.root, state, 4, "cross-validation", "correct", {})
        state.update(journal=[dict(at="2026-06-01T10:07:00Z")], phase=4, step="cross-validation")
        tracking.advance(self.root, state, 3, "implementation-review", "accept", {})
        restored = json.loads(json.dumps(track))
        self.assertEqual(tracking.elapsed(restored, "2026-06-01T10:09:00Z"),
                         dict(phase1=60, phase2=60, phase3=180, phase4=180, phase5=None,
                              total=480, reviewAndImplementation=300))
        self.assertTrue(all(t is None for t in tracking.elapsed(restored, "2026-06-01T10:06:00Z").values()))

    def test_timing_neither_infers_completion_nor_relabels_historical_delivery(self):
        track = self.state["tracking"]
        original = tracking.summarize(self.state)
        self.assertNotIn("phaseLabels", original)
        self.assertNotIn("phase5", original["timing"])
        self.assertEqual(original["timing"]["phase4"], 60)
        owner_workflow.initialize(self.state)
        self.assertTrue(all(t is None for t in tracking.elapsed(track).values()))
        track["starts"]["5"] = "2026-06-01T10:04:15Z"
        report = tracking.summarize(self.state)
        self.assertEqual(report["phaseLabels"][-2:], ["Independent Cross-Validation", "Release and Protect"])
        self.assertEqual(report["timing"], dict(phase1=60, phase2=60, phase3=60, phase4=15,
                                                 phase5=45, total=240, reviewAndImplementation=180))
        self.assertEqual(report["timing"], tracking.elapsed(track, "2026-06-01T11:00:00Z"))
        del track["starts"]["3"]
        self.assertTrue(all(t is None for t in tracking.elapsed(track).values()))

    def test_returning_to_implementation_with_missing_history_keeps_timing_unknown(self):
        state = self.state
        state.update(tracking={}, journal=[dict(at="2026-06-01T10:04:00Z")], phase=3, step="implement")
        owner_workflow.initialize(state)
        tracking.advance(self.root, state, 4, "cross-validation", "recheck", {})
        restored = state["tracking"]
        self.assertEqual(restored["starts"], {"3":"2026-06-01T10:04:00Z"})
        self.assertTrue(all(t is None for t in tracking.elapsed(restored, "2026-06-01T10:06:00Z").values()))

    def test_owner_correction_invalidates_previous_verification_until_new_measurements(self):
        self.state.update(journal=[dict(at="2026-06-01T10:06:00Z")],phase=3,step="implement")
        tracking.advance(self.root,self.state,3,"deployment-question","correct",{})
        track = self.state["tracking"]
        self.assertNotIn("implementation",track)
        self.assertNotIn("4",track["starts"])
        self.assertIn("baseline",track)
        self.assertIn("audit",track)

    def test_partial_counts_do_not_round_to_total_success_or_total_failure(self):
        self.assertEqual(tracking.ratio(2999,3000),99.9667)
        self.assertEqual(tracking.ratio(1,3000),0.0333)
        self.assertEqual(tracking.ratio(3000,3000),100)
        self.assertEqual(tracking.ratio(0,3000),0)
        self.assertIsNone(tracking.ratio(0,0))

    def test_relative_type_needs_comparable_measurements(self):
        data, sheet = inventory()
        base = objects.baseline(data,sheet)
        data[0]["objects"][0]["rootFontSizePx"] = 16
        row = sheet["rows"][0]
        row["baseline"] = {"font-size":"1rem"}
        observed = {row["id"]:dict(styles={"font-size":"1rem"})}
        def changes():
            return objects.changed(base, sheet, observed, data,set())
        self.assertFalse(changes()["changes"])
        self.assertEqual(changes()["measured"],[row["id"]])
        observed[row["id"]]["styles"]["font-size"] = "17px"
        self.assertTrue(changes()["changes"])
        del data[0]["objects"][0]["rootFontSizePx"]
        self.assertFalse(changes()["measured"])
        self.assertFalse(changes()["changes"])
        row["baseline"]["height"] = observed[row["id"]]["styles"]["height"] = "44px"
        self.assertFalse(changes()["measured"])
        observed[row["id"]]["styles"]["height"] = "46px"
        self.assertEqual(next(iter(changes()["changes"].values()))[row["id"]], ["height"])
        observed[row["id"]]["styles"]["height"] = "44px"
        data[0]["objects"][0]["rootFontSizePx"] = 16
        observed[row["id"]]["styles"]["font-size"] = "16px"
        self.assertFalse(changes()["changes"])

    def test_two_widths_two_properties_one_identity_per_page_and_separate_output(self):
        report = tracking.summarize(self.state)
        m = report["metrics"]
        self.assertEqual((m["pages"],m["views"],m["discovered"],m["inspected"]), (2,1,4,4))
        self.assertEqual((m["updated"],m["pagesAffected"],m["outputsUpdated"],m["verifiedUpdates"]), (3,2,1,3))
        self.assertEqual((m["sharedComponents"],m["componentsUpdated"],m["sharedStyleUpdates"]), (1,1,2))
        self.assertEqual((m["accessibility"],m["responsive"],m["exceptions"]), (1,1,1))
        self.assertEqual((m["complianceBefore"],m["complianceAfter"],m["verificationCoverage"]), (50,100,100))
        self.assertEqual((m["findings"],m["resolved"],m["remaining"]), (3,3,0))
        self.assertEqual(report["styles"]["modified"],1)
        self.assertEqual(report["timing"]["total"],240)
        self.assertEqual(report["timing"]["reviewAndImplementation"],180)
        self.assertIn(dict(name="PDF",discovered=1,updated=1),report["surfaces"])
        groups = self.state["tracking"]["audit"]["groups"]
        self.assertEqual([(len(g["ids"]),len(g["objects"])) for g in groups],[(3,2)])
        self.assertEqual(len(self.state["tracking"]["baseline"]["rowIds"]),10)
        self.assertEqual(report["severity"][0],dict(name="High",findings=3,remaining=0))

    def test_partial_check_does_not_resolve_group_or_imply_zero_for_missing_category(self):
        track = self.state["tracking"]
        track["audit"]["findings"]["three"]["checks"].append("other")
        self.state["approvals"]["2"]["bundle"]["fixes"]["three"] = dict(checkIds=["three"])
        after = track["implementation"]
        after.update(changes={}, measured=["oneink"], shared=[])
        after["statuses"][track["baseline"]["rowIds"]["twoink"]] = "unverified"
        report = tracking.summarize(self.state)
        self.assertEqual(report["metrics"]["verificationCoverage"],75)
        self.assertEqual(report["metrics"]["remaining"],1)
        self.assertIsNone(report["categories"][1]["updated"])
        self.assertIsNone(report["metrics"]["outputsUpdated"])
        self.assertTrue(report["limitations"])

    def test_same_styles_local_overrides_and_ambiguous_multiple_observations(self):
        data, sheet = inventory()
        base = objects.baseline(data,sheet)
        sample = {r["id"]:dict(styles={"color":"black","font-size":"16px"}) for r in sheet["rows"]}
        for row in sheet["rows"]:
            row["baseline"]["color"]="black"
        result = objects.changed(base,sheet,sample,data,set())
        self.assertEqual(result["changes"],{})
        sample["oneink"]["styles"]["color"]="white"
        sheet["rows"][0]["propertySources"]={"color":{"localOverride":True}}
        result = objects.changed(base,sheet,sample,data,{("site.css",vs.digest(".action"),"color")})
        self.assertEqual(len(result["changes"]),1)
        self.assertFalse(result["shared"])
        from object_review_test import ObjectReviewTests
        case = ObjectReviewTests()
        case.setUp()
        second = deepcopy(case.proof)
        second["capture"]["sample"]["buttonInventory"]["buttons"][0]["styles"]["display"]="block"
        seen = {}
        _, results = case.reconcile(case.sheet,case.audit,[case.proof,second],observed=seen)
        self.assertEqual(len(results),4)
        self.assertIn("color",seen["row-0"]["styles"])
        self.assertNotIn("display",seen["row-0"]["styles"])

    def test_legacy_and_missing_start_are_unknown(self):
        self.state.pop("tracking")
        report = tracking.summarize(self.state)
        self.assertTrue(report["limitations"])
        for key in ("updated","inspected","complianceAfter","verificationCoverage","findings"):
            self.assertIsNone(report["metrics"][key])
        self.assertTrue(all(v is None for v in report["timing"].values()))

    def test_unknown_ids_and_inferred_selectors_cannot_be_counted(self):
        data, sheet = inventory()
        for row in data:
            row["objects"][0]["objectId"]="unmapped-123"
        self.assertFalse(objects.baseline(data,sheet)["objects"])
        data, sheet = inventory()
        data[1]["objects"][0]["componentId"]="other"
        with self.assertRaises(ValueError):
            objects.baseline(data,sheet)

    def test_history_pdf_integrity_retry_and_isolation(self):
        home = vs.storage(self.root)
        def publish(key):
            final_results.publish(home,self.state,key,dict(result="not authorized"),dict(status="pending"))
            return final_results.projection(home,key)
        from unittest.mock import patch
        from types import SimpleNamespace
        renderer = SimpleNamespace(render=lambda *args: (b"overview",b"detail"))
        with patch.dict(sys.modules, results_pdf=renderer):
            self.state["handoffContext"]["project"]="Shop_A"
            first = publish("one")
            detail = home/first["detailPdf"]
            original = detail.read_bytes()
            detail.write_bytes(b"changed")
            self.assertIsNone(final_results.projection(home,"one")["detailPdf"])
            publish("one")
            self.assertEqual(detail.read_bytes(),original)
            with patch.object(renderer, "render", side_effect=ImportError):
                self.assertIsNone(publish("failed")["detailPdf"])
            self.state["tracking"]["starts"]["1"]="2026-06-01T10:01:30Z"
            self.state["tracking"]["completed"]="2026-06-01T10:08:00Z"
            self.assertEqual(len(publish("second")["history"]),1)
            self.state["handoffContext"]["project"]="Shop_B"
            self.assertFalse(publish("other")["history"])
            self.state["handoffContext"]["project"]="Shop_A"
            self.state["final"]["coverage"]["evidenceMode"]="fictional"
            self.assertFalse(publish("practice")["history"])
            self.assertEqual(detail.read_bytes(),original)
            self.assertNotIn("Save.tsx", json.dumps(first))

    def test_validated_visual_pairs_require_matching_context_and_preserved_bytes(self):
        from guided_test import PIXEL
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow unavailable")
        original, after = self.root/"before.png", self.root/"after.png"
        original.write_bytes(PIXEL)
        Image.new("RGB",(1,1),"orange").save(after)
        (self.root/"audit.json").write_text("{}")
        audit = self.state["approvals"]["2"]["bundle"]
        def file(p):
            return dict(path=p.name,sha256=vs.file_hash(p))
        audit.update(artifacts=dict(audit=file(self.root/"audit.json"),before=file(original)),
                     items={"one":dict(object="Button",comparison=dict(current=original.name,context=dict(page="/")) )})
        pair = dict(actual=after.name,context=dict(page="/"))
        self.state["final"].update(artifacts=dict(after=file(after)),items={"one":dict(status="verified",comparison=pair)})
        self.assertEqual(len(final_results.examples(self.root,self.state)),1)
        from io import BytesIO
        Image.new("RGBA",(1,1),(255,0,0,0)).save(original)
        png, _ = final_results._image(self.root, original.name, {original.name:vs.file_hash(original)})
        with Image.open(BytesIO(png)) as clean:
            self.assertEqual(clean.getpixel((0,0)), (255,255,255))
        original.write_bytes(PIXEL)
        pair["context"]["page"]="/different"
        self.assertFalse(final_results.examples(self.root,self.state))
        pair["context"]["page"]="/"
        after.write_bytes(b"bad")
        self.assertFalse(final_results.examples(self.root,self.state))
