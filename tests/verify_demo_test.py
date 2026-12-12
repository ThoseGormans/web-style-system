"""Only local training data. The browser response in the reference test is synthetic."""
import importlib.util
import json
from pathlib import Path
import subprocess
import threading
from urllib.request import urlopen
from urllib.error import HTTPError
from unittest.mock import patch
from verify_cli_test import Command
from verify_capture_test import mock_capture
from verify_state_test import vs
import verify
import verify_reports


class Demo(Command):
    def setUp(self):
        super().setUp()
        spec=importlib.util.spec_from_file_location("training",self.root/"demo.py")
        self.module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_loopback_fixture_uses_current_revision_and_rejects_unlisted_paths(self):
        base=self.setup()
        http=self.module.server(0)
        self.addCleanup(http.server_close)
        threading.Thread(target=http.serve_forever,daemon=True).start()
        self.addCleanup(http.shutdown)
        origin="http://127.0.0.1:"+str(http.server_address[1])
        def page():
            with urlopen(origin+"/orders.html",timeout=3) as response:
                self.assertEqual(response.getheader("Cache-Control"),"no-store")
                return response.read().decode()
        self.assertIn(base["revision"],page())
        self.edit()
        html=page()
        self.assertNotIn(base["revision"],html)
        self.assertIn("14px",html)
        self.assertIn(self.call("doctor")["revision"],html)
        for path in ("/", "/.local/", "/../../plan.json", "/orders.html?test", "/site/header.css"):
            with self.assertRaises(HTTPError):
                urlopen(origin+path,timeout=3)
        self.header.write_text("th { background: url(http://example.invalid) }")
        with self.assertRaises(HTTPError):
            page()

    def test_reference_uses_frozen_fixture_then_cannot_be_overwritten(self):
        self.setup()
        original=(self.root/"style/approval.json").read_bytes()
        def render(settings,ctx,revision,rules):
            return mock_capture(ctx,revision,"16px")
        with patch.object(verify.browser,"capture",side_effect=render):
            config=vs.load(self.home/"config.json")
            config.update(driver="http://127.0.0.1:10005",origin="http://127.0.0.1:8124")
            vs.save(self.home/"config.json",config)
            self.edit()
            with self.assertRaises(ValueError):
                self.module.reference()
            self.header.write_text(self.original)
            name=self.module.reference()
            model=vs.standard(self.root,vs.read_plan(self.root,name))
            self.assertEqual(len(model["references"]["TABLE-01"]),3)
            self.assertEqual(original,(self.root/"style/approval.json").read_bytes())
            with self.assertRaises(ValueError):
                self.module.reference()


    def prepare_native(self):
        self.setup("codex")
        config=vs.load(self.home/"config.json")
        config.update(driver="http://127.0.0.1:9515",origin="http://127.0.0.1:8124")
        vs.save(self.home/"config.json",config)

    def test_preflight_never_creates_evidence_or_claims_execution(self):
        self.prepare_native()
        before=(self.root/"style/approval.json").read_bytes()
        for session,ready,expected in [("started",True,True),("sandbox unavailable",True,False),
                                       ("started",False,False)]:
            with patch.object(verify.hooks,"codex_probe",return_value=dict(status="loaded",session=session)) as host, \
                 patch.object(verify.browser,"request",return_value=dict(ready=ready)) as driver:
                report=self.module.preflight()
                self.assertTrue(host.call_args.kwargs["check_session"])
                driver.assert_called_once_with("http://127.0.0.1:9515","GET","/status")
                self.assertIs(report["readyForReference"],expected)
                self.assertEqual(report["liveEnforcement"],"unverified")
                self.assertEqual(report["watcher"],"inactive")
                self.assertEqual(report["session"],session)
        self.assertFalse(list((self.home/"runs").iterdir()))
        self.assertFalse((self.home/"event.json").exists())
        self.assertFalse((self.home/"training-plan.json").exists())
        self.assertEqual(before,(self.root/"style/approval.json").read_bytes())

    def test_preflight_refuses_an_active_watcher_or_an_edited_fixture(self):
        self.prepare_native()
        with patch.object(verify.hooks,"codex_probe") as probe:
            with vs.lock(self.home,"watch.lock"):
                with self.assertRaisesRegex(ValueError,"watcher"):
                    self.module.preflight()
            self.edit()
            with self.assertRaisesRegex(ValueError,"original"):
                self.module.preflight()
            probe.assert_not_called()

    def test_preflight_does_not_start_an_untrusted_or_disabled_session(self):
        self.prepare_native()
        with patch.object(verify.hooks,"codex_probe",return_value={"status":"not loaded"}), \
             patch.object(verify.browser,"request",side_effect=OSError("private details")):
            report=self.module.preflight()
            self.assertFalse(report["readyForReference"])
            self.assertEqual(report["session"],"not started")
            self.assertNotIn("private details",json.dumps(report))
        with patch.object(verify.hooks,"pref",return_value={"status":"disabled"}), \
             patch.object(verify.hooks,"codex_probe") as probe:
            with self.assertRaises(ValueError):
                self.module.preflight()
            probe.assert_not_called()


class Filters(Command):
    def test_dashboard_filters_and_reset(self):
        js="""
        const assert=require('node:assert/strict');
        const listeners={}, count={};
        const fields=['page','component','status','run'].map(name=>({name,value:''}));
        const rows=[['orders','heading','Adjust','r1'],['orders','link','Match','r1'],['about','link','Missing','r2']]
          .map(values=>({dataset:Object.fromEntries(fields.map((f,i)=>[f.name,values[i]]))}));
        const document={
          querySelector:s=>s==='form'?{addEventListener:(k,f)=>listeners[k]=f,querySelectorAll:()=>fields}:count,
          querySelectorAll:()=>rows
        };
        function setTimeout(callback){ callback(); }
        """+ "(() => {" +verify_reports.FILTER+ "})();" +"""
        assert.equal(count.textContent,'3 of 3 findings shown');
        for (const f of fields) {
          f.value=rows[2].dataset[f.name];listeners.change();assert.equal(rows[2].hidden,false);
          assert.equal(rows[0].hidden,true);
        }
        fields[0].value='orders';listeners.change();assert.equal(count.textContent,'0 of 3 findings shown');
        fields.forEach(f=>f.value='');listeners.reset();assert.equal(count.textContent,'3 of 3 findings shown');
        """
        subprocess.run(["node","-e",js],check=True,capture_output=True)


    def test_review_notes_must_bind_to_the_current_ledger_and_pdf(self):
        self.setup()
        self.edit()
        outcome=self.call('run',code=2)
        folder=self.home/'runs'/outcome['runId']
        path=folder/'review.json'
        note=dict(runId=folder.name,ledgerSha256=vs.file_hash(folder/'page-verification.json'),
                  pdfSha256=vs.file_hash(folder/'PAGE-VERIFICATION.pdf'),inspected=[1],
                  tests=dict(passed=10,total=11,skipped=1,source="test-results.txt"),
                  updated="2026-12-10T10:00:00Z")
        evidence=folder/'test-results.txt'
        evidence.write_text("Fictional tests. 10 passed. 1 skipped.")
        note['tests']['sha256']=vs.file_hash(evidence)
        path.write_text(json.dumps(note))
        def display():
            self.call('dashboard')
            return (self.home/'dashboard.html').read_text()
        markup=display()
        self.assertIn("10 / 11",markup)
        self.assertIn("PDF pages inspected<b>1 / 1",markup)
        self.assertIn("1 skipped",markup)
        evidence.write_text("changed")
        self.assertNotIn("10 / 11",display())
        path.write_text(json.dumps(dict(note,ledgerSha256="wrong")))
        self.assertNotIn("PDF pages inspected<b>1 / 1",display())

