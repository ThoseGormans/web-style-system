"""Run the census and a real CSS substitution against an offline, disposable fixture."""
import json
import os
import subprocess
import unittest

import visual_audit_test as fixture
import implementation_visual_test as synthetic
import correction_source
import implementation_evidence


RENDER = r"""
const fs = require('node:fs');
const {chromium} = require('playwright');
(async () => {
  const browser = await chromium.launch({channel:process.env.WSS_TEST_BROWSER_CHANNEL,headless:true,
    args:['--disable-background-networking']});
  try {
    const page = await browser.newPage({viewport:{width:192,height:96},offline:true,serviceWorkers:'block'});
    const source = fs.readFileSync(process.argv[1],'utf8')
      .replace('const includeVisualCensus = false;', 'const includeVisualCensus = true;')
      .replace('const visualTargets = [];', 'const visualTargets = [{selector:"h1",objectId:"heading"},{selector:".action",objectId:"pay"}];');
    const css = fs.readFileSync(process.argv[2],'utf8');
    await page.setContent('<!doctype html><html><head><style>:root{--ordinary:16px}body{margin:0;padding:2px 12px;font:16px Arial}h1{margin:0 0 7px;height:20px;font:17px/20px Arial}.action{display:block;width:128px;height:36px;line-height:36px;background:#174e63;color:white;text-align:center}'+css+'</style></head><body><h1>Invoice</h1><a class="action">Pay</a></body></html>');
    await page.evaluate(() => document.fonts.ready.then(() => true));
    const sample = await page.evaluate(source);
    await page.screenshot({path:process.argv[3]});
    process.stdout.write(JSON.stringify(sample));
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
"""


class Browser(unittest.TestCase):
    @unittest.skipUnless(os.getenv("WSS_TEST_BROWSER_CHANNEL"),"Set a local Playwright channel")
    def test_canonical_fix_and_rerender(self):
        case = synthetic.Verification()
        case.setUp()
        self.addCleanup(case.doCleanups)
        app = case.base

        def capture(sheet, image):
            raw = subprocess.check_output(["node","-e",RENDER,str(fixture.SCRIPTS/"collect-dom.js"),str(sheet),str(image)],
                                          timeout=45)
            return json.loads(raw), fixture.file_hash(image)

        app.source.write_bytes(b".action { font-size:14px }")
        app.binding["inputs"][0]["sha256"] = fixture.file_hash(app.source)
        app.ctx.update(engine="Blink",renderer="Chrome")
        for row in (app.check,app.rule,app.other,app.seed["inventory"][0]):
            row.update(app.ctx)
        sample, sha = capture(app.source, app.folder/"phone.png")
        app.check["evidence"][0]["capture"]["imageSha256"] = sha
        app.sample = dict(sample, auditContext=app.ctx, imageSha256=sha, inputs=app.binding["inputs"],
                          captureId="first",pageId="exhibit",checkId="phone")
        sheet = case.root/"app.css"
        sheet.write_bytes(b".action { font-size:16px }")
        _, approved = capture(sheet, app.folder/"approved.png")
        app.record["evidence"]["proposed"] = approved
        case.freeze()
        sheet.write_bytes(correction_source.patch(app.source.read_bytes(),".action","font-size","14px","16px","--ordinary"))
        case.source = implementation_evidence.source_checkpoint(case.root,["app.css"])
        sample, sha = capture(sheet,case.root/"actual.png")
        self.assertNotEqual(sha,app.sample["imageSha256"])
        self.assertEqual(sha,approved)
        case.receipt.update(sample=sample,context=app.ctx,sourceSha256=case.source["sha256"])
        case.receipt["image"]["sha256"] = sha
        report = case.assess()
        self.assertTrue(report["ready"], (report["blockers"],report["inventoryChanges"]))
        self.assertEqual([c["actual"] for c in report["changes"]],["16px",7,0,128])
