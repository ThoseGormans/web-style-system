"""V11.4 Phase 1. Only current measurements can justify a preserved value."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
import json
import unittest
from unittest.mock import patch

import phase1_inventory_test
import object_inventory
import object_review
import stage1


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.d = d = phase1_inventory_test.Discovery()
        d.setUp()
        self.addCleanup(d.doCleanups)
        d.bind()
        d.review(0)
        self.row = d.rows[0]
        self.sheet = d.data["sheets"][0]
        self.current = self.sheet["reference"]["callouts"][0]
        self.proposal = self.sheet["callouts"][0]
        self.current["objectId"] = self.proposal["objectId"] = "save"
        self.obj = self.control(1, "save", "16px")
        self.row["objects"] = [self.obj]

    def control(self, index, name, size):
        return dict(objectId=name, styleIds=["action"], styles={"font-size":size}, button=True,
                    selector=f"html > body:nth-of-type(1) > button:nth-of-type({index})")

    def build(self):
        def render(data, root, path, stats):
            path.write_bytes(b"fixture")
            return 1
        f = self.d.f
        f.save()
        with patch.object(stage1, "render_pdf", render), redirect_stdout(StringIO()):
            stage1.build(f.manifest, f.packs)
        stage1.verify_pack(f.manifest, f.packs)
        return stage1.read_json(f.pack / stage1.OBJECT_WORKSHEET)

    def test_keep_current_cannot_preserve_conflicting_11px_instead_of_16px(self):
        self.d.ws["decisionHistory"] = dict(schemaVersion="guided-decisions/2", phase=1, history=[],
            items=[dict(id="R1",choice="rejected",keepCurrent=True,members=["action"],
                        scope="Fictional exhibit",terms="Keep current")])
        self.sheet["provenance"]["cssSha256"] = sha256(stage1.build_stylesheet(self.d.data).encode()).hexdigest()
        self.obj["styles"]["font-size"] = "11px"
        with self.assertRaisesRegex(ValueError,"current measurement"):
            self.build()
        self.assertFalse(self.d.f.pack.exists())
        self.obj["styles"]["font-size"] = "16px"
        result = object_review.plan(self.build(), dict(ids=[], keepCurrentIds=["action"]), {"rules":[]})
        self.assertEqual(result["rows"][0]["target"], {"font-size":"16px"})
        self.assertFalse(result["editAuthorized"])

    def test_condition_disagreement_and_exception_are_also_held(self):
        self.row["measurements"]["font-size"] = "11px"
        with self.assertRaisesRegex(ValueError,"current measurement"):
            self.build()
        self.row.update(assessment="exception", measurements={"font-size":"16px"})
        self.obj["styles"] = {"font-size":"11px"}
        with self.assertRaisesRegex(ValueError,"current measurement"):
            self.build()

    def test_reference_is_current_even_when_proposed_size_differs(self):
        self.current["styles"]["font-size"] = self.row["measurements"]["font-size"] = "14px"
        self.obj["styles"].update({"font-size":"14px","color":"rgb(255, 255, 255)"})
        self.row["objects"].append(self.control(2, "save-copy", "11px"))
        rows = self.build()["rows"]
        self.assertEqual([r["baseline"]["font-size"] for r in rows], ["14px","11px"])
        self.assertEqual(self.proposal["styles"]["font-size"],"16px")

    def test_identity_and_measurements_must_agree(self):
        with patch.dict(self.proposal, objectId="other"), self.assertRaises(ValueError):
            object_inventory.build(self.d.data)
        with patch.dict(self.obj, styles={"color":"#fff"}), self.assertRaises(ValueError):
            object_inventory.build(self.d.data)
        self.row["objects"].append(self.control(1, "second", "16px"))
        with self.assertRaises(ValueError):
            object_inventory.build(self.d.data)

    def test_repeated_controls_keep_independent_values_without_an_identified_example(self):
        del self.proposal["objectId"], self.current["objectId"]
        self.row["objects"].append(self.control(2, "copy", "12px"))
        self.row["objects"].reverse()
        self.assertEqual([r["baseline"]["font-size"] for r in self.build()["rows"]], ["12px","16px"])

    def test_unnamed_current_example_must_still_correspond_to_an_observation(self):
        del self.proposal["objectId"], self.current["objectId"]
        self.row["objects"].append(self.control(2, "copy", "12px"))
        self.obj["styles"]["font-size"] = "11px"
        with self.assertRaisesRegex(ValueError, "current measurement"):
            self.build()

    def test_missing_explicit_evidence_cannot_substitute_the_proposal(self):
        self.obj.pop("styles")
        with self.assertRaisesRegex(ValueError, "current measurement"):
            self.build()

    def test_condition_can_identify_an_object_even_without_a_callout(self):
        self.d.observe(0)
        self.d.cov["captures"][0].pop("callouts")
        self.obj["styles"]["font-size"] = "11px"
        with self.assertRaisesRegex(ValueError, "current measurement"):
            object_inventory.build(self.d.data)

    def test_geometry_uses_current_capture_only(self):
        self.obj["buttonFacts"] = dict(self.proposal["buttonFacts"], height=44)
        with patch.dict(self.current, buttonFacts=self.proposal["buttonFacts"]), self.assertRaises(ValueError):
            object_inventory.build(self.d.data)
        self.assertEqual(object_inventory.build(self.d.data)["rows"][0]["buttonFacts"]["height"],44)

    def test_property_source_is_bound_to_the_verified_excerpt(self):
        site = dict(startLine=1, endLine=1, localOverride=True)
        self.obj["propertySources"] = {"font-size":site}
        for bad in [dict(site, startLine=0), dict(site, endLine=2), dict(site, localOverride=1),
                    dict(site, path="../outside"), dict(site, startLine=True)]:
            with self.subTest(bad=bad), patch.dict(self.obj["propertySources"], {"font-size":bad}), self.assertRaises(ValueError):
                self.build()
        with patch.dict(self.obj["propertySources"], {"bad":site}), self.assertRaises(ValueError):
            self.build()
        first = self.build()["rows"][0]
        self.assertEqual(first["source"], "sample.txt:1")
        self.assertEqual(first["sourceEvidence"], self.d.proof)
        self.assertEqual(first["propertySources"], {"font-size":site})
        (self.d.root/"sample.txt").write_text("Modified")
        with self.assertRaises(ValueError):
            stage1.verify_pack(self.d.f.manifest, self.d.f.packs)

    def test_unknown_properties_do_not_invent_an_override_or_location(self):
        original = deepcopy(self.d.data)
        sheet = object_inventory.build(self.d.data)
        self.assertEqual(self.d.data, original)
        self.assertEqual(sheet["baselineVersion"], 2)
        self.assertEqual(sheet["rows"][0]["propertySources"], {"font-size":None})
        self.row.pop("sourceEvidence")
        self.obj["propertySources"] = {"font-size":dict(startLine=1,endLine=1,localOverride=False)}
        with self.assertRaises(ValueError):
            object_inventory.build(self.d.data)

    def test_anchor_and_button_geometry_cannot_be_forged_or_lost(self):
        facts = self.proposal["buttonFacts"]
        for bad in [dict(anchor="other"), dict(anchor=None), dict(buttonFacts={"width":1}),
                    dict(buttonFacts=facts, button=False)]:
            with self.subTest(bad=bad), patch.dict(self.obj,bad), self.assertRaises(ValueError):
                object_inventory.build(self.d.data)
        with patch.dict(self.obj,buttonFacts=None):
            self.assertIsNone(object_inventory.build(self.d.data)["rows"][0]["buttonFacts"])
        self.obj.update(anchor="save",buttonFacts=facts)
        first = self.build()["rows"][0]
        self.assertEqual(first["anchor"], "save")
        self.assertEqual(first["buttonFacts"], facts)

    def test_previous_worksheet_receipt_stays_verifiable_without_rewriting(self):
        self.build()
        folder = self.d.f.pack
        path = folder / stage1.OBJECT_WORKSHEET
        old = dict(id="object-e57fa26fe9dd382b8be141e2", conditionId="front-222cf715911c82ddbda4",
                   page="/exhibit", pageId="page-e4bd6b8fe54ef4d42cd7fc94", objectId="save", styleId="action",
                   selector=self.obj["selector"], button=True, state="populated", enumerated=True,
                   disposition="reviewed", decision="draft", baseline={"font-size":"16px"}, system="public",
                   role="guest", viewport={"width":192,"height":96}, theme="day", fixture="sample-01", scroll={"x":0,"y":0})
        path.write_text(json.dumps(dict(schema="object-worksheet/1", version="fixture-1", rows=[old], gaps=[])))
        receipt = folder / "build.json"
        build = stage1.read_json(receipt)
        build["objectWorksheetSha256"] = stage1.file_hash(path)
        receipt.write_text(json.dumps(build))
        with self.assertRaises(ValueError):
            stage1.verify_pack(self.d.f.manifest, self.d.f.packs)
        build.pop("baselineVersion")
        receipt.write_text(json.dumps(build))
        original = [p.read_bytes() for p in (path,receipt)]
        stage1.verify_pack(self.d.f.manifest, self.d.f.packs)
        self.assertEqual(original, [p.read_bytes() for p in (path,receipt)])
