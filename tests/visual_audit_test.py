"""Private synthetic audit of a nested view with inspected V12 approval receipts."""
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import visual_standards_test
from guided_packages_test import attest_for_fixture
from worksheet_evidence_test import SCRIPTS, fictional_png
import audit_capture
import guided
import guided_packages as packages
import object_capture_test
import phase2_review
import visual_audit as va
from worksheet_io import file_hash, read_json

BODY = "html > body:nth-of-type(1)"
TITLE = BODY + " > h1:nth-of-type(1)"
ACTION = BODY + " > a:nth-of-type(1)"


def save(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")
    return file_hash(path)


def node(selector, parent, oid, target):
    return dict(selector=selector, parentSelector=parent, visible=True, gaps=[],
                **(dict(objectId=oid,targetSelector=target) if oid else {}))


def element(tag, selector, x, y, width, height):
    return dict(tag=tag, selector=selector, visible=True, styles={"font-size":"16px"},
                bounds=dict(x=x,y=y,width=width,height=height))


def make_sample(context, image, inputs):
    objects = [element("body",BODY,0,0,192,96), element("h1",TITLE,12,1,100,10),
               element("a",ACTION,12,18,128,36)]
    return dict(object_capture_test.sample(), components=objects, scanned=3,captured=3,truncated=False,
                checkId="phone",pageId="exhibit",captureId="one",imageSha256=image,inputs=inputs,
                viewport=context["viewport"],scroll=context["scroll"],auditContext=context,
                componentInventory=dict(schemaVersion="component-inventory/1",gaps=[],scanned=3,captured=3,
                                        truncated=False,components=objects),
                visualCensus=dict(schemaVersion="visual-census/1",rootFontSizePx=16,gaps=[],nodes=[
                    node(BODY,None,None,None),node(TITLE,BODY,"heading","h1"),node(ACTION,BODY,"pay",".action")]))


class MeasuredAudit(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder = self.root/"private"
        self.folder.mkdir()
        self.path = self.folder/"draft.json"
        self.source = self.folder/"screen.css"
        self.source.write_text(".action { width:128px }")
        inputs = [packages.artifact(self.folder,self.source)]
        image = fictional_png(self.folder/"phone.png",(25,41,112))
        ctx = self.ctx = dict(system="public",page="/exhibit",state="populated",role="guest",fixture="sample-01",
            theme="day",renderer="simulated",engine="test",viewport=dict(width=192,height=96),scroll=dict(x=0,y=0),
            viewId="drawer")
        self.sample = make_sample(ctx,image,inputs)
        self.binding = dict(image="phone.png",sample="phone.json",inputs=inputs)
        self.check = dict(ctx,id="phone",disposition="reviewed",visualCapture=self.binding,
            coverage={k:dict(status="complete",inspected=1,discovered=1) for k in ("text","controls","scroll")},
            findingIds=[],evidence=[dict(path="phone.png",note="Current phone",
            capture=dict(imageSha256=image,rasterScale=1,context=ctx)),dict(path="phone.json",note="Measured screen")])
        self.page = dict(id="exhibit",name="Exhibit",route=ctx["page"],pageType="fixture",roles=["guest"],
            expectedStates=["populated"],discoveryEvidence="Synthetic",disposition="reviewed-no-change",checks=[self.check])
        self.audit = dict(schemaVersion="page-audit/1.0",project=dict(name="Fictional fixture",url="http://localhost"),
            run=dict(id="audit",title="Example",kind="audit-results",status="complete-with-gaps",createdAt="2026-01-01T00:00:00Z"),
            scope=dict(coverage="all-discovered-pages",allowedOrigins=["http://localhost"],roles=["guest"],
                viewports=[ctx["viewport"]],discoveryComplete=False,
                discoverySources=[dict(kind="routes",status="reviewed",detail="Local snapshot")]),
            pages=[self.page],findings=[],inventoryReconciliation=[dict(id="action",checkIds=["phone"])])
        self.rule = dict(id="r",objectId="pay",styleId="action",selector=".action",conditionId="action",decision="approved",
                         target={"font-size":"16px"},disposition="reviewed",enumerated=True,**ctx)
        self.other = dict(self.rule,id="t",selector="h1",styleId=None,objectId="heading",target={},decision="unmapped")
        self.specs = [dict(metric="css.font-size",expected="16px",comparison="exact",binding="var(--ordinary)"),
                      dict(metric="gap-below",to="heading",referenceRow="t",expected=7,unit="px",tolerance=0,comparison="within"),
                      dict(metric="align-left",to="heading",referenceRow="t",expected=0,unit="px",tolerance=0,comparison="within"),
                      dict(metric="width",unit="px",expected=128,comparison="minimum")]
        for spec in self.specs:
            spec.update(status="approved",label="Example",axis=None,current=spec["expected"],proposed=spec["expected"])
        self.record = dict(rowId="r",context=ctx,label="Pay",status="approved",measures=self.specs)
        self.seed = dict(objectWorksheet=dict(rows=[self.rule,self.other]),inventory=[dict(ctx,id="action")],
                         visualStandards=dict(approvalSha256="a"*64,records=[self.record]))
        self.button = self.sample["components"][-1]
        self.nodes = self.sample["visualCensus"]["nodes"]

    def persist(self):
        self.binding["sha256"] = save(self.folder/"phone.json",self.sample)
        save(self.path,self.audit)

    def result(self):
        self.persist()
        return va.assess(self.folder,self.audit,self.seed,audit_capture.files(self.folder,self.audit))

    def test_measured_conditions_and_nested_objects(self):
        report = self.result()
        self.assertFalse(report["complete"])
        self.assertFalse(report["editAuthorized"])
        self.assertEqual(report["results"][0]["status"],"checked")
        self.assertEqual(report["inventory"]["phone"][0]["mapping"],"new")
        self.assertEqual(report["inventory"]["phone"][2]["previousSibling"],TITLE)
        self.assertEqual(report["coverage"]["objects"],dict(checked=1,known=3,total=None))
        self.assertEqual(report["coverage"]["measurements"]["checked"],4)
        self.assertEqual(report["coverage"]["relationships"]["checked"],2)
        self.assertIn("unknown",va.progress(report["coverage"]["measurements"]))
        self.assertEqual(va.progress(dict(checked=29,total=30)),"Phase 2 "+"█"*19+"░ 29/30 · 96.7%")

    def test_stable_findings_and_shared_consumers(self):
        self.button["bounds"].update(x=11,y=16,width=119)
        self.button["styles"]["font-size"]="14px"
        self.other.update(styleId="action",source="theme.css")
        self.rule.update(source="theme.css",propertySources={"font-size":dict(localOverride=True)})
        self.seed["visualOrigins"]=[dict(conditionId="action",objectId=oid,componentId="toolbar",
            sharedStyles={"font-size":dict(path="theme.css",selector=".toolbar")}) for oid in ("pay","heading")]
        report = self.result()
        self.assertEqual(len(report["findings"]),4)
        row = report["results"][0]
        self.assertEqual([m["actual"] for m in row["measures"]],["14px",5,-1,119])
        self.assertTrue(row["propertySources"]["font-size"]["localOverride"])
        self.assertIn(dict(kind="source",key="theme.css",rows=["r","t"]),report["consumers"])
        self.assertIn(dict(kind="component",key="toolbar",rows=["r","t"]),report["consumers"])
        self.assertTrue(any(g["kind"]=="declaration" and g["rows"]==["r","t"] for g in report["consumers"]))
        self.sample["captureId"]="second"
        self.assertEqual(report["findings"],self.result()["findings"])

    def test_missing_inaccessible_and_partial_values_never_match(self):
        del self.button["styles"]["font-size"]
        self.button["styles"]["color"]="#000"
        self.assertEqual(self.result()["results"][0]["measures"][0]["status"],"unverified")
        self.nodes[1]["gaps"]=["unavailable"]
        self.assertEqual(self.result()["coverage"]["relationships"]["checked"],0)
        self.nodes[2]["clipped"]=True
        self.assertEqual(self.result()["results"][0]["status"],"clipped")
        self.check["disposition"]="blocked"
        self.assertEqual(self.result()["results"][0]["status"],"blocked")
        self.rule["disposition"]="excluded"
        self.assertEqual(self.result()["results"][0]["status"],"excluded")

    def test_explicit_tolerance_baseline_and_typed_facts(self):
        self.button["bounds"]["y"]=18.125
        self.specs[1]["tolerance"]=.125
        self.nodes[2].update(baseline=30,facts={"price":dict(value="£8.00",unit="text")})
        self.nodes[1]["baseline"]=9
        self.specs.extend([dict(self.specs[1],metric="align-baseline",expected=21),
                           dict(self.specs[0],metric="fact.price",unit="text",expected="£8.00")])
        self.assertEqual(self.result()["results"][0]["status"],"checked")
        self.button["bounds"]["y"]=18.126
        self.nodes[2]["facts"]["price"]["unit"]="px"
        detail = self.result()["results"][0]["measures"]
        self.assertEqual(detail[1]["status"],"difference")
        self.assertEqual(detail[-1]["status"],"unverified")
        self.button["bounds"]["x"]=333
        self.assertEqual(self.result()["coverage"]["measurements"]["checked"],0)

    def test_exception_and_keep_current_cannot_expand_authority(self):
        self.record["status"]="approved-exception"
        self.rule["decision"]="exception"
        self.assertEqual(self.result()["results"][0]["measures"][0]["status"],"exception")
        self.button["styles"]["font-size"]="13px"
        self.assertTrue(self.result()["findings"][0]["protected"])
        self.record.update(status="keep-current",measures=[])
        self.assertTrue(self.result()["findings"][0]["protected"])
        self.record["status"]="deferred"
        self.assertEqual(self.result()["results"][0]["status"],"deferred")

    def test_conflicting_values_are_withheld(self):
        self.seed["objectWorksheet"]["rows"].append(dict(self.rule,id="duplicate",target={"font-size":"17px"}))
        report = self.result()
        self.assertEqual(report["results"][0]["status"],"conflict")
        self.assertFalse(report["findings"])

    def test_reject_substituted_output_context_and_anchor(self):
        self.rule["anchor"]="pay"
        self.assertEqual(self.result()["results"][0]["status"],"ambiguous")
        del self.rule["anchor"]
        self.sample["auditContext"]=dict(self.ctx,viewId="sidebar")
        with self.assertRaisesRegex(ValueError,"same page"):
            self.result()
        self.sample["auditContext"]=self.ctx
        self.sample["schemaVersion"]="visual-output/1"
        with self.assertRaisesRegex(ValueError,"renderer"):
            self.result()
        self.ctx["system"]=self.check["system"]="email"
        for row in (self.rule,self.other):
            row["system"]="email"
        self.sample["objects"]=self.sample["components"]
        self.assertEqual(self.result()["results"][0]["status"],"checked")
        self.button["anchor"]="different"
        self.nodes[2]["objectId"]=None
        with self.assertRaisesRegex(ValueError,"Ambiguous"):
            self.result()

    def test_stale_inputs_and_reused_images(self):
        self.source.write_text("changed")
        self.assertEqual(self.result()["results"][0]["status"],"stale")
        self.source.write_text(".action { width:128px }")
        other = deepcopy(self.check)
        other["id"]="alternate"
        sample = deepcopy(self.sample)
        sample.update(checkId="alternate",captureId="two")
        other["visualCapture"].update(sample="alternate.json",sha256=save(self.folder/"alternate.json",sample))
        other["evidence"][1]["path"]="alternate.json"
        self.audit["pages"].append(dict(self.page,id="other",checks=[other]))
        sample.update(pageId="other")
        other["visualCapture"]["sha256"]=save(self.folder/"alternate.json",sample)
        with self.assertRaisesRegex(ValueError,"reused"):
            self.result()

    def test_links_traversal_and_private_data(self):
        self.sample["access_token"]="private"
        with self.assertRaisesRegex(ValueError,"Credential"):
            self.result()
        del self.sample["access_token"]
        self.check["evidence"][1]["path"]="../phone.json"
        with self.assertRaises(ValueError):
            self.result()

    def test_hardlinked_measurement(self):
        self.persist()
        os.link(self.folder/"phone.json",self.folder/"alias.json")
        with self.assertRaises(ValueError):
            audit_capture.files(self.folder,self.audit)

    def test_page_exclusions_cannot_be_overridden_by_a_child_check(self):
        for value in ("excluded","blocked","not-inspected"):
            self.page["disposition"]=value
            with self.assertRaisesRegex(ValueError,"cannot expand"):
                self.result()

    def test_private_checkpoint_recovery_reconciliation_and_owner_review(self):
        self.exercise_package(approve=False)

    def test_only_displayed_css_can_be_selected(self):
        self.exercise_package(approve=True)

    def exercise_package(self,approve, *, stylesheet=None):
        base = visual_standards_test.Standards()
        base.setUp()
        self.addCleanup(base.doCleanups)
        if stylesheet:
            base.ws["coverage"]["rows"].pop()
            base.rule["visualStandards"].pop()
            base.g.bind()
        base.g.prepare()
        folder = base.root / "private"
        self.folder.rename(folder)
        self.folder = folder
        if stylesheet:
            self.source = folder/"screen.css"
            self.source.write_text(stylesheet, encoding="utf-8")
            self.binding["inputs"][0]["sha256"] = file_hash(self.source)
        self.root = base.root
        self.path = folder/"draft.json"
        path = self.root/"state.json"
        guided.start(path,self.root,base.ws["owner"])

        def send(action,**event):
            return guided.apply(path,dict(type=action,atRevision=guided.load(path)["revision"],**event))
        send("present",bundle=base.g.descriptor,
             items=[dict(id="R1",name="Pay",terms="Space below heading",members=["action"],scope="Drawer")])
        self.assertIn("#standards",guided.owner_message(path))
        send("approve-guide",reply="Approve the design package and start Phase 2.",advance=True,messageRef="visual-1")
        original = guided.load(path)["approvals"]["1"]
        seed = packages.audit_seed(self.root,original)
        self.audit.update(style=seed["style"],inventoryReconciliation=[
            dict(id=base.row["id"],checkIds=["phone"]),dict(id="pending",checkIds=[],reason="Focus unavailable")])
        if stylesheet:
            self.audit["inventoryReconciliation"].pop()
        self.button["bounds"]["y"]=16
        self.check["component"]=".action"
        self.button.update(role="button",inputType=None,buttonFacts=dict(width=128,height=36,
            padding=[16,16,6,6],clear=[16,16,6,6],gap=None,iconOffset=None,lines=1,avoidable=False,
            clipped=False,overflow=False))
        self.button["styles"]=object_capture_test.control(1)["styles"]
        self.sample["buttonInventory"].update(scanned=1,captured=1,buttons=[self.button])
        self.sample["componentInventory"].update(scanned=2,captured=2,components=self.sample["components"][:2])
        self.button["styles"]["font-size"]="14px"
        ref = seed["approvedPages"][-1]["proposed"]
        shutil.copyfile(self.root/ref["path"],folder/"approved.png")
        self.check["evidence"].append(dict(path="approved.png",note="Approved visual reference"))
        self.persist()
        first = send("audit-batch",draft="private/draft.json")
        self.assertEqual(first["auditBatch"]["reusableCaptures"],["phone"])
        guided.steering(path,"pause","pause")
        with self.assertRaises(ValueError):
            send("audit-batch",draft="private/draft.json")
        with self.assertRaises(ValueError):
            packages.reconcile_draft(path,self.path)
        self.assertEqual(guided.start(path,self.root,base.ws["owner"])["action"],"stopped")
        guided.steering(path,"resume","Continue")
        before = (folder/"screen.css").read_bytes()
        (folder/"screen.css").write_text("changed")
        self.assertEqual(guided.status(path)["auditBatch"]["outstanding"],["phone"])
        (folder/"screen.css").write_bytes(before)
        send("audit-batch",draft="private/draft.json")
        self.assertEqual(guided.load(path)["auditBatch"]["unchanged"],["phone"])
        result = packages.reconcile_draft(path,self.path)
        self.assertFalse(result["editAuthorized"])
        final = folder/"page-audit.json"
        report = read_json(final)["visualAudit"]
        self.assertEqual({f["metric"] for f in report["findings"]},{"gap-below","css.font-size"})
        self.assertEqual(result["added"],1)
        self.assertEqual(report["coverage"]["measurements"]["checked"],4)
        html = (folder/"VISUAL-AUDIT.html").read_text(encoding="utf-8")
        self.assertIn("Approved reference",html)
        self.assertIn("5 px",html)
        self.assertIn("7 px",html)
        with self.assertRaises(ValueError):
            packages.reconcile_draft(path,self.path)
        for command in (["node",str(SCRIPTS/"page-audit.mjs"),"render",str(final),"--out",str(folder)],
                        [sys.executable,"-B",str(SCRIPTS/"render-page-audit-pdf.py"),str(final),
                         "--out",str(folder/"PAGE-AUDIT.pdf")]):
            subprocess.run(command,check=True,capture_output=True)
        packages.render_inspection(folder/"PAGE-AUDIT.pdf",folder/"review")
        attest_for_fixture(folder/"review/inspection.json")
        desc = dict(version="audit",folder="private",inspection="private/review/inspection.json")
        send("present",bundle=desc)
        text = guided.owner_message(path)
        self.assertIn("VISUAL-AUDIT.html",text)
        self.assertIn("total unknown",text)
        self.assertIn("Leave out 1.",text)
        self.assertIn("192 × 96",text)
        self.assertIn("drawer",text)
        if approve:
            self.assertTrue(guided.load(path)["auditReview"]["objectGroups"][0]["objects"])
            send("approve",reply="yes",advance=True,messageRef="only-displayed")
            approval = guided.load(path)["approvals"]["2"]
            self.assertEqual(len(approval["selection"]),1)
            selection = next(iter(approval["selection"].values()))
            self.assertEqual(selection["finding"]["expected"]["styles"],{"font-size":"16px"})
            self.assertEqual(selection["finding"]["selector"],ACTION)
            self.assertEqual(selection["fix"]["checkIds"],["phone"])
            self.assertEqual(packages.implementation_seed(self.root,approval)["fixes"],approval["selection"])
            for key,value in (("decisionScopes",{}),("summarySha256","0"*64),("scope","Everything")):
                with self.assertRaises(ValueError):
                    packages.verify_frozen(self.root,dict(approval,**{key:value}))
            return
        with self.assertRaises(ValueError):
            send("narrow-audit",reply="Leave out 2.",messageRef="outside")
        send("narrow-audit",reply="Leave out 1.",messageRef="narrow")
        self.assertNotIn("Approve Phase 3",guided.owner_message(path))
        self.assertNotIn("2",guided.load(path)["approvals"])
        self.assertFalse(guided.owner_message(path))
        self.assertEqual(guided.load(path)["approvals"]["1"],original)
        with self.assertRaises(ValueError):
            send("approve",reply="yes",advance=True,messageRef="no-changes")
        with self.assertRaises(ValueError):
            send("start-phase5",reply="yes",messageRef="no-release")
        (folder/"screen.css").write_text("stale")
        self.assertEqual(guided.next_step(path)["action"],"recover")
        with self.assertRaisesRegex(ValueError,"Stale visual"):
            packages.validate_audit(self.root,final,seed)

    @unittest.skipUnless(os.environ.get("WSS_TEST_BROWSER_CHANNEL"),"Set a local Chrome channel")
    def test_browser_to_reconciled_discovery_and_affected_changes(self):
        import audit_discovery
        app = self.folder/"source/index.html"
        app.parent.mkdir()
        app.write_text("""<!doctype html><style>
            body{margin:0} h1{font-size:10px;line-height:10px;margin:0 0 7px}
            a{display:block;width:128px;font-size:16px;line-height:36px}
            </style><h1>Booking</h1><a class="action">Pay</a>""")
        script = """
        const fs = require('node:fs');
        (async()=>{
          const browser=await require('playwright').chromium.launch({channel:process.env.WSS_TEST_BROWSER_CHANNEL});
          try {
            const page=await browser.newPage({viewport:{width:192,height:96},offline:true,serviceWorkers:'block'});
            await page.setContent(fs.readFileSync(process.argv[2],'utf8'));
            await page.evaluate(()=>document.fonts.ready.then(()=>true));
            const targets=[{objectId:'pay',selector:'.action'},{objectId:'heading',selector:'h1'}];
            const code=fs.readFileSync(process.argv[1],'utf8')
                .replace('const includeVisualCensus = false;', 'const includeVisualCensus = true;')
                .replace('const visualTargets = [];', ()=>'const visualTargets = '+JSON.stringify(targets)+';');
            const sample=await page.evaluate(code);
            await page.screenshot({path:process.argv[3]});
            console.log(JSON.stringify(sample));
          } finally {await browser.close()}
        })()
        """
        picture = self.folder/"phone.png"
        raw = subprocess.check_output(["node","-e",script,str(SCRIPTS/"collect-dom.js"),str(app),str(picture)],timeout=45)
        self.sample=json.loads(raw)
        for ctx in (self.check,self.ctx,self.rule,self.other,self.seed["inventory"][0]):
            ctx["page"]="/"
            ctx["engine"]="Chromium"
            ctx["renderer"]="Chrome"
        self.page["route"]="/"
        self.audit["scope"]["discoveryComplete"]=True
        inputs={k:dict(status="not-applicable",reason="Single static fixture") for k in audit_discovery.INPUTS}
        self.binding["inputs"]=[packages.artifact(self.folder,app)]
        self.audit["visualDiscovery"]=dict(schema="visual-discovery/1",inputs=inputs,unknowns=[],sources=self.binding["inputs"])
        sha=file_hash(picture)
        self.check["evidence"][0]["capture"]["imageSha256"]=sha
        self.sample.update(imageSha256=sha,inputs=self.binding["inputs"],auditContext=self.ctx,checkId="phone",
                           pageId="exhibit",captureId="initial")
        for kind in ("runtime","source"):
            cond=dict(route="/",viewId="drawer",role="guest",state="populated",viewport=self.ctx["viewport"])
            receipt=dict(schema="discovery-input/1",kind=kind,project=self.audit["project"]["name"],runId="audit",
                         routes=["/"],conditions=[cond],unknowns=[])
            if kind=="source":
                receipt["sourceFiles"]=["source/index.html"]
            else:
                cond.update(checkId="phone",imageSha256=sha)
            name=kind+".json"
            inputs[kind]=dict(status="checked",path=name,sha256=save(self.folder/name,receipt))
        self.other.update(decision="approved",target={"font-size":"10px"},styleId="title")
        self.seed["objectWorksheet"]["rows"].append(dict(self.other,id="b",selector=BODY,objectId="body",
                                                         target={"font-size":"16px"},styleId="page"))
        for key,size in (("t","10px"),("b","16px")):
            spec=dict(self.specs[0],expected=size,proposed=size)
            self.seed["visualStandards"]["records"].append(dict(self.record,rowId=key,measures=[spec]))
        report=self.result()
        self.assertTrue(report["complete"],report["limits"])
        self.assertFalse(report["findings"])
        self.assertEqual(report["coverage"]["measurements"],dict(total=6,known=6,checked=6))
        self.audit["visualDiscovery"]["unknowns"].append("Unconfirmed new role")
        self.assertIsNone(self.result()["coverage"]["measurements"]["total"])
        app.write_text("Changed layout")
        with self.assertRaisesRegex(ValueError,"Discovery evidence changed"):
            self.result()
