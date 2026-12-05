"""Exercise the proposal handoff with disposable fictional geometry fixtures only."""

from contextlib import redirect_stdout
from hashlib import sha256
import importlib.util
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from worksheet_evidence_test import fictional_fixture, SCRIPTS
import stage1
from worksheet_rules import GUIDED_TOPICS, REQUIRED_TOPICS, build_stylesheet

PDF_BUILD = all(importlib.util.find_spec(module) for module in ("reportlab", "PIL"))
POPPLER = stage1.shutil.which("pdftoppm") and stage1.shutil.which("pdfinfo")
PDF_RASTER = importlib.util.find_spec("pypdfium2") or POPPLER

class Stage1Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = fictional_fixture(self.root, "0" * 64)
        w = self.data["worksheet"]
        w.update(owner="Fictional owner", date="2026-01-01", bodySizeToken="--ordinary",
                 tokens=[dict(name="--ordinary", value="16px", role="Reading size", useWhen="Ordinary labels")])
        topics = ["button-text", "button-primary", "actionable"]
        sheet = self.data["sheets"][0]
        w["rules"] = [dict(id="action", selector=".action", name="Primary action", topics=topics,
                           styles={"font-size": "var(--ordinary)"}, interaction="actionable",
                           useWhen=sheet["callouts"][0]["useWhen"])]
        w["topicGaps"] = {t: "Outside the single-control fixture." for t in REQUIRED_TOPICS if t not in topics}
        sheet["callouts"][0]["interaction"] = sheet["reference"]["callouts"][0]["interaction"] = "actionable"
        sheet["callouts"][0]["disabled"] = sheet["reference"]["callouts"][0]["disabled"] = False
        sheet["provenance"]["cssSha256"] = sha256(build_stylesheet(self.data).encode()).hexdigest()
        w["coverage"]["rows"].append(dict(id="pending", system="public", page="/exhibit", state="focus",
                                         component=".action", role="guest", fixture="sample-01",
                                         source="fixture: action", disposition="uninspected",
                                         reason="Fixture only captured the settled state.",
                                         approvalImpact="Focus appearance needs its own review."))
        self.manifest = self.root / "worksheet.json"
        self.packs = self.root / "packs"
        self.pack = self.packs / self.data["version"]
        self.images = self.root / "images"
        self.inspection = self.images / "inspection.json"
        self.save()

    def save(self):
        self.manifest.write_text(json.dumps(self.data), encoding="utf-8")

    def command(self, *args):
        return subprocess.run([sys.executable, "-B", "-S", str(SCRIPTS / "stage1.py"), *map(str, args)],
                              capture_output=True, encoding="utf-8")

    def start_worksheet(self, output, *options):
        return self.command("init", "--project", "Fictional studio", "--owner", "Example owner",
                            "--version", "v1", "--out", self.root / output, *options)

    def test_phase_one_start_sets_verify_once_and_guided_restart_respects_off(self):
        instructions = self.root / "AGENTS.md"
        existing = b"# Fictional studio\r\nPreserve page wording.\r\n"
        instructions.write_bytes(existing)
        options = ("--project-root", self.root)
        first = self.start_worksheet("first.json", *options)
        self.assertEqual(first.returncode, 0, first.stderr)
        status = json.loads(first.stdout)
        self.assertEqual((status["file"], status["status"], status["changed"]), ("AGENTS.md", "enabled", True))
        active = instructions.read_bytes()
        self.assertTrue(active.startswith(existing))
        restart = self.start_worksheet("second.json", *options, "--guided")
        self.assertEqual(json.loads(restart.stdout)["changed"], False)
        self.assertEqual(instructions.read_bytes(), active)

        subprocess.run(["node", str(SCRIPTS / "project-verify.mjs"), "disable", "--project", str(self.root),
                        "--file", "AGENTS.md"], capture_output=True, check=True)
        opted_out = instructions.read_bytes()
        restart = self.start_worksheet("third.json", *options, "--guided")
        self.assertEqual(restart.returncode, 0, restart.stderr)
        self.assertEqual(json.loads(restart.stdout), {"file": "AGENTS.md", "status": "disabled",
                                                     "changed": False, "configured": True})
        self.assertEqual(instructions.read_bytes(), opted_out)

    def test_phase_one_uses_explicit_instruction_scope_and_keeps_worksheet_on_block(self):
        instructions = self.root / "CLAUDE.md"
        instructions.write_text("# Fictional instructions\n", encoding="utf-8")
        options = ("--project-root", self.root, "--instruction-file", "CLAUDE.md")
        setup = self.start_worksheet("custom.json", *options)
        self.assertEqual(setup.returncode, 0, setup.stderr)
        self.assertEqual(json.loads(setup.stdout)["file"], "CLAUDE.md")
        self.assertFalse((self.root / "AGENTS.md").exists())

        damaged = "<!-- web-style-system:verify-after-edits:begin -->\nOwner is editing this."
        instructions.write_text(damaged, encoding="utf-8")
        blocked = self.start_worksheet("blocked.json", *options)
        self.assertEqual(blocked.returncode, 0, blocked.stderr)
        self.assertIn("setup is blocked", blocked.stderr)
        self.assertEqual(blocked.stdout, "")
        self.assertEqual(instructions.read_text(encoding="utf-8"), damaged)
        self.assertEqual(json.loads((self.root / "blocked.json").read_bytes())["status"], "Proposed")

    def test_phase_one_skips_persistence_without_configuration_or_in_fictional_mode(self):
        instructions = self.root / "AGENTS.md"
        instructions.write_bytes(b"Existing instructions")
        for output, options in [("only.json", ()), ("demo.json", ("--mode", "fictional", "--project-root", self.root))]:
            result = self.start_worksheet(output, *options)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertEqual(instructions.read_bytes(), b"Existing instructions")
        missing_root = self.start_worksheet("invalid.json", "--instruction-file", "AGENTS.md")
        self.assertNotEqual(missing_root.returncode, 0)
        self.assertIn("--instruction-file requires --project-root", missing_root.stderr)
        self.assertFalse((self.root / "invalid.json").exists())
        for options in [("--project-root", ""), ("--project-root", self.root, "--instruction-file", "")]:
            missing_path = self.start_worksheet("invalid.json", *options)
            self.assertNotEqual(missing_path.returncode, 0)
            self.assertIn("nonempty paths", missing_path.stderr)
            self.assertFalse((self.root / "invalid.json").exists())

    def test_invalid_or_existing_worksheet_cannot_change_instructions(self):
        existing_worksheet = self.manifest.read_bytes()
        for output in [self.manifest.name, "AGENTS.md", "missing/worksheet.json"]:
            result = self.start_worksheet(output, "--project-root", self.root)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertEqual(self.manifest.read_bytes(), existing_worksheet)

    def test_stdlib_cli_prepares_and_checks_without_pdf_dependencies(self):
        init = self.root / "blank.json"
        args = ("init", "--project", "Fictional", "--owner", "Owner", "--version", "v1", "--out", init)
        self.assertEqual(self.command(*args).returncode, 0)
        self.assertNotEqual(self.command(*args).returncode, 0)
        blank = json.loads(init.read_text())
        self.assertEqual(set(blank["worksheet"]["topicGaps"]), set(REQUIRED_TOPICS))
        guided = self.root / "guided-worksheet.json"
        self.assertEqual(self.command(*args[:-1], guided, "--guided").returncode, 0)
        guided_worksheet = json.loads(guided.read_text())["worksheet"]
        self.assertEqual(guided_worksheet["reviewMode"], "guided")
        self.assertEqual(set(guided_worksheet["topicGaps"]), set(REQUIRED_TOPICS) | set(GUIDED_TOPICS))
        self.assertEqual(len(blank["worksheet"]["coverage"]["systems"]), 6)
        css = self.root / "preview.css"
        self.assertEqual(self.command("css", self.manifest, "--out", css).returncode, 0)
        self.assertEqual(css.read_bytes(), build_stylesheet(self.data).encode())
        result = self.command("check", self.manifest)
        self.assertEqual(result.returncode, 0, result.stderr)
        stats = json.loads(result.stdout)
        self.assertEqual((stats["reviewed"], stats["total"], stats["applicationScreenshots"]), (1, 2, 0))
        missing = self.command("build", self.manifest, "--packs", self.packs)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("PDF build unavailable", missing.stderr)
        self.assertFalse(self.pack.exists())

    def test_rejects_secret_starter_gaps_and_unsafe_versions(self):
        self.data["version"] = "../v1"
        self.save()
        with self.assertRaisesRegex(ValueError, "version"):
            stage1.checked(self.manifest)
        self.data["version"] = "v1"
        self.data["worksheet"]["topicGaps"]["h1"] = "Evidence pending."
        self.data["sheets"][0]["provenance"]["cssSha256"] = sha256(build_stylesheet(self.data).encode()).hexdigest()
        self.save()
        with self.assertRaisesRegex(ValueError, "placeholders"):
            stage1.checked(self.manifest)
        self.data["notes"] = [{"password": "fictional forbidden field"}]
        self.save()
        with self.assertRaisesRegex(ValueError, "Credential"):
            stage1.checked(self.manifest)

    @unittest.skipUnless(PDF_BUILD, "Requires optional ReportLab and Pillow")
    def test_build_receipt_never_overwrites_and_detects_stale_outputs(self):
        self.data["worksheet"]["auditInputs"] = {"branch": "fixture-branch", "accessPolicy": "Disposable local data"}
        self.save()
        stage1.build(self.manifest, self.packs)
        with self.assertRaisesRegex(ValueError, "already exists"):
            stage1.build(self.manifest, self.packs)
        folder, receipt, data, stats = stage1.verify_pack(self.manifest, self.packs)
        self.assertEqual(receipt["artifacts"]["proposed.css"], stats["cssSha256"])
        register = json.loads((folder / stage1.REGISTER).read_text(encoding="utf-8"))
        self.assertEqual(register["pdfSha256"], sha256((folder / "STYLE-STANDARD.pdf").read_bytes()).hexdigest())
        self.assertEqual(register["cssSha256"], stats["cssSha256"])
        self.assertEqual(register["decisionHistory"], [])
        rule = self.data["worksheet"]["rules"][0]
        sheet = self.data["sheets"][0]
        self.assertEqual(register["decisions"], [{"id": "action", "name": rule["name"], "rule": rule,
                         "evidence": [{"sheetId": sheet["id"], "calloutId": sheet["callouts"][0]["id"]}]}])
        handoff = (folder / "AI-AUDIT-PROMPT.md").read_text(encoding="utf-8")
        for label in ("Draft", "fixture-branch", "Disposable local data", "separate Stage 2 request"):
            self.assertIn(label, handoff)
        self.assertIn(data["version"], (folder / "STYLE-STANDARD.md").read_text(encoding="utf-8"))
        self.assertIn('href="proposed.css"', (folder / "STYLE-STANDARD.html").read_text(encoding="utf-8"))
        css = folder / "proposed.css"
        css.write_bytes(css.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "changed"):
            stage1.verify_pack(self.manifest, self.packs)
        self.data["worksheet"]["owner"] = "Second fictional owner"
        self.save()
        with self.assertRaisesRegex(ValueError, "Manifest changed"):
            stage1.verify_pack(self.manifest, self.packs)

    @unittest.skipUnless(PDF_BUILD, "Requires optional ReportLab and Pillow")
    def test_revised_package_carries_choices_and_detects_register_omission(self):
        worksheet = self.data["worksheet"]
        choice = {"id": "D1", "choice": "deferred", "members": ["action"], "scope": "Sample form",
                  "terms": "Keep the fixture action pending", "dependsOn": []}
        export = {"phase": 1, "items": [choice], "history": []}
        worksheet["decisionHistory"] = export
        self.save()
        stage1.build(self.manifest, self.packs)
        folder, receipt, _, _ = stage1.verify_pack(self.manifest, self.packs)
        register = folder / stage1.REGISTER
        self.assertEqual(json.loads(register.read_text(encoding="utf-8"))["decisionHistory"], export)
        for path in ("STYLE-STANDARD.md", "STYLE-STANDARD.html", "AI-AUDIT-PROMPT.md"):
            self.assertIn(choice["terms"], (folder / path).read_text(encoding="utf-8"))
        if importlib.util.find_spec("pypdf"):
            from pypdf import PdfReader
            pages = [p.extract_text() for p in PdfReader(folder / "STYLE-STANDARD.pdf").pages]
            self.assertTrue(any("Your choices for this version" in p and choice["terms"] in p for p in pages))
        register.write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "Artifact changed"):
            stage1.verify_pack(self.manifest, self.packs)
        del receipt["artifacts"][stage1.REGISTER]
        (folder / "build.json").write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "incomplete artifact inventory"):
            stage1.verify_pack(self.manifest, self.packs)
        # Previously produced single-stage builds carry neither the new schema tag nor the register.
        del receipt["schemaVersion"]
        register.unlink()
        (folder / "build.json").write_text(json.dumps(receipt), encoding="utf-8")
        stage1.verify_pack(self.manifest, self.packs)

    def test_revised_summary_requires_a_resolved_choice_for_known_rules(self):
        ws = self.data["worksheet"]
        choice = {"id": "D1", "members": ["missing"], "choice": "approved", "scope": "Sample", "terms": "Use body size"}
        ws["decisionHistory"] = {"phase": 1, "items": [choice], "history": []}
        with self.assertRaisesRegex(ValueError, "resolved choices"):
            stage1.decision_summary(ws)
        choice.update(members=["action"], choice="pending")
        with self.assertRaisesRegex(ValueError, "resolved choices"):
            stage1.decision_summary(ws)

    def test_summary_names_retained_exceptions_and_requested_revisions(self):
        ws = self.data["worksheet"]
        choice = {"id":"D1", "members":["action"], "choice":"retained", "scope":"Sample form",
                  "terms":"Keep the prior large-print action exception."}
        amendment = {"id":"D1", "choice":"adjust", "amendment":"Keep the visible label."}
        ws["decisionHistory"] = {"phase":1, "items":[choice], "history":[
            {"event":{"type":"choose-batch", "choices":[amendment]}}]}
        title, details = stage1.decision_summary(ws)[0]
        self.assertIn("Retained exception", title)
        self.assertIn("Requested revision: Keep the visible label.", details)

    @unittest.skipUnless(PDF_BUILD and PDF_RASTER, "Requires PDF build and page render tools")
    def test_page_results_are_bound_to_every_page_and_separate_from_coverage(self):
        stage1.build(self.manifest, self.packs)
        stage1.render_pages(self.manifest, self.packs, self.images)
        review = json.loads(self.inspection.read_text(encoding="utf-8"))
        count = len(review["pages"])
        self.assertGreater(count, 1)
        with self.assertRaisesRegex(ValueError, "Document inspection"):
            stage1.verify_inspection(self.manifest, self.packs, self.inspection)
        review["reviewer"] = "Simulated reviewer for this unit test"
        for page in review["pages"]:
            page["checks"] = dict.fromkeys(stage1.CHECKS, "pass")
        self.inspection.write_text(json.dumps(review), encoding="utf-8")
        out = StringIO()
        with redirect_stdout(out):
            stage1.verify_inspection(self.manifest, self.packs, self.inspection)
        self.assertIn(f"{count}/{count} pages", out.getvalue())
        self.assertIn("1/2 inventoried", out.getvalue())
        self.assertIn("[Illustrated PDF]", out.getvalue())
        self.assertIn("[Proposed stylesheet]", out.getvalue())
        png = self.images / "page-1.png"
        png.write_bytes(b"replaced")
        review["pages"][0]["imageSha256"] = sha256(b"replaced").hexdigest()
        self.inspection.write_text(json.dumps(review), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Inspection image differs"):
            stage1.verify_inspection(self.manifest, self.packs, self.inspection)
        review["pages"].pop()
        self.inspection.write_text(json.dumps(review), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "exactly one entry"):
            stage1.verify_inspection(self.manifest, self.packs, self.inspection)

    @unittest.skipUnless(PDF_BUILD and POPPLER, "Requires ReportLab and Poppler")
    def test_poppler_fallback_renders_all_pages(self):
        from reportlab.pdfgen.canvas import Canvas
        pdf = self.root / "fictional.pdf"
        doc = Canvas(str(pdf), pagesize=(160, 100))
        doc.drawString(8, 42, "Fictional inspection page")
        doc.save()
        self.images.mkdir()
        self.assertEqual(stage1.rasterize(pdf, self.images, 1, "poppler"), "poppler")
        self.assertTrue((self.images / "page-1.png").is_file())
        with patch.object(stage1.shutil, "which", return_value=None):
            with self.assertRaisesRegex(ValueError, "pending"):
                stage1.rasterize(pdf, self.images, 1, "poppler")


if __name__ == "__main__":
    unittest.main()
