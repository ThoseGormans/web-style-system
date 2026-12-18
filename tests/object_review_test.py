"""Use disposable, matched measurements for full-page review."""
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from worksheet_evidence_test import SCRIPTS
import guided
import guided_packages as packages
import guided_packages_test
import verify_phase4
import verify_capture_test
import verify_review


class ObjectReviewTests(unittest.TestCase):
    def setUp(self):
        from object_review import plan, reconcile
        import object_capture
        self.reconcile = reconcile
        self.context = dict(page="/orders", state="normal", role="editor", viewport={"width":375,"height":600},
                            scroll={"x":0,"y":0}, theme="light", fixture="one", system="web")
        self.audit = {"inventoryReconciliation":[{"id":"c", "checkIds":["seen"]}]}
        rule = dict(id="action", expected={"color":"#fff", "font-weight":"bold"})
        approval = dict(ids=["action"], conditions={"action":["c"]}, keepCurrentIds=["keep"], retainedExceptionIds=[])
        self.rows = [dict(self.context, id=f"row-{i}", conditionId="c", pageId="orders", enumerated=True,
                          objectId=k, selector=f"html > button:nth-of-type({i+1})", styleId=s, decision=choice,
                          disposition="reviewed", button=True, baseline={"color":"#000"})
                     for i,(k,s,choice) in enumerate([("save","action","draft"),("other","action","draft"),
                                                      ("old","keep","rejected"),("except","action","exception")])]
        self.sheet = plan(dict(rows=self.rows, gaps=[], schema="object-worksheet/1", version="1"),
                          approval, {"rules":[rule]})
        self.controls = [dict(selector=r["selector"],tag="button",role=None,inputType=None,visible=True,
                              styles={**{k:"1px" for k in object_capture.REQUIRED},
                                      "font-weight":"700","color":"rgb(255, 255, 255)" if i < 2 else "rgb(0, 0, 0)"})
                         for i,r in enumerate(self.rows)]
        self.inventory = dict(schemaVersion="button-inventory/1",scanned=4,captured=4,truncated=False,
                              gaps=[],buttons=self.controls)
        self.sample = dict(schemaVersion="dom-sample-1.0",components=[],buttonInventory=self.inventory,
                           viewport=self.context["viewport"],scroll=self.context["scroll"])
        self.capture = dict(context=deepcopy(self.context), sample=self.sample)
        self.proof = dict(checkId="seen",capture=self.capture,selector="html > button:nth-of-type(1)", historical="html > button:nth-of-type(1)")

    def result(self):
        return self.reconcile(self.sheet, self.audit, [self.proof])

    def test_independent_sibling_missed_despite_selected_fix_passing(self):
        summary, rows = self.result()
        self.assertEqual((summary["buttonsVerified"],summary["kept"],summary["exceptions"]), (4,1,1))
        self.assertEqual([r["decision"] for r in self.sheet["rows"]],["approved","approved","keep-current","exception"])
        self.assertEqual(self.rows[0]["decision"],"draft")
        self.controls[1]["styles"]["font-weight"] = "400"
        summary, rows = self.result()
        self.assertEqual((summary["buttonsVerified"],summary["buttonsOpen"]), (3,1))
        self.assertEqual(summary["examples"][0]["objectId"], "other")
        self.assertEqual(rows[1]["differences"],{"font-weight":{"expected":"bold","actual":"400"}})
        self.assertTrue(any("worksheet" in s.lower() for s in guided.qa_blockers(
            {"items":{}, "coverage":{"objectReview":summary}}, [])))

    def test_changed_keep_or_exception_cannot_pass(self):
        for i in (2,3):
            self.controls[i]["styles"]["color"] = "#fff"
        summary, rows = self.result()
        self.assertEqual((summary["buttonsOpen"], summary["open"]), (2,2))

    def test_keep_current_protects_just_the_owners_selected_properties(self):
        from object_review import plan
        row = dict(self.rows[2],baseline={"font-size":"20px","color":"black"})
        choices = dict(ids=[], keepCurrentIds=["keep"],bundle={"items":{"keep":{"styles":{"color":"red"}}}})
        projected = plan({"rows":[row]}, choices, {"rules":[]})
        self.assertEqual(projected["rows"][0]["target"], {"color":"black"})
        self.assertFalse(projected["editAuthorized"])

    def test_excluded_scope_is_neither_a_pass_nor_a_request_for_more_evidence(self):
        row = dict(self.sheet["rows"][0], id="excluded",conditionId="other",page="/private",
                   disposition="excluded",enumerated=False)
        self.sheet["rows"].append(row)
        self.sheet["gaps"].append("other: condition is excluded.")
        summary, rows = self.result()
        self.assertEqual(len(rows),4)
        self.assertEqual(summary["verified"],4)
        self.assertTrue(summary["scopeKnown"])

    def test_added_missing_and_changed_selector_cannot_cancel_each_other(self):
        self.controls[1]["selector"] = "html > button:nth-of-type(5)"
        summary, rows = self.result()
        self.assertEqual((summary["buttons"],summary["buttonsOpen"]), (5,2))
        self.assertFalse(summary["scopeKnown"])
        self.assertEqual({r["status"] for r in rows}, {"missing","new","verified"})
        self.controls[1]["selector"] = "html > button:nth-of-type(2)"
        self.proof["selector"] = self.controls[0]["selector"] = "html > button:nth-of-type(6)"
        self.assertEqual(self.result()[0]["buttonsVerified"],4)

    def test_wrong_context_or_view_and_truncation_do_not_pass(self):
        for prop in ("state","page","role","theme","fixture","system","scroll","viewport"):
            self.capture["context"][prop] = "different"
            self.assertEqual(self.result()[0]["buttonsVerified"],0)
            self.capture["context"] = deepcopy(self.context)
        self.proof["checkId"] = "other"
        self.assertFalse(self.result()[0]["scopeKnown"])
        self.proof["checkId"] = "seen"
        self.inventory["truncated"] = True
        self.assertEqual(self.result()[0]["buttonsVerified"],0)

    def test_one_control_with_two_styles_counts_once_and_both_must_pass(self):
        row = dict(self.sheet["rows"][0], id="another", styleId="size",target={"font-size":"16px"})
        self.sheet["rows"].append(row)
        summary, rows = self.result()
        self.assertEqual((summary["total"],summary["buttons"], summary["buttonsOpen"]), (4,4,1))
        self.assertEqual((summary["verified"],summary["open"]), (3,1))
        self.assertEqual(len(rows),5)

    def test_two_component_conditions_share_a_page_without_spurious_additions(self):
        self.audit["inventoryReconciliation"].append(dict(id="second",checkIds=["seen"]))
        self.sheet["rows"][1]["conditionId"] = "second"
        self.assertEqual(self.result()[0]["buttons"],4)
        self.assertTrue(self.result()[0]["scopeKnown"])

    def test_dashboard_limits_live_counts_to_current_verified_inputs(self):
        from object_review import totals
        summary, _ = self.result()
        aggregate = totals([dict(objectReview=summary, objectWorksheetSha256="w")])
        recent = dict(objectReview=aggregate,source="revision",at="2026-01-02")
        data = dict(freshness="Current at refresh",revision="revision")
        def latest():
            return verify_phase4.object_snapshot(summary,"w",[recent],data,True,"2026-01-01")
        self.assertTrue(latest()["latestEdit"])
        self.assertEqual(latest()["buttonsVerified"],4)
        for k,v in (("freshness","Stale"),("revision","old")):
            with patch.dict(data,{k:v}):
                self.assertEqual(latest()["buttonsVerified"],0)
        with patch.dict(aggregate,worksheetSha256="other"):
            self.assertEqual(latest()["buttonsVerified"],0)
        with patch.dict(recent,at="2025-12-31"):
            self.assertEqual(latest()["buttonsVerified"],0)

    def test_unknown_view_never_inherits_a_pass(self):
        from object_review import inspect_edit
        sheet = dict(self.sheet, conditions=[dict(self.context,id="c",enumerated=True,disposition="reviewed")],
                     sha256="x")
        page = dict(context=dict(self.context,page="/settings"),page="other",checks=[])
        inspect_edit(sheet, page, self.sample)
        self.assertEqual(page["objectReview"]["buttonsOpen"], 4)
        self.assertFalse(page["objectReview"]["scopeKnown"])
        self.assertTrue(page["objectGap"])

    def test_unscoped_or_duplicate_control_does_not_gain_authority(self):
        from object_review import plan
        scoped = plan(self.sheet, {"ids":["action"],"conditions":{"action":["other"]}},
                      {"rules":[dict(id="action",expected={"color":"red"})]})
        self.assertFalse(scoped["rows"][0]["target"])
        self.sheet["rows"][0]["selector"] = "html > button:nth-of-type(2)"
        self.assertGreaterEqual(self.result()[0]["buttonsOpen"],2)

    def test_replaced_snapshot_clears_old_credit(self):
        summary, _ = self.result()
        current = verify_phase4.object_status(summary, True)
        self.assertEqual((current["buttonsVerified"],current["buttonsOpen"],current["scopeKnown"]), (0,4,False))
        self.assertEqual(summary["verified"],4)

    def test_live_edit_of_a_sibling_has_an_explanation_and_matching_evidence(self):
        fixture = verify_capture_test.CaptureTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.capture = verify_capture_test.mock_capture(fixture.ctx, "hash", "16px")
        self.sample.update(viewport=fixture.ctx["viewport"], scroll=fixture.ctx["scroll"])
        fixture.capture["objectSample"] = self.sample
        for row in self.sheet["rows"]:
            row.update(fixture.ctx)
            row.pop("system", None)
            if row["styleId"] == "action":
                row["styleId"] = "TABLE-01"
        self.sheet.update(conditions=[dict(fixture.ctx,id="c",pageId="orders",enumerated=True,disposition="reviewed")],
                          sha256="b"*64)
        fixture.model["objectWorksheet"] = self.sheet
        result = fixture.check()
        self.assertEqual(result["objectReview"]["buttonsVerified"], 4)
        self.controls[1]["styles"]["font-weight"] = "400"
        result = fixture.check()
        self.assertEqual(result["objectReview"]["buttonsOpen"], 1)
        self.assertNotEqual(result["checks"][0]["outcome"], "Match")
        owner = "\n".join(verify_review.owner_review(dict(pages=[result], standard=fixture.model["style"])))
        for fragment in ("other", "font weight", "bold", "400", "![Approved design]", "![Current page]"):
            self.assertIn(fragment, owner)
        fixture.capture.pop("objectSample")
        self.assertEqual(fixture.check()["objectReview"]["buttonsVerified"], 0)
        self.assertEqual(fixture.header.read_text(),fixture.original)

    def test_driver_compares_the_same_inventory_on_both_sides_of_the_screenshot(self):
        import base64
        import verify_capture as browser
        fixture = verify_capture_test.CaptureTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        samples = []
        def driver(endpoint, method, url, data=None):
            if url == "/session":
                return dict(sessionId="sample", capabilities=dict(browserName="chrome",browserVersion="fixture"))
            if url.endswith("/url"):
                return "http://127.0.0.1:8234/orders.html"
            if url.endswith("/screenshot"):
                return base64.b64encode(verify_capture_test.image()).decode()
            if url.endswith("/execute/sync"):
                if data["args"] == [390,844]:
                    return True
                if data["script"] == browser.MEASURE:
                    return dict(ready=True,safe=True,x=0,y=0,width=390,height=844,dpr=1,zoom=1,extent=844,
                                revision="hash",role="guest",state="default",fixture="training",
                                theme="light",nested=False,findings=fixture.capture["findings"])
                if "buttonInventory" in data["script"]:
                    return samples.pop()
                return [0,0]
        settings = dict(driver="http://127.0.0.1:9634",origin="http://127.0.0.1:8234",_objects=True)
        with patch.object(browser,"request",side_effect=driver):
            samples.extend([self.sample,self.sample])
            args = settings,fixture.ctx,"hash",fixture.model["style"]["rules"]
            self.assertEqual(browser.capture(*args)["objectSample"], self.sample)
            samples.extend([{},self.sample])
            with self.assertRaisesRegex(ValueError, "inventory changed"):
                browser.capture(*args)

    def test_supplemental_check_uses_frozen_sheet_image_and_scoped_source(self):
        fixture = guided_packages_test.PackageTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        root = fixture.root
        source = packages.read_json(root / "worksheet.json")
        source["version"] = "fixture-objects"
        source["sheets"][0]["provenance"]["cssSha256"] = sha256(
            packages.stage1.build_stylesheet(source).encode()).hexdigest()
        ws = source["worksheet"]
        ws["coverage"]["rows"][0]["objects"] = [
            dict(objectId=name,button=True,styleIds=["action"],styles={"font-size":"12px"},
                 selector=self.controls[i]["selector"]) for i,name in enumerate(["first","second"])]
        manifest = root / "objects.json"
        packages.write_json(manifest, source)
        with redirect_stdout(StringIO()):
            packages.stage1.build(manifest, root / "packs")
            packages.stage1.render_pages(manifest, root / "packs", root / "pages")
        guided_packages_test.attest_for_fixture(root / "pages/inspection.json")
        desc = dict(manifest="objects.json",folder="packs/fixture-objects",inspection="pages/inspection.json")
        fixture.style = guided_packages_test.approval(packages.inspect_bundle(root,1,desc),["action"])
        approved, _, audit, pair, _ = fixture.audit_pack()
        (root/"shared.css").write_text(".action {font-size:16px}")
        src = packages.implementation.source_checkpoint(root, ["shared.css"])
        packages.write_json(root/"source.json", src)
        packages.write_json(root/"tests.json", dict(sourceSha256=src["sha256"], cases=[]))
        ledger = dict(sourceSha256=src["sha256"], findings=[dict(id="f1",status="blocked",reason="Test")],
                      objectChecks=[dict(checkId="c1",measurement="sample.json")])
        packages.write_json(root/"ledger.json", ledger)
        context = pair["context"]
        self.inventory.update(buttons=self.controls[:2], captured=2, scanned=2)
        self.controls[0]["styles"]["font-size"] = "16px"
        self.controls[1]["styles"]["font-size"] = "12px"
        self.sample.update(viewport=context["viewport"],scroll=context["scroll"])
        (root/"actual.png").write_bytes((root/"proposed.png").read_bytes())
        capture = dict(context=context, rasterScale=1,sourceSha256=src["sha256"], sample=self.sample,
                       image=packages.artifact(root,root/"actual.png"),method="disposable-local-fixture",
                       stateOrigin="application-flow")
        descriptor = dict(ledger="ledger.json", sourceCheckpoint="source.json", testResults="tests.json",
                          version="r1",environment="fictional test",releaseScope="fixture",
                          visualEvidence=["actual.png"],testEvidence=["tests.json"])
        def measure():
            (root/"sample.json").write_text(json.dumps(capture))
            return packages.implementation_inputs(root,descriptor,fixture.style,approved,{})[0]
        model = measure()
        self.assertEqual(model["objectResults"][1]["status"], "style changed")
        self.assertIn("sample.json",model["artifacts"])
        self.assertEqual(model["coverage"]["objectReview"]["buttonsVerified"],1)
        self.controls[1]["styles"]["font-size"] = "16px"
        self.assertEqual(measure()["coverage"]["objectReview"]["buttonsVerified"],2)
        self.assertEqual(measure()["coverage"]["verified"],0)
        for key, value in (("sourceSha256","old"), ("stateOrigin","generated"), ("rasterScale",0)):
            with self.subTest(key=key), patch.dict(capture,{key:value}), self.assertRaises(ValueError):
                measure()
        (root/"actual.png").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            measure()


class Decisions(unittest.TestCase):
    def test_keep_current_is_explicit_and_confers_no_edit_right(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            img = root / "shown.png"
            img.write_bytes(b"illustration")
            stamp = packages.artifact(root,img)
            shown = dict(visual=img.name,imageSha256=stamp["sha256"],pdf=stamp)
            item = dict(id="R1", choice="pending", dependsOn=[], members=["action"])
            state = dict(phase=1,decisions={"R1":item})
            event = dict(id="R1",choice="keep-current")
            for reply in ("approve", "do not keep current", "keep current if approved","keep current R2"):
                with self.assertRaises(ValueError):
                    guided.choose_item(root, state, event, shown, reply)
            guided.choose_item(root, state, event, shown, "Keep current")
            self.assertTrue(item["keepCurrent"])
            self.assertEqual(item["choice"],"rejected")
            guided.reopen(state, "R1")
            self.assertFalse(item.get("keepCurrent"))

    def test_sheet_inherits_existing_frozen_approval(self):
        fixture = guided_packages_test.PackageTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        seed = packages.audit_seed(fixture.root, fixture.style)
        receipt = fixture.style["bundle"]["artifacts"]["objectWorksheet"]
        self.assertEqual(seed["objectWorksheet"]["sha256"], receipt["sha256"])
        self.assertTrue(any(r["decision"] == "approved" for r in seed["objectWorksheet"]["rows"]))
        path = fixture.root/"checkpoint.json"
        state = guided.init(path,fixture.root,fixture.style["by"])
        state.update(phase=3,approvals={"1":fixture.style})
        guided.store(path,state)
        original = path.read_bytes()
        self.assertEqual(guided.objects(path),dict(seed["objectWorksheet"],finalApproval=True))
        self.assertEqual(original,path.read_bytes())
        forged = deepcopy(fixture.style)
        forged["keepCurrentIds"] = ["action"]
        with self.assertRaises(ValueError):
            packages.audit_seed(fixture.root,forged)
        (fixture.root/receipt["path"]).write_text("{}")
        with self.assertRaises(ValueError):
            packages.audit_seed(fixture.root, fixture.style)
