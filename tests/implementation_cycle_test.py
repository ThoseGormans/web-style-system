"""Exercise guided review from a measured, fictional V12 application to owner acceptance."""
from copy import deepcopy
import unittest

import visual_audit_test as fixture
import design_guide
import guided
import guided_packages as gp
import implementation_cycle as cycle
import implementation_evidence as evidence

CSS = ":root { --ordinary:16px } .action { width:128px; font-size:14px }"


class Cycle(unittest.TestCase):
    def test_attempt_limits_ignore_capture_ids_and_revisions(self):
        history = []
        for value, action in [(14,"correct"),(15,"correct"),(14,"hold")]:
            report = dict(ready=False, failedIds=["f"], blockers=["difference"], inventoryChanges=[],
                          changes=[dict(id="x",actual=value,status="failed")])
            result, signature = cycle.next_action(report,history,["f"])
            self.assertEqual(result,action)
            history.append(dict(outcome=signature,failedIds=["f"]))
            self.assertEqual(cycle.next_action(report,history,["f"])[0],"hold")
        self.assertEqual(cycle.next_action(report,[],["other"])[0],"hold")
        report["changes"][0]["status"]="regression"
        self.assertEqual(cycle.next_action(report,[],["f"])[0],"hold")

    def test_independent_batches_and_holds(self):
        batch = dict(ready=False,failedIds=[],pendingIds=["later"],inventoryChanges=[],changes=[])
        self.assertEqual(cycle.next_action(batch,[],["later"])[0],"continue")
        for previous in ("hold","prepare"):
            self.assertEqual(cycle.next_action(batch,[dict(next=previous)],["later"])[0],"hold")
        batch["testFailure"] = True
        self.assertEqual(cycle.next_action(batch,[],["later"])[0],"hold")

    def test_unchanged_receipt_can_resume_but_not_cross_revisions(self):
        capture = dict(status="measured",captureId="one",context={"view":"first"},
                       sourceSha256="a",sha256="m",imageSha256="i")
        report = dict(checks={"first":capture})
        state = dict(implementationAttempts=[dict(report=report)])
        cycle.check_captures(state,deepcopy(report))
        for key in ("context","sourceSha256","imageSha256","sha256"):
            with self.assertRaises(ValueError):
                cycle.check_captures(state,dict(checks={"first":dict(capture,**{key:"different"})}))

    def test_review_recovery_and_handoff(self):
        app = fixture.MeasuredAudit()
        app.setUp()
        self.addCleanup(app.doCleanups)
        app.exercise_package(True,stylesheet=CSS)
        root = app.root
        path = root/"state.json"
        state = guided.load(path)
        style, approval = state["approvals"].values()
        key, = approval["ids"]
        edit, = cycle.active_plan(root,state)["edits"]
        self.assertEqual(edit["binding"],"var(--ordinary)")
        self.assertEqual(edit["path"],"screen.css")

        def send(action, **kw):
            return guided.apply(path,dict(type=action,atRevision=guided.load(path)["revision"],**kw))

        with self.assertRaises(ValueError):
            send("operation-start",id="extra",kind="edit",ids=["other"],description="Adjust width")
        (root/"screen.css").write_text(CSS+" extra")
        with self.assertRaises(ValueError):
            send("operation-start",id="stale",kind="edit",ids=[key],description="Stale source")
        (root/"screen.css").write_text(CSS)
        send("operation-start",id="font",kind="edit",ids=[key],description="Use approved size")
        (root/"screen.css").write_text(CSS.replace("14px",edit["binding"]))
        send("operation-end",id="font",outcome="Updated fixture")
        folder = root/"done"
        folder.mkdir()
        source = evidence.source_checkpoint(root,["screen.css"])
        fixture.save(folder/"source.json",source)
        sha = source["sha256"]
        method = "disposable-local-fixture"
        cases = []
        for purpose in ("functional","security","regression"):
            name = folder/(purpose+".txt")
            name.write_text("Simulated fixture "+purpose)
            cases.append(dict(id=purpose,kind="automated",status="passed",purpose=purpose,
                              result="Fictional output",evidence=gp.artifact(root,name)))
        cases[0].update(criterion="keyboard",findingId=key,checkId="phone",fixture="sample-01",
                        method=method,expected="Tab to the control")
        fixture.save(folder/"tests.json",dict(sourceSha256=sha,cases=cases))
        draft = dict(testResults="done/tests.json",testEvidence=[c["evidence"]["path"] for c in cases],
                     sourceCheckpoint="done/source.json")
        change = {k:edit[k] for k in cycle.implementation_scope.FIELDS}
        change.update(cause="Wrong local font size",sourceSha256=sha)
        sample = deepcopy(app.sample)
        for k in ("pageId","checkId","captureId","inputs","imageSha256","auditContext"):
            sample.pop(k)
        sample["components"][-1]["styles"]["font-size"]="16px"
        pages = gp.audit_seed(root,style)["approvedPages"]
        guide, images = [], []
        for i,page in enumerate(pages):
            ctx = page["context"]
            image = folder/f"{i}.png"
            from PIL import Image
            with Image.open(root/page["proposed"]["path"]) as approved:
                Image.new("RGB",approved.size,(41,51,122+i)).save(image)
            receipt = gp.artifact(root,image)
            images.extend([receipt["path"],page["proposed"]["path"]])
            capture = dict(context=ctx,rasterScale=1,sourceSha256=sha,image=receipt,method=method,
                           stateOrigin="application-flow",sample=dict(viewport=ctx["viewport"],scroll=ctx["scroll"]))
            name = f"done/{i}.json"
            if ctx == app.ctx:
                capture.update(checkId="phone",captureId="after",sample=sample,
                               binding=dict(path="screen.css",line=1,anchor=".action",selector=fixture.ACTION))
                pair = dict(context=ctx,reference=page["proposed"]["path"],actual=receipt["path"],
                            selector=fixture.ACTION,measurement=name)
            fixture.save(root/name,capture)
            guide.append(dict(id=page["id"],measurement=name,accuracy=True,reason="dynamic-data",
                              differences="Fictional data",**{k:True for k in design_guide.CHECKS}))
        attempt = dict(draft,visualChanges=[change],measurements=[dict(checkId="phone",measurement=pair["measurement"])])
        old_proof = cases[0]["evidence"]
        cases[0]["evidence"] = gp.artifact(root,root/pair["measurement"])
        fixture.save(folder/"bad-tests.json",dict(sourceSha256=sha,cases=cases))
        fixture.save(folder/"bad.json",dict(attempt,testResults="done/bad-tests.json",
            testEvidence=[c["evidence"]["path"] for c in cases]))
        with self.assertRaisesRegex(ValueError,"Separate test results"):
            send("implementation-batch",draft="done/bad.json")
        cases[0]["evidence"] = old_proof
        fixture.save(folder/"empty.json",dict(attempt,measurements=[],visualChanges=[]))
        with self.assertRaisesRegex(ValueError,"changed stylesheet"):
            send("implementation-batch",draft="done/empty.json")
        fixture.save(folder/"batch.json",attempt)
        for _ in range(2):
            status = send("implementation-batch",draft="done/batch.json")["implementationBatch"]
            self.assertEqual(status["attempts"],1)
            report = guided.load(path)["implementationAttempts"][-1]["report"]
            self.assertEqual(status["next"],"prepare",(status,report["affectedRows"],
                [(r["rowId"],r["checkId"],r["decision"],r["status"],r["selector"]) for r in report["results"]]))
            self.assertIn("unknown",status["progress"])
        guided.steering(path,"pause","Pause")
        with self.assertRaises(ValueError):
            send("implementation-batch",draft="done/batch.json")
        guided.steering(path,"resume","Continue")
        old = (root/"screen.css").read_bytes()
        (root/"screen.css").write_text("changed")
        self.assertFalse(guided.status(path)["implementationBatch"]["reusableCaptures"])
        (root/"screen.css").write_bytes(old)
        with self.assertRaises(ValueError):
            send("operation-start",kind="edit",id="again",ids=[key],description="Edit completed work")
        matrix = {k:dict(status="not-applicable",reason="Single fictional state") for k in evidence.CONTROL_CHECKS}
        matrix["keyboard"]=dict(status="passed",caseId="functional")
        item = dict(id=key,status="verified",testResult="Simulated",testStatus="passed",visualEvidence=images,
                    testEvidence=draft["testEvidence"],comparison=pair,controlChecks={"phone":matrix})
        ledger = dict(sourceSha256=sha,findings=[item],visualChanges=[change],guideComparisons=guide)
        descriptor = dict(draft,folder="done",version="v1",environment="fictional",releaseScope="Only font size",
                          inspection="done/review/inspection.json",ledger="done/ledger.json",visualEvidence=images)
        fixture.save(folder/"ledger.json",dict(ledger,ownerAcceptance=dict(status="accepted",sourceSha256=sha,
                     by="fixture",at="now",scope="all",messageRef="early")))
        with self.assertRaisesRegex(ValueError,"owner acceptance"):
            gp.implementation_inputs(root,descriptor,style,approval,{})
        fixture.save(folder/"ledger.json",ledger)
        model, _ = gp.implementation_inputs(root,descriptor,style,approval,{})
        self.assertTrue(model["coverage"]["implementationVisual"]["ready"])
        cycle.examples(root,descriptor,style,approval,model,create=True)
        self.report(root,folder,model)
        send("finish",bundle=descriptor)
        with self.assertRaises(ValueError):
            cycle.handoff(path)
        self.assertIn("IMPLEMENTATION-VISUAL.html",guided.owner_message(path))
        with self.assertRaises(ValueError):
            send("correct",ids=[key],reply="I accept the Phase 3 result.",messageRef="local-review")
        revised = guided.load(path)
        request = dict(type="correct",atRevision=revised["revision"],ids=[key],
                       reply="Please adjust the Pay button on the invoice.",messageRef="adjust")
        guided.process(revised,request,root,path)
        guided.record(revised,request)
        cycle.check_edits(root,revised,[key])
        revised["correctionIds"] = []
        with self.assertRaises(ValueError):
            cycle.active_plan(root,revised)
        send("accept",reply="I accept the Phase 3 result.",messageRef="local-review")
        handoff = cycle.handoff(path)
        self.assertFalse(handoff["releaseAuthorized"])
        self.assertEqual(handoff["approvals"],state["approvals"])
        with self.assertRaises(ValueError):
            send("start-phase5")
        send("missed-issue",id="miss",row=edit["rowId"],cause="Missing state",scope="project",
             check="Check alternate state",evidence=gp.artifact(root,folder/"functional.txt"))
        with self.assertRaises(ValueError):
            cycle.handoff(path)
        self.assertIn("evidenceIssue",guided.status(path))
        send("recheck",reason="Add regression for alternate state")
        self.assertEqual(guided.load(path)["step"],"implement")
        self.assertEqual(guided.load(path)["previousReports"][0]["acceptance"],handoff["acceptance"])
        (folder/"IMPLEMENTATION-VISUAL.html").write_text("substituted")
        with self.assertRaises(ValueError):
            gp.verify_evidence(root,handoff["implementation"])

    def report(self,root,folder,model):
        from reportlab.pdfgen.canvas import Canvas
        fixture.save(folder/"implementation-inputs.json",model)
        stamp = evidence.report_identity(model)
        pdf = folder/"IMPLEMENTATION-REVIEW.pdf"
        canvas = Canvas(str(pdf))
        canvas.setFont("Helvetica",8)
        canvas.drawString(40,720,stamp)
        canvas.drawString(40,704,"Fictional fixture. All observations are simulated.")
        for i,line in enumerate(model["reportSummary"]):
            canvas.drawString(40,440-16*i,line)
        for caption in model["captions"]:
            for i,k in enumerate(("caption","source","selector","findingId")):
                canvas.drawString(40,690-15*i,caption[k])
            for i,(name,label) in enumerate((("reference","Approved reference"),("actual","Actual implementation"))):
                canvas.drawString(40+i*200,590,label)
                canvas.drawImage(str(root/caption[name]),40+i*200,470,192,96)
        canvas.save()
        release = [str(model[k]) for k in ("version","environment","releaseScope","sourceSha256")]
        (folder/"AI-RELEASE-PROMPT.md").write_text("\n".join([*release,stamp]),encoding="utf-8")
        gp.render_inspection(pdf,folder/"review")
        fixture.attest_for_fixture(folder/"review/inspection.json")
