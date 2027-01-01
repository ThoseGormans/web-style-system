"""Behavioral checks for safe, complete direct dependency audit inputs."""

import ast
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest


SPEC = importlib.util.spec_from_file_location(
    "check_audit_inputs", Path(__file__).resolve().parents[1] / "tools/check-audit-inputs.py"
)
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
HASH = "--hash=sha256:" + "a" * 64
DIRECT = "reportlab==4.4.9\nPillow==13.0.0\npypdf==6.21.4\npypdfium2==5.13.0\npdfplumber==0.11.9\n"


def report_sources(folder):
    """Include nested tools without walking installed packages or local environments."""
    def fail_walk(error):
        raise error

    ignored = {"node_modules", "venv", "__pycache__"}
    for parent, dirs, files in os.walk(folder, onerror=fail_walk):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ignored]
        for name in files:
            if name.endswith(".py"):
                yield Path(parent) / name


class ReportDependencyTests(unittest.TestCase):
    def test_report_code_avoids_pillow_imagemath_until_patched(self):
        # GHSA-rr9w-vmjp-9cg9. This checks our own imports, not transitive library use.
        root = Path(__file__).resolve().parents[1]
        blocked = {"PIL.ImageMath", "PIL._imagingmath"}
        for folder in (root / "tools", root / "skills/web-style-system/scripts"):
            for path in report_sources(folder):
                tree = ast.parse(path.read_bytes(), filename=str(path))
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        imports = {alias.name for alias in node.names}
                    elif isinstance(node, ast.ImportFrom):
                        imports = {node.module, *(f"{node.module}.{alias.name}" for alias in node.names)}
                    else:
                        continue
                    self.assertFalse(
                        blocked & imports, f"Review Pillow use at {path.relative_to(root)}:{node.lineno}"
                    )

    def test_report_sources_fail_if_the_source_folder_is_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(FileNotFoundError):
                list(report_sources(Path(temp) / "missing"))

    def test_report_sources_include_nested_tools_but_skip_installed_packages(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            script = root / "video/scripts/author.py"
            for path in (script, root / "video/node_modules/lib/dependency.py", root / ".venv/lib/vendor.py"):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            self.assertEqual(list(report_sources(root)), [script])


class AuditInputsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.direct = Path(self.temp.name) / "requirements.txt"
        self.lock = Path(self.temp.name) / "requirements.lock.txt"
        self.direct.write_text(DIRECT, encoding="utf-8")
        self.lock.write_text(
            "# Resolved dependency lock\n"
            + "\n".join(f"{pin} \\\n    {HASH}" for pin in DIRECT.splitlines())
            + f"\ncharset-normalizer==3.4.4 {HASH}\n",
            encoding="utf-8",
        )

    def test_accepts_hashed_multiline_lock_and_transitive_pins(self):
        self.assertEqual(CHECK.validate_audit_inputs(self.direct, self.lock), 6)

    def test_rejects_unsafe_requirement_syntax_before_audit(self):
        for text in (
            "--index-url https://example.invalid/simple",
            "--extra-index-url https://example.invalid/simple",
            "-r other.txt",
            "-e git+https://example.invalid/repo",
            "package @ https://example.invalid/package.whl",
            "package==1.*",
            "package>=1",
            "package[extra]==1.0",
            "package==1.0; python_version > '3.10'",
        ):
            with self.subTest(text=text):
                self.direct.write_text(text + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    CHECK.validate_audit_inputs(self.direct, self.lock)

    def test_rejects_missing_or_changed_direct_lock_pins(self):
        original = self.lock.read_text(encoding="utf-8")
        for replacement in ("", f"reportlab==4.4.8 {HASH}"):
            with self.subTest(replacement=replacement):
                self.lock.write_text(
                    original.replace(f"reportlab==4.4.9 \\\n    {HASH}", replacement), encoding="utf-8"
                )
                with self.assertRaisesRegex(ValueError, "lock does not match"):
                    CHECK.validate_audit_inputs(self.direct, self.lock)

    def test_rejects_unhashed_duplicate_and_incomplete_lock_entries(self):
        original = self.lock.read_text(encoding="utf-8")
        for extra in (
            "other==1.0",
            f"PILLOW==13.0.0 {HASH}",
            "other==1.0 \\",
            "\\",
            "other==1.0 --hash=sha1:" + "a" * 40,
            f"other==1.0 {HASH} --index-url https://example.invalid/simple",
            f"other==1.0 {HASH}; python_version > '3.10'",
        ):
            with self.subTest(extra=extra):
                self.lock.write_text(original + extra + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    CHECK.validate_audit_inputs(self.direct, self.lock)

    def test_rejects_new_direct_dependency_until_policy_review(self):
        with self.direct.open("a", encoding="utf-8") as output:
            output.write("other==1.0\n")
        with self.assertRaisesRegex(ValueError, "dependency names changed"):
            CHECK.validate_audit_inputs(self.direct, self.lock)


if __name__ == "__main__":
    unittest.main()
