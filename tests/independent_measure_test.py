"""Independent observations are evaluated against the candidate and frozen design."""
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import unittest

import visual_audit_test as fixtures
import audit_discovery
import implementation_evidence
import independent_measure
from worksheet_io import file_hash


class IndependentMeasurements(unittest.TestCase):
    def setUp(self):
        app = self.app = fixtures.MeasuredAudit()
        app.setUp()
        self.addCleanup(app.doCleanups)
        self.root = app.root
        self.folder = self.root / "independent"
        self.folder.mkdir()
        (self.folder/"source").mkdir()
        app.ctx["page"] = app.page["route"] = "/"
        for row in (app.check, app.rule, app.other, app.seed["inventory"][0]):
            row["page"] = "/"
        app.other.update(selector="h1", target={"font-size":"16px"}, decision="keep-current")
        body = dict(app.other, id="body", objectId="layout", selector=fixtures.BODY)
        app.seed["objectWorksheet"]["rows"].append(body)
        baseline = app.result()
        self.audit = dict(app.audit,visualAudit=baseline)
        self.original = deepcopy(baseline)
        self.original["checks"]["phone"].update(captureId="phase-three", sha256="f"*64)
        source_names = ["index.html","screen.css"]
        (self.root/"index.html").write_text("<h1>Title</h1><a>Pay</a>",encoding="utf-8")
        shutil.copyfile(app.source,self.root/"screen.css")
        self.source = implementation_evidence.source_checkpoint(self.root,source_names)
        snapshots = []
        for name, sha in self.source["files"].items():
            shutil.copyfile(self.root/name,self.folder/"source"/name)
            snapshots.append(dict(path="source/"+name,sha256=sha))
        image = self.folder/"review.png"
        shutil.copyfile(app.folder/"phone.png", image)
        self.check = dict(id="phone",disposition="reviewed",coverage=deepcopy(app.check["coverage"]),
                          evidence=[dict(path="review.png",capture=dict(imageSha256=file_hash(image),
                                                                       context=app.ctx,rasterScale=1)),
                                    dict(path="review.json")],
                          visualCapture=dict(image="review.png",sample="review.json",inputs=snapshots))
        self.sample = deepcopy(app.sample)
        self.sample.update(runId="session-1",sourceSha256=self.source["sha256"],captureId="separate-render",
                           inputs=snapshots)
        self.ledger = dict(schema="visual-discovery/1", sources=snapshots, unknowns=[],
                           inputs={k:dict(status="not-applicable",reason="Single local document")
                                   for k in audit_discovery.INPUTS})
        self.observation = dict(runId="session-1",pages=[dict(id="exhibit",checks=[self.check])],
                            inventoryReconciliation=deepcopy(app.audit["inventoryReconciliation"]),
                            visualDiscovery=self.ledger)
        self.condition = {k:v for k,v in app.ctx.items() if k in audit_discovery.CONTEXT}
        self.condition.update(route="/",pageId="exhibit")
        self.review("source", [self.condition],sourceFiles=[s["path"] for s in snapshots])
        self.review("runtime", [dict(self.condition,checkId="phone",imageSha256=file_hash(image))])

    def review(self, kind, conditions, **fields):
        record = dict(schema="discovery-input/1",kind=kind,project=self.app.audit["project"]["name"],
                      runId=self.observation["runId"],routes=["/"],conditions=conditions,unknowns=[])
        record.update(fields)
        path = self.folder/(kind+".json")
        self.ledger["inputs"][kind] = dict(status="checked",path=path.name,sha256=fixtures.save(path,record))

    def run_review(self, **options):
        self.check["visualCapture"]["sha256"] = fixtures.save(self.folder/"review.json",self.sample)
        return independent_measure.assess(self.root,self.folder,self.observation,self.audit,
                                          self.app.seed,self.source,self.original,**options)

    def test_complete_independent_review_allows_matching_pixels_at_same_identity(self):
        result = self.run_review()
        self.assertTrue(result["ready"],result["blockers"])
        self.assertEqual(result["coverage"]["objects"],dict(checked=3,total=3,known=3))
        self.assertEqual(result["coverage"]["measurements"],dict(checked=6,total=6,known=6))
        self.assertEqual(result["coverage"]["relationships"]["checked"],2)
        self.assertEqual(result["discrepancies"],[])
        self.assertEqual(set(result["evidence"]), {"independent/runtime.json","independent/source.json",
                        "independent/source/index.html","independent/source/screen.css",
                        "independent/review.png","independent/review.json"})

    def test_catches_false_pass_with_original_retained_for_comparison(self):
        self.sample["componentInventory"]["components"][-1]["styles"]["font-size"] = "13px"
        before = deepcopy(self.original)
        result = self.run_review()
        d, = [d for d in result["discrepancies"] if d["kind"] == "incorrect-original-pass"]
        self.assertFalse(result["ready"])
        self.assertEqual((d["original"],d["independent"],d["expected"]),("16px","13px","16px"))
        self.assertEqual((d["rowId"],d["checkId"],d["metric"]),("r","phone","css.font-size"))
        self.assertEqual(self.original,before)

    def test_retained_consumer_and_geometry_are_rechecked(self):
        self.sample["componentInventory"]["components"][1]["styles"]["font-size"] = "14px"
        self.sample["componentInventory"]["components"][-1]["bounds"]["y"] = 16
        result = self.run_review()
        self.assertFalse(result["ready"])
        items = {i["metric"]:i for i in result["findings"]}
        self.assertTrue(items["css.font-size"]["protected"])
        self.assertEqual(items["gap-below"]["occurrences"][0]["checkId"],"phone")

    def test_qualitative_difference_is_bound_to_actual_view(self):
        self.observation["observations"] = [dict(checkId="phone",selector=fixtures.ACTION,kind="difference",
                                                 summary="The label appears cropped.")]
        result = self.run_review()
        self.assertFalse(result["ready"])
        self.assertEqual(result["discrepancies"][0]["kind"],"independent-observation")
        self.observation["observations"][0]["selector"]="missing"
        with self.assertRaisesRegex(ValueError,"actual observed object"):
            self.run_review()

    def test_unavailable_and_new_conditions_keep_denominator_unknown(self):
        self.review("navigation", [], routes=["/","/unreviewed"])
        result = self.run_review()
        self.assertFalse(result["ready"])
        self.assertIn("/unreviewed",result["discovery"]["missingRoutes"])
        self.assertIsNone(result["coverage"]["pages"]["total"])
        self.ledger["inputs"]["runtime"] = dict(status="unknown",reason="Fixture unavailable")
        self.observation["pages"][0]["checks"]=[]
        result = self.run_review()
        self.assertEqual(result["coverage"]["states"]["checked"],0)
        self.assertIsNone(result["coverage"]["measurements"]["total"])

    def test_incomplete_inventory_cannot_label_itself_complete(self):
        self.check["coverage"]["controls"]["discovered"] = 2
        with self.assertRaisesRegex(ValueError,"coverage counts"):
            self.run_review()
        self.check["coverage"]["controls"].update(status="partial",reason="Menu could not open.")
        result = self.run_review()
        self.assertFalse(result["ready"])
        self.assertIsNone(result["coverage"]["objects"]["total"])

    def test_discovery_cannot_omit_candidate_inputs_or_prior_route_leads(self):
        snapshot = dict(self.sample["inputs"][0])
        path = self.folder/snapshot["path"]
        path.write_text("<h1>Unrelated</h1>",encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"Discovery evidence changed"):
            self.run_review()
        shutil.copyfile(self.root/"index.html",path)
        self.audit["visualAudit"]["discovery"]["missingRoutes"] = ["/prior-lead"]
        result = self.run_review()
        self.assertFalse(result["ready"])
        self.assertIn("/prior-lead",result["discovery"]["missingRoutes"])
        self.assertIsNone(result["coverage"]["pages"]["total"])
        self.audit["visualAudit"]["discovery"].update(
            missingRoutes=[],unmatched=[dict(route="/",state="pending",input="components")])
        result = self.run_review()
        self.assertFalse(result["ready"])
        self.assertEqual(result["discovery"]["priorUnresolvedConditions"][0]["state"],"pending")

    def test_unsupported_candidate_source_omission_cannot_claim_complete_discovery(self):
        (self.root/"routes.js").write_text("const route = {path:'/example'};",encoding="utf-8")
        self.source = implementation_evidence.source_checkpoint(
            self.root,[*self.source["files"],"routes.js"])
        self.sample["sourceSha256"] = self.source["sha256"]
        result = self.run_review()
        self.assertFalse(result["ready"])
        self.assertIn("Review every candidate application source that can affect discovery.",result["blockers"])
        self.assertIsNone(result["coverage"]["pages"]["total"])

    def test_declared_tolerance_preserves_variations_and_denies_exact_conflicts(self):
        self.app.specs[1]["tolerance"] = 1
        self.sample["componentInventory"]["components"][-1]["bounds"]["y"] = 17.25
        result = self.run_review()
        self.assertTrue(result["ready"],result["discrepancies"])
        self.assertEqual([d["kind"] for d in result["discrepancies"]],["approved-variation"])
        old = self.original["results"][0]["measures"][0]
        old["status"],old["actual"] = "difference","15px"
        result = self.run_review()
        self.assertFalse(result["ready"])
        self.assertIn("conflicting-measurements",{d["kind"] for d in result["discrepancies"]})

    def test_applicable_button_geometry_and_saved_exception(self):
        for sample in (self.app.sample,self.sample):
            control = sample["components"][-1]
            control.update(role="button",inputType=None,styles=dict(
                fixtures.object_capture_test.control(1)["styles"],**control["styles"]))
            sample["buttonInventory"].update(scanned=1,captured=1,buttons=[control])
            sample["componentInventory"].update(scanned=2,captured=2,components=sample["components"][:2])
        result = self.run_review()
        self.assertFalse(result["ready"])
        self.assertIn("The button has no measured geometry.",[d.get("summary") for d in result["discrepancies"]])
        facts = dict(width=128,height=36,padding=[16,16,6,6],clear=[16,16,6,6],
                     gap=None,iconOffset=None,lines=1,avoidable=False,clipped=False,overflow=False)
        button = self.sample["components"][-1]
        button["buttonFacts"] = facts
        self.assertTrue(self.run_review()["ready"])
        facts["overflow"] = True
        self.assertFalse(self.run_review()["ready"])
        # Only the approved exception on this measured instance retains this known behavior.
        self.app.rule["buttonFacts"] = deepcopy(facts)
        self.app.record["status"] = "approved-exception"
        for spec in self.app.specs:
            spec["status"] = "approved-exception"
        self.audit["visualAudit"] = self.app.result()
        self.original = deepcopy(self.audit["visualAudit"])
        self.assertTrue(self.run_review()["ready"])
        facts["avoidable"] = True
        self.assertFalse(self.run_review()["ready"])

    def test_candidate_inputs_context_and_replay_are_validated(self):
        with self.assertRaisesRegex(ValueError,"new files"):
            self.run_review(reserved=["independent/review.png"])
        same_run = self.run_review()
        with self.assertRaisesRegex(ValueError,"new files"):
            self.run_review(prior=[same_run])
        self.sample["captureId"]="phase-three"
        with self.assertRaisesRegex(ValueError,"new capture"):
            self.run_review()
        self.sample["captureId"]="separate-render"
        self.check["evidence"][0]["capture"]["context"] = dict(self.app.ctx,theme="other")
        with self.assertRaisesRegex(ValueError,"equivalent"):
            self.run_review()
        self.check["evidence"][0]["capture"]["context"] = self.app.ctx
        self.sample["sourceSha256"]="different"
        with self.assertRaisesRegex(ValueError,"current session and accepted candidate"):
            self.run_review()
        self.sample["sourceSha256"]=self.source["sha256"]
        (self.root/"screen.css").write_text(".action {width:120px}",encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"source changed"):
            self.run_review()

    def test_suppressed_condition_and_unauthorized_exclusion_are_rejected(self):
        self.observation["inventoryReconciliation"][0]["checkIds"]=[]
        with self.assertRaisesRegex(ValueError,"exact check"):
            self.run_review()
        self.observation["inventoryReconciliation"][0]["checkIds"]=["phone"]
        self.check["disposition"]="excluded"
        with self.assertRaisesRegex(ValueError,"alter approved exclusions"):
            self.run_review()

    @unittest.skipUnless(os.getenv("WSS_TEST_BROWSER_CHANNEL"), "Set a local Playwright channel")
    def test_chrome_detects_false_earlier_pass_in_actual_candidate_render(self):
        # The fictitious earlier verifier described an approved 16px action.
        # A separate offline browser observes the accepted source as it renders.
        source_page = """<!doctype html><html lang="en"><head><style>
          body {margin:0;padding:2px 12px;font:16px Arial}
          h1 {margin:0 0 7px;height:20px;font:16px/20px Arial}
          .action {display:block;width:128px;height:36px;line-height:36px;
                   text-align:center;color:white;background:#174e63}
          </style></head><body><h1>Invoice</h1><a class="action">Pay now</a></body></html>"""
        (self.root/"index.html").write_text(source_page,encoding="utf-8")
        (self.root/"screen.css").write_text(".action {font-size:13px}",encoding="utf-8")
        self.source = implementation_evidence.source_checkpoint(self.root,["index.html","screen.css"])
        for snapshot in self.ledger["sources"]:
            name = snapshot["path"].removeprefix("source/")
            shutil.copyfile(self.root/name,self.folder/snapshot["path"])
            snapshot["sha256"] = self.source["files"][name]
        self.sample["sourceSha256"]=self.source["sha256"]
        self.app.ctx.update(engine="Blink",renderer="Chrome")
        self.app.check.update(self.app.ctx)
        for row in (*self.app.seed["objectWorksheet"]["rows"],*self.app.seed["inventory"]):
            row.update(self.app.ctx)
        self.audit["visualAudit"]["checks"]["phone"]["context"] = self.app.ctx
        self.original["checks"]["phone"]["context"] = self.app.ctx
        image = self.folder/"review.png"
        reference = self.folder/"approved.png"
        script = r"""
const fs = require('node:fs');
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch({channel:process.env.WSS_TEST_BROWSER_CHANNEL, headless:true,
    args:['--disable-background-networking']});
  try {
    const html = fs.readFileSync(process.argv[2],'utf8');
    const css = fs.readFileSync(process.argv[3],'utf8');
    const census = fs.readFileSync(process.argv[1],'utf8')
      .replace('const includeVisualCensus = false;', 'const includeVisualCensus = true;')
      .replace('const visualTargets = [];', 'const visualTargets = [{selector:"h1",objectId:"heading"},{selector:".action",objectId:"pay"}];');
    for (const [rules, path] of [['.action {font-size:16px}',process.argv[4]],[css,process.argv[5]]]) {
      const page = await browser.newPage({viewport:{width:192,height:96},offline:true,serviceWorkers:'block'});
      await page.setContent(html);
      await page.addStyleTag({content:rules});
      await page.evaluate(() => document.fonts.ready.then(() => true));
      await page.screenshot({path});
      if (path === process.argv[5]) process.stdout.write(JSON.stringify(await page.evaluate(census)));
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
"""
        raw = subprocess.check_output(["node","-e",script,str(fixtures.SCRIPTS/"collect-dom.js"),
                                       str(self.root/"index.html"),str(self.root/"screen.css"),
                                       str(reference),str(image)],timeout=45)
        sha = file_hash(image)
        self.assertNotEqual(sha,file_hash(reference))
        self.sample.update(json.loads(raw),imageSha256=sha,auditContext=self.app.ctx)
        self.check["evidence"][0]["capture"]["imageSha256"]=sha
        self.review("runtime", [dict(self.condition,checkId="phone",imageSha256=sha)])
        result = self.run_review()
        selected = [d for d in result["discrepancies"]
                    if d["metric"]=="css.font-size" and d["kind"]=="incorrect-original-pass"]
        self.assertEqual(len(selected),1,(result["results"],result["discrepancies"]))
        detail, = selected
        self.assertEqual((detail["original"],detail["independent"]),("16px","13px"))
        self.assertFalse(result["ready"])
