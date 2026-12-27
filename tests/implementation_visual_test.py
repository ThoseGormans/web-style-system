"""Remeasure a private synthetic view without editing the approved audit."""
from copy import deepcopy
import unittest

import visual_audit_test as fixture
import implementation_evidence as evidence
import implementation_visual as visual
import object_audit


class Verification(unittest.TestCase):
    def setUp(self):
        base = self.base = fixture.MeasuredAudit()
        base.setUp()
        self.addCleanup(base.doCleanups)
        self.root = base.root
        ref = fixture.fictional_png(base.folder/"approved.png",(9,20,35))
        base.record["evidence"] = {"proposed":ref}
        base.check["evidence"].append(dict(path="approved.png"))
        base.button["styles"]["font-size"] = "14px"
        base.button["bounds"]["y"] = 16  # Separate unselected spacing difference.
        self.freeze()
        (self.root/"app.css").write_text(".action {font-size:16px}")
        (self.root/"app.html").write_text("<a class='action'>Example</a>")
        self.source = evidence.source_checkpoint(self.root, ["app.css","app.html"])
        image = fixture.fictional_png(self.root/"actual.png",(19,20,35))
        sample = deepcopy(base.sample)
        del sample["inputs"]
        sample.update(captureId="new",imageSha256=image)
        self.receipt = dict(checkId="phone",captureId="new",sample=sample,context=deepcopy(base.ctx),
                            image=dict(path="actual.png",sha256=image),sourceSha256=self.source["sha256"],
                            stateOrigin="application-flow",method="disposable-local-fixture",rasterScale=1)
        self.sample = sample
        self.objects = sample["components"]
        self.action = self.objects[-1]
        self.action["styles"]["font-size"] = "16px"

    def freeze(self):
        base = self.base
        report = base.result()
        self.audit = dict(base.audit,visualAudit=report)
        finding = dict(id="pay",object="pay",ruleId="action",selector=fixture.ACTION,checkIds=["phone"],
                       comparison=dict(current="phone.png",measurement="phone.json",reference="approved.png"),
                       recommendation=object_audit.RECOMMENDATION,current=dict(styles={"font-size":"14px"}),
                       expected=dict(styles={"font-size":"16px"}))
        self.approval = dict(selection={"pay":dict(finding=finding,fix=dict(checkIds=["phone"]))},
                             bundle=dict(artifacts=dict(audit=dict(path="private/draft.json")),
                                         coverage=dict(visualAudit=deepcopy(report))))

    def measurement(self, name="capture.json", receipt=None):
        receipt = receipt or self.receipt
        fixture.save(self.root/name,receipt)
        return dict(checkId=receipt["checkId"],measurement=name,capture=receipt)

    def assess(self, measurements=None, **options):
        if measurements is None:
            measurements = [self.measurement()]
        return visual.assess(self.root,self.audit,self.base.seed,self.approval,self.source,measurements,**options)

    def test_selected_fix_preserves_unselected_difference_and_unknown_totals(self):
        original = deepcopy(self.audit)
        report = self.assess()
        self.assertEqual(self.audit,original)
        self.assertTrue(report["ready"],report["blockers"])
        self.assertFalse(report["editAuthorized"])
        self.assertFalse(report["complete"])
        self.assertEqual(report["coverage"]["measurements"],dict(checked=4,known=4,total=None))
        self.assertEqual(report["coverage"]["relationships"]["checked"],2)
        self.assertEqual(report["checks"]["phone"]["sample"],"capture.json")
        self.assertEqual(report["affectedChecks"],["phone"])
        self.assertEqual([m["status"] for m in report["changes"]],["verified"]+["unchanged"]*3)
        self.assertEqual(report["changes"][1]["actual"],5)
        self.assertTrue(any("unchanged" in reason for reason in report["limits"]))

    def test_rework_is_limited_to_selected_defects(self):
        self.action["styles"]["font-size"]="15px"
        report = self.assess()
        self.assertFalse(report["ready"])
        self.assertEqual(report["failedIds"],["pay"])
        self.action["styles"]["font-size"]="16px"
        self.action["bounds"]["x"]=12.001
        report = self.assess()
        self.assertFalse(report["ready"])
        self.assertEqual(report["failedIds"],[])
        self.assertEqual(report["changes"][2]["status"],"regression")
        self.action["bounds"].update(x=12,y=18)
        report = self.assess()
        self.assertFalse(report["ready"])
        self.assertEqual(report["changes"][1]["status"],"unapproved change")

    def test_keep_current_and_shared_consumers_are_checked(self):
        self.base.rule["source"] = "shared.css"
        self.base.other.update(decision="keep-current",source="shared.css",target={"font-size":"16px"})
        self.freeze()
        report = self.assess()
        self.assertTrue(report["ready"],report["blockers"])
        self.assertEqual(report["affectedRows"],["r","t"])
        self.objects[1]["styles"]["font-size"]="15px"
        report = self.assess()
        self.assertFalse(report["ready"])
        self.assertEqual(report["failedIds"],[])
        self.assertTrue(any(f["protected"] for f in report["findings"]))

    def test_narrowing_and_unmapped_relationship_endpoint(self):
        scope = dict(edits=[dict(findingId="pay",rowId="r",property="font-size")],
                     consumerRows=["r","t"],impactedChecks=["phone"])
        report = self.assess(scope=scope)
        self.assertTrue(report["ready"],report["blockers"])
        self.objects[1]["styles"]["font-size"]="13px"
        self.assertFalse(self.assess(scope=scope)["ready"])
        self.objects[1]["styles"]["font-size"]="16px"
        scope["edits"][0]["rowId"]="t"
        with self.assertRaisesRegex(ValueError,"exceeds"):
            self.assess(scope=scope)
        report = self.assess(scope={"edits":[]})
        self.assertFalse(report["ready"])
        self.assertEqual(report["changes"][0]["status"],"unapproved change")

    def test_additional_views_are_required_only_when_affected(self):
        base = self.base
        other = deepcopy(base.check)
        other["id"]="other"
        other["role"]="member"
        other["evidence"][0]["capture"]["context"]["role"]="member"
        old = deepcopy(base.sample)
        old.update(checkId="other",captureId="two")
        old["auditContext"]["role"]="member"
        sha = fixture.fictional_png(base.folder/"other.png",(31,2,30))
        old["imageSha256"] = other["evidence"][0]["capture"]["imageSha256"] = sha
        other["evidence"][0]["path"]="other.png"
        other["evidence"][1]["path"]="other.json"
        other["visualCapture"].update(image="other.png",sample="other.json",
                                      sha256=fixture.save(base.folder/"other.json",old))
        base.page["checks"].append(other)
        self.freeze()
        report = self.assess()
        self.assertTrue(report["ready"],report["blockers"])
        self.assertFalse(report["complete"])
        self.assertEqual(report["coverage"]["states"]["checked"],1)
        scope = dict(impactedChecks=["phone","other"])
        self.assertFalse(self.assess(scope=scope)["ready"])
        receipt = deepcopy(self.receipt)
        receipt.update(checkId="other",captureId="another")
        receipt["sample"].update(checkId="other",captureId="another")
        receipt["context"]["role"]=receipt["sample"]["auditContext"]["role"]="member"
        first = self.measurement()
        with self.assertRaisesRegex(ValueError,"independently"):
            self.assess([first,self.measurement("another.json",receipt)],scope=scope)
        receipt["sample"]["components"][-1]["styles"]["font-size"]="14px"
        image = fixture.fictional_png(self.root/"another.png",(31,2,30))
        receipt["image"]=dict(path="another.png",sha256=image)
        receipt["sample"]["imageSha256"]=image
        report = self.assess([first,self.measurement("another.json",receipt)],scope=scope)
        self.assertTrue(report["ready"],report["blockers"])
        self.assertEqual(report["coverage"]["states"]["checked"],2)

    def test_missing_measurements_and_inventory_changes(self):
        report = self.assess([])
        self.assertFalse(report["ready"])
        self.assertEqual(report["coverage"]["measurements"]["checked"],0)
        self.assertEqual(report["checks"]["phone"]["status"],"unverified")
        nodes = self.sample["visualCensus"]["nodes"]
        nodes[2]["clipped"] = True
        self.assertFalse(self.assess()["ready"])
        del nodes[2]["clipped"]
        self.objects[0]["bounds"]["width"]=191
        self.assertEqual(self.assess()["inventoryChanges"][0]["status"],"unselected box changed")
        self.objects[0]["bounds"]["width"]=192
        self.objects.pop(1)
        nodes.pop(1)
        self.sample.update(scanned=2,captured=2)
        self.sample["componentInventory"].update(scanned=2,captured=2)
        report = self.assess()
        self.assertFalse(report["ready"])
        self.assertEqual(report["inventoryChanges"][0]["status"],"missing")
        self.assertEqual(report["coverage"]["relationships"]["checked"],0)
        extra = fixture.BODY+" > div:nth-of-type(1)"
        self.objects.append(fixture.element("div",extra,0,0,5,5))
        nodes.append(fixture.node(extra,fixture.BODY,None,None))
        self.sample.update(scanned=3,captured=3)
        self.sample["componentInventory"].update(scanned=3,captured=3)
        self.assertIn("new",{d["status"] for d in self.assess()["inventoryChanges"]})

    def test_selected_object_still_protects_other_properties(self):
        self.base.button["styles"]["font-weight"]="400"
        self.base.nodes[-1]["baseline"]=20
        self.freeze()
        self.action["styles"]["font-weight"]="400"
        node = self.sample["visualCensus"]["nodes"][-1]
        node["baseline"]=20
        self.assertTrue(self.assess()["ready"])
        for obj, key, changed in ((self.action["styles"],"font-weight","900"),
                                  (self.action["bounds"],"height",8), (node,"baseline",21)):
            with self.subTest(key=key):
                prior = obj[key]
                obj[key] = changed
                self.assertFalse(self.assess()["ready"])
                obj[key] = prior

    def test_a_button_cannot_lose_its_geometry_or_become_clipped(self):
        for sample in (self.base.sample,self.sample):
            button = sample["components"][-1]
            styles = fixture.object_capture_test.control(1)["styles"]
            button.update(role="button",inputType=None,styles=dict(styles,**button["styles"]),
                          buttonFacts=dict(width=128,height=36,padding=[16,16,6,6],clear=[16,16,6,6],
                                           gap=None,iconOffset=None,lines=1,avoidable=False,clipped=False,overflow=False))
            sample["buttonInventory"].update(scanned=1,captured=1,buttons=[button])
            sample["componentInventory"].update(scanned=2,captured=2,components=sample["components"][:2])
        self.freeze()
        self.assertTrue(self.assess()["ready"])
        self.action["buttonFacts"]["clipped"]=True
        self.assertFalse(self.assess()["ready"])
        del self.action["buttonFacts"]
        self.assertFalse(self.assess()["ready"])

    def test_reject_changed_context_identity_and_raster_replay(self):
        for key, value in (("viewId","header"), ("state","empty"), ("theme","dark"), ("role","another")):
            with self.subTest(key=key):
                receipt = deepcopy(self.receipt)
                receipt["context"][key] = value
                with self.assertRaises(ValueError):
                    self.assess([self.measurement(receipt=receipt)])
        with self.assertRaises(ValueError):
            self.assess([dict(self.measurement(),selector=fixture.TITLE,historical=fixture.ACTION)])
        self.sample["captureId"]=self.receipt["captureId"]="one"
        with self.assertRaisesRegex(ValueError,"reuse"):
            self.assess()
        self.sample["captureId"]=self.receipt["captureId"]="new"
        original = self.base.folder/"phone.png"
        (self.root/"actual.png").write_bytes(original.read_bytes())
        self.receipt["image"]["sha256"]=self.sample["imageSha256"]=fixture.file_hash(original)
        with self.assertRaisesRegex(ValueError,"reuse"):
            self.assess()

    def test_multiple_bindings_need_one_consistent_render(self):
        first = self.measurement()
        other = dict(self.receipt,binding=dict(path="app.css",line=1))
        second = self.measurement("other.json",other)
        report = self.assess([first,second])
        self.assertEqual(report["coverage"]["states"]["checked"],1)
        self.assertIn("other.json",report["evidence"])
        other = deepcopy(other)
        other["sample"]["components"][1]["styles"]["font-size"]="12px"
        with self.assertRaisesRegex(ValueError,"consistent render"):
            self.assess([first,self.measurement("other.json",other)])

    def test_only_trusted_source_subset_can_be_reused(self):
        subset = evidence.source_checkpoint(self.root,["app.css"])
        self.receipt["sourceSha256"]=subset["sha256"]
        with self.assertRaisesRegex(ValueError,"subset"):
            self.assess()
        self.assertTrue(self.assess(sources={"phone":subset})["ready"])
        (self.root/"app.css").write_text(".action {font-size:14px}")
        with self.assertRaisesRegex(ValueError,"checkpoint"):
            self.assess(sources={"phone":subset})
        self.source = evidence.source_checkpoint(self.root,["app.css","app.html"])
        with self.assertRaisesRegex(ValueError,"subset"):
            self.assess(sources={"phone":subset})

    def test_evidence_and_frozen_approvals_cannot_be_replaced(self):
        record = self.measurement()
        self.receipt["rasterScale"]=2
        with self.assertRaisesRegex(ValueError,"original implementation"):
            self.assess([record])
        self.receipt["rasterScale"]=1
        self.audit["visualAudit"]["results"][0]["measures"][0]["expected"]="14px"
        with self.assertRaisesRegex(ValueError,"frozen audit"):
            self.assess()


if __name__ == "__main__":
    unittest.main()
