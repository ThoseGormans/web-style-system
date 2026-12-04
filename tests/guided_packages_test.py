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

    def test_audit_and_implementation_from_real_style_pack(self):
        seed = gp.audit_seed(self.root, self.style)
        folder = self.root / "audit-v2"
        folder.mkdir()
        shutil.copy(self.root / "current.png", folder / "actual.png")
        shutil.copy(self.root / "proposed.png", folder / "reference.png")
        cap = dict(path="actual.png", note="Fictional simulated control measurement")
        pair = dict(reference="reference.png", current="actual.png", context=seed["references"]["action"][0]["context"])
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
                                    evidence=[cap, dict(path="reference.png",note="Fictional approved reference")])])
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
        plan = dict(version="audit-v2",fixes=[dict(id="f1", scope="Fictional exhibit",verification="Compare the label",
                                                   correction=audit["findings"][0]["recommendation"])])
        gp.write_json(folder/"plan.json", plan)
        desc = dict(folder="audit-v2",version="audit-v2",plan="audit-v2/plan.json",inspection="audit-v2/review/inspection.json")
        audit_approval = approval(gp.inspect_bundle(self.root, 2, desc, self.style), ["f1"])
        self.assertEqual(list(gp.implementation_seed(self.root,audit_approval)["fixes"]), ["f1"])
        impl = self.root/"implemented"
        impl.mkdir()
        from reportlab.pdfgen.canvas import Canvas
        pdf = impl / "IMPLEMENTATION-REVIEW.pdf"
        canvas = Canvas(str(pdf)); canvas.drawString(45, 700, "Fictional simulated implementation."); canvas.save()
        gp.render_inspection(pdf, impl/"review")
        attest_for_fixture(impl/"review"/"inspection.json")
        (impl/"AI-RELEASE-PROMPT.md").write_text("Ask about fictional test environment.",encoding="utf-8")
        gp.write_json(impl/"ledger.json", {"findings":[{"id":"f1","status":"blocked","reason":"No local application in fixture."}]})
        desc3 = dict(folder="implemented",version="v3",inspection="implemented/review/inspection.json",
                     ledger="implemented/ledger.json", environment="fictional test",releaseScope="one label",
                     testEvidence=["implemented/ledger.json"],visualEvidence=["implemented/ledger.json"])
        result = gp.inspect_bundle(self.root, 3, desc3, self.style, audit_approval)
        self.assertEqual(result["coverage"], dict(verified=0,total=1))
        ledger = impl/"ledger.json"
        verified = dict(id="f1",status="verified",testStatus="passed",testResult="Fictional fixture checks passed",
                        testEvidence=["implemented/result.txt"],visualEvidence=["reference.png","actual.png"])
        (impl/"result.txt").write_text("Fictional test output", encoding="utf-8")
        shutil.copy(self.root/"proposed.png", self.root/"reference.png")
        shutil.copy(self.root/"proposed.png", self.root/"actual.png")
        desc3.update(testEvidence=verified["testEvidence"],visualEvidence=verified["visualEvidence"])
        ledger.write_text(json.dumps({"findings":[verified]}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "distinct approved reference"):
            gp.inspect_bundle(self.root, 3, desc3, self.style, audit_approval)
        verified["comparison"] = dict(reference="reference.png",actual="actual.png",context=pair["context"])
        ledger.write_text(json.dumps({"findings":[verified]}), encoding="utf-8")
        self.assertEqual(gp.inspect_bundle(self.root, 3, desc3, self.style, audit_approval)["coverage"]["verified"], 1)
        audit["findings"][0]["recommendationStatus"] = "deferred"
        save()
        with self.assertRaisesRegex(ValueError, "unaccepted"):
            gp.inspect_bundle(self.root, 2, desc, self.style)
        with self.assertRaisesRegex(ValueError, "Frozen audit"):
            gp.implementation_seed(self.root,audit_approval)


if __name__ == "__main__":
    unittest.main()
