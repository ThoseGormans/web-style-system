"""Synthetic inventory and immutable handoff regression. All approvals and rasters are fixtures."""
from copy import deepcopy
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import unittest

import stage1_test
from worksheet_evidence_test import fictional_png, validate_evidence
from guided_packages_test import approval, attest_for_fixture
import guided
import guided_packages as gp
import phase1_inventory as inventory
import stage1
from worksheet_io import file_hash, write_json


class Discovery(unittest.TestCase):
    def setUp(self):
        self.f = stage1_test.Stage1Tests()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.root, self.data = self.f.root, self.f.data
        self.ws = self.data["worksheet"]
        self.ws.update(captureProtocol="measured/1", reviewMode="guided")
        self.ws["topicGaps"].update({k:"Not applicable to synthetic actions." for k in stage1.GUIDED_TOPICS})
        self.css = self.data["sheets"][0]["provenance"]["cssSha256"]
        self.view = self.data["sheets"][0]["viewport"]
        for side in (self.data["sheets"][0], self.data["sheets"][0]["reference"]):
            side["provenance"].update(viewport=self.view, state="populated", rasterScale=1)
        source = self.root/"sample.txt"
        source.write_text("Synthetic routes, consumers and appearance measurements.")
        self.proof = dict(path=source.name, sha256=file_hash(source))
        self.plan = inventory.draft(self.data["project"]["name"], "discovery-1",
                                    self.ws["coverage"]["systems"], "full", None, "repository")
        self.plan.update(revision="synthetic revision", sourceFiles=1)
        for k in self.plan["topics"]:
            self.plan["topics"][k] = "Action example evaluated or outside the synthetic control family."
        for k in self.plan["inputs"]:
            self.plan["inputs"][k].update(status="absent", reason="No other inputs in this synthetic example.")
        self.add_surface("front", "/exhibit")

    def add_surface(self, key, route, component=".action"):
        self.plan["surfaces"].append(dict(id=key, consumer=key, system="public", page=route,
            component=component, role=["guest"], state=["populated"], fixture=["sample-01"],
            viewport=[self.view], theme=["day"], scroll=[dict(x=0,y=0)], basis="All fixture states"))
        for k in ("source", "router", "consumers"):
            entry = self.plan["inputs"][k]
            entry.update(status="checked", reason="Inspected synthetic route list", evidence=self.proof)
            entry["surfaces"].append(key)

    def bind(self, name="inventory.json", previous=()):
        path = self.root/name
        write_json(path, self.plan)
        self.ref = dict(path=name, sha256=file_hash(path))
        cov = inventory.scaffold(self.root, self.ref, previous)
        self.ws["coverage"] = self.cov = cov
        self.rows = cov["rows"]
        return self.rows

    def review(self, index, sheet="show-action"):
        row = self.rows[index]
        for k in ("reason", "approvalImpact", "sourceGap", "resume"):
            row.pop(k, None)
        row.update(source="sample.txt:1", sourceEvidence=self.proof, disposition="reviewed",
                   sheet=sheet, assessment="conforms", measurements={"font-size":"16px"})

    def observe(self, index):
        row = self.rows[index]
        cap = deepcopy(self.data["sheets"][0]["reference"])
        name = f"current-{index}"
        cap.update(id=name, page=row["page"], image=name+".png", viewport=row["viewport"], state=row["state"])
        size = row["viewport"]
        cap["provenance"].update({k:row[k] for k in ("page","state","scroll","role","fixture","viewport","theme")})
        cap["provenance"].update(components=[row["component"]], imageSha256=fictional_png(
            self.root/cap["image"], (index//256,index%256,42),size["width"],size["height"]))
        self.cov.setdefault("captures", []).append(cap)
        self.review(index, name)

    def result(self):
        return validate_evidence(self.data, self.root, self.css)

    def test_default_read_only_and_explicit_component_scope(self):
        self.assertEqual(self.f.start_worksheet("whole.json","--audit-only","--project-root",self.root).returncode,0)
        self.assertFalse((self.root/"AGENTS.md").exists())
        self.assertEqual(gp.read_json(self.root/"whole.discovery.json")["scope"], "full")
        self.assertNotEqual(self.f.start_worksheet("no.json","--scope","scoped").returncode,0)
        self.assertEqual(self.f.start_worksheet("one.json","--scope","scoped","--owner-scope","Only the menu").returncode,0)
        self.assertEqual(gp.read_json(self.root/"one.discovery.json")["ownerScope"], "Only the menu")

    def test_sample_is_not_the_denominator(self):
        self.plan["sourceFiles"] = 1367
        self.plan["inputs"]["history"].update(status="checked",evidence=self.proof)
        self.plan["historicalCounts"] = dict(views=368, states=1708)
        self.plan["history"] = [dict(id="retired",status="obsolete",reason="Removed in fixture",evidence=self.proof)]
        for n in range(1, 369):
            self.add_surface(str(n), "/example/"+str(n))
        for n,group in enumerate(self.plan["surfaces"]):
            group["state"] += [f"state-{j}" for j in range(4 if n < 233 else 3)]
            group["viewport"] += [dict(width=w,height=96) for w in (210,260)]
        self.bind()
        self.review(0)
        for i in range(1,42*3):
            self.observe(i)
        self.assertEqual(len(self.rows), 1709*3)
        stats = self.result()
        self.assertEqual((stats["reviewed"],stats["total"]),(126,5127))
        self.assertFalse(stats["inventoryComplete"])
        self.cov["rows"] = self.rows[:126]
        with self.assertRaisesRegex(ValueError,"5001 missing"):
            self.result()

    def test_missing_consumer_and_axis_mutation(self):
        self.add_surface("back","/detail")
        self.bind()
        self.review(0)
        missing = self.rows.pop()
        with self.assertRaisesRegex(ValueError,"1 missing"):
            self.result()
        self.rows.append(missing)
        for axis in ("consumer","role","page","state","viewport","theme","scroll"):
            old = missing[axis]
            missing[axis] = "wrong"
            with self.assertRaisesRegex(ValueError, "context differs"):
                self.result()
            missing[axis] = old

    def test_batch_revalidates_capture_on_resume(self):
        state = self.root/"checkpoint.json"
        guided.init(state,self.root,"Fixture owner")
        self.bind()
        original = self.data["sheets"]
        self.data["sheets"] = []
        self.f.save()
        guided.apply(state,dict(type="inventory",atRevision=0,receipt=self.ref))
        event = dict(type="inventory-batch",atRevision=1,receipt=gp.artifact(self.root,self.f.manifest))
        result = guided.apply(state,event)
        self.assertEqual(result["progress"]["uninspectedChecks"],1)
        self.assertEqual(result["progress"]["reviewedChecks"],0)
        self.data["sheets"] = original
        self.observe(0)
        self.data["sheets"] = []
        batch=self.root/"batch2.json"
        write_json(batch,self.data)
        result=guided.apply(state,dict(event,atRevision=2,receipt=gp.artifact(self.root,batch)))
        self.assertEqual(result["progress"]["reviewedChecks"],1)
        guided.steering(state,"pause","Pause")
        (self.root/"current-0.png").write_bytes(b"changed")
        result=guided.steering(state,"resume","Resume")
        self.assertIn("evidenceIssue",result)
        self.assertIsNone(result["progress"]["reviewedChecks"])

    def test_context_drift_and_exclusions_cannot_satisfy_phase_two(self):
        self.bind()
        row=dict(self.rows[0],phase1=dict(disposition="excluded"))
        check=dict(row,id="check",disposition="reviewed")
        audit=dict(run=dict(status="complete"),pages=[dict(route=row["page"],checks=[check])],
                   inventoryReconciliation=[dict(id=row["id"],checkIds=["check"])])
        with self.assertRaisesRegex(ValueError,"exclusions"):
            gp.reconcile_inventory(audit,[row])
        row["phase1"]["disposition"]="reviewed"
        check["consumer"]="unrelated"
        audit["inventoryReconciliation"][0]["reason"]="Other consumer"
        with self.assertRaisesRegex(ValueError,"changed context"):
            gp.reconcile_inventory(audit,[row])

    def test_exclusions_access_unknowns_and_history(self):
        self.add_surface("detail","/detail")
        self.plan["access"]="url-only"
        self.plan["unknowns"]=["Unknown admin total"]
        self.plan["history"]=[dict(id="old",status="unresolved",reason="Need router evidence")]
        self.bind()
        self.review(0)
        for status in ("blocked","deferred","uninspected"):
            self.rows[1].update(disposition=status)
            stats=self.result()
            self.assertEqual(stats["dispositions"][status],1)
            self.assertEqual(stats["reviewed"],1)
            self.assertFalse(stats["complete"])
        self.rows[1].update(disposition="excluded",ownerDecision="Owner message restricted scope")
        self.assertEqual(len(self.result()["inventory"]["unknownTotals"]),3)
        self.cov["claimSiteWide"]=True
        with self.assertRaisesRegex(ValueError,"Site-wide claim"):
            self.result()
        self.plan["history"][0]["status"]="obsolete"
        with self.assertRaisesRegex(ValueError,"receipt"):
            self.bind("unproven.json")

    def test_shared_render_requires_equivalence(self):
        self.add_surface("second", "/exhibit")
        self.bind()
        self.review(0)
        self.review(1)
        with self.assertRaisesRegex(ValueError,"equivalence"):
            self.result()
        self.rows[1]["equivalence"]="Both instances visible in this exact fixture and viewport."
        self.assertTrue(self.result()["inventoryComplete"])
        self.assertFalse(self.result()["siteWide"])

    def test_pause_resume_late_screen_and_changed_inventory(self):
        state=self.root/"checkpoint.json"
        guided.init(state,self.root,"Fixture owner")
        self.bind()
        def event():
            return guided.apply(state,dict(type="inventory",atRevision=guided.load(state)["revision"],receipt=self.ref))
        self.assertEqual(event()["progress"]["requiredChecks"],1)
        self.review(0)
        guided.steering(state,"pause","Pause")
        self.assertTrue(guided.status(state)["stopped"])
        self.assertEqual(guided.steering(state,"resume","Resume")["progress"]["requiredChecks"],1)
        self.add_surface("late","/detail")
        self.plan["version"]="next"
        self.bind("next.json", self.rows)
        self.assertEqual(event()["progress"]["requiredChecks"],2)
        self.assertEqual((self.result()["reviewed"],self.result()["total"]),(1,2))
        (self.root/"next.json").write_text("{}")
        self.assertIn("evidenceIssue",guided.status(state))

    def four_changes(self):
        for i in range(1,4):
            key=f"action{i}"
            self.add_surface(key, "/example/"+key, "."+key)
            rule=deepcopy(self.ws["rules"][0])
            rule.update(id=key,selector="."+key,name=key)
            self.ws["rules"].append(rule)
            sheet=deepcopy(self.data["sheets"][0])
            sheet.update(id=key,page="/example/"+key,title=key)
            for j,side in enumerate((sheet,sheet["reference"])):
                side["image"]=f"{key}-{j}.png"
                side["callouts"][0].update(ruleId=key,selector="."+key)
                side["provenance"].update(page=sheet["page"],components=["."+key],
                     imageSha256=fictional_png(self.root/side["image"],(110,i,j)))
            self.data["sheets"].append(sheet)
        self.css=sha256(stage1.build_stylesheet(self.data).encode()).hexdigest()
        for sheet in self.data["sheets"]:
            sheet["provenance"]["cssSha256"]=self.css
        self.add_surface("other","/other")
        old=self.root/"prior.json"
        write_json(old,dict(id="baseline",status="approved",project=self.plan["project"],version="earlier",
                scope="Last consumer only",decision="Retain reading size",at="2026-01-01",
                expected={"font-size":"16px"},exceptions=["Special label on detail"]))
        self.plan["inputs"]["standards"].update(status="checked",evidence=self.proof)
        self.plan["priorRules"]=[dict(path=old.name,sha256=file_hash(old),
                                      conditions=[list(inventory.conditions(self.plan)[0])[-1]])]
        self.bind()
        for i,sheet in enumerate(self.data["sheets"]):
            self.review(i,sheet["id"])
            self.rows[i]["assessment"]="proposed"

    def test_complete_fewer_changes_than_covered_conditions(self):
        self.four_changes()
        self.assertFalse(self.result()["inventoryComplete"])
        self.observe(4)
        stats=self.result()
        self.assertEqual((stats["total"],stats["matchedPairs"]),(5,4))
        self.assertTrue(stats["inventoryComplete"])
        self.assertFalse(stats["siteWide"])
        del self.rows[0]["sourceEvidence"]
        self.assertFalse(self.result()["inventoryComplete"])

    def test_legacy_even_with_complete_rows_lacks_inventory_proof(self):
        self.ws["coverage"]["rows"].pop()
        self.assertFalse(self.result()["inventoryComplete"])
        self.ws["coverage"]["claimSiteWide"]=True
        with self.assertRaisesRegex(ValueError,"Site-wide claim"):
            self.result()

    @unittest.skipUnless(stage1_test.PDF_BUILD and stage1_test.PDF_RASTER, "Requires PDF tools")
    def test_inspected_sample_cannot_override_larger_checkpoint(self):
        self.four_changes()
        # Deliberately internally consistent subset, four illustrations, 42 states x three widths.
        self.plan["sourceFiles"]=1367
        for n in range(5,42):
            self.add_surface(str(n), f"/sample/{n}")
        for group in self.plan["surfaces"]:
            group["viewport"] += [dict(width=w,height=96) for w in (204,224)]
        self.bind("sample.json")
        for i in range(126):
            if i in (0,3,6,9):
                self.review(i,self.data["sheets"][i//3]["id"])
            else:
                self.observe(i)
        self.f.save()
        with redirect_stdout(StringIO()):
            stage1.build(self.f.manifest,self.f.packs)
            stage1.render_pages(self.f.manifest,self.f.packs,self.f.images)
        attest_for_fixture(self.f.inspection)
        desc=dict(manifest="worksheet.json",folder=self.f.pack.relative_to(self.root).as_posix(),
                  inspection="images/inspection.json")
        bundle=gp.inspect_bundle(self.root,1,desc)
        self.assertEqual(bundle["coverage"]["reviewed"],126)
        self.assertEqual(len(bundle["items"]),4)
        self.assertGreater(bundle["pageCount"],0)
        self.plan["historicalCounts"]=dict(views=368,states=1708)
        self.plan["inputs"]["history"].update(status="checked",evidence=self.proof)
        for n in range(42,369):
            self.add_surface(str(n),f"/current/{n}")
            self.plan["surfaces"][-1]["viewport"] += [dict(width=w,height=96) for w in (204,224)]
        for n,group in enumerate(self.plan["surfaces"]):
            group["state"] += [f"state-{j}" for j in range(4 if n < 233 else 3)]
        self.plan["version"]="current"
        self.bind("reconciled.json")
        state=self.root/"checkpoint.json"
        guided.init(state,self.root,self.ws["owner"])
        result=guided.apply(state,dict(type="inventory",atRevision=0,receipt=self.ref))
        self.assertEqual(result["progress"]["requiredChecks"],5127)
        with self.assertRaisesRegex(ValueError,"independent inventory"):
            guided.apply(state,dict(type="present",atRevision=1,bundle=desc,items=[]))
        self.assertFalse(guided.load(state)["approvals"])

    @unittest.skipUnless(stage1_test.PDF_BUILD and stage1_test.PDF_RASTER, "Requires PDF tools")
    def test_pdf_and_seed(self):
        self.four_changes()
        self.observe(4)
        self.f.save()
        with redirect_stdout(StringIO()):
            stage1.build(self.f.manifest,self.f.packs)
            stage1.render_pages(self.f.manifest,self.f.packs,self.f.images)
        attest_for_fixture(self.f.inspection)
        desc=dict(manifest="worksheet.json",folder=self.f.pack.relative_to(self.root).as_posix(),
                  inspection="images/inspection.json")
        bundle=gp.inspect_bundle(self.root,1,desc)
        selected=approval(bundle,["action"])
        selected["conditions"]={"action":[self.rows[0]["id"]]}
        seed=gp.audit_seed(self.root,selected)
        self.assertEqual(len(seed["inventory"]),5)
        self.assertTrue(all(r["disposition"]=="not-inspected" for r in seed["inventory"]))
        self.assertFalse(seed["phase1"]["editAuthorized"])
        rules=seed["style"]["rules"]
        self.assertEqual([r["id"] for r in rules],["action","baseline"])
        self.assertEqual(rules[0]["conditions"],[self.rows[0]["id"]])
        self.assertEqual(rules[1]["exceptions"],["Special label on detail"])
        self.assertEqual(rules[1]["conditions"],[self.rows[-1]["id"]])
        (self.root/"prior.json").write_text("{}")
        with self.assertRaises(ValueError):
            gp.audit_seed(self.root,selected)
