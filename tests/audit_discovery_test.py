"""Offline discovery reconciles evidence. It never executes a target or changes approvals."""
from base64 import b64decode
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/web-style-system/scripts"))
from audit_discovery import INPUTS, inspect_sources, reconcile


class Discovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name).resolve()
        (self.folder / "source").mkdir()
        image = self.folder / "home.png"
        image.write_bytes(b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="))
        self.digest = sha256(image.read_bytes()).hexdigest()
        self.ctx = dict(role="reader", state="ready", system="public", theme="light", viewId="main",
                        fixture="Synthetic", scroll=dict(x=0, y=0), viewport=dict(width=1, height=1))
        self.row = dict(self.ctx, id="condition", page="/", component="h1", consumer="Title")
        self.seed = dict(inventory=[self.row])
        capture = dict(imageSha256=self.digest, context=dict(self.ctx, page="/"), rasterScale=1)
        self.check = dict(self.ctx, id="current", disposition="reviewed", component="h1", consumer="Title",
                          evidence=[dict(path="home.png", capture=capture)])
        self.page = dict(route="/", checks=[self.check], roles=["reader"], expectedStates=["ready"])
        self.inputs = {k:dict(status="not-applicable", reason="Outside this fictional page") for k in INPUTS}
        self.ledger = dict(schema="visual-discovery/1", sources=[], unknowns=[], inputs=self.inputs)
        self.audit = dict(project=dict(name="Example"), run=dict(id="now"), pages=[self.page],
                          visualDiscovery=self.ledger, inventoryReconciliation=[dict(id="condition",checkIds=["current"])],
                          scope=dict(allowedOrigins=["https://example.test"], viewports=[self.ctx["viewport"]],
                                     discoveryComplete=True, discoverySources=[dict(status="reviewed")]))
        self.source("index.html", "<h1>Overview</h1>")
        self.condition = dict(self.ctx, route="/")
        self.review("source", [self.condition])
        self.review("runtime", [dict(self.condition, checkId="current", imageSha256=self.digest)])
        self.review("components", [dict(self.condition, component="h1", consumer="Title")])

    def source(self, name, text):
        name = "source/" + name
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())
        self.ledger["sources"].append(dict(path=name, sha256=sha256(path.read_bytes()).hexdigest()))

    def review(self, kind, conditions, **kwargs):
        record = dict(schema="discovery-input/1", kind=kind, project="Example", runId="now",
                      routes=["/"], conditions=conditions, unknowns=[])
        if kind == "source":
            record["sourceFiles"] = [s["path"] for s in self.ledger["sources"]]
        record.update(kwargs)
        path = self.folder / (kind + ".json")
        path.write_bytes(json.dumps(record).encode())
        self.inputs[kind] = dict(status="checked", path=path.name, sha256=sha256(path.read_bytes()).hexdigest())

    def result(self):
        return reconcile(self.folder, self.audit, self.seed)

    def test_evidence_and_input_preservation(self):
        before = deepcopy((self.audit, self.seed))
        result = self.result()
        self.assertTrue(result["known"], result)
        self.assertEqual(result["files"], ["components.json","home.png","runtime.json","source.json","source/index.html"])
        self.assertEqual(before, (self.audit, self.seed))
        del self.audit["visualDiscovery"]
        self.assertFalse(self.result()["known"])

    def test_source_sample_or_partial_render_is_not_discovery(self):
        ref = self.inputs.pop("runtime")
        self.assertFalse(self.result()["known"])
        self.inputs["runtime"] = ref
        self.page["expectedStates"].append("error")
        self.assertFalse(self.result()["known"])
        self.page["expectedStates"].pop()
        self.ledger["unknowns"].append("No access to email templates.")
        self.assertFalse(self.result()["known"])

    def test_static_source_links_and_sitemap_are_not_executed(self):
        self.source("routes.js", """throw Error("do not run"); const r = {path: "/events"};""")
        self.source("reports/index.html", '<dialog><a href="/back">Back</a></dialog>')
        self.source("sitemap.xml", '<urlset xmlns="urn:example"><url><loc>https://example.test/help</loc></url></urlset>')
        self.source("navigation.html", '<a href="/other?query=private">Test</a>')
        result = self.result()
        self.assertFalse(result["known"])
        self.assertEqual(set(result["missingRoutes"]), {"/events","/back","/help","/navigation.html"})
        self.assertEqual(result["static"]["conditional"], ["source/reports/index.html"])
        self.assertNotIn("query", json.dumps(result))
        self.assertEqual(result["static"]["templates"], ["source/reports/index.html"])

    def test_unknown_surface_permissions_and_independent_roles_remain_open(self):
        self.review("documentation", [dict(self.condition, role="editor", state="validation",
                                            visualContext=dict(mode="restricted"), viewId="drawer")])
        result = self.result()
        self.assertFalse(result["known"])
        self.assertEqual(result["unmatched"][0]["role"], "editor")
        self.row["viewId"] = "alternate"
        self.assertEqual(self.result()["missingConditions"], ["condition"])
        self.assertEqual(self.result()["addedChecks"], ["current"])
        self.row["page"] = "/old"
        self.assertEqual(self.result()["notRediscoveredRoutes"], ["/old"])

    def test_shared_consumers_and_exclusions(self):
        self.ledger["sources"].clear()
        for name in ["index.html", "second.html"]:
            self.source(name, '<link rel="stylesheet" href="base.css">')
        self.source("base.css", "h1 { color: navy; }")
        result = self.result()
        self.assertEqual(result["static"]["shared"], {"source/base.css":["/","/second.html"]})
        self.assertTrue(any("shared" in s for s in result["limits"]))
        self.row["phase1"] = dict(disposition="excluded")
        self.assertEqual(self.result()["missingConditions"], ["condition"])

    def test_current_render_and_source_review_must_agree(self):
        source = self.ledger["sources"][0]
        self.check["visualCapture"] = dict(image="home.png", inputs=[source])
        self.assertTrue(self.result()["known"])
        self.check["visualCapture"]["inputs"] = [dict(source,sha256="e"*64)]
        self.assertFalse(self.result()["known"])
        self.check["visualCapture"]["image"] = "other.png"
        with self.assertRaisesRegex(ValueError, "Rendered"):
            self.result()

    def test_conditional_review_needs_distinct_observations(self):
        self.ledger["sources"].clear()
        self.source("index.html", "<button aria-expanded='false'>Show more</button>")
        before = dict(self.condition, sourceFile="source/index.html")
        broad = dict(before)
        del broad["viewId"]
        self.review("source", [before, broad])
        self.assertFalse(self.result()["known"])
        opened = deepcopy(self.check)
        opened.update(id="expanded",viewId="expanded")
        opened["evidence"][0]["capture"]["context"]["viewId"] = "expanded"
        self.page["checks"].append(opened)
        after = dict(before, viewId="expanded")
        self.review("source", [before, after])
        self.review("components", [dict(c, component="h1", consumer="Title") for c in (before,after)])
        self.review("runtime", [dict(before, checkId="current", imageSha256=self.digest),
                                dict(after, checkId="expanded", imageSha256=self.digest)])
        with self.assertRaisesRegex(ValueError, "distinct current capture"):
            self.result()
        (self.folder / "expanded.png").write_bytes((self.folder / "home.png").read_bytes())
        opened["evidence"][0]["path"] = "expanded.png"
        self.assertTrue(self.result()["known"])
        self.assertEqual(self.result()["addedChecks"], ["expanded"])

    def test_wrong_run_stale_snapshot_and_unrelated_capture_rejected(self):
        self.review("documentation", [], runId="other")
        with self.assertRaises(ValueError):
            self.result()
        self.inputs.pop("documentation")
        self.check["evidence"][0]["capture"]["context"]["theme"] = "dark"
        with self.assertRaisesRegex(ValueError, "context"):
            self.result()
        (self.folder/"source/index.html").write_text("changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.result()

    def test_no_traversal_sensitive_or_linked_snapshots(self):
        original = self.ledger["sources"][0]
        for name in ["../outside.html", "source/../home.png", "source/.env", "source/credentials.js",
                     "source//host", "source/C:/path", "source/../source/index.html", "source/index.html:other"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                inspect_sources(self.folder, [dict(original,path=name)])
        self.source("unsafe.js", 'const password = "synthetic";')
        with self.assertRaisesRegex(ValueError, "credential"):
            self.result()
        os.link(self.folder/"source/index.html", self.folder/"copy.html")
        with self.assertRaisesRegex(ValueError, "unlinked"):
            inspect_sources(self.folder, [original])


if __name__ == "__main__":
    unittest.main()
