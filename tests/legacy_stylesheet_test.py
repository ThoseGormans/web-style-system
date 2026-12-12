"""Read prior worksheet bytes without opting new proposals into the old CSS rules."""
from hashlib import sha256
import json
import unittest

import stage1_test
import stage1


class LegacyStylesheetTests(unittest.TestCase):
    def test_only_an_existing_pack_uses_its_historical_css_projection(self):
        fixture = stage1_test.Stage1Tests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        data = fixture.data
        version = data["version"]
        data["worksheet"]["tokens"].append(dict(name="--spacing", value="150px", role="Gap", useWhen="Other views"))
        archived = (f"/* Stage 1 proposed stylesheet | version {version} */\n\n"
                    ":root {\n  --ordinary: 16px;\n  --spacing: 150px;\n}\n\n"
                    ".action {\n  font-size: var(--ordinary);\n}\n").encode()
        digest = sha256(archived).hexdigest()
        data["sheets"][0]["provenance"]["cssSha256"] = digest
        fixture.save()

        # Synthetic prior build inventory. No PDF generation or owner acceptance is claimed.
        fixture.pack.mkdir(parents=True)
        receipt = dict(schemaVersion="stage1-build/2", version=version, manifestSha256=stage1.file_hash(fixture.manifest),
                       artifacts={})
        for name in stage1.FILES:
            path = fixture.pack / name
            path.write_bytes(archived if name == "proposed.css" else b"fixture")
            receipt["artifacts"][name] = stage1.file_hash(path)
        record = fixture.pack / "build.json"
        record.write_text(json.dumps(receipt), encoding="utf-8")
        self.assertEqual(stage1.verify_pack(fixture.manifest, fixture.packs)[3]["cssSha256"], digest)
        self.assertEqual((fixture.pack / "proposed.css").read_bytes(), archived)
        with self.assertRaisesRegex(ValueError, "stylesheet|CSS"):
            stage1.checked(fixture.manifest)
        receipt["schemaVersion"] = "stage1-build/3"
        record.write_text(json.dumps(receipt), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "stylesheet|CSS"):
            stage1.verify_pack(fixture.manifest, fixture.packs)
