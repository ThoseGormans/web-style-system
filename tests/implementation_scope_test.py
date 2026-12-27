"""Private, synthetic frozen audit and local stylesheet. No application edits."""
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from worksheet_evidence_test import SCRIPTS
import correction_engine
import guided
import guided_packages
import implementation_cycle
import implementation_evidence as evidence
import implementation_scope as scope
import object_audit
import object_capture_test
import verify_capture
import verify_capture_test
import verify_governance
import verify_state
import visual_audit
from worksheet_io import file_hash

CSS = ":root { --ordinary:16px } .action { width:128px; font-size:14px }"
AFTER = CSS.replace("14px", "var(--ordinary)")


class ImplementationScope(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder = self.root/"review"
        self.folder.mkdir()
        self.before = self.folder/"screen.css"
        self.before.write_text(CSS)
        self.after = self.root/"screen.css"
        self.after.write_text(AFTER)
        self.input = dict(path="screen.css", sha256=file_hash(self.before))
        self.check = dict(dom=True, status="measured", inputs=[self.input], gaps=[], image="before.png",
                          sample="phone.json", context=dict(page="/home", viewId="drawer", role="guest"))
        self.measure = dict(metric="css.font-size", status="difference", actual="14px", expected="16px",
                            binding="var(--ordinary)")
        self.row = dict(rowId="pay", conditionId="home", checkId="phone", objectId="action", ruleId="primary",
                        selector="body > a", decision="approved", status="difference", measures=[self.measure],
                        referenceSha256="a"*64, propertySources={"font-size":None})
        self.origin = dict(conditionId="home", objectId="action", sharedStyles={})
        self.report = dict(schema=visual_audit.VERSION, approvalSha256="b"*64, checks=dict(phone=self.check),
                           results=[self.row], consumers=[], origins=[self.origin], limits=[],
                           evidence={"ref.png":"a"*64}, discovery=dict(missingConditions=[]))
        self.finding = dict(id="fix", checkIds=["phone"], ruleId="primary", selector="body > a", object="action",
                            current=dict(styles={"font-size":"14px"}), expected=dict(styles={"font-size":"16px"}),
                            comparison=dict(current="before.png", reference="ref.png", measurement="phone.json"),
                            classification="confirmed", recommendation=object_audit.RECOMMENDATION)
        self.audit = dict(visualAudit=self.report, findings=[self.finding])
        self.rule = dict(selector=".action", styles={"font-size":"var(--ordinary)"})
        self.style = dict(id="primary", rule=self.rule, expected={"font-size":"16px"}, scope=dict(final="Home"))
        self.seed = dict(style=dict(path="approved/proposed.css",rules=[self.style]),
                         visualStandards=dict(approvalSha256="b"*64))
        self.approval = dict(ids=["fix"], auditSha256="c"*64, scope="Only the chosen items",
                             decisionScopes=dict(fix="Home"), selection=dict(fix=dict(
                                 finding=self.finding, fix=dict(id="fix", checkIds=["phone"],scope="Drawer"))),
                             bundle=dict(coverage=dict(visualAudit=self.report, objectHolds=[])))

    def plan(self, ids=("fix",)):
        return scope.plan(self.audit, self.seed, self.approval, ids)

    def change(self):
        source = evidence.source_checkpoint(self.root, ["screen.css"])
        row = {"findingId":"fix", "property":"font-size", "from":"14px", "to":"16px", "path":"screen.css",
               "selector":".action", "binding":"var(--ordinary)", "cause":"The action used a literal size.",
               "sourceSha256":source["sha256"]}
        return row, source

    def verify(self, changes, source, ids=("fix",)):
        return scope.verify(self.plan(ids), changes, source, root=self.root, audit_folder=self.folder)

    def test_report_only_the_selected_approved_css_with_exact_before_and_after_proof(self):
        original = deepcopy(self.audit)
        plan = self.plan()
        self.assertEqual(json.loads(json.dumps(plan)), plan)
        self.assertEqual(plan["impactedChecks"], ["phone"])
        self.assertEqual(plan["edits"][0]["objectSelector"], "body > a")
        change, source = self.change()
        result, = self.verify([change], source)
        self.assertEqual(result["sourceSha256Before"], file_hash(self.before))
        self.assertEqual(result["sourceSha256After"], file_hash(self.after))
        self.assertEqual(result["context"], self.check["context"])
        self.assertEqual(self.audit, original)
        self.assertEqual(self.before.read_text(), CSS)
        self.assertEqual(self.after.read_text(), AFTER)

    def test_later_narrowing_holds_and_unknown_fixes_never_expand_permission(self):
        change, source = self.change()
        self.assertEqual(self.plan([])["edits"], [])
        self.assertEqual(self.verify([], source, []), [])
        with self.assertRaises(ValueError):
            self.verify([change], source, [])
        with self.assertRaises(ValueError):
            self.plan(["other"])
        self.approval["bundle"]["coverage"]["objectHolds"] = ["fix"]
        with self.assertRaises(ValueError):
            self.plan()

    def test_keep_retained_consumers_equivalent_token_uses_and_relationships_separate(self):
        self.origin["sharedStyles"]["font-size"] = dict(path="screen.css", selector=".action")
        self.row["propertySources"]["font-size"] = dict(startLine=1,endLine=1,localOverride=False)
        for name, values in (("related", [dict(metric="align-left",referenceRow="pay")]),
                             ("scale", [dict(metric="css.height",binding="calc(2 * var(--ordinary))")]),
                             ("exception", []), ("unknown", []), ("unrelated", [])):
            self.report["checks"][name] = dict(inputs=[])
            self.report["results"].append(dict(rowId=name, checkId=name, measures=values, status="checked",
                                               decision="approved-exception" if name=="exception" else "approved"))
        self.report["consumers"] = [dict(kind="declaration", key="source", rows=["pay","exception"]),
                                    dict(kind="component", key="button", rows=["pay","unknown"])]
        plan = self.plan()
        edit, = plan["edits"]
        self.assertEqual(edit["propertySource"]["startLine"], 1)
        self.assertEqual(edit["protectedRows"], ["exception","related","scale","unknown"])
        self.assertEqual(plan["impactedChecks"], ["exception","phone","related","scale","unknown"])
        self.assertNotIn("unrelated", plan["consumerRows"])

    def test_ambiguous_sources_unsafe_paths_and_local_overrides_are_held(self):
        self.check["inputs"].append(dict(path="other.css",sha256="d"*64))
        self.assertIsNone(self.plan()["edits"][0]["path"])
        for bad in ("../screen.css","/screen.css","dist/test.css","approved/proposed.css","private/screen.css"):
            with self.subTest(path=bad):
                self.input["path"] = bad
                self.origin["sharedStyles"]["font-size"] = dict(path=bad, selector=".action")
                self.assertIsNone(self.plan()["edits"][0]["path"])
        self.input["path"] = "source/site/screen.css"
        self.origin["sharedStyles"]["font-size"] = dict(path="site/screen.css", selector=".shared")
        edit, = self.plan()["edits"]
        self.assertEqual((edit["path"],edit["selector"]), ("site/screen.css",".shared"))
        self.row["propertySources"]["font-size"] = dict(localOverride=True)
        self.assertIsNone(self.plan()["edits"][0]["path"])

    def test_no_substituted_values_stale_sources_duplicates_or_extra_fields(self):
        change, source = self.change()
        for updates in ({"findingId":"other"}, {"property":"width"}, {"from":"13px"}, {"to":"15px"},
                        {"selector":"body"}, {"binding":"16px"}, {"path":"other.css"}, {"cause":" "},
                        {"sourceSha256":"a"*64}, {"checkId":"other"}, {"cause":"password=fictional"}):
            with self.subTest(fields=updates.keys()), self.assertRaises(ValueError):
                self.verify([dict(change, **updates)], source)
        with self.assertRaises(ValueError):
            self.verify([change,change], source)
        self.after.write_text(AFTER+" ")
        with self.assertRaises(ValueError):
            self.verify([change], source)
        self.after.write_text(AFTER)
        self.before.write_text(CSS+" ")
        with self.assertRaises(ValueError):
            self.verify([change], source)

    def test_unreported_effects_and_lost_shared_binding_cannot_pass_even_with_new_hashes(self):
        for css in (CSS, AFTER.replace("128px","129px"), AFTER.replace("16px","18px"),
                    AFTER.replace("var(--ordinary)", "16px"), AFTER+" .action {color:red}",
                    AFTER.replace(".action",".action, .other"), AFTER.replace(")"," ) !important")):
            with self.subTest(css=css), self.assertRaises(ValueError):
                self.after.write_text(css)
                change, source = self.change()
                self.verify([change], source)

    def test_bom_and_absolute_source_size_must_survive_the_exact_delta(self):
        self.before.write_bytes(("\ufeff"+CSS).encode())
        self.after.write_bytes(("\ufeff"+AFTER).encode())
        self.input["sha256"] = file_hash(self.before)
        change, source = self.change()
        self.assertTrue(self.verify([change], source))
        self.before.write_bytes(("\ufeff"+CSS.replace("14px","27px")).encode())
        self.input["sha256"] = file_hash(self.before)
        with self.assertRaisesRegex(ValueError, "literal source"):
            self.verify([change], source)

    def test_other_frozen_stylesheet_must_remain_unchanged(self):
        self.origin["sharedStyles"]["font-size"] = dict(path="screen.css", selector=".action")
        path = self.root/"other.css"
        path.write_text(".title {color:red}")
        self.check["inputs"].append(dict(path="source/other.css",sha256=file_hash(path)))
        path.write_text(".title {color:blue}")
        change, _ = self.change()
        source = evidence.source_checkpoint(self.root, ["screen.css","other.css"])
        with self.assertRaisesRegex(ValueError, "unselected stylesheet"):
            self.verify([dict(change,sourceSha256=source["sha256"])], source)

    def test_verify_proposal_intersects_current_selection_permission_and_source(self):
        # Simulate the browser response and the two package readers, keeping the actual Verify inspection.
        name = "site/actions.css"
        sheet = self.root/name
        sheet.parent.mkdir()
        sheet.write_text(".action { font-size:14px }")
        sha = file_hash(sheet)
        self.input.update(path="source/"+name, sha256=sha)
        address = "html > body:nth-of-type(1)"
        self.row["selector"] = self.finding["selector"] = address
        self.check["context"].update(system="public",viewport=dict(width=390,height=844),theme="light",
                                     engine="chrome",renderer="Chrome",scroll=dict(x=0,y=0),fixture="demo",state="saved")
        state_path = self.root/"state.json"
        state = guided.init(state_path, self.root, "Fictional owner")
        self.approval["advance"] = True
        initial = dict(standardsSha256="b"*64, bundle=dict(artifacts={}))
        state.update(phase=3, step="implement", approvals={"1":initial, "2":self.approval})
        state_path.write_text(json.dumps(state))
        approved = dict(self.seed["style"], status="approved", version="demo", cssSha256=file_hash(self.before),
                        path="review/screen.css", approval=dict(by="Owner",at="today",scope="Home"))
        with patch.object(guided_packages, "approved_style", return_value=(approved,{})):
            model = verify_state.standard(self.root,dict(standard=dict(kind="checkpoint",file="state.json")))
            (self.root/"detached.json").write_text(json.dumps(initial))
            detached = verify_state.standard(self.root,dict(standard=dict(kind="approval",file="detached.json")))
        self.assertIsNone(detached["measuredStandard"]["checkpoint"])
        ctx = dict(self.check["context"],scale=1,zoom=1)
        decision = dict(status="active",version="demo",context=verify_state.digest(ctx),conditions=ctx,
                        expected=self.style["expected"],decision="d")
        model["governance"] = dict(exceptions=[],rules=dict(page=dict(primary=decision)))
        ref = self.root/"example.png"
        ref.write_bytes(verify_capture_test.image())
        model["references"] = dict(primary=[dict(context=ctx,image=dict(path=ref.name,sha256=file_hash(ref)))])
        condition = dict(ctx,id="home",pageId="home",disposition="reviewed",enumerated=True)
        row = dict(id="pay",objectId="action",styleId="primary",conditionId="home",decision="approved",
                   pageId="home",state="saved",button=False,baseline={"font-size":"14px"},
                   selector=".action",target={"font-size":"16px"})
        model["objectWorksheet"] = dict(rows=[row],conditions=[condition],sha256="f"*64)
        current = dict(gaps=[],differentIndex=False,pages=dict(page={name:[name]}),files={name:sha})
        def capture(settings, context, revision, rules):
            self.assertEqual(settings["_measuredTargets"], [dict(objectId="action",selector=".action")])
            self.assertEqual(verify_state.correction_tokens(rules[0]["rule"],True), {"font-size":"--ordinary"})
            observed = verify_capture_test.mock_capture(context,revision)
            observed["findings"][0].update(sheetHashes={"font-size":sha},declarations={"font-size":".action"})
            component = dict(tag="body",selector=address,styles={"font-size":"14px"},visible=True,
                             bounds=dict(x=0,y=0,width=390,height=100))
            node = dict(selector=address, parentSelector=None, visible=True, gaps=[],
                        objectId="action",targetSelector=".action")
            observed["objectSample"] = dict(object_capture_test.sample(),viewport=ctx["viewport"],scroll=ctx["scroll"],
                scanned=1,captured=1,truncated=False,components=[component],
                componentInventory=dict(schemaVersion="component-inventory/1",scanned=1,captured=1,
                                        truncated=False,gaps=[],components=[component]),
                visualCensus=dict(schemaVersion="visual-census/1",gaps=[],nodes=[node]))
            return observed
        with patch.object(verify_capture,"capture",side_effect=capture):
            page = verify_capture.inspect(self.root,self.folder,dict(context=ctx),
                                          dict(id="page",route="/home",rules=["primary"]), model,
                                          "fixture",dict(governance=True,correction=True))
        item, = page["checks"]
        sources = {item["id"]:item["declarations"]}
        verify_governance.bind(self.root,current,model["governance"],"page",item)
        item.update(context=page["context"])
        gaps = ["page · "+page["objectGap"]]
        data = dict(summary=dict(coverageGaps=list(gaps)),standard=approved,checks=[item],pages=[page],
                    correctionSources=sources,impact=dict(changes={name:"edited"}))
        self.assertEqual(item["objectSelector"],address)
        self.assertEqual(row["selector"],".action")
        self.check_restoration(data)
        grant = dict(files=[name],rules=["primary"])
        def proposed():
            return correction_engine.proposal(self.root,current,model,data,grant,(".action","font-size"),[("page",item)])

        with patch.object(guided_packages, "verify_frozen"), patch.object(guided_packages,"audit_seed",return_value=self.seed), \
                patch.object(implementation_cycle, "inputs", return_value=(self.audit,self.folder)):
            self.assertIn(b"var(--ordinary)", proposed()[2])
            self.assertEqual(file_hash(sheet),sha)
            self.assertNotIn("correctionTokens", self.rule)
            self.assertEqual(data["summary"]["coverageGaps"],gaps)
            with patch.dict(page["objectReview"],scopeKnown=False), self.assertRaises(ValueError):
                proposed()
            with patch.dict(page["objectResults"][0],decision="exception"), self.assertRaises(ValueError):
                proposed()
            with patch.dict(item,objectSelector=address+" > a:nth-of-type(1)"), self.assertRaises(ValueError):
                proposed()
            with patch.dict(data["summary"],coverageGaps=gaps+["Missing page"]), self.assertRaises(ValueError):
                proposed()
            with patch.dict(model,measuredStandard=detached["measuredStandard"]), self.assertRaises(ValueError):
                proposed()
            with patch.dict(grant,rules=[]), self.assertRaises(ValueError):
                proposed()
            with patch.dict(self.rule,correctionTokens={"font-size":"--other"}), self.assertRaises(ValueError):
                proposed()
            with patch.dict(self.check["context"],viewId="other"), self.assertRaises(ValueError):
                proposed()
            for changes in (dict(stopped=True),dict(correctionIds=[]),dict(step="implementation-review"),
                            dict(handoffContext=dict(auditOnly=True))):
                state_path.write_text(json.dumps(dict(state, **changes)))
                with self.subTest(changed=changes.keys()), self.assertRaises(ValueError):
                    proposed()

    def check_restoration(self, data):
        event = dict(affected=["page"],changes=[{"from":"14px","to":"16px","property":"font-size"}])
        restored = deepcopy(data)
        result = correction_engine.restored_worksheet(data,restored,event)
        self.assertTrue(correction_engine.complete(result))
        self.assertEqual(restored,data)
        restored["summary"]["coverageGaps"].append("New issue")
        self.assertFalse(correction_engine.complete(correction_engine.restored_worksheet(data,restored,event)))
        for field in ("objectSelector","objectId"):
            changed=deepcopy(data)
            if field=="objectSelector":
                changed["checks"][0][field]="html > div:nth-of-type(1)"
            else:
                changed["pages"][0]["objectResults"][0][field]="other"
            with self.assertRaises(ValueError):
                correction_engine.restored_worksheet(data,changed,event)

    @unittest.skipUnless(os.environ.get("WSS_TEST_BROWSER_CHANNEL"), "Set a local Chrome channel")
    def test_local_browser_preserves_the_matched_occurrence_and_shared_token(self):
        # Intercept the entire local origin so the synthetic page has Web Crypto without a server.
        script = """
        const {chromium} = require('playwright');
        const {measure, args, collector} = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
        (async()=>{
          const browser=await chromium.launch({channel:process.env.WSS_TEST_BROWSER_CHANNEL});
          try {
            const page=await browser.newPage({offline:true,serviceWorkers:'block'});
            await page.route('**/*', route=>route.fulfill({contentType:'text/html',body:
              '<!doctype html><style>:root{--ordinary:16px}</style><style>.action {font-size:14px}</style>' +
              '<div><p class="action">Save</p><p>Other</p></div>'}));
            await page.goto('http://localhost/');
            const run=()=>page.evaluate('(()=>{return (function(){'+measure+'})('+JSON.stringify([args])+',0,0)})()');
            const before=await run();
            const sample=await page.evaluate('(function(){'+collector[0]+'})(...'+JSON.stringify(collector[1])+')');
            await page.evaluate(()=>document.querySelectorAll('style')[1].textContent='.action {font-size:var(--ordinary)}');
            const after=await run();
            console.log(JSON.stringify([before.findings[0],after.findings[0],sample]));
          } finally {await browser.close()}
        })()
        """
        paths = [f"html > body:nth-of-type(1) > div:nth-of-type(1) > p:nth-of-type({i})" for i in (2,1)]
        args = dict(selector=".action",names=["font-size"],paths=paths,governed=True,correction=True,
                    tokens=verify_state.correction_tokens(self.rule, True))
        target = dict(objectId="pay",selector=".action")
        collector = verify_capture.object_collector({"_measuredTargets":[target]})
        self.assertNotIn(".action",collector[0])
        before, after, sample = json.loads(subprocess.check_output(["node","-e",script],timeout=45,
            input=json.dumps(dict(measure=verify_capture.MEASURE,args=args,collector=collector)).encode()))
        self.assertEqual([c["tag"] for c in sample["components"]],["body","div","p","p"])
        resolved, aliases = verify_capture.measured_objects(dict(rows=[target]),sample)
        self.assertEqual(resolved["rows"][0]["selector"],paths[1])
        self.assertEqual(aliases,{".action":paths[1]})
        with self.assertRaises(ValueError):
            verify_capture.measured_objects(dict(rows=[dict(target,objectId="other")]),sample)
        sample["visualCensus"]["gaps"].append("missing-frame")
        with self.assertRaises(ValueError):
            verify_capture.measured_objects(dict(rows=[target]),sample)
        for item in (before, after):
            self.assertEqual(item["objectSelector"],paths[1])
            self.assertEqual(item["declarations"],{"font-size":".action"})
        self.assertEqual(before["values"],{"font-size":"14px"})
        self.assertEqual(after["values"],{"font-size":"16px"})
        self.assertNotEqual(before["sheetHashes"]["font-size"],after["sheetHashes"]["font-size"])

    def test_exact_media_scope_and_duplicate_declarations(self):
        self.rule["media"] = "(max-width: 600px)"
        change, source = self.change()
        with self.assertRaises(ValueError):
            self.verify([change], source)
        pattern = "@media (max-width: 600px) { %s }"
        self.before.write_text(pattern % CSS)
        self.input["sha256"] = file_hash(self.before)
        self.after.write_text(pattern % AFTER)
        change, source = self.change()
        self.assertTrue(self.verify([change], source))
        self.before.write_text(pattern % (CSS+CSS))
        self.input["sha256"] = file_hash(self.before)
        with self.assertRaises(ValueError):
            self.verify([change], source)

    def test_stale_standards_changed_targets_and_partial_finding(self):
        self.seed["visualStandards"]["approvalSha256"] = "e"*64
        with self.assertRaises(ValueError):
            self.plan()
        self.seed["visualStandards"]["approvalSha256"] = "b"*64
        self.finding["expected"]["styles"]["font-size"] = "12px"
        with self.assertRaises(ValueError):
            self.plan()
        self.finding["expected"]["styles"].update({"font-size":"16px","width":"140px"})
        self.finding["current"]["styles"]["width"] = "128px"
        self.style["expected"]["width"] = self.rule["styles"]["width"] = "140px"
        self.row["measures"].append(dict(metric="css.width", binding="140px", actual="128px",
                                         expected="140px", status="difference"))
        change, source = self.change()
        with self.assertRaises(ValueError):
            self.verify([change], source)


if __name__ == "__main__":
    unittest.main()
