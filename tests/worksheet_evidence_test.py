"""Disposable fictional raster fixtures for Stage 1 accounting and provenance checks."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/web-style-system/scripts"
sys.path.insert(0, str(SCRIPTS))
from worksheet_evidence import PRESERVATION_FIELDS, SYSTEMS, mark_inspection_raster, validate_evidence


def fictional_png(path, fill, width=192, height=96):
    """A synthetic colored rectangle for geometry tests; no application is involved."""
    def chunk(name, payload):
        return struct.pack(">I", len(payload)) + name + payload + struct.pack(">I", zlib.crc32(name + payload))
    raw = b"".join(b"\0" + b"".join(
        bytes(fill if 12 <= x < 140 and 18 <= y < 54 else (248, 248, 248))
        for x in range(width)) for y in range(height))
    image = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0))
    image += chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    path.write_bytes(image)
    return sha256(image).hexdigest()


def fictional_fixture(root, css_hash):
    """A valid evidence section with one illustrated control and one current inventory row."""
    css_view = {"width": 192, "height": 96}
    info = dict(origin="fictional-render", system="public", page="/exhibit",
                kind="browser-capture", engine="fictional raster fixture", renderer="fixture-v1",
                role="guest", fixture="sample-01", theme="day", scroll={"x": 0, "y": 0},
                components=[".action"], measurement="computed", result="accepted")
    proposed = dict(info, imageSha256=fictional_png(root / "proposed.png", (35, 101, 121)), cssSha256=css_hash)
    current = dict(info, imageSha256=fictional_png(root / "current.png", (32, 67, 83)))
    obj = dict(id="action", title="Primary action", ruleId="action", selector=".action",
               bounds=dict(x=12, y=18, width=128, height=36),
               useWhen="Run the available action in the fictional example",
               styles={"font-family": "sans-serif", "font-size": "16px", "font-weight": "600",
                       "color": "#ffffff", "text-align": "start"})
    ref = dict(label="Current fictional render", state="populated", viewport=css_view.copy(),
               image="current.png", provenance=current, callouts=[deepcopy(obj)])
    sheet = dict(id="show-action", title="Fictional action example", status="Proposed",
                 page="/exhibit", state="populated", presentation="specimens-only", image="proposed.png",
                 viewport=css_view.copy(), provenance=proposed, reference=ref, callouts=[obj])
    systems = {s: {"inventory": "absent", "basis": "Outside this fixture's authored presentation systems"}
               for s in SYSTEMS}
    systems["public"] = {"inventory": "enumerated", "basis": "Single fixture view"}
    row = dict(id="front/action", system="public", page="/exhibit", component=".action",
               state="populated", role="guest", fixture="sample-01", viewport=css_view.copy(),
               source="fixture: action", disposition="reviewed", sheet="show-action")
    return dict(schemaVersion="1.0", title="Fictional evidence check", status="Proposed", version="fixture-1",
                project={"name": "Fictional fixture"}, sheets=[sheet], worksheet=dict(
                    evidenceMode="fictional", coverage=dict(scope="full", systems=systems, rows=[row])))


class WorksheetEvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.digest = sha256(b"/* fictional stylesheet */\n").hexdigest()
        self.data = fictional_fixture(self.root, self.digest)
        self.sheet = self.data["sheets"][0]
        self.coverage = self.data["worksheet"]["coverage"]
        self.row = self.coverage["rows"][0]

    def validate(self):
        return validate_evidence(self.data, self.root, self.digest)

    def test_caption_is_bound_to_observed_viewport_state_and_raster_scale(self):
        self.data["worksheet"]["captureProtocol"] = "measured/1"
        for side in (self.sheet, self.sheet["reference"]):
            side["provenance"].update(viewport=deepcopy(side["viewport"]), state=side["state"], rasterScale=1)
        self.assertEqual(self.validate()["matchedPairs"], 1)
        # Both captions can repeat the same incorrect width while the captured ratio stays identical.
        self.sheet["viewport"] = self.sheet["reference"]["viewport"] = {"width": 384, "height": 192}
        with self.assertRaisesRegex(ValueError, "Caption viewport"):
            self.validate()
        self.sheet["viewport"] = self.sheet["reference"]["viewport"] = {"width": 192, "height": 96}
        self.sheet["state"] = "loading"
        with self.assertRaisesRegex(ValueError, "Caption state"):
            self.validate()
        self.sheet["state"] = "populated"
        self.sheet["provenance"]["rasterScale"] = 2
        with self.assertRaisesRegex(ValueError, "Image pixels"):
            self.validate()

    def test_complete_fixture_does_not_claim_application_scope_or_screenshots(self):
        result = self.validate()
        self.assertEqual((result["reviewed"], result["total"], result["matchedPairs"]), (1, 1, 1))
        self.assertTrue(result["complete"])
        self.assertFalse(result["siteWide"])
        self.assertEqual((result["applicationScreenshots"], result["fictionalCaptures"]), (0, 2))
        self.data["worksheet"]["evidenceMode"] = "application"
        with self.assertRaisesRegex(ValueError, "origin"):
            self.validate()

    def test_gap_does_not_disappear_when_the_only_reviewed_row_has_a_document(self):
        self.coverage["rows"].append(dict(self.row, id="back", page="/back", disposition="blocked",
                                          reason="Fixture unavailable", approvalImpact="Second view needs review"))
        self.coverage["rows"][1].pop("sheet")
        self.coverage["systems"]["email"].update(inventory="unknown", basis="Mail templates unavailable")
        result = self.validate()
        self.assertEqual((result["reviewed"], result["total"], result["unknownSystems"]), (1, 2, ["email"]))
        self.assertFalse(result["complete"])
        self.assertTrue(any("Second view needs review" in g for g in result["gaps"]))

    def test_owner_scope_change_has_separate_denominator(self):
        self.coverage["rows"].append(dict(self.row, id="later", state="empty", disposition="excluded",
                                          reason="Out of agreed scope", approvalImpact="Limit decision to populated view"))
        excluded = self.coverage["rows"][-1]
        del excluded["sheet"]
        with self.assertRaisesRegex(ValueError, "scope decision"):
            self.validate()
        excluded["ownerDecision"] = "Fictional scope decision S-1"
        result = self.validate()
        self.assertEqual((result["reviewed"], result["total"], result["excluded"]), (1, 1, 1))
        self.assertFalse(result["siteWide"])

    def test_shared_component_loading_record_or_engine_cannot_cover_other_condition(self):
        for key, value in (("page", "/different"), ("state", "loading"), ("role", "other"),
                           ("fixture", "empty"), ("engine", "different engine"), ("component", ".other")):
            with self.subTest(key=key):
                self.coverage["rows"].append(dict(self.row, id="second", **{key: value}))
                with self.assertRaisesRegex(ValueError, "Coverage"):
                    self.validate()
                self.coverage["rows"].pop()

    def test_reject_mismatches_stale_css_and_rejected_or_report_page_sources(self):
        ref = self.sheet["reference"]
        for receipt, key, bad, error in (
                (ref["provenance"], "renderer", "another renderer", "matching context"),
                (ref["provenance"], "theme", "night", "matching context"),
                (ref["provenance"], "scroll", {"x": 0, "y": 30}, "matching context"),
                (ref["provenance"], "scroll", {"x": 0, "y": 0, "container": ".other"}, "matching context"),
                (ref, "viewport", {"width": 384, "height": 192}, "matching context"),
                (ref, "state", "loading", "matching context"),
                (ref["provenance"], "kind", "worksheet-page", "capture kind"),
                (ref["provenance"], "result", "rejected", "capture result"),
                (ref["provenance"], "measurement", "source-only", "measurement"),
                (self.sheet["provenance"], "cssSha256", "a" * 64, "stale"),
                (ref["provenance"], "imageSha256", "0" * 64, "capture image|Capture image")):
            with self.subTest(key=key):
                old = receipt[key]
                receipt[key] = bad
                with self.assertRaisesRegex(ValueError, error):
                    self.validate()
                receipt[key] = old

    def test_source_only_or_proposed_only_cannot_support_current_inspection(self):
        self.sheet.pop("reference")
        self.sheet["comparisonGap"] = "No accepted current capture"
        with self.assertRaisesRegex(ValueError, "Current evidence"):
            self.validate()
        self.row.update(disposition="uninspected", reason="Current screenshot missing",
                        approvalImpact="Rule remains provisional")
        self.row.pop("sheet")
        result = self.validate()
        self.assertEqual((result["reviewed"], result["comparisonGaps"], result["matchedPairs"]), (0, 1, 0))
        self.assertFalse(result["complete"])

    def test_url_only_source_gap_keeps_combined_coverage_open(self):
        self.row.pop("source")
        self.row["sourceGap"] = "Repository unavailable on this URL-only run"
        result = self.validate()
        self.assertEqual((result["reviewed"], result["sourceGaps"]), (1, 1))
        self.assertFalse(result["complete"])

    def test_local_source_receipt_hash_containment_and_line_ranges(self):
        self.assertEqual(self.validate()["sourceReceipts"], 0)  # text binding only
        path = self.root / "binding.css"
        payload = b"/* fictional source excerpt */\n.action { font: inherit }\n"
        path.write_bytes(payload)
        receipt = dict(path=path.name, sha256=sha256(payload).hexdigest(), startLine=2, endLine=2)
        self.row["sourceEvidence"] = receipt
        self.assertEqual(self.validate()["sourceReceipts"], 1)
        for field, invalid, error in (("startLine", 0, "line range"), ("endLine", 3, "line range"),
                                       ("startLine", True, "line range"), ("path", "../out.txt", "escapes"),
                                       ("path", "missing.txt", "missing"), ("sha256", "a"*64, "SHA-256")):
            with self.subTest(field=field):
                self.row["sourceEvidence"] = dict(receipt, **{field: invalid})
                with self.assertRaisesRegex(ValueError, error):
                    self.validate()
        self.row["sourceEvidence"] = receipt
        path.write_bytes(payload + b"/* later revision */")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.validate()
        path.write_bytes(b"\xff\x00")
        with self.assertRaisesRegex(ValueError, "UTF-8"):
            self.validate()
        self.row.pop("source")
        self.row["sourceGap"] = "External repository unavailable"
        with self.assertRaisesRegex(ValueError, "source gap cannot claim"):
            self.validate()

    def test_both_independent_specimen_crops_must_fit(self):
        for side in (self.sheet, self.sheet["reference"]):
            with self.subTest(image=side["image"]):
                b = side["callouts"][0]["bounds"]
                orig = b["x"]
                b["x"] = -1
                with self.assertRaisesRegex(ValueError, "Partial specimen"):
                    self.validate()
                b["x"] = orig
        self.sheet["reference"]["callouts"][0]["bounds"]["x"] += 10
        self.assertEqual(self.validate()["matchedPairs"], 1)
        self.sheet["reference"]["callouts"][0]["id"] = "other-control"
        with self.assertRaisesRegex(ValueError, "corresponding IDs"):
            self.validate()

    def test_deduplicate_reused_capture_files_and_refuse_cross_page_relabeling(self):
        extra = deepcopy(self.sheet)
        extra["id"] = "repeated-detail"
        (self.root / "same-image.png").write_bytes((self.root / "proposed.png").read_bytes())
        extra["image"] = "same-image.png"
        self.data["sheets"].append(extra)
        self.assertEqual(self.validate()["fictionalCaptures"], 2)
        extra["page"] = extra["provenance"]["page"] = extra["reference"]["provenance"]["page"] = "/other"
        with self.assertRaisesRegex(ValueError, "reuse"):
            self.validate()

    def test_source_paths_and_attested_measurements_checked(self):
        for path in ("not-here.png", "../escape.png", "https://example.invalid/a.png"):
            with self.subTest(path=path):
                self.sheet["image"] = path
                with self.assertRaises(ValueError):
                    self.validate()
        self.sheet["image"] = "proposed.png"
        self.sheet["provenance"]["components"] = [".another-control"]
        with self.assertRaisesRegex(ValueError, "selectors tied"):
            self.validate()

    def test_renaming_a_worksheet_review_page_cannot_turn_it_into_an_application_capture(self):
        image = self.root / "current.png"
        mark_inspection_raster(image)
        renamed = image.rename(self.root / "renamed-evidence.png")
        self.sheet["reference"].update(image=renamed.name)
        self.sheet["reference"]["provenance"]["imageSha256"] = sha256(renamed.read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError, "PDF inspection pages"):
            self.validate()

    def test_raster_shape_must_support_the_declared_crop_and_each_object_needs_a_row(self):
        self.sheet["provenance"]["imageSha256"] = fictional_png(self.root / "proposed.png", (4, 10, 12), 192, 40)
        with self.assertRaisesRegex(ValueError, "aspect ratio"):
            self.validate()
        self.sheet["imageCssBounds"] = {"x": 0, "y": 18, "width": 192, "height": 40}
        self.sheet["reference"]["imageCssBounds"] = self.sheet["imageCssBounds"].copy()
        self.sheet["reference"]["provenance"]["imageSha256"] = fictional_png(self.root / "current.png", (4, 5, 9), 192, 40)
        self.sheet["provenance"]["components"].append(".other")
        with self.assertRaisesRegex(ValueError, "Unlinked illustrated object"):
            self.validate()

    def test_annotated_pairs_need_current_measurements_bounds_and_matching_control_role(self):
        self.sheet["presentation"] = "annotated"
        ref = self.sheet["reference"]
        current = ref.pop("callouts")
        with self.assertRaisesRegex(ValueError, "callouts"):
            self.validate()
        ref["callouts"] = current
        current[0]["bounds"]["x"] = 250
        with self.assertRaisesRegex(ValueError, "outside its source"):
            self.validate()
        current[0]["bounds"]["x"] = -3
        self.assertEqual(self.validate()["matchedPairs"], 1)  # Partial non-specimen target.
        current[0]["disabled"] = True
        self.sheet["callouts"][0]["disabled"] = False
        with self.assertRaisesRegex(ValueError, "disagree on disabled"):
            self.validate()

    def test_identical_bytes_cannot_silently_illustrate_two_different_measurements(self):
        ref = self.sheet["reference"]
        ref["image"] = self.sheet["image"]
        ref["provenance"]["imageSha256"] = self.sheet["provenance"]["imageSha256"]
        self.assertEqual(self.validate()["fictionalCaptures"], 1)  # Genuinely identical at this viewport.
        ref["callouts"][0]["styles"]["font-size"] = "12px"
        with self.assertRaisesRegex(ValueError, "Identical image bytes"):
            self.validate()

    def test_preservation_is_separate_from_visual_coverage_and_requires_each_digest_on_both_sides(self):
        result = self.validate()
        self.assertEqual((result["preservationReviewed"], result["preservationTotal"]), (0, 1))
        self.assertEqual((result["reviewed"], result["total"]), (1, 1))
        self.assertIn("preservation unverified", " ".join(result["gaps"]))
        signatures = dict.fromkeys(PRESERVATION_FIELDS, sha256(b"[]").hexdigest())
        signatures["wording"] = sha256(b'["Synthetic action"]').hexdigest()
        for side in (self.sheet, self.sheet["reference"]):
            side["provenance"]["preservation"] = signatures.copy()
        self.assertEqual(self.validate()["preservationReviewed"], 1)
        protected = self.sheet["reference"]["provenance"]["preservation"]
        del protected["icons"]
        self.assertIn("preservation unverified for icons", " ".join(self.validate()["gaps"]))
        protected["wording"] = sha256(b'["Different action"]').hexdigest()
        with self.assertRaisesRegex(ValueError, "Protected wording signature differs"):
            self.validate()
        protected["wording"] = "not a SHA-256"
        with self.assertRaisesRegex(ValueError, "SHA-256 digests"):
            self.validate()

    def test_email_or_pdf_output_is_classified_as_its_own_system(self):
        for system, kind in (("email", "email-output"), ("print", "print-output"),
                             ("generated-pdf", "generated-pdf-output")):
            with self.subTest(system=system):
                # Keep the synthetic origin explicit, including when a test changes
                # which presentation system its synthetic rectangle represents.
                self.coverage["systems"] = {s: dict(inventory="absent", basis="fixture design") for s in SYSTEMS}
                self.coverage["systems"][system]["inventory"] = "enumerated"
                self.row["system"] = system
                for side in (self.sheet, self.sheet["reference"]):
                    side["provenance"].update(system=system, kind=kind, measurement="output-inspection")
                result = self.validate()
                self.assertEqual(result["systems"][system]["reviewed"], 1)
                self.assertEqual(result["applicationScreenshots"], 0)
                self.sheet["provenance"]["kind"] = "worksheet-page"
                with self.assertRaisesRegex(ValueError, "capture kind"):
                    self.validate()


if __name__ == "__main__":
    unittest.main()
