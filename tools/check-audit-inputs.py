"""Refuse unsafe requirements syntax or drift before auditing the resolved lock.

Only exact package pins and SHA-256 hashes belong in the audit inputs. This
validation does not resolve dependencies or execute package build hooks. The
lock must be regenerated and reviewed whenever documentation dependencies change.
"""

from pathlib import Path
import re
import sys


DIRECT_PACKAGES = frozenset(
    {"reportlab", "pillow", "pypdf", "pypdfium2", "pdfplumber"}
)
PIN = re.compile(r"([A-Za-z0-9][A-Za-z0-9._-]*)==([0-9][A-Za-z0-9.!+_-]*)")
HASH = re.compile(r"--hash=sha256:[0-9a-fA-F]{64}")
MAX_INPUT_BYTES = 1024 * 1024


def canonical_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def read_pins(path: Path, *, hashed: bool) -> dict[str, str]:
    """Read a deliberately restricted subset of pip requirements syntax."""
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path.name}: expected a regular file, not a symlink")
    if path.stat().st_size > MAX_INPUT_BYTES:
        raise ValueError(f"{path.name}: audit input exceeds 1 MiB")

    pins: dict[str, str] = {}
    pending = ""
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        continued = line.endswith("\\")
        if continued:
            if not hashed:
                raise ValueError(f"{path.name}:{line_number}: direct pins must occupy one line")
            line = line[:-1].rstrip()
            if not line:
                raise ValueError(f"{path.name}:{line_number}: empty line continuation")
        pending = f"{pending} {line}".strip()
        if continued:
            continue

        tokens = pending.split()
        match = PIN.fullmatch(tokens[0])
        if match is None:
            raise ValueError(f"{path.name}:{line_number}: only exact name==version pins are allowed")
        hashes = tokens[1:]
        if hashed and (not hashes or any(HASH.fullmatch(value) is None for value in hashes)):
            raise ValueError(f"{path.name}:{line_number}: each lock pin needs SHA-256 hashes only")
        if not hashed and hashes:
            raise ValueError(f"{path.name}:{line_number}: unexpected direct requirement options")
        name, version = canonical_name(match[1]), match[2]
        if name in pins:
            raise ValueError(f"{path.name}:{line_number}: duplicate package {name}")
        pins[name] = version
        pending = ""

    if pending:
        raise ValueError(f"{path.name}: incomplete line continuation")
    if not pins:
        raise ValueError(f"{path.name}: no pinned dependencies found")
    return pins


def validate_audit_inputs(direct_path: Path, lock_path: Path) -> int:
    direct = read_pins(direct_path, hashed=False)
    locked = read_pins(lock_path, hashed=True)
    if direct.keys() != DIRECT_PACKAGES:
        raise ValueError("direct dependency names changed; review the audit policy before proceeding")
    for name, version in direct.items():
        if locked.get(name) != version:
            raise ValueError(f"lock does not match direct pin {name}=={version}; regenerate it")
    return len(locked)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    try:
        count = validate_audit_inputs(
            root / "tools/requirements-docs.txt",
            root / "tools/requirements-docs.lock.txt",
        )
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Dependency audit input rejected: {error}", file=sys.stderr)
        return 1
    print(f"Validated {count} exact, hashed dependency pins and all five direct requirements.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
