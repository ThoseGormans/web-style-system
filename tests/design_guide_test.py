"""Synthetic, isolated Phase 1 through 4 guide and evidence checks."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
import os
import unittest

import stage1_test as standard
from guided_packages_test import attest_for_fixture
from worksheet_io import file_hash, read_json
from worksheet_rules import GUIDED_TOPICS
import design_guide as guide
import final_results
import guided
import guided_packages
import stage1


@unittest.skipUnless(standard.PDF_BUILD and standard.PDF_RASTER, "Needs the local PDF inspection tools")
class GuideTests(unittest.TestCase):
    def setUp(self):
        from PIL import Image
        f = self.f = standard.Stage1Tests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.root = f.root
        self.ws = f.data["worksheet"]
        self.ws["reviewMode"] = "guided"
        self.ws["topicGaps"].update({t:"Outside fixture" for t in GUIDED_TOPICS})
        self.css = f.data["sheets"][0]["provenance"]["cssSha256"]
        self.index = f.root / "samples.json"
        self.pages = []
        for device, width in zip(guide.DEVICES, (1280, 800, 390)):
            ctx = dict(system="public", page="/exhibit", role="guest", fixture="sample-01", state="populated",
                       theme="light", engine="test", renderer="simulated", viewport=dict(width=width, height=100),
                       scroll=dict(x=0,y=0))
            page = dict(id=device.lower(), title="Exhibit", device=device, context=ctx, notes=["A larger label."],
                        checks=dict.fromkeys(guide.CHECKS, True),
                        receipt=dict(current={"fingerprint":"a"*64}, proposed={"fingerprint":"a"*64},
                                     wrapRegressions=0, proposedOverflow=False, alignment=[]),
                        specimens=[dict(ruleId="action",selector=".action",box=dict(x=12,y=18,width=128,height=36),
                                        styles={"font-size":"16px"})])
            for side in ("current","proposed"):
                path = f.root / f"{device}-{side}.png"
                picture = Image.new("RGB",(width,100),"white")
                with Image.open(f.root / (side + ".png")) as original:
                    picture.paste(original)
                picture.save(path)
                page[side] = dict(path=path.name,sha256=file_hash(path))
            self.pages.append(page)
        self.bind()

    def bind(self):
        self.index.write_text(json.dumps(dict(schema="design-previews/1", synthetic=True,
                                   cssSha256=self.css, pages=self.pages)), encoding="utf-8")
        self.ws["designPreviews"] = dict(path=self.index.name, sha256=file_hash(self.index))
        self.f.save()

    def test_coverage_rejects_relabelled_reused_clipped_or_unmatched_evidence(self):
        page = self.pages[1]
        for obj, key, value in [
            (page, "device", "Desktop"), (page, "id", "desktop"), (page, "specimens", []),
            (page["specimens"][0]["box"], "x", 799), (page["specimens"][0]["styles"], "font-size", "12px"),
            (page["checks"], "alignment", False), (page["receipt"], "wrapRegressions", 1),
            (page["receipt"], "current", {"fingerprint":"b"*64}),
            (page["current"], "path", "../outside.png"), (page["proposed"], "sha256", "0"*64)]:
            with self.subTest(field=key):
                old = obj[key]
                obj[key] = value
                self.bind()
                with self.assertRaises((ValueError, OSError)):
                    guide.project(self.root, self.f.data, self.css)
                obj[key] = old
        self.bind()
        with self.assertRaisesRegex(ValueError, "Recapture"):
            guide.project(self.root, self.f.data, "0"*64)

    def test_dedicated_specimen_and_exception_stay_distinct_from_page_coverage(self):
        del self.ws["designPreviews"]
        self.ws["rules"][0]["exception"] = dict(name="Compact",reason="Preserve the narrow toolbar.")
        data, images, register = guide.project(self.root, self.f.data, self.css)
        self.assertTrue(data["fictional"])
        self.assertEqual(len(images), 1)
        self.assertEqual(data["pages"], [])
        self.assertEqual(register["missingStyles"], [])
        self.assertEqual(set(register["missingSamples"]), set(guide.DEVICES))
        self.assertIn("narrow toolbar",data["exceptions"][0])
        self.assertEqual(register["styles"][0]["evidence"]["source"],"show-action")
        with self.assertRaisesRegex(ValueError,"Finish"):
            guide.require_ready(dict(designGuide=dict(register, inspected=True, fictional=False)))

    def test_kept_style_uses_measured_original_pixels(self):
        del self.ws["designPreviews"]
        self.ws["decisionHistory"] = dict(items=[dict(members=["action"], choice="rejected", keepCurrent=True,
                                                      scope="Toolbar")])
        self.f.data["sheets"][0]["reference"]["callouts"][0]["styles"]["font-size"] = "15px"
        data, images, register = guide.project(self.root, self.f.data, self.css)
        self.assertEqual(register["styles"][0]["evidence"]["side"], "current")
        self.assertEqual(data["styles"][0]["values"]["font-size"], "15px")
        self.assertEqual(len(images), 1)

    def test_missing_device_and_output_examples_stay_open(self):
        self.ws["coverage"]["rows"].append(dict(system="email",page="notice",state="ready",disposition="reviewed"))
        self.ws["coverage"]["rows"].append(dict(self.ws["coverage"]["rows"][0],viewId="detail-panel"))
        self.pages[1]["context"]["state"] = "focus"
        self.bind()
        _, _, register = guide.project(self.root, self.f.data, self.css)
        self.assertIn("email", register["missingSamples"])
        self.assertIn("/exhibit (populated) on Tablet", register["missingSamples"])
        self.assertEqual(len(register["inventory"]), 4)
        self.assertIn("detail-panel", register["inventory"][-1]["view"])

    @unittest.skipUnless(os.getenv("WSS_TEST_BROWSER_CHANNEL"), "Set an installed Chromium channel to exercise capture")
    def test_browser_plan_builds_a_fresh_bound_worksheet(self):
        del self.ws["designPreviews"]
        self.f.save()
        original = self.f.manifest.read_bytes()
        work = self.root / "snapshot"
        work.mkdir()
        html = '<!doctype html><html><body><main><a href="#test" class="action">Open</a></main></body></html>'
        (work / "index.html").write_text(html, encoding="utf-8")
        plan = dict(synthetic=True, pages=[dict(id="exhibit", title="Exhibit", file="index.html",
            context=dict(system="public",page="/exhibit",state="populated",role="guest",fixture="sample-01",theme="light"),
            specimens=[dict(ruleId="action",selector=".action",properties=["font-size"])])])
        (work / "plan.json").write_text(json.dumps(plan),encoding="utf-8")
        manifest = stage1.capture_guide(self.f.manifest, "snapshot/plan.json", os.environ["WSS_TEST_BROWSER_CHANNEL"])
        with redirect_stdout(StringIO()):
            stage1.build(manifest, self.f.packs)
            folder, *_ = stage1.verify_pack(manifest, self.f.packs)
        register = read_json(folder / guide.FILES["guideRegister"])
        self.assertEqual(register["missingSamples"], [])
        self.assertEqual(register["missingStyles"], [])
        self.assertEqual(len(register["pages"]),3)
        self.assertEqual(original,self.f.manifest.read_bytes())
        self.assertEqual(html,(work / "index.html").read_text(encoding="utf-8"))

    def prepare(self):
        f = self.f
        with redirect_stdout(StringIO()):
            stage1.build(f.manifest, f.packs)
            stage1.render_pages(f.manifest, f.packs, f.images)
            stage1.render_guide(f.manifest, f.packs, f.root / "guide")
        attest_for_fixture(f.inspection)
        path = f.root / "guide/inspection.json"
        attest_for_fixture(path)
        inspection = read_json(path)
        with self.assertRaisesRegex(ValueError, "Inspect the exact HTML"):
            guide.check_inspection(f.pack, read_json(f.pack/"build.json"),path)
        inspection.update(dict.fromkeys(guide.VISUAL_CHECKS, True))
        path.write_text(json.dumps(inspection),encoding="utf-8")
        self.descriptor = dict(manifest="worksheet.json", folder=f.pack.relative_to(f.root).as_posix(),
                               inspection="images/inspection.json", guideInspection="guide/inspection.json")

    def test_package_delivery_single_approval_and_frozen_inputs(self):
        self.prepare()
        check = self.root / "checkpoint.json"
        guided.init(check,self.root,self.ws["owner"], simple=True)
        def send(kind, **kw):
            return guided.apply(check, dict(type=kind, atRevision=guided.load(check)["revision"], **kw))
        send("present",bundle=self.descriptor,items=[dict(id="R1",name="Button",terms="Use 16px",
                                                       members=["action"],scope="Exhibit")])
        args = dict(messageRef="new message",reply="Approve the design package and start Phase 2. Keep my application unchanged.",advance=True)
        with self.assertRaisesRegex(ValueError,"Show this exact"):
            send("approve-guide",**args)
        self.assertEqual(guided.next_step(check)["action"],"owner")
        message = guided.owner_message(check)
        scope_file = self.root/guided.load(check)["guideScope"]["path"]
        self.assertIn(scope_file.name,message)
        scope = scope_file.read_bytes()
        self.assertIn(b"Use 16px",scope)
        self.assertIn(b"Exhibit",scope)
        scope_file.write_bytes(scope + b"other pages")
        with self.assertRaisesRegex(ValueError,"scope changed"):
            send("approve-guide", **args)
        scope_file.write_bytes(scope)
        # Delivering the initial package cannot authorize a later revision.
        revised = guided.load(check)
        revised.update(step="final", final=revised["initial"],current=None)
        revised["decisions"]["R1"]["choice"] = "approved"
        event = dict(args,type="approve",ids=["action"],scope="Exhibit")
        with self.assertRaisesRegex(ValueError,"Show this exact"):
            guided.process(revised,event,self.root)
        body = guide.owner_summary(self.root,revised["final"],revised["guideScope"])
        revised["deliveredView"] = guided.delivery_id(revised,body)
        with self.assertRaisesRegex(ValueError,"only when the owner asks"):
            guided.process(revised,dict(event,reply="Approved"),self.root)
        self.assertIn("VISUAL-DESIGN-GUIDE.html#pages", message)
        self.assertIn("Download PDF", message)
        self.assertIn("A larger label.", message)
        self.assertEqual(guided.owner_message(check),"")
        for key, value in (("ids", []), ("scope", "Only the home page"), ("choices", [])):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "displayed design package"):
                send("approve-guide", **args, **{key:value})
        with self.assertRaisesRegex(ValueError, "only when the owner asks"):
            send("approve-guide", reply="Approved", messageRef="approval-only", advance=True)
        with self.assertRaisesRegex(ValueError,"adjustments"):
            send("approve-guide",messageRef="question",reply="Approve but change the type",advance=False)
        send("approve-guide", **args)
        state = guided.load(check)
        self.assertEqual((state["phase"],state["step"]),(2,"audit"))
        self.assertEqual(guided.last_decision(state)["ids"], ["action"])
        approval = state["approvals"]["1"]
        self.assertEqual(guided.handoff_scope(approval)["decisions"], [dict(ids=["action"], terms="Use 16px")])
        self.assertIn("1 unique decision approved", guided.status(check)["continuation"]["completed"])
        seed = guided_packages.audit_seed(self.root, approval)
        self.assertEqual(len(seed["approvedPages"]), 3)
        self.assertEqual(approval["ids"], ["action"])
        with self.assertRaisesRegex(ValueError, "package scope changed"):
            guided_packages.verify_frozen(self.root,dict(approval,scope="Any other screens"))
        changed = deepcopy(approval)
        changed["decisionScopes"]["action"] = "All screens"
        with self.assertRaisesRegex(ValueError,"displayed scope"):
            guided_packages.verify_frozen(self.root,changed)
        for file in [self.index, self.root/"Mobile-proposed.png", self.f.pack/"proposed.css",
                     *(self.f.pack/name for name in guide.FILES.values())]:
            original = file.read_bytes()
            file.write_bytes(original+b" ")
            with self.assertRaisesRegex(ValueError, "Frozen"):
                guided_packages.verify_frozen(self.root, approval)
            file.write_bytes(original)

    def test_implementation_and_final_results_use_the_approved_page(self):
        _, _, register = guide.project(self.root, self.f.data, self.css)
        page = register["pages"][0]
        baseline = dict(pages=[page])
        actual = self.root/"local.png"
        actual.write_bytes((self.root/page["proposed"]["path"]).read_bytes())
        measurement = self.root/"actual.json"
        context = page["context"]
        source = {"sha256":"b"*64}
        capture = dict(sourceSha256=source["sha256"],method="disposable-local-fixture",
                       stateOrigin="application-flow",context=context,rasterScale=1,
                       image=dict(path=actual.name,sha256=file_hash(actual)),
                       sample=dict(viewport=context["viewport"],scroll=context["scroll"]))
        row = dict(id=page["id"],measurement=measurement.name,accuracy=True,**dict.fromkeys(guide.CHECKS,True))
        files = set()
        def compare(rows):
            measurement.write_text(json.dumps(capture),encoding="utf-8")
            return guide.compare(self.root,baseline,dict(guideComparisons=rows),source,[actual.name],files)
        with self.assertRaisesRegex(ValueError, "each approved"):
            compare([])
        with self.assertRaisesRegex(ValueError, "same full page"):
            compare([dict(row,accuracy=False)])
        capture["context"] = dict(context, state="different")
        with self.assertRaisesRegex(ValueError,"separate implementation"):
            compare([row])
        capture["context"] = context
        capture["image"] = deepcopy(page["proposed"])
        with self.assertRaisesRegex(ValueError, "separate implementation"):
            compare([row])
        capture["image"] = dict(path=actual.name,sha256=file_hash(actual))
        pairs = compare([row])
        final = dict(coverage=dict(guideComparisons=pairs),
                     artifacts={p.name:dict(path=p.name,sha256=file_hash(p)) for p in files})
        state = dict(final=final,approvals={"1":dict(bundle=dict(designGuide=baseline))})
        example, = final_results.approved_examples(self.root,state)
        self.assertTrue(example["approved"])
        self.assertEqual(example["before"],example["after"])
        actual.write_bytes((self.root/page["current"]["path"]).read_bytes())
        with self.assertRaises(ValueError):
            final_results.approved_examples(self.root,state)
        capture["image"]["sha256"] = file_hash(actual)
        with self.assertRaisesRegex(ValueError, "unexpected differences"):
            compare([row])
