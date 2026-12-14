// Supplemental Chromium checks only. No platform receipts or approval claims.
// Use the same existing environment as examples/verify-v8/web/collect.cjs.
// node tests/v8_web_access.cjs ../fresh-private-folder
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const {chromium} = require('playwright');

const repo = path.resolve(__dirname,'..');
const source = path.join(repo,'examples/verify-v8/web');
const files = ['index.html','style.css','app.js'];
const read = () => files.map(name => fs.readFileSync(path.join(source,name)));
const content = read();
const hash = bytes => createHash('sha256').update(bytes).digest();
const origin = 'http://127.0.0.1:8288/';
assert.equal(process.argv.length,3,'Use a new output directory outside the repository');
const output = path.resolve(process.argv[2]);
const relative = path.relative(repo,fs.realpathSync(path.dirname(output)));
assert(relative.split(path.sep)[0] === '..' || path.isAbsolute(relative));
fs.mkdirSync(output);
const report = {
  scope:'Fictional maintenance web fixture only', source:hash(Buffer.concat(content.map(hash))).toString('hex'),
  width:320,height:710,softKeyboard:'Unverified',speech:'Unverified',focus:[],issues:[]
};

async function run() {
  const browser = await chromium.launch({executablePath:process.env.WSS_CHROMIUM_BINARY});
  report.chromium = browser.version();
  try {
    const context = await browser.newContext({viewport:{width:320,height:710},locale:'en-US',
      reducedMotion:'reduce',serviceWorkers:'block'});
    await context.route('**/*',route => {
      const url = new URL(route.request().url());
      const index = files.indexOf(url.pathname.slice(1));
      if (url.origin+'/' !== origin || index < 0 || route.request().method() !== 'GET') {
        report.issues.push('Unexpected resource');
        return route.abort();
      }
      const type = ['text/html','text/css','text/javascript'][index];
      return route.fulfill({body:content[index],contentType:type+';charset=utf-8'});
    });
    const page = await context.newPage();
    page.on('pageerror',error => report.issues.push(error.message));
    page.setDefaultTimeout(4000);
    const keyboard = page.keyboard;
    const shot = name => page.screenshot({path:path.join(output,name+'.png'),fullPage:true});
    async function focus(id,key='Tab') {
      if (key) await keyboard.press(key);
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      const info = await page.evaluate(() => {
        const el = document.activeElement;
        const box = el.getBoundingClientRect();
        const css = getComputedStyle(el);
        const clearance = parseFloat(css.outlineWidth)+parseFloat(css.outlineOffset);
        return {id:el.id || el.dataset.record,top:box.top,bottom:box.bottom,clearance,
          visible:box.top>=clearance && box.bottom+clearance<=innerHeight &&
          box.left>=clearance && box.right+clearance<=innerWidth && box.width>0 && box.height>0,
          outline:getComputedStyle(el).outlineStyle,keyboard:el.matches(':focus-visible')};
      });
      report.focus.push(info);
      assert.equal(info.id,id);
      assert(info.keyboard && info.outline!=='none',id+' lost its keyboard focus indicator');
      if (!info.visible) {
        await page.screenshot({path:path.join(output,id+'-viewport.png')});
        report.issues.push(id+' focus extends beyond the viewport');
      }
    }
    await page.goto(origin+'index.html?view=request');
    report.motion = await page.evaluate(() => ({
      reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,animations:document.getAnimations().length
    }));
    assert.deepEqual(report.motion,{reduced:true,animations:0});
    for (const id of ['title','location','description','cancel','save']) await focus(id);
    await focus('title','Enter');
    assert.equal(await page.getAttribute('#title','aria-describedby'),'title-error');
    await keyboard.type('Repair shelf');
    assert.equal(await page.locator('[aria-invalid]').count(),1);
    await focus('location');
    await keyboard.press('ArrowDown');
    await focus('description');
    await keyboard.type('Replace the damaged shelf bracket.');
    await focus('cancel');
    await focus('save');
    await keyboard.press('Enter');
    assert.equal(await page.getAttribute('#feedback','data-state'),'synced');
    await focus('cancel','Shift+Tab');
    await keyboard.press('Enter');
    await page.waitForURL(/view=list/);
    for (const id of ['query','filter','sort','doc-01','doc-02','doc-03','doc-04','doc-05','next']) await focus(id);
    await keyboard.press('Enter');
    assert.equal(await page.textContent('#range'),'6–9 of 9');
    await page.goto(origin+'index.html?view=cards');
    await focus('back');
    await focus('delete');
    await focus('keep','Enter');
    await shot('keyboard-dialog');
    await focus('delete','Escape');
    assert.equal(await page.isVisible('dialog'),false);
    // Real rendered visual viewport zoom, separate from browser UI zoom or OS scaling.
    const cdp = await context.newCDPSession(page);
    const viewport = () => page.evaluate(() => ({scale:visualViewport.scale,width:visualViewport.width}));
    report.zoom = {method:'CDP Emulation.setPageScaleFactor',before:await viewport()};
    await cdp.send('Emulation.setPageScaleFactor',{pageScaleFactor:2});
    report.zoom.after = await viewport();
    assert.deepEqual(report.zoom.before,{scale:1,width:320});
    assert.deepEqual(report.zoom.after,{scale:2,width:160});
    await page.screenshot({path:path.join(output,'visual-viewport-2x.png')});
    await cdp.send('Emulation.setPageScaleFactor',{pageScaleFactor:1});
    assert.deepEqual(await viewport(),report.zoom.before);

    // Simulated labels and filename only. Keep these out of admissible evidence bundles.
    await page.goto(origin+'index.html?view=list');
    report.simulation = await page.evaluate(() => {
      const replacements = [
        ['label[for=query]','Rechercher les documents de maintenance et les pièces justificatives'],
        ['label[for=filter]','Emplacement de l’atelier de maintenance'],
        ['label[for=sort]','Trier les documents par critère'],
        ['[data-record="doc-01"]','Inspection_du_système_de_ventilation_du_nouveau_bâtiment_d’entretien_2026.pdf']
      ];
      const nodes = replacements.map(([selector,text]) => {
        const node = document.querySelector(selector);
        node.firstChild.nodeValue = text;
        node.lang = 'fr';
        return node;
      });
      const boxes = nodes.map(n => n.getBoundingClientRect());
      return {
        kind:'DOM simulation of French labels and one long filename',
        wrapped:nodes.every(n => n.offsetHeight>parseFloat(getComputedStyle(n).lineHeight)*1.8),
        clipped:nodes.some(n => n.scrollWidth>n.clientWidth || n.scrollHeight>n.clientHeight),
        overlap:boxes.some((a,i) => boxes.slice(i+1).some(b =>
          a.right>b.left && a.left<b.right && a.bottom>b.top && a.top<b.bottom)),
        width:document.documentElement.scrollWidth
      };
    });
    await shot('simulation-fr');
    assert(report.simulation.wrapped && !report.simulation.clipped && !report.simulation.overlap);
    assert.equal(report.simulation.width,320);
    assert.deepEqual(read(),content);
    assert.deepEqual(report.issues,[]);
    report.completed = true;
  } catch (error) {
    report.issues.push(error.message);
    throw error;
  } finally {
    await browser.close();
    fs.writeFileSync(path.join(output,'access.json'),JSON.stringify(report,null,2));
  }
  console.log('Keyboard stops checked',report.focus.length,report.motion,report.zoom,report.simulation);
}
run().catch(error => {console.error(error);process.exitCode=1;});
