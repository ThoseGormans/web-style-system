"""Local evidence-contract tests over disposable source, sample records and captured bytes."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/web-style-system/scripts"))
import implementation_evidence as impl
from worksheet_io import file_hash


class ImplementationEvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        (self.root/"fixture.css").write_text(".meter { color: #fff; }", encoding="utf-8")
        self.source = impl.source_checkpoint(self.root, ["fixture.css"])
        (self.root/"capture.bin").write_bytes(b"fictional evidence payload (image decoding is tested in the package suite)")
        self.context = dict(viewport={"width":390,"height":844},scroll={"x":0,"y":10},
                            page="/fictional",state="ready",engine="Fixture")
        self.pair = dict(actual="capture.bin",reference="reference.bin",context=self.context,
                         selector=".meter",measurement="observed.json",historicalSelector=".old")
        self.capture = dict(sourceSha256=self.source["sha256"],rasterScale=2,image=dict(path="capture.bin",sha256=file_hash(self.root/"capture.bin")),
                            context=deepcopy(self.context),method="disposable-local-fixture",stateOrigin="application-flow",
                            binding=dict(selector=".meter",path="fixture.css",line=1,anchor=".meter"),
                            sample=dict(viewport=dict(width=390,height=844),scroll=dict(x=0,y=10),pixelRatio=2,
                                        components=[dict(tag="output",selector=".meter",styles={"color":"rgb(255, 255, 255)"},
                                                         bounds=dict(x=5,y=6,width=20,height=20))]))

    def measure(self):
        (self.root/"observed.json").write_text(json.dumps(self.capture),encoding="utf-8")
        return impl.measure_pair(self.root,self.pair,{"color":"#fff"},self.source,set(),(780,1688),".old")

    def test_original_packet_matches_exact_source_and_current_locator(self):
        result = self.measure()
        self.assertIn("390 x 844", result["caption"])
        self.assertEqual((result["selector"],result["source"],result["historicalSelector"]),(".meter","fixture.css:1",".old"))

    def test_wrong_style_fails_until_actual_measurement_matches_the_approval(self):
        measured = self.capture["sample"]["components"][0]["styles"]
        measured["color"] = "rgb(255, 0, 0)"
        with self.assertRaisesRegex(ValueError,"approved rule"):
            self.measure()
        measured["color"] = "rgb(255, 255, 255)"
        self.assertEqual(self.measure()["actual"],"capture.bin")

    def test_wrong_viewport_and_crop_are_rejected(self):
        self.capture["sample"]["viewport"]["width"] = 393
        with self.assertRaisesRegex(ValueError,"viewport"):
            self.measure()
        self.capture["sample"]["viewport"]["width"] = 390
        self.capture["sample"]["components"][0]["bounds"]["x"] = 383
        with self.assertRaisesRegex(ValueError,"clipped"):
            self.measure()

    def test_stale_selector_source_and_forced_state_are_rejected(self):
        self.capture["sample"]["components"][0]["selector"] = ".outdated"
        with self.assertRaisesRegex(ValueError, "selector"):
            self.measure()
        self.capture["sample"]["components"][0]["selector"] = ".meter"
        self.capture["binding"]["anchor"] = ".removed"
        with self.assertRaisesRegex(ValueError,"source binding"):
            self.measure()
        self.capture["stateOrigin"] = "forced-dom"
        with self.assertRaisesRegex(ValueError,"application state"):
            self.measure()

    def test_unavailable_check_or_other_case_cannot_verify_a_control(self):
        matrix = {k:dict(status="not-applicable", reason="Outside fixture") for k in impl.CONTROL_CHECKS}
        item = {"id":"F1", "controlChecks":{"C1":matrix}}
        matrix["processing"] = {"caseId":"held","status":"passed"}
        case = dict(status="blocked",criterion="processing",findingId="F1",checkId="C1",
                    fixture="pending fixture",expected="Progress",method="disposable-local-fixture")
        with self.assertRaisesRegex(ValueError, "passing control"):
            impl.control_results(item,"C1",{"held":case},True,True)
        case.update(status="passed",criterion="unavailable")
        with self.assertRaisesRegex(ValueError, "passing control"):
            impl.control_results(item,"C1",{"held":case},True,True)
        case.update(criterion="processing",appearance=dict(ruleId="busy",selector="button.run",styles={"color":"#fff"}))
        approved = {"busy":{"expected":{"color":"#000"}}}
        with self.assertRaisesRegex(ValueError, "approved rule"):
            impl.control_results(item,"C1",{"held":case},True,True,approved)
        case["appearance"]["styles"] = {"color":"rgb(0, 0, 0)"}
        impl.control_results(item,"C1",{"held":case},True,True,approved)
        matrix["processing"] = {"status":"blocked","reason":"No response-hold fixture"}
        with self.assertRaisesRegex(ValueError, "cannot count as verified"):
            impl.control_results(item,"C1",{},True,True)
        impl.control_results(item,"C1",{},True,False)

    def test_test_counts_include_skips_and_keep_other_gaps_separate(self):
        evidence = dict(path="capture.bin", sha256=file_hash(self.root/"capture.bin"))
        cases = [dict(id=status,kind="manual" if status=="skipped" else "automated",
                      status=status,result="Fictional check",evidence=evidence)
                 for status in ("passed", "failed", "blocked", "deferred", "skipped", "excluded", "uninspected")]
        (self.root/"tests.json").write_text(json.dumps(dict(sourceSha256=self.source["sha256"],cases=cases)))
        tests = impl.inspect_tests(self.root, dict(testResults="tests.json", testEvidence=["capture.bin"]),
                                   self.source, set())
        counts = impl.test_counts(tests)
        self.assertEqual([counts[key] for key in ("passed","failed","skipped","blocked")], [1,1,1,1])

    def test_shared_control_counts_each_consumer_and_state(self):
        rows = [dict(page=page, consumer=(page,"save"), condition=(page,state), status=status)
                for page, state, status in (("detail","ready","verified"), ("list","ready","verified"),
                                            ("list","busy","blocked"), ("edit","ready","verified"))]
        metrics = impl.coverage(rows, [{"shared"}], {"shared":{"status":"blocked"}}, {}, {"status":"pending"})
        self.assertEqual(metrics["consumers"], {"verified":2,"selected":3})
        self.assertEqual(metrics["states"], {"verified":3,"selected":4})
        self.assertEqual(metrics["verified"], 0)

    def test_completion_counts_use_selected_groups_and_all_selected_consumers(self):
        rows = [dict(page="detail",consumer=("detail","label"),condition="ready",status="verified"),
                dict(page="detail",consumer=("detail","label"),condition="empty",status="blocked")]
        findings = {"f1":{"status":"verified"},"f2":{"status":"blocked"}}
        metrics = impl.coverage(rows,[{"f1","f2"}],findings,{},{"status":"pending"})
        self.assertEqual(metrics["correctionGroups"],{"implemented":0,"partial":1,"approved":1})
        self.assertEqual(metrics["pages"],{"verified":0,"selected":1})
        self.assertEqual(metrics["states"],{"verified":1,"selected":2})
