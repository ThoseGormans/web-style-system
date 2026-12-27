"""Disposable fictional review artifacts. No network, real site or deployment."""

from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

import stage1_test as standard
from worksheet_evidence_test import SCRIPTS
import guided_packages as gp
import guided
import implementation_evidence as impl_evidence
import stage1
from worksheet_rules import GUIDED_TOPICS


def approval(bundle, ids):
    scope = "Fictional exhibit only"
    return dict(bundle=bundle, ids=ids, scope=scope, by="Fictional owner", at="2026-01-01T12:00:00Z",
                decisionScopes={key: scope for key in ids}, selection=gp.bind_selection(bundle, ids, scope))


def attest_for_fixture(p):
    report = gp.read_json(p)
    report["reviewer"] = "Fixture reviewer (simulated in test)"
    for row in report["pages"]:
        row["checks"] = {name: "pass" for name in stage1.CHECKS}
    p.write_text(json.dumps(report), encoding="utf-8")


class PlanTests(unittest.TestCase):
    def test_shared_finding_needs_each_selected_consumer(self):
        first = {"checkId":"guest"}
        second = {"checkId":"member"}
        with self.assertRaisesRegex(ValueError, "Every selected"):
            gp.comparison_rows({"comparison":first}, ["guest","member"])
        with self.assertRaisesRegex(ValueError, "another check"):
            gp.comparison_rows({"comparison":second}, ["guest"])
        self.assertEqual(gp.comparison_rows({"comparisons":[first,second]}, ["guest","member"]), [first,second])

    def test_subset_of_individually_accepted_fixes_and_deferred_exclusion(self):
        items = {key: {"id": key} for key in ("f1", "f2", "f3")}
        bundle = dict(phase=2, items=items, fixes={k: {"id": k} for k in ("f1", "f2")})
        self.assertEqual(set(gp.bind_selection(bundle, ["f2"], "One page")), {"f2"})
        with self.assertRaisesRegex(ValueError, "outside"):
            gp.bind_selection(bundle, ["f3"], "Any")
        with self.assertRaisesRegex(ValueError, "Missing frozen approval"):
            gp.audit_seed(Path("."), None)


@unittest.skipUnless(standard.PDF_BUILD and standard.PDF_RASTER and shutil.which("node"),
                     "Requires local PDF tools and Node.js to bind real generated example packages")
class PackageTests(unittest.TestCase):
    def setUp(self):
        fixture = standard.Stage1Tests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.root = fixture.root
        ws = fixture.data["worksheet"]
        ws["reviewMode"] = "guided"
        ws["captureProtocol"] = "measured/1"
        for sheet in fixture.data["sheets"]:
            for side in (sheet, sheet["reference"]):
                side["provenance"].update(viewport=deepcopy(side["viewport"]), state=side["state"], rasterScale=1)
        ws["topicGaps"].update({key: "Outside the fictional control fixture." for key in GUIDED_TOPICS})
        fixture.save()
        with redirect_stdout(StringIO()):
            stage1.build(fixture.manifest, fixture.packs)
            stage1.render_pages(fixture.manifest, fixture.packs, fixture.images)
        self.style_desc = dict(manifest="worksheet.json", folder=fixture.pack.relative_to(self.root).as_posix(),
                               inspection="images/inspection.json")
        attest_for_fixture(fixture.inspection)
        self.style = approval(gp.inspect_bundle(self.root, 1, self.style_desc), ["action"])

    def test_digests_and_uninspected_seed(self):
        seed = gp.audit_seed(self.root, self.style)
        self.assertEqual(seed["style"]["rules"][0]["expected"], {"font-size": "16px"})
        self.assertEqual([(r["id"], r["disposition"]) for r in seed["inventory"]],
                         [("front/action", "not-inspected"), ("pending", "not-inspected")])
        self.assertTrue(all("sheet" not in row for row in seed["inventory"]))
        narrower = deepcopy(self.style)
        narrower["scope"] = "Only labels on the exhibit"
        limits = gp.audit_seed(self.root, narrower)["style"]["rules"][0]["scope"]
        self.assertEqual(limits, {"individual":"Fictional exhibit only", "final":"Only labels on the exhibit",
                                  "appliesWithin":"intersection"})
        with self.assertRaisesRegex(ValueError, "recorded approval"):
            gp.audit_seed(self.root, {**self.style, "by": ""})
        modified = deepcopy(self.style)
        modified["bundle"]["tokens"][0]["value"] = "23px"
        with self.assertRaisesRegex(ValueError, "decision register"):
            gp.audit_seed(self.root, modified)
        css = self.root / self.style["bundle"]["artifacts"]["css"]["path"]
        css.write_text("/* changed after inspection */", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Frozen css"):
            gp.audit_seed(self.root, self.style)

    def test_verify_after_edit_checks_held_style_approval_without_advancing(self):
        import guided
        checkpoint = self.root / "guided.json"
        state = guided.init(checkpoint, self.root, "Fictional owner")
        def check(*args, project=self.root):
            return subprocess.run([sys.executable, "-B", str(Path(gp.__file__)), "verify-standard",
                                   str(project), *map(str, args)], capture_output=True, text=True)

        self.assertNotEqual(check("--checkpoint", checkpoint).returncode, 0)
        state.update(step="held", approvals={"1": {**self.style, "advance": False}})
        guided.store(checkpoint, state)
        before = checkpoint.read_bytes()
        result = check("--checkpoint", checkpoint)
        self.assertEqual(result.returncode, 0, result.stderr)
        packet = json.loads(result.stdout)
        self.assertEqual(set(packet), {"style", "references"})
        self.assertEqual([rule["id"] for rule in packet["style"]["rules"]], self.style["ids"])
        self.assertEqual(packet["style"]["approval"]["scope"], self.style["scope"])
        self.assertEqual(checkpoint.read_bytes(), before)

        exported = self.root / "approved.json"
        gp.write_json(exported, state["approvals"]["1"])
        self.assertEqual(json.loads(check("--approval", exported).stdout), packet)
        self.assertIn("different project", check("--checkpoint", checkpoint, project=self.root.parent).stderr)
        guided.steering(checkpoint, "stop", "Stop")
        self.assertIn("stopped", check("--checkpoint", checkpoint).stderr)
        css = self.root / packet["style"]["path"]
        css.write_text("/* a different version */", encoding="utf-8")
        self.assertIn("Frozen css changed", check("--approval", exported).stderr)

    def audit_pack(self, state=None, *, pending=False):
        seed = gp.audit_seed(self.root, self.style)
        folder = self.root / "audit-v2"
        folder.mkdir()
        shutil.copy(self.root / "current.png", folder / "actual.png")
        shutil.copy(self.root / "proposed.png", folder / "reference.png")
        cap = dict(path="actual.png", note="Fictional simulated control measurement")
        pair = dict(reference="reference.png", current="actual.png", measurement="observed.json",
                    context=seed["references"]["action"][0]["context"])
        cap["capture"] = dict(context=deepcopy(pair["context"]),imageSha256=gp.file_hash(folder/"actual.png"),rasterScale=1)
        gp.write_json(folder/"observed.json",dict(viewport=pair["context"]["viewport"],scroll=pair["context"]["scroll"],
                      imageSha256=cap["capture"]["imageSha256"],components=[
                          dict(selector=".action",bounds=dict(x=12,y=18,width=128,height=36),styles={"font-size":"12px"})]))
        check = dict(id="c1", role="guest", state="populated", viewport={"width":192,"height":96},
                     disposition="reviewed", coverage={g: dict(status="complete", inspected=1, discovered=1)
                                                     for g in ("text", "controls", "scroll")},
                     evidence=[cap], findingIds=["f1"])
        audit = dict(schemaVersion="page-audit/1.0", project=dict(name="Fictional exhibit",url="http://localhost"),
                     run=dict(id="audit-v2",title="Fictional audit",createdAt=self.style["at"],
                              kind="audit-results",status="complete-with-gaps"), style=seed["style"],
                     scope=dict(coverage="all-discovered-pages",allowedOrigins=["http://localhost"],roles=["guest"],
                                viewports=[check["viewport"]],discoveryComplete=False,
                                discoverySources=[dict(kind="routes",status="reviewed",detail="Fixture only")]),
                     pages=[dict(id="p1",name="Fictional exhibit",route="/exhibit",pageType="fixture",
                                 roles=["guest"],expectedStates=["populated"],discoveryEvidence="Fictional fixture",
                                 disposition="reviewed-findings",checks=[check])],
                     inventoryReconciliation=[{"id":"front/action","checkIds":["c1"]},
                                              {"id":"pending","checkIds":[],"reason":"Focus not yet inspected"}],
                     findings=[dict(id="f1",object="Action label",selector=".action",ruleId="action",kind="typography",
                                    classification="confirmed",priority="low",pageIds=["p1"],checkIds=["c1"],
                                    current=dict(summary="Small label",provenance="rendered",styles={"font-size":"12px"}),
                                    expected=dict(summary="Use reading size",styles={"font-size":"16px"}),
                                    recommendation="Apply the accepted label size",recommendationStatus="accepted",
                                    recommendationDecision=seed["style"]["approval"], comparison=pair,
                                    evidence=[cap, dict(path="reference.png",note="Fictional approved reference"),
                                              dict(path="observed.json",note="Simulated read-only DOM sample")])])
        if pending:
            audit["findings"][0].pop("recommendationDecision")
            audit["findings"][0]["recommendationStatus"] = "pending"
        if state is not None:
            decision = dict(id="label", members=["f1"], name="Label", scope=self.style["scope"], terms="16 px",
                            dependsOn=[], expected={"f1":audit["findings"][0]}, choice="approved")
            state.update(phase=2, approvals={"1":self.style}, decisions={"label":decision}, step="final",
                         initial=dict(version="audit-v1", descriptor={"folder":"audit-v1"}, itemIds=["f1"]))
            guided.record(state, dict(type="choose", id="label", choice="approve", reply="Yes", messageRef="one"))
            audit["decisionHistory"] = guided.decision_export(state)
        path = folder / "page-audit.json"
        def save():
            path.write_text(json.dumps(audit), encoding="utf-8")
        save()
        gp.validate_audit(self.root, path, seed)
        for obj, key, bad, error in [(audit["findings"][0]["expected"], "styles", {"font-size":"17px"}, "outside"),
                                     (pair, "context", {**pair["context"], "role":"other"}, "capture conditions"),
                                     (audit, "inventoryReconciliation", [], "every inherited")]:
            original = obj[key]
            obj[key] = bad
            save()
            with self.assertRaisesRegex(ValueError, error):
                gp.validate_audit(self.root, path, seed)
            obj[key] = original
        save()
        commands = [["node", str(SCRIPTS/"page-audit.mjs"), "render", str(path), "--out", str(folder)],
                    [sys.executable, str(SCRIPTS/"render-page-audit-pdf.py"), str(path), "--out", str(folder/"PAGE-AUDIT.pdf")]]
        for cmd in commands:
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        gp.render_inspection(folder/"PAGE-AUDIT.pdf", folder/"review")
        attest_for_fixture(folder/"review"/"inspection.json")
        if pending:
            return dict(folder="audit-v2", version="audit-v2", inspection="audit-v2/review/inspection.json")
        plan = dict(version="audit-v2",fixes=[dict(id="f1", scope="Fictional exhibit",verification="Compare the label",
                                                   correction=audit["findings"][0]["recommendation"])])
        gp.write_json(folder/"plan.json", plan)
        desc = dict(folder="audit-v2",version="audit-v2",plan="audit-v2/plan.json",inspection="audit-v2/review/inspection.json")
        audit_approval = approval(gp.inspect_bundle(self.root, 2, desc, self.style), ["f1"])
        counts = audit_approval["bundle"]["coverage"]
        self.assertEqual((counts["reviewedChecks"], counts["expectedChecks"], counts["blockedChecks"]), (1,1,0))
        self.assertEqual(list(gp.implementation_seed(self.root,audit_approval)["fixes"]), ["f1"])
        return audit_approval, desc, audit, pair, save

    def test_resume_and_approve_archived_audit_without_regenerating_its_companions(self):
        path = self.root / "review.json"
        state = guided.init(path, self.root, self.style["by"])
        frozen, desc, _, _, _ = self.audit_pack(state)
        earlier = deepcopy(frozen["bundle"])
        for name in ("blockedChecks", "excludedChecks", "uninspectedChecks", "partialChecks", "openDecisions"):
            earlier["coverage"].pop(name)
        # Simulate the exact companion bytes and hashes sealed by an earlier renderer.
        for name in ("handoff", "markdown", "html"):
            file = self.root / earlier["artifacts"][name]["path"]
            file.write_bytes(file.read_bytes() + b"\n")
            if name == "handoff":
                shutil.copyfile(file, file.with_name("CODEX-HANDOFF.md"))
            earlier["artifacts"][name] = gp.artifact(self.root, file)
        state["final"] = earlier
        guided.record(state, dict(type="final", bundle=desc))
        guided.store(path, state)
        event = dict(type="approve", ids=["f1"], scope=self.style["scope"], advance=True, reply="Yes", messageRef="two")
        with self.assertRaisesRegex(ValueError, "Stale audit companion"):
            gp.inspect_bundle(self.root, 2, desc, self.style)
        # A recorded receipt cannot excuse changes to a single file or material field.
        for key in ("markdown", "html", "handoff", "audit", "pdf", "plan", "inspection", "evidence:audit-v2/actual.png"):
            file = self.root / earlier["artifacts"][key]["path"]
            original = file.read_bytes()
            file.write_bytes(original + b" ")
            with self.subTest(key=key), self.assertRaises(ValueError):
                guided.apply(path, dict(event, atRevision=state["revision"]))
            file.write_bytes(original)
        for field, value in (("version","changed"), ("decisionHistory",[]), ("fixes",{}),
                             ("coverage",dict(earlier["coverage"], reviewedChecks=0))):
            altered = dict(state, final=dict(earlier, **{field:value}))
            guided.store(path, altered)
            with self.subTest(field=field):
                self.assertNotIn("question", guided.status(path))
            with self.subTest(field=field), self.assertRaises(ValueError):
                guided.apply(path, dict(event, atRevision=state["revision"]))
        changed_decision = deepcopy(state)
        changed_decision["decisions"]["label"]["scope"] = "Different scope"
        guided.store(path, changed_decision)
        self.assertNotIn("question", guided.status(path))
        with self.assertRaises(ValueError):
            guided.apply(path, dict(event, atRevision=state["revision"]))
        review = dict(state, initial=earlier, final=None, step="review", current="label")
        guided.store(path, review)
        self.assertEqual(guided.status(path)["progress"]["blockedChecks"], 0)
        self.assertEqual(guided.inspect(self.root, review, desc), earlier)
        guided.store(path, state)
        guided.steering(path, "stop", "Stop")
        resumed = guided.steering(path, "resume", "Resume")
        self.assertIn("question", resumed)
        verified = guided.apply(path, dict(event, atRevision=resumed["revision"]))
        self.assertEqual(verified["phase"], 3)
        self.assertEqual(guided.load(path)["approvals"]["2"]["bundle"], earlier)
        self.assertEqual(verified["progress"]["blockedChecks"], 0)

    def test_audit_and_implementation_from_real_style_pack(self):
        audit_approval, desc, audit, pair, save = self.audit_pack()
        impl = self.root/"implemented"
        impl.mkdir()
        from reportlab.pdfgen.canvas import Canvas
        pdf = impl / "IMPLEMENTATION-REVIEW.pdf"
        component = self.root / "fixture.css"
        component.write_text(".current-action {font-size: 16px;}", encoding="utf-8")
        source = impl_evidence.source_checkpoint(self.root, ["fixture.css"])
        gp.write_json(impl/"source.json", source)
        results = {"sourceSha256":source["sha256"], "cases":[]}
        gp.write_json(impl/"tests.json", results)
        ledger_data = {"sourceSha256":source["sha256"], "findings":[{"id":"f1","status":"blocked","reason":"Fixture not checked."}]}
        ledger_data["qaBlockers"] = ["Required mobile check is missing"]
        gp.write_json(impl/"ledger.json", ledger_data)
        desc3 = dict(folder="implemented",version="v3",inspection="implemented/review/inspection.json",
                     ledger="implemented/ledger.json", environment="fictional test",releaseScope="one label",
                     sourceCheckpoint="implemented/source.json", testResults="implemented/tests.json",
                     testEvidence=["implemented/ledger.json"],visualEvidence=["implemented/ledger.json"])
        def report():
            model, _ = gp.implementation_inputs(self.root, desc3, self.style, audit_approval, {})
            (impl/"implementation-inputs.json").write_text(json.dumps(model), encoding="utf-8")
            stamp = impl_evidence.report_identity(model)
            canvas = Canvas(str(pdf))
            canvas.setFont("Helvetica", 9)
            canvas.drawString(40, 720, stamp)
            canvas.drawString(40, 704, "Fictional fixture. All observations are simulated.")
            for i,line in enumerate(model["reportSummary"]):
                canvas.drawString(40,440-16*i,line)
            for caption in model["captions"]:
                for i, k in enumerate(("caption","source","selector","findingId")):
                    canvas.drawString(40, 690 - 15 * i, caption[k])
                for i,(name,label) in enumerate((("reference","Approved reference"),("actual","Actual implementation"))):
                    canvas.drawString(40+i*200, 590, label)
                    canvas.drawImage(str(self.root/caption[name]),40+i*200,470,192,96)
            canvas.save()
            release = [str(model[k]) for k in ("version","environment","releaseScope","sourceSha256")]
            (impl/"AI-RELEASE-PROMPT.md").write_text("\n".join([*release, stamp]), encoding="utf-8")
            gp.render_inspection(pdf, self.root/desc3["inspection"].rsplit("/",1)[0])
            attest_for_fixture(self.root/desc3["inspection"])
        report()
        result = gp.inspect_bundle(self.root, 3, desc3, self.style, audit_approval)
        self.assertEqual(result["coverage"]["verified"], 0)
        self.assertEqual(result["qaBlockers"], ["Required mobile check is missing"])
        self.assertEqual(result["coverage"]["tests"]["passed"], 0)
        ledger_data.pop("qaBlockers")
        self.assertEqual(result["coverage"]["reportPdfPages"], dict(inspected=1,total=1))
        model = gp.read_json(impl/"implementation-inputs.json")
        without_counts = impl/"without-counts.pdf"
        canvas = Canvas(str(without_counts))
        canvas.setFont("Helvetica", 8)
        canvas.drawString(30,700,"Fictional review. " + impl_evidence.report_identity(model))
        canvas.save()
        with self.assertRaisesRegex(ValueError,"owner-facing PDF count"):
            impl_evidence.validate_report(self.root,model,without_counts,impl/"AI-RELEASE-PROMPT.md",{})
        ledger = impl/"ledger.json"
        verified = dict(id="f1",status="verified",testStatus="passed",testResult="Fictional fixture checks passed",
                        testEvidence=["implemented/result.txt"],visualEvidence=["reference.png","actual.png"])
        (impl/"result.txt").write_text("Fictional test output", encoding="utf-8")
        shutil.copy(self.root/"proposed.png", self.root/"reference.png")
        shutil.copy(self.root/"proposed.png", self.root/"actual.png")
        desc3.update(testEvidence=verified["testEvidence"],visualEvidence=verified["visualEvidence"])
        ledger_data["findings"] = [verified]
        log = gp.artifact(self.root, impl/"result.txt")
        tests = results["cases"]
        tests.append(dict(id="click",kind="automated",status="passed",result="One fictional click",
                          expected="One saved entry",fixture="sample-01",method="disposable-local-fixture",
                          evidence=log,criterion="enabled", findingId="f1",checkId="c1",
                          appearance={"ruleId":"action","selector":".current-action","styles":{"font-size":"16px"}}))
        matrix = {name:dict(status="not-applicable",reason="Single fictional state") for name in impl_evidence.CONTROL_CHECKS}
        matrix["enabled"] = {"status":"passed","caseId":"click"}
        verified["controlChecks"] = {"c1": matrix}
        (impl/"tests.json").write_text(json.dumps(results),encoding="utf-8")
        verified["comparison"] = dict(reference="reference.png",actual="actual.png",context=pair["context"],
                                      selector=".current-action",historicalSelector=".action",measurement="implemented/capture.json")
        context = pair["context"]
        capture = dict(context=context, rasterScale=1, sourceSha256=source["sha256"],image=gp.artifact(self.root,self.root/"actual.png"),
                       method="disposable-local-fixture", stateOrigin="application-flow",
                       binding=dict(path="fixture.css",line=1,anchor=".current-action",selector=".current-action"),
                       sample=dict(viewport=context["viewport"],scroll=context["scroll"],pixelRatio=2,components=[
                           dict(tag="button",selector=".current-action",bounds=dict(x=12,y=18,width=128,height=36),styles={"font-size":"16px"})]))
        gp.write_json(impl/"capture.json", capture)
        ledger.write_text(json.dumps(ledger_data), encoding="utf-8")
        desc3["inspection"] = "implemented/final-review/inspection.json"
        report()
        final = gp.inspect_bundle(self.root, 3, desc3, self.style, audit_approval)
        gp.verify_evidence(self.root, final)
        self.assertEqual(final["coverage"]["tests"]["passed"], 1)
        self.assertEqual(final["qaBlockers"], [])
        self.assertEqual(final["coverage"]["correctionGroups"], dict(implemented=1,partial=0,approved=1))
        self.assertEqual(final["coverage"]["automatedTests"], dict(passed=1,recorded=1))
        self.assertEqual(final["coverage"]["states"], dict(verified=1,selected=1))
        self.assertEqual(final["coverage"]["ownerAcceptance"], {"status":"pending"})
        self.assertEqual(final["coverage"]["evidenceMode"], "fictional")
        self.assertEqual(final["pdfComparisons"][0]["method"], "matched embedded pair")
        for name, data in (("p1",self.style), ("p2",audit_approval), ("descriptor",desc3)):
            gp.write_json(self.root/(name+".json"),data)
        args = [str(self.root),str(self.root/"descriptor.json"),"--style-approval",str(self.root/"p1.json"),
                "--fix-approval",str(self.root/"p2.json")]
        new_input = self.root/"standalone-inputs.json"
        for command, options in (("prepare-standalone", [*args,"--out",str(new_input)]),("verify-standalone",args)):
            result = subprocess.run([sys.executable,"-B",str(SCRIPTS/"implementation_evidence.py"),command,*options],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(gp.read_json(new_input), gp.read_json(impl/"implementation-inputs.json"))
        # Exercise the real checkpoint, measured pair, PDF inspection and missing security evidence.
        path = self.root/"review-state.json"
        from guided_test import historical_checkpoint
        state = historical_checkpoint(path,self.root,self.style["by"])
        state.update(phase=3,step="implement",approvals={"1":self.style,"2":audit_approval})
        guided.store(path,state)
        def event(kind, **values):
            return guided.apply(path,dict(type=kind,atRevision=guided.load(path)["revision"],**values))
        missing = event("finish",bundle=desc3)
        self.assertFalse(missing["qa"]["eligible"])
        self.assertIn("Security",guided.owner_message(path))
        event("recheck",reason="Finish the missing security and regression checks")
        earlier = impl,pdf,desc3
        impl = self.root/"checked"
        impl.mkdir()
        pdf = impl/"IMPLEMENTATION-REVIEW.pdf"
        desc3 = dict(desc3,folder="checked",version="v4",inspection="checked/review/inspection.json",
                     testResults="checked/tests.json",testEvidence=list(desc3["testEvidence"]))
        for purpose in ("security","regression"):
            proof = impl/(purpose+".txt")
            proof.write_text("Simulated test output for "+purpose)
            receipt = gp.artifact(self.root,proof)
            desc3["testEvidence"].append(receipt["path"])
            tests.append(dict(id=purpose,kind="automated",purpose=purpose,status="passed",
                              result="Fictional test case",evidence=receipt))
        gp.write_json(impl/"tests.json",results)
        report()
        # The same real inspected report must lead to different handoffs by workflow.
        migrated = self.root/"v12-review.json"
        guided.migrate(path, migrated)
        def record_v12(kind, **values):
            return guided.apply(migrated, dict(type=kind, atRevision=guided.load(migrated)["revision"], **values))
        record_v12("finish", bundle=desc3)
        local = guided.owner_message(migrated).split("~~~")[1].strip()
        held = record_v12("accept", reply=local, messageRef="approved-locally")
        self.assertEqual((held["phase"], held["step"]), (4, "cross-validation"))
        self.assertFalse(held["qa"]["eligible"])
        self.assertEqual(guided.load(migrated)["approvals"], state["approvals"])
        with self.assertRaises(ValueError):
            record_v12("release-report",path="checked/IMPLEMENTATION-REVIEW.pdf",outcome="simulated")
        ready = event("finish",bundle=desc3)
        self.assertEqual(ready["step"],"implementation-review")
        self.assertFalse(ready["qa"]["eligible"])
        message = guided.owner_message(path)
        self.assertIn("Action label",message)
        self.assertIn("reference.png",message)
        self.assertIn("actual.png",message)
        self.assertIn("sample data",message)
        self.assertNotIn("fixture.css",message)
        self.assertNotIn(".pdf",message)
        self.assertFalse(guided.owner_message(path))
        proof.write_text("Edited test output")
        self.assertIn("evidenceIssue",guided.status(path))
        with self.assertRaises(ValueError):
            event("accept",reply="Yes",messageRef="stale")
        proof.write_text("Simulated test output for regression")
        accepted = event("accept",reply=message.split("~~~")[1].strip(),messageRef="approved-local")
        self.assertFalse(accepted["qa"]["eligible"], "A simulated result cannot authorize real delivery.")
        self.assertIn("Phase 4",accepted["continuation"]["ownerReply"])
        self.assertEqual(guided.load(path)["approvals"],state["approvals"])
        def owner_cli():
            return subprocess.run([sys.executable, "-B", str(SCRIPTS/"guided.py"), "owner", str(path)],
                                  capture_output=True, check=True).stdout.decode("utf-8").strip()
        invitation = owner_cli()
        self.assertIn("preparation only",invitation)
        with self.assertRaises(ValueError):
            event("release-report",path="checked/IMPLEMENTATION-REVIEW.pdf",outcome="delivered",
                  reply=invitation.split("~~~")[1].strip(),messageRef="preparation")
        simulation = self.root/"simulated.pdf"
        report_pdf = Canvas(str(simulation))
        report_pdf.drawString(36,756,"Fictional demonstration - Simulated - not deployed")
        report_pdf.save()
        event("release-report",path=simulation.name,outcome="simulated")
        body = owner_cli()
        self.assertIn("practice run", body)
        self.assertNotIn("~~~", body)
        self.assertIn("One-page overview", body)
        self.assertIn("Detailed report", body)
        self.assertIn("Design dashboard", body)
        self.assertNotIn("simulated.pdf", body)
        self.assertNotIn("✅", body)
        self.assertEqual(owner_cli(), "")
        self.assertEqual(guided.load(path)["approvals"],state["approvals"])
        impl,pdf,desc3 = earlier
        original = pdf.read_bytes()
        pdf.write_bytes(original + b"\n% fictional post-inspection edit\n")
        with self.assertRaisesRegex(ValueError, "different PDF"):
            gp.inspect_bundle(self.root, 3, desc3, self.style, audit_approval)
        pdf.write_bytes(original)
        component.write_text(".current-action {font-size: 17px;}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Source checkpoint changed"):
            gp.verify_evidence(self.root, final)
        with self.assertRaisesRegex(ValueError, "Source checkpoint changed"):
            gp.inspect_bundle(self.root, 3, desc3, self.style, audit_approval)
        audit["findings"][0]["recommendationStatus"] = "deferred"
        save()
        with self.assertRaisesRegex(ValueError, "unaccepted"):
            gp.inspect_bundle(self.root, 2, desc, self.style)
        with self.assertRaisesRegex(ValueError, "Frozen audit"):
            gp.implementation_seed(self.root,audit_approval)


if __name__ == "__main__":
    unittest.main()
