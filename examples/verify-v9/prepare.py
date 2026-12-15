"""Generate three unregistered, fictional projects under a new disposable folder."""
import hashlib
import json
from pathlib import Path
import shutil
import sys


CASES = (
    ("Harbor", "Maintenance", "Pump", 16, "#075847", ["web", "ios"], "automatic"),
    ("Papertrail", "Documents", "Invoice", 18, "#41356b", ["web", "android"], "preview"),
    ("Cedar", "Catalog", "Service", 17, "#783519", ["web"], "verify"),
)


def prepare(folder):
    base = Path(__file__).resolve().parents[1] / "verify-v2"
    folder.mkdir(mode=0o700)
    for brand, kind, item, size, ink, platforms, mode in CASES:
        root = folder / brand
        for sub in ("site", "style"):
            shutil.copytree(base / sub, root / sub)
        shutil.copyfile(base / "plan.json", root / "plan.json")
        for file in (root / "site").glob("*.html"):
            text = file.read_text().replace("Fieldnotes", brand).replace("Training", kind)
            file.write_text(text.replace("Maple", item+" One").replace("Willow", item+" Two"))
        css = root / "site/base.css"
        css.write_text(css.read_text().replace("16px", f"{size}px").replace("#153535", ink))
        standard = root / "style/standard.css"
        data = standard.read_bytes().replace(b"#075847", ink.encode())
        standard.write_bytes(data)
        (root / "site/header.css").write_bytes(data)
        path = root / "style/approval.json"
        model = json.loads(path.read_bytes())
        model["style"]["cssSha256"] = hashlib.sha256(data).hexdigest()
        model["style"]["approval"]["by"] = "Fictional owner of " + brand
        path.write_text(json.dumps(model, indent=2))
        # Descriptive inventory only. Never configure permissions or create a receipt here.
        inventory = dict(name=brand+" "+kind, platforms=platforms, intendedMode=mode,
                         body=size, fictional=True, shared=brand!="Cedar")
        (root / "inventory.json").write_text(json.dumps(inventory, indent=2))


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
