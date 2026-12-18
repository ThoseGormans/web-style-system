"""CLI integration using two disposable fictional proposals and simulated owner replies."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from pathlib import Path
import subprocess
import sys
import unittest

import stage1_test
from guided_packages_test import attest_for_fixture
from guided import pdf_page_text
from worksheet_evidence_test import SCRIPTS
from worksheet_rules import GUIDED_TOPICS, build_stylesheet
import stage1


@unittest.skipUnless(stage1_test.PDF_BUILD and stage1_test.PDF_RASTER, "PDF build and raster tools required")
class GuidedJourneyTests(unittest.TestCase):
    def test_owner_can_resume_on_another_turn_and_start_only_the_approved_audit(self):
        self.journey()

    def test_earlier_guided_build_can_resume_and_freeze_unchanged_artifacts(self):
        self.journey(archived=True)

    def test_fresh_assistant_reads_current_handoff_and_verifies_frozen_draft(self):
        self.journey(held=True)

    def test_independent_ledger_reaches_the_new_chat_and_scoped_seed(self):
        self.journey(held=True, inventory=True)

    def journey(self, archived=False, held=False, inventory=False):
        if inventory:
            from phase1_inventory_test import Discovery
            scenario = Discovery()
            scenario.setUp()
            self.addCleanup(scenario.doCleanups)
            scenario.add_surface("other","/other")
            scenario.bind()
            scenario.review(0)
            fixture = scenario.f
        else:
            fixture = stage1_test.Stage1Tests()
            fixture.setUp()
            self.addCleanup(fixture.doCleanups)
        root = fixture.root
        checkpoint = root / "private" / "review.json"
        owner = fixture.data["worksheet"]["owner"]
        scope = "One fictional exhibit"
        worksheet = fixture.data["worksheet"]
        worksheet.update(reviewMode="guided")
        worksheet["topicGaps"].update({topic: "Outside the fictional control fixture." for topic in GUIDED_TOPICS})

        def cli(script, *args, succeeds=True):
            run = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *map(str, args)],
                                 cwd=root, capture_output=True, encoding="utf-8")
            if succeeds:
                self.assertEqual(run.returncode, 0, run.stderr)
                return json.loads(run.stdout) if run.stdout.strip() else None
            self.assertNotEqual(run.returncode, 0)

        def guided(command, *args, **kwargs):
            return cli("guided.py", command, checkpoint, *args, **kwargs)

        def event(kind, **fields):
            entry = root / "next-event.json"
            revision = guided("status")["revision"]
            entry.write_text(json.dumps(dict(type=kind, atRevision=revision, **fields)), encoding="utf-8")
            return guided("event", entry)

        def build(version):
            fixture.data["version"] = version
            fixture.data["sheets"][0]["provenance"]["cssSha256"] = sha256(build_stylesheet(fixture.data).encode()).hexdigest()
            manifest = root / (version + ".json")
            manifest.write_text(json.dumps(fixture.data), encoding="utf-8")
            images = root / ("pages-" + version)
            with redirect_stdout(StringIO()):
                stage1.build(manifest, fixture.packs)
                if archived:
                    # This example uses every token, so its CSS is identical under both build contracts.
                    path = fixture.packs / version / "build.json"
                    build_record = json.loads(path.read_text(encoding="utf-8"))
                    build_record["schemaVersion"] = "stage1-build/2"
                    path.write_text(json.dumps(build_record), encoding="utf-8")
                stage1.render_pages(manifest, fixture.packs, images)
            inspection = images / "inspection.json"
            attest_for_fixture(inspection)
            return dict(folder="packs/" + version, manifest=manifest.name,
                        inspection=inspection.relative_to(root).as_posix())

        guided("init", "--root", root, "--owner", owner)
        if inventory:
            event("inventory", receipt=scenario.ref)
        first = build("fiction-1")
        group = dict(id="D-01", name="Action label size", members=["action"], scope=scope, terms="16px label")
        event("present", bundle=first, items=[group])
        receipt = json.loads((root / first["inspection"]).read_text(encoding="utf-8"))
        pdf = root / first["folder"] / "STYLE-STANDARD.pdf"
        page = next(row["page"] for row in receipt["pages"]
                    if "CONTROL SPECIMENS" in pdf_page_text(pdf, row["page"]))
        event("show", id="D-01", visual="proposed.png", pdfPage=page)
        event("choose", id="D-01", choice="approve", reply="Yes", messageRef="fictional-message-1")
        guided("approval", 1, succeeds=False)

        worksheet["decisionHistory"] = guided("decisions")
        final = build("fiction-2")
        result = event("final", bundle=final)
        self.assertIn("directly to Phase 2", result["question"])
        if archived:
            guided("stop", "--message", "Stop")
            self.assertEqual(guided("resume", "--message", "Resume")["package"], result["package"])
        if held:
            event("checkpoint", completed=["Decisions"], remaining=["Audit this exhibit"],
                  handoffContext=dict(project=fixture.data["project"]["name"], branch="museum",
                                      auditOnly=True, restrictions=["Existing checkout only"]))
            draft = root/final["folder"]/"AI-AUDIT-PROMPT.md"
            original = draft.read_bytes()
            response = event("approve", reply="I approve the exact standard only", messageRef="approved",
                             ids=["action"], scope=scope, advance=False,
                             **({"conditions":{"action":[scenario.rows[0]["id"]]}} if inventory else {}))
            card = response["continuation"]
            self.assertIn("Continue in this chat", card["ownerReply"])
            self.assertIn("Start a new chat or switch assistants", card["ownerReply"])
            self.assertIn("Proceed to Phase 2, audit only.", card["ownerReply"])
            self.assertEqual(card, guided("status")["continuation"])
            full = Path(card["handoffPath"])
            body = full.read_text(encoding="utf-8")
            self.assertIn(full.as_uri(), card["ownerReply"])
            self.assertIn(sha256(original).hexdigest(), body)
            for value in ("AI-AUDIT-PROMPT.md", "STYLE-STANDARD.pdf", "proposed.css", "DECISION-REGISTER.json",
                          scope, "action", "Audit this exhibit", "museum", "Existing checkout only"):
                self.assertIn(value, body)
            if inventory:
                self.assertIn("could not check every", card["ownerReply"])
                self.assertEqual(response["approvals"]["1"]["bundle"]["coverage"]["reviewed"], 1)
                self.assertEqual(response["approvals"]["1"]["bundle"]["coverage"]["total"], 2)
                self.assertIn("inventory.json", body)
                self.assertIn(scenario.rows[1]["resume"], body)
            self.assertEqual(draft.read_bytes(), original)
            cli("guided_packages.py", "seed", checkpoint, "--phase", 2, "--out", root/"denied.json", succeeds=False)
            selection = event("proceed", reply=card["shortReply"], messageRef="owner-audit")
        else:
            selection = event("approve", reply="Yes", messageRef="fictional-message-2",
                              ids=["action"], scope=scope, advance=True)
        self.assertEqual(selection["continuation"]["mode"], "continue")
        self.assertNotIn("shortReply", selection["continuation"])
        self.assertNotIn("handoffPath", selection["continuation"])
        self.assertEqual((selection["phase"], selection["step"]), (2, "audit"))
        approval = guided("approval", 1)
        self.assertEqual(approval["bundle"], result["package"])
        for key, name in [("css", "proposed.css"), ("pdf", "STYLE-STANDARD.pdf")]:
            digest = sha256((root / final["folder"] / name).read_bytes()).hexdigest()
            self.assertEqual(approval["bundle"]["artifacts"][key]["sha256"], digest)
        self.assertTrue((root / first["folder"] / "STYLE-STANDARD.pdf").is_file())

        seed_path = root / "audit-seed.json"
        seed_args = ("seed", checkpoint, "--phase", 2, "--out", seed_path)
        guided("stop", "--message", "Stop")
        cli("guided_packages.py", *seed_args, succeeds=False)
        self.assertFalse(seed_path.exists())
        self.assertTrue(guided("status")["stopped"])
        guided("resume", "--message", "Please resume")
        cli("guided_packages.py", *seed_args)
        seed = json.loads(seed_path.read_text(encoding="utf-8"))
        self.assertEqual([rule["id"] for rule in seed["style"]["rules"]], ["action"])
        self.assertEqual({row["disposition"] for row in seed["inventory"]}, {"not-inspected"})
        if inventory:
            self.assertEqual(len(seed["inventory"]),2)
            self.assertEqual(seed["inventory"][1]["consumer"],"other")
            self.assertEqual(seed["style"]["rules"][0]["conditions"], [scenario.rows[0]["id"]])
            self.assertFalse(seed["phase1"]["editAuthorized"])
