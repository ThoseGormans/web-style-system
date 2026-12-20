"""Evidence and allow-list tests for the list-control extension."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/web-style-system/scripts'))
import list_controls as lc


SPEC = dict(component="table", variant="shared", records="[data-record]",
            controls=dict(previous="#previous", next="#next", range="#range", current="#current"),
            expected=dict(ids=["r1", "r2"], total=3, page=1, size=2,
                          labels=dict(previous="Previous", next="Next")))


class Lists(unittest.TestCase):
    def test_discovery_only_reports_candidate_roles(self):
        found = lc.discover('<input type="search" value="private"><select id="page-size"></select>'
                            '<button aria-label="Clear filters"></button><th aria-sort="ascending">'
                            '<button>Private record</button></th><script>"<select id=page>"</script>')
        self.assertEqual([r["role"] for r in found], ["search","size","clear","sort"])
        self.assertNotIn("private", str(found).lower())

    def setUp(self):
        self.ref = {role: dict(count=1, bounds=[0, 10, 44, 44], order=i, visible=True, fit=True,
                               style={k: '16px' for k in lc.PROPERTIES}, checks={k: True for k in lc.tests(role)})
                    for i, role in enumerate(SPEC["controls"])}
        self.observed = deepcopy(self.ref)

    def rows(self):
        return lc.grade("orders:Pager", SPEC, self.observed, self.ref)

    def test_valid(self):
        self.assertTrue(lc.valid(SPEC))
        for changes in [dict(page=True), dict(size=0), dict(ids=["r1","r1"]), dict(ids=["r1"]),
                        dict(total=0), dict(sort="ascending"), dict(options=[2])]:
            self.assertFalse(lc.valid(dict(SPEC, expected=dict(SPEC["expected"], **changes))))
        self.assertFalse(lc.valid(dict(SPEC, controls=dict(SPEC["controls"], next="input"))))

    def test_filter_options_names_and_clear_are_scoped(self):
        controls = dict(SPEC["controls"], filter="#filter", clear="#clear", results="#results")
        state = dict(SPEC["expected"], filter="all", filterOptions=["all","Gold"],filterLabels=["All","Gold"],
                     names={"filter":"Team"}, labels=dict(SPEC["expected"]["labels"], clear="Clear"))
        spec = dict(SPEC, controls=controls, expected=state)
        self.assertTrue(lc.valid(spec))
        for change in (dict(filter="missing"), dict(filterOptions=[]), dict(filterOptions=["all","all"]),
                       dict(names={"page":"Page"}), dict(names={"filter":""})):
            self.assertFalse(lc.valid(dict(spec, expected=dict(state, **change))))

    def test_absent_optional_not_a_mismatch(self):
        rows = self.rows()
        self.assertEqual({r['role'] for r in rows if r['status']=='Match'}, set(SPEC['controls']))
        self.assertEqual({r['role'] for r in rows if r['behavior']=='Absent'},
                         {'page','size','filter','search','sort','clear','results'})
        self.assertTrue(lc.repairable(rows, []))

    def test_missing_and_unknown_are_distinct(self):
        self.observed["next"] = dict(count=0)
        self.observed.pop("range")
        rows = {r["role"]: r for r in self.rows()}
        self.assertEqual(rows["next"]["status"], "Adjust")
        self.assertEqual(rows["next"]["behavior"], "Unverified")
        self.assertEqual(rows["range"]["status"], "Unverified")
        self.assertFalse(lc.repairable(self.rows(), []))

    def test_only_matching_source_property_may_be_repaired(self):
        self.observed["next"]["style"]["font-size"]="14px"
        check = dict(selector="#next", outcome="Adjust", differences=["font-size"],
                     observed={"font-size":"14px"}, expected={"font-size":"16px"})
        self.assertTrue(lc.repairable(self.rows(), [check]))
        self.assertFalse(lc.repairable(self.rows(), [dict(check, selector="#previous")]))
        self.assertFalse(lc.repairable(self.rows(), [dict(check, expected={"font-size":"12px"})]))
        self.observed["previous"]["bounds"][0] = 10
        self.assertFalse(lc.repairable(self.rows(), [check]))

    def test_wrong_ids_cannot_be_approved_by_reference(self):
        self.observed["range"]["checks"]["records"] = False
        self.ref = deepcopy(self.observed)
        row = next(r for r in self.rows() if r['role']=='range')
        self.assertEqual(row["behavior"], "Adjust")
        self.assertEqual(row["status"], "Unverified")  # The reference itself fails the approved ID sequence.
        self.assertFalse(lc.repairable(self.rows(), []))

    def test_incomplete_or_malformed_evidence_blocks(self):
        for value in [None, {}, [], False, dict(count=True)]:
            self.ref["previous"] = value
            self.assertFalse(lc.repairable(self.rows(), []))
        self.observed = None
        self.assertTrue(all(r["status"] in ("Unverified","Absent") for r in self.rows()))
