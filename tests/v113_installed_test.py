"""Exercise the installed programs together. Use independent temporary copies and no live host."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class InstalledProject(unittest.TestCase):
    def test_upgrade_rechecks_adapter_without_resetting_review_or_approvals(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        project = folder / "application"
        src = folder / "checkout" / "skills" / "web-style-system"
        shutil.copytree(ROOT / "examples/verify-v2", project)
        shutil.copytree(ROOT / "skills/web-style-system", src, ignore=shutil.ignore_patterns("__pycache__"))
        installed = project / ".agents/skills/web-style-system"
        scripts = installed / "scripts"
        state = project / ".local/reviews/owner.json"
        instructions = project / "AGENTS.md"
        instructions.write_text("Preserve the approved exception for printed order headings.\n")
        other = project / "CLAUDE.md"
        other.write_text("<!-- web-style-system:verify-after-edits:off -->\n")
        installer = src / "scripts/install.mjs"
        fixture = src / "scripts/verify_protection.py"
        current = fixture.read_bytes()
        fixture.write_bytes(current + b"\n# Synthetic previous build.\n")

        def call(*args):
            return json.loads(subprocess.check_output(args, cwd=project, timeout=30))

        def run(script, *args):
            return call(sys.executable, "-B", scripts / script, *args)

        def manage(*args):
            return call("node", installer, "--host", "codex", "--json", *args)

        def snapshot():
            return {p.relative_to(project):sha256(p.read_bytes()).hexdigest() for p in project.rglob("*")
                    if p.is_file() and not p.is_relative_to(installed)
                    and not p.is_relative_to(project / ".local/web-style-system/installations")}

        first = manage()
        self.assertEqual(first["action"], "installed")
        self.assertEqual(manage()["action"], "current")
        self.assertEqual(run("project_discovery.py")["projectType"], "existing")
        start = ("start", state, "--root", project, "--owner", "Example owner")
        view = run("guided.py", *start)
        self.assertEqual(view["action"], "prepare")
        setup = ("setup", "--host", "codex", "--plan", "plan.json")
        self.assertEqual(run("verify.py", *setup)["protection"]["status"], "Configured")
        before = snapshot()
        fixture.write_bytes(current)
        preview = manage("--upgrade", "--dry-run")
        self.assertEqual(preview["action"], "upgraded")
        upgrade = manage("--upgrade")
        self.assertEqual(upgrade["automaticChecks"], "unconfirmed")
        self.assertEqual(upgrade["digest"], preview["digest"])
        self.assertTrue((project / upgrade["backup"]).is_dir())
        self.assertEqual(run("guided.py", *start), view)
        self.assertEqual(run("guided.py", "next", state), view)
        self.assertEqual(run("verify.py", "doctor")["protection"]["status"], "Attention required")
        self.assertEqual(snapshot(), before)
        self.assertEqual(manage("--rollback")["digest"], first["digest"])
        self.assertEqual(run("verify.py", "doctor")["protection"]["status"], "Configured")
        self.assertEqual(snapshot(), before)
        self.assertEqual(manage("--upgrade")["digest"], upgrade["digest"])
        refreshed = run("verify.py", *setup)
        self.assertFalse(refreshed["protection"]["observed"])
        self.assertTrue(refreshed["currentInstallation"])
        for relative in ("AGENTS.md", "CLAUDE.md", "style/standard.css", "style/approval.json",
                         "plan.json", ".local/reviews/owner.json", ".codex/hooks.json"):
            self.assertEqual(snapshot()[Path(relative)], before[Path(relative)])
