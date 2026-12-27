"""Fictional evidence only. The live browser example uses an isolated static page."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
import os
import subprocess
import sys
import unittest

import design_guide_test
import design_guide
import guided
import guided_packages
import object_inventory
import phase1_review
import stage1
import stage1_test
import visual_standards as vs
from worksheet_evidence_test import fictional_png
from worksheet_io import read_json


def measure(metric, expected, **options):
    return dict(dict(metric=metric, expected=expected, unit="px", tolerance=0), **options)


def pair(oid, selector, before, after, styles=None):
    return dict(objectId=oid, selector=selector,
                current=dict(box=before, styles=styles or {}), proposed=dict(box=after, styles=styles or {}))


def box(x, y, w, h):
    return dict(x=x, y=y, width=w, height=h)


def relation(metric, expected, **options):
    return measure(metric, expected, to="heading", referenceLabel="Heading", **options)


@unittest.skipUnless(stage1_test.PDF_BUILD and stage1_test.PDF_RASTER, "Local document libraries required")
class Standards(unittest.TestCase):
    def setUp(self):
        self.g = g = design_guide_test.GuideTests()
        g.setUp()
        self.addCleanup(g.doCleanups)
        self.root = g.root
        self.data = g.f.data
        self.ws = g.ws
        self.ws["standardVersion"] = vs.VERSION
        self.ws["changeScope"] = "component-alignment"
        self.row, pending = self.ws["coverage"]["rows"]
        sheet = self.data["sheets"][0]
        page = self.page = g.pages[-1]
        for sample in g.pages:
            sample["context"].update(theme="day", viewId="drawer")
        page["context"].update(viewport=deepcopy(self.row["viewport"]), viewId="drawer", theme="day")
        self.row.update(viewId="drawer", theme="day", scroll=dict(x=0,y=0),
                        objects=[dict(objectId="pay", selector=".action", styleIds=["action"],
                                      styles={"font-size":"16px"}),
                                 dict(objectId="heading", selector="h1", styleIds=[])])
        pending["objects"] = deepcopy(self.row["objects"])
        for side, source in zip(vs.SIDES, (sheet["reference"], sheet)):
            page[side] = dict(path=source["image"], sha256=source["provenance"]["imageSha256"])
        self.button = pair("pay", ".action", box(12,18,128,36), box(12,18,128,36), {"font-size":"16px"})
        self.heading = pair("heading", "h1", box(10,1,100,12), box(12,1,100,10))
        page["objects"] = [self.button, self.heading]
        self.case = dict(conditionId=self.row["id"], objectId="pay", kind="action", label="Pay",
                         previewId=page["id"], measures=[dict(metric="css.font-size"),
                         relation("gap-below", 7), relation("align-left", 0), measure("width", 128)])
        self.rule = self.ws["rules"][0]
        self.rule["visualStandards"] = [self.case, dict(conditionId=pending["id"], objectId="pay",
            kind="action", label="Pay", gap="Focus unavailable in the static example.")]
        g.bind()

    def project(self):
        self.g.bind()
        return design_guide.project(self.root, self.data, self.g.css)

    def detail(self):
        return self.project()[2]["visualStandards"]["records"][0]

    def test_measured_scope_real_crops_shared_values_and_unavailable_focus(self):
        data, images, register = self.project()
        record, gap = register["visualStandards"]["records"]
        self.assertEqual(record["measures"][0]["binding"], "var(--ordinary)")
        self.assertEqual(record["measures"][0]["expected"], "16px")
        self.assertEqual(record["measures"][1]["current"], 5)
        self.assertEqual(record["measures"][1]["proposed"], 7)
        self.assertEqual(record["measures"][2]["current"], 2)
        self.assertEqual(record["measures"][2]["proposed"], 0)
        rows = object_inventory.build(self.data)["rows"]
        self.assertEqual(record["rowId"], rows[0]["id"])
        self.assertEqual(record["measures"][1]["referenceRow"], rows[1]["id"])
        self.assertIn("Focus unavailable", gap["gap"])
        example = data["visualStandards"][0]["examples"][0]
        self.assertNotEqual(images[example["current"]], images[example["proposed"]])
        self.assertIn("drawer", example["context"])
        self.assertEqual(len(register["visualStandards"]["unverifiedRows"]), 2)
        self.assertNotIn("approved", record)

    @unittest.skipUnless(os.environ.get("WSS_TEST_BROWSER_CHANNEL"), "Local browser required")
    def test_local_nested_layout_to_frozen_guide(self):
        del self.ws["designPreviews"]
        self.case["previewId"] = "exhibit-mobile"
        self.row.update(theme="light", viewport=dict(width=390,height=844))
        sheet = self.data["sheets"][0]
        for side, color in zip((sheet, sheet["reference"]), ((35,101,121),(32,67,83))):
            side["viewport"] = self.row["viewport"]
            digest = fictional_png(self.root / side["image"], color, 390, 844)
            side["provenance"].update(theme="light", imageSha256=digest)
        self.g.f.save()
        work = self.root / "snapshot"
        work.mkdir()
        (work / "index.html").write_text("""<!doctype html><style>
            main {padding:16px} h1 {margin:0} .action {display:block;width:128px;height:36px;margin-top:7px}
            </style><main><section><h1>Exhibit</h1><a class="action">Pay</a></section></main>""")
        page = dict(id="exhibit", title="Exhibit", file="index.html", viewId="drawer",
                    context=dict(system="public", page="/exhibit", role="guest", fixture="sample-01",
                                 state="populated", theme="light"),
                    specimens=[dict(ruleId="action",selector=".action",properties=["font-size"])],
                    objects=[dict(objectId="pay",selector=".action",properties=["font-size"]),
                             dict(objectId="heading",selector="h1",properties=[])])
        (work / "plan.json").write_text(json.dumps(dict(synthetic=True, pages=[page])))
        with redirect_stdout(StringIO()):
            path = stage1.capture_guide(self.g.f.manifest,"snapshot/plan.json",os.environ["WSS_TEST_BROWSER_CHANNEL"])
            stage1.build(path, self.g.f.packs)
            folder, *_ = stage1.verify_pack(path, self.g.f.packs)
        register = read_json(folder / design_guide.FILES["guideRegister"])
        self.assertFalse(register["missingSamples"])
        measures = register["visualStandards"]["records"][0]["measures"]
        self.assertEqual([m["proposed"] for m in measures],["16px",7,0,128])

    def test_precise_values_scope_and_active_specimen(self):
        self.ws["changeScope"] = "format-only"
        with self.assertRaisesRegex(ValueError,"component-alignment"):
            self.project()
        self.case["measures"] = self.case["measures"][:1]
        self.assertEqual(self.detail()["measures"][0]["expected"], "16px")
        sample = self.page["specimens"][0]
        sample.update(selector="#other",ruleSelector=".action")
        with self.assertRaisesRegex(ValueError,"active rule"):
            self.project()
        sample["selector"] = ".action"
        sample["styles"]["font-size"] = "16.000001px"
        self.button["proposed"]["styles"] = sample["styles"]
        with self.assertRaisesRegex(ValueError,"resolved"):
            self.project()
        self.ws["changeScope"] = "component-alignment"
        sample["styles"]["font-size"] = "16px"
        self.case["measures"] = [relation("gap-below",.1)]
        self.button["proposed"]["box"]["y"] = .3
        self.heading["proposed"]["box"].update(y=.1,height=.1)
        self.assertEqual(self.detail()["measures"][0]["proposed"],.1)

    def test_subviews_and_provenance_cannot_be_pooled(self):
        self.g.pages[0]["context"]["viewId"] = "panel"
        with self.assertRaisesRegex(ValueError,"inventory"):
            self.project()
        self.ws["coverage"]["rows"].append(dict(self.row, id="panel", viewId="panel"))
        self.assertTrue(self.project()[2]["missingSamples"])
        self.ws["coverage"]["rows"].pop()
        self.data["sheets"][0]["reference"]["provenance"]["viewId"] = "other"
        self.g.f.save()
        with self.assertRaisesRegex(ValueError,"viewId"):
            stage1.checked(self.g.f.manifest)

    def test_extensions_can_only_add_mappings(self):
        old = dict(designGuide=dict(visualStandards={}),items=dict(action=self.rule),
                   inventory=[self.row, dict(id="blocked", disposition="blocked", objects=[])])
        new = deepcopy(old)
        objects = new["inventory"][0]["objects"]
        objects[0]["styleIds"].append("new")
        objects.append(dict(objectId="extra",selector="h2",styleIds=["new"]))
        guided.check_object_bindings(old,new,extending=True)
        with self.assertRaises(ValueError):
            guided.check_object_bindings(old,new)
        objects[0]["styles"]["font-size"]="19px"
        with self.assertRaises(ValueError):
            guided.check_object_bindings(old,new,extending=True)

    def test_dimensions_direction_baseline_ratios_and_explicit_ranges(self):
        self.button["current"]["baseline"] = self.button["proposed"]["baseline"] = 28
        self.heading["current"]["baseline"] = self.heading["proposed"]["baseline"] = 9
        self.case["measures"] = [relation("gap-right", -100), relation("gap-left", -128),
            relation("gap-above", -53), relation("align-baseline", 19), relation("align-center-x", 14),
            relation("inset-bottom", -43), relation("width-ratio", 1.28, unit="ratio"),
            measure("height", 35.75, tolerance=.25), dict(metric="width", expected=127, unit="px", comparison="minimum")]
        values = self.detail()["measures"]
        self.assertEqual(values[0]["axis"], "horizontal")
        self.assertEqual(values[3]["axis"], "alignment")
        self.assertEqual(values[6]["unit"], "ratio")
        self.case["measures"][-1]["comparison"] = "maximum"
        with self.assertRaisesRegex(ValueError, "misses"):
            self.project()

    def test_renderer_facts_format_accessibility_and_unknowns(self):
        for side in vs.SIDES:
            self.button[side]["facts"] = dict(display=dict(value="£42.00", unit="text"),
                                              contrast=dict(value=5.8, unit="ratio"))
        self.case["measures"] = [dict(metric="fact.display", label="Price", expected="£42.00", unit="text"),
            dict(metric="fact.contrast", label="Contrast", expected=4.5, comparison="minimum", unit="ratio"),
            dict(metric="fact.focus", label="Focus indicator", gap="Keyboard interaction unavailable.")]
        self.assertEqual(self.detail()["measures"][1]["proposed"], 5.8)
        self.assertIn("gap", self.detail()["measures"][2])
        self.button["proposed"]["facts"]["display"]["value"] = "42"
        with self.assertRaisesRegex(ValueError, "wording"):
            self.project()

    def test_condition_and_measurement_refusals(self):
        self.row["visualContext"] = dict(zoom=125, textScale=110, content="long", mode="edit",
                                         permissions="team", breakpoint="compact", orientation="landscape")
        ctx = self.page["context"]
        ctx["visualContext"] = deepcopy(self.row["visualContext"])
        self.assertIn("Zoom 125%", self.detail()["contextLabel"])
        for obj, key, value in (
            (ctx,"visualContext",dict(zoom=100)), (ctx,"viewId","wrong"), (ctx,"role","guest-plus"),
            (ctx,"theme","dark"), (ctx,"viewport",dict(width=193,height=96)),
            (self.case,"conditionId","pending"), (self.case,"objectId","other"),
            (self.case,"approved",True), (self.button,"selector",".different"),
            (self.case["measures"][0],"expected","40px"), (self.case["measures"][1],"to","pay"),
            (self.case["measures"][1],"to","outside"), (self.case["measures"][1],"expected",False),
            (self.case["measures"][1],"tolerance",-1), (self.case["measures"][1],"unit","em"),
            (self.case["measures"][1],"tolerance",float("inf")), (self.case["measures"][2],"status","approved"),
            (self.button["proposed"]["box"],"x",float("nan")), (self.heading["current"]["box"],"x",-10),
            (self.button["current"]["styles"],"font-size","18px"), (self.case, "label","password=sample"),
            (self.button["proposed"]["styles"],"font-size","12px"), (self.ws,"standardVersion","future")):
            with self.subTest(key=key,value=value):
                old = obj.get(key)
                obj[key] = value
                with self.assertRaises((ValueError,TypeError)):
                    self.project()
                if old is None:
                    del obj[key]
                else:
                    obj[key] = old
        del self.case["measures"][1]["tolerance"]
        with self.assertRaisesRegex(ValueError,"tolerance"):
            self.project()

    def test_repeated_controls_have_distinct_records_and_conflicts_fail(self):
        self.row["objects"].append(dict(self.row["objects"][0], objectId="other", selector="#other"))
        self.page["objects"].append(pair("other", "#other", box(145,22,36,36), box(145,22,36,36),
                                         {"font-size":"16px"}))
        self.rule["visualStandards"].append(dict(self.case, objectId="other", measures=[measure("width",36)]))
        record, _, other = self.project()[2]["visualStandards"]["records"]
        self.assertNotEqual(record["rowId"], other["rowId"])
        self.assertEqual(other["measures"][0]["expected"], 36)
        self.case["measures"].append(measure("width",128, tolerance=5))
        with self.assertRaisesRegex(ValueError,"conflicting"):
            self.project()

    def test_shared_tokens_exact_units_and_owner_adjustment(self):
        self.ws["tokens"][0]["value"] = "1rem"
        for page in self.g.pages:
            page["specimens"][0]["rootFontSizePx"] = 16
        self.button["proposed"]["rootFontSizePx"] = 16
        self.assertEqual(self.detail()["measures"][0]["expected"],"1rem")
        self.button["proposed"]["rootFontSizePx"] = 17
        with self.assertRaisesRegex(ValueError, "resolved"):
            self.project()
        with self.assertRaisesRegex(ValueError,"reviewed guide scope"):
            guided.check_guide_reply({}, self.root, dict(scope="All other views"), dict(designGuide=dict(visualStandards={})), False)

    def test_regular_approval_is_read_only_and_carries_view_identity(self):
        self.row["visualContext"] = self.page["context"]["visualContext"] = {"mode":"booking"}
        self.g.bind()
        self.g.prepare()
        path = self.root / "state.json"
        guided.start(path, self.root, self.ws["owner"])
        guided.apply(path,dict(type="present",atRevision=guided.load(path)["revision"],bundle=self.g.descriptor,
            items=[dict(id="R1",name="Pay",terms="Space below heading",members=["action"],scope="Drawer")]))
        self.assertIn("#standards", guided.owner_message(path))
        guided.apply(path,dict(type="approve-guide",atRevision=guided.load(path)["revision"],advance=False,
                               reply="Approve the design package.",messageRef="visual-1"))
        frozen = path.read_bytes()
        exported = json.loads(subprocess.check_output([sys.executable,"-B",guided.__file__,"standards",path]))
        self.assertEqual(frozen,path.read_bytes())
        seed = guided_packages.audit_seed(self.root,guided.load(path)["approvals"]["1"])
        self.assertEqual(exported,seed["visualStandards"])
        self.assertEqual(exported["records"][0]["status"],"approved")
        self.assertEqual(seed["objectWorksheet"]["rows"][0]["viewId"],"drawer")
        self.assertEqual(seed["inventory"][0]["visualContext"],{"mode":"booking"})
        self.assertFalse(exported["editAuthorized"])

    def test_amendment_requires_original_receipt_and_precise_conditions(self):
        cid = self.row["id"]
        prior = dict(id="old", version="v1", receipt=dict(sha256="a"*64), conditions=[cid,"other"],
                     expected={"font-size":"14px"}, exceptions=[])
        self.rule["amends"] = dict(id="old", version="v1", sha256="a"*64, conditions=[cid], reason="Larger label")
        self.ws["proposalReview"] = dict(action=dict(occurrences={cid:{}}))
        vs.amendments(self.ws, dict(priorRules=[prior]))
        approval = dict(ids=["action"], conditions=dict(action=[cid]), standardsSha256="a"*64,
                        bundle=dict(items=dict(action=self.rule)))
        self.assertEqual(vs.remaining_conditions(prior, approval), ["other"])
        self.assertEqual(vs.remaining_conditions(prior, dict(approval,ids=[])), [cid,"other"])
        self.assertEqual(prior["conditions"], [cid,"other"])
        bundle = dict(coverage=dict(inventory=dict(priorRules=[dict(prior,decision="Small text",scope="Form")])),
                      version="v2",items=dict(action=self.rule),inventory=[self.row],
                      designGuide=dict(visualStandards=dict(records=[])),proposalReview=self.ws["proposalReview"])
        terms = design_guide.scope_text(bundle,[dict(id="R1",choice="pending",members=["action"],
                                                    terms="Larger text",scope="Drawer")])
        self.assertIn("Small text", terms)
        self.assertIn("Larger label", terms)
        for change in (dict(exceptions=["Retain compact navigation"]), dict(expected={"color":"#000"})):
            with self.assertRaisesRegex(ValueError,"Preserve"):
                vs.amendments(self.ws,dict(priorRules=[dict(prior,**change)]))
        self.case["measures"][0]["gap"] = "No value"
        with self.assertRaisesRegex(ValueError,"every replacement"):
            vs.amendments(self.ws,dict(priorRules=[prior]))
        del self.case["measures"][0]["gap"]
        for key, value in (("id","unknown"),("sha256","b"*64),("version","v2"),("conditions",[cid,"other"])):
            with self.subTest(key=key):
                old = self.rule["amends"][key]
                self.rule["amends"][key] = value
                with self.assertRaises(ValueError):
                    vs.amendments(self.ws, dict(priorRules=[prior]))
                self.rule["amends"][key] = old

    def test_grouping_cannot_merge_distinct_conditions_or_tolerances(self):
        plan = dict(family="actions", purpose="primary")
        other = deepcopy(self.rule)
        other["visualStandards"][0]["measures"][1]["tolerance"] = 1
        bundle = dict(items=dict(a=self.rule, b=other), proposalReview=dict(a=plan,b=plan))
        entries = [dict(id=k,scope="form",terms="Button",members=[k]) for k in ("a","b")]
        self.assertEqual(len(phase1_review.group(entries,bundle)),2)
        with self.assertRaisesRegex(ValueError,"Separate"):
            phase1_review.group([dict(entries[0],members=["a","b"])],bundle)

    def test_prior_decisions_do_not_become_new_approvals(self):
        del self.page["objects"]
        for choice, keep in (("deferred",False),("rejected",False),("rejected",True)):
            self.ws["decisionHistory"] = dict(items=[dict(choice=choice,keepCurrent=keep,members=["action"])])
            record = vs.project(self.ws, object_inventory.build(self.data), {})["records"][0]
            self.assertEqual(record["disposition"], "keep-current" if keep else choice)
            self.assertEqual(record["measures"], [])

    def test_inspected_approval_pause_restore_frozen_scope_and_read_only_handoff(self):
        self.rule["exception"] = dict(name="Compact",reason="Only in the drawer")
        with self.assertRaisesRegex(ValueError,"Preserve the existing exception"):
            self.project()
        self.heading["current"] = deepcopy(self.heading["proposed"])
        self.g.bind()
        self.g.prepare()
        path = self.root / "state.json"
        guided.start(path, self.root, self.ws["owner"])
        def send(kind, **kwargs):
            return guided.apply(path,dict(type=kind,atRevision=guided.load(path)["revision"],**kwargs))
        send("present",bundle=self.g.descriptor,
             items=[dict(id="R1",name="Pay",terms="Space below heading",members=["action"],scope="Drawer")])
        self.assertIn("#standards", guided.owner_message(path))
        guided.steering(path, "pause", "Pause now")
        self.assertEqual(guided.start(path,self.root,self.ws["owner"])["action"], "stopped")
        guided.steering(path, "resume", "Continue now")
        self.assertFalse(guided.owner_message(path))
        send("approve-guide",reply="Approve the design package.",advance=False,messageRef="visual-1")
        approval = guided.load(path)["approvals"]["1"]
        self.assertEqual(guided.next_step(path)["step"],"held")
        send("proceed",reply="Please start Phase 2",messageRef="audit-1")
        updated = guided.load(path)["approvals"]["1"]
        self.assertEqual(updated["standardsSha256"],approval["standardsSha256"])
        seed = guided_packages.audit_seed(self.root,updated)
        self.assertFalse(seed["visualStandards"]["editAuthorized"])
        self.assertEqual([r["status"] for r in seed["visualStandards"]["records"]],
                         ["approved-exception","unverified"])
        with self.assertRaises(ValueError):
            send("start-phase5",reply="Yes",messageRef="unrelated")
        with self.assertRaises(ValueError):
            guided_packages.verify_frozen(self.root,dict(updated,scope="All pages"))
        altered = deepcopy(updated)
        altered["bundle"]["designGuide"]["visualStandards"]["records"][0]["measures"][2]["expected"] = False
        with self.assertRaises(ValueError):
            guided_packages.verify_frozen(self.root,altered)
        altered["bundle"]["designGuide"]["visualStandards"]["records"][0]["measures"][1]["expected"] = 100
        with self.assertRaises(ValueError):
            guided_packages.verify_frozen(self.root,altered)
        self.g.index.write_text("{}")
        self.assertEqual(guided.next_step(path)["action"],"recover")
        with self.assertRaises(ValueError):
            guided_packages.audit_seed(self.root, updated)
