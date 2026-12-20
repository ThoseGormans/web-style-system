"""Replay a complete worksheet against the same view across Phases 2, 3 and 4."""
from copy import deepcopy
from unittest import TestCase

import object_review_test
from object_capture_test import control, sample
import object_capture
import object_review
import verify_buttons


def geometry(**overrides):
    return dict(dict(width=120, height=44, padding=[16,16,10,10], clear=[24,24,12,12],
                     gap=8, iconOffset=0, lines=1, avoidable=False, clipped=False, overflow=False), **overrides)


def link(index=1, **overrides):
    path=f"html > a:nth-of-type({index})"
    return dict(dict(selector=path, tag="a", styles={"color":"#f00"}), **overrides)


class Review(TestCase):
    def setUp(self):
        self.fixture = f = object_review_test.ObjectReviewTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.components = f.sample["components"]
        for button in f.controls:
            self.components.append(dict(tag="button", selector=button["selector"],
                                        styles=button["styles"], buttonFacts=geometry()))
        f.sample.update(scanned=4, captured=4, truncated=False)

    def test_clipping_and_shifted_icon_on_sibling_survive_selected_match(self):
        f = self.fixture
        self.assertEqual(f.result()[0]["buttonsVerified"],4)
        self.components[1]["buttonFacts"] = geometry(clipped=True,iconOffset=2)
        summary, rows = f.result()
        self.assertEqual((summary["buttonsVerified"],summary["buttonsOpen"]),(3,1))
        self.assertEqual(rows[1]["status"],"geometry changed")
        self.assertEqual(rows[1]["differences"]["buttonGeometry"]["actual"],"icon alignment, clipping")
        self.assertEqual(summary["openRows"][0]["objectId"],"other")
        f.controls[1]["styles"]["font-weight"]="400"
        self.assertEqual(set(f.result()[1][1]["differences"]),{"font-weight","buttonGeometry"})
        self.components[1]["buttonFacts"] = geometry()
        f.controls[1]["styles"]["font-weight"]="700"
        self.assertEqual(f.result()[0]["buttonsVerified"],4)

    def test_approved_compact_geometry_and_protected_baseline(self):
        f = self.fixture
        compact = geometry(height=36,padding=[12,12,6,6],clear=[14,14,8,8])
        self.components[0]["buttonFacts"] = compact
        self.assertEqual(f.result()[0]["buttonsOpen"],1)
        rule=dict(id="action",expected={"font-weight":"bold"},rule={"buttonGeometry":{"y":6,"x":12,"minHeight":36}})
        f.sheet=object_review.plan({"rows":f.rows},{"ids":["action"],"keepCurrentIds":["keep"]},{"rules":[rule]})
        self.assertEqual(f.result()[0]["buttonsOpen"],0)
        self.components[3]["buttonFacts"] = compact
        f.sheet["rows"][3]["buttonFacts"] = deepcopy(compact)
        self.assertEqual(f.result()[0]["buttonsOpen"],0)
        self.components[3]["buttonFacts"] = dict(compact,clipped=True)
        self.assertEqual(f.result()[0]["buttonsOpen"],1)
        self.assertFalse(f.sheet["editAuthorized"])

    def test_missing_inconsistent_or_invalid_geometry_stays_open(self):
        f = self.fixture
        for value in (None,{},geometry(height=float("nan"))):
            self.components[1]["buttonFacts"]=value
            summary,rows=f.result()
            self.assertFalse(summary["scopeKnown"])
            self.assertEqual(rows[1]["status"],"unverified")
        self.components[1].pop("buttonFacts")
        self.assertEqual(f.result()[0]["buttonsVerified"],3)
        f.controls[1]["buttonFacts"]=geometry()
        self.assertEqual(f.result()[0]["buttonsVerified"],4)
        self.components[1]["buttonFacts"]=geometry(clipped=True)
        self.assertFalse(f.result()[0]["scopeKnown"])
        self.components[1].pop("buttonFacts")
        f.controls[1]["bounds"]=dict(x=0,y=0,width=60,height=44)
        self.assertFalse(f.result()[0]["scopeKnown"])

    def test_new_link_and_truncated_generic_capture_never_earn_full_credit(self):
        f = self.fixture
        self.components.append(link())
        f.sample.update(scanned=5,captured=5)
        summary, rows = f.result()
        self.assertFalse(summary["scopeKnown"])
        self.assertEqual((summary["buttonsVerified"],summary["open"],rows[-1]["status"]),(4,1,"new"))
        self.components[:] = [link(i+1) for i in range(500)]
        f.sample.update(scanned=501,captured=500,truncated=True)
        self.assertFalse(f.result()[0]["scopeKnown"])
        self.components.clear()
        f.sample.update(scanned=1,captured=0,truncated=True)
        self.assertFalse(f.result()[0]["scopeKnown"])
        f.sample.update(scanned=1,captured=1,truncated=False)
        self.assertFalse(f.result()[0]["scopeKnown"])

    def test_missing_or_unsafe_component_measurement_cannot_propose_a_correction(self):
        f = self.fixture
        row = dict(f.sheet["rows"][0], id="heading-head", button=False, objectId="heading",
                   styleId="text", selector=link()["selector"], target={"color":"#f00"})
        f.sheet["rows"].append(row)
        self.components.append(link())
        f.sample.update(scanned=5,captured=5)
        self.assertEqual(f.result()[0]["verified"],5)
        for styles in ({},{"color":None},{"color":'url(file:///LOCAL_PRIVATE_DATA)'}):
            self.components[-1]["styles"]=styles
            summary, results=f.result()
            self.assertFalse(summary["scopeKnown"])
            self.assertNotIn("LOCAL_PRIVATE_DATA",str(results))
            self.assertNotEqual(results[-1]["status"],"style changed")

    def test_swapped_or_removed_project_anchors_are_not_the_old_objects(self):
        f=self.fixture
        first,second=f.sheet["rows"][:2]
        for row,button in zip((first,second),f.controls):
            row["anchor"]=button["anchor"]=row["objectId"]
        self.assertEqual(f.result()[0]["buttonsVerified"],4)
        f.controls[0]["anchor"],f.controls[1]["anchor"]="other","save"
        summary,rows=f.result()
        self.assertEqual(summary["buttonsVerified"],2)
        self.assertFalse(summary["scopeKnown"])
        self.assertEqual(rows[1]["status"],"ambiguous")
        f.controls[0].pop("anchor")
        self.assertFalse(f.result()[0]["scopeKnown"])
        f.controls[0]["anchor"]="save"
        self.assertFalse(f.result()[0]["scopeKnown"])

    def test_frozen_worksheet_replay_stays_distinct_from_the_current_review(self):
        f=self.fixture
        self.components[1]["buttonFacts"]=geometry(clipped=True)
        old,rows=object_review.reconcile(f.sheet,f.audit,[f.proof],archived=True)
        self.assertEqual(old["buttonsVerified"],4)
        self.assertNotIn("openRows",old)
        self.assertNotIn("decision",rows[0])
        current,rows=f.result()
        self.assertEqual(current["buttonsVerified"],3)
        self.assertEqual(rows[3]["decision"],"exception")
        f.sheet["baselineVersion"]=2
        for field in ("scanned","captured","truncated"):
            f.sample.pop(field)
        self.components.clear()
        self.assertFalse(f.result()[0]["scopeKnown"])

    def test_partial_measurements_do_not_establish_a_complete_view(self):
        f=self.fixture
        f.audit["inventoryReconciliation"][0]["checkIds"].append("second")
        self.assertFalse(f.result()[0]["scopeKnown"])
        f.audit["inventoryReconciliation"][0]["checkIds"].pop()
        f.sample["scanned"]+=1
        self.assertFalse(f.result()[0]["scopeKnown"])

    def test_no_example_limit_on_private_open_counts(self):
        f = self.fixture
        for c in self.components:
            c["buttonFacts"]=geometry(clipped=True)
        self.assertEqual(len(f.result()[0]["examples"]),3)
        page = dict(context=f.context,page="orders",checks=[dict(outcome="Match",ruleId="action")])
        sheet=dict(f.sheet, conditions=[dict(f.context,id="c",enumerated=True,disposition="reviewed")],sha256="abc")
        object_review.inspect_edit(sheet,page,f.sample)
        self.assertEqual(len(page["objectResults"]),4)
        self.assertEqual(page["checks"][0]["outcome"],"Unverified")
        self.assertEqual(len(object_review.totals([page])["openRows"]),4)


class Collector(TestCase):
    def test_uncapped_separate_control_and_component_inventory_preserves_known_bindings(self):
        button=control(1,anchor="save",buttonFacts=geometry())
        other=link(501,visible=True)
        doc=dict(sample(button),scanned=502,captured=500,truncated=True)
        doc["components"]=[link(i+1) for i in range(500)]
        doc["componentInventory"]=dict(schemaVersion="component-inventory/1",scanned=501,captured=501,
                                       truncated=False,gaps=[],components=[dict(c,visible=True) for c in doc["components"]]+[other])
        mapping={button["selector"]:dict(objectId="save",styleIds=["action"]),
                 other["selector"]:dict(objectId="next",styleIds=["link"])}
        snapshot=deepcopy(doc)
        rows=object_capture.objects(doc,mapping)
        self.assertEqual(len(rows),502)
        self.assertEqual(rows[0]["buttonFacts"],geometry())
        self.assertEqual(rows[0]["anchor"],"save")
        self.assertFalse(rows[-1]["button"])
        self.assertEqual(rows[-1]["objectId"],"next")
        self.assertEqual(rows[-1]["styles"],other["styles"])
        self.assertEqual(rows[1]["styleIds"],[])
        self.assertEqual(doc,snapshot)
        for field,val in (("scanned",2),("truncated",True),("gaps",["frame"])):
            doc=deepcopy(snapshot)
            doc["componentInventory"][field]=val
            with self.assertRaises(ValueError): object_capture.objects(doc,mapping)
        with self.assertRaises(ValueError): object_capture.objects(dict(snapshot,scanned=504),mapping)
        mapping[button["selector"]]["objectId"]="different"
        with self.assertRaises(ValueError): object_capture.objects(snapshot,mapping)

    def test_audit_checks_buttons_past_generic_cutoff(self):
        button=control(1,buttonFacts=geometry(clipped=True))
        doc=dict(sample(button),scanned=501,captured=500,truncated=True)
        doc["components"]=[link(i+1) for i in range(500)]
        report=verify_buttons.audit(doc)
        self.assertFalse(report["ready"])
        self.assertEqual(report["results"][0]["problems"],["clipping"])


class DimensionAgreement(TestCase):
    def test_conflict_on_one_button_keeps_only_that_button_open(self):
        for origin in ('preview','inventory','preview-only'):
            for key in ('width','height'):
                with self.subTest(origin=origin, key=key):
                    fixture=Review()
                    fixture.setUp()
                    self.addCleanup(fixture.doCleanups)
                    f=fixture.fixture
                    preview,record=fixture.components[1],f.controls[1]
                    box=dict(x=0,y=0,width=120,height=44)
                    preview['bounds']=box.copy()
                    if origin!='preview-only':
                        record['bounds']=box.copy()
                    (record if origin=='inventory' else preview)['bounds'][key] -= 5
                    before=deepcopy(f.sample)
                    summary,rows=f.result()
                    self.assertEqual(summary['buttonsVerified'],3)
                    self.assertFalse(summary['scopeKnown'])
                    self.assertEqual(rows[1]['status'],'unverified')
                    report=verify_buttons.audit(f.sample)
                    self.assertFalse(report['ready'])
                    self.assertEqual(report['results'][1]['status'],'Unverified')
                    self.assertIsNone(object_capture.objects(f.sample,{})[1]['buttonFacts'])
                    self.assertEqual(f.sample,before)

    def test_rounding_invalid_bounds_and_legacy_observations(self):
        for width,expected in [(120.5,True),(120.51,False),(None,False),(True,False),(float('nan'),False)]:
            for legacy in (True,False):
                with self.subTest(width=width,legacy=legacy):
                    doc=sample(control(1,buttonFacts=geometry()))
                    doc.update(truncated=False,components=[dict(id='save',tag='button',
                        selector=control(1)['selector'],bounds=dict(width=width,height=44),buttonFacts=geometry())])
                    if legacy:
                        del doc['buttonInventory']
                    self.assertEqual(verify_buttons.audit(doc)['ready'],expected)

    def test_inventory_beyond_preview_and_opposite_rounding(self):
        row=control(1,buttonFacts=geometry(),bounds=dict(x=0,y=0,width=119.5,height=44))
        doc=dict(sample(row),truncated=False)
        doc['components']=[dict(tag='button',selector=row['selector'],bounds=dict(width=120.5,height=44))]
        self.assertFalse(verify_buttons.audit(doc)['ready'])
        doc.update(components=[],truncated=True)
        row['bounds']['width']=60
        self.assertEqual(verify_buttons.audit(doc)['results'][0]['status'],'Unverified')
