import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

const source = readFileSync(new URL('../skills/web-style-system/scripts/collect-dom.js',import.meta.url),'utf8');
// Only a trusted local adapter opts in. Encode reviewed selectors as data, with
// a callback to prevent replacement-string interpolation. Never modify the file.
function census(targets = []) {
  return source.replace('const includeVisualCensus = false;', 'const includeVisualCensus = true;')
    .replace('const visualTargets = [];', () => 'const visualTargets = ' + JSON.stringify(targets) + ';');
}

let chromium, skip = false;
let channel = process.env.WSS_TEST_BROWSER_CHANNEL;
try {
  ({ chromium } = createRequire(import.meta.url)('playwright'));
  if (!channel && !existsSync(chromium.executablePath())) {
    if (existsSync(path.join(process.env.ProgramFiles ?? '', 'Google/Chrome/Application/chrome.exe'))) channel = 'chrome';
    else skip = 'No approved local Chromium browser.';
  }
} catch { skip = 'Optional Playwright unavailable.'; }

const options = {skip, timeout:60000};
async function fixture(t, body) {
  const browser = await chromium.launch({channel, headless:true, args:['--disable-background-networking']});
  t.after(() => browser.close());
  const page = await browser.newPage({viewport:{width:390,height:844}, offline:true, serviceWorkers:'block'});
  const requests = [];
  page.on('request', r => requests.push(r.resourceType()));
  await page.setContent('<!doctype html><html><head><style>html{font:15.5px Arial}</style></head><body>' +
    body + '</body></html>');
  await page.evaluate(() => document.fonts.ready.then(() => true));
  t.after(() => assert.deepEqual(requests, []));
  return page;
}

test('opt-in measures unlabelled wrappers, decoration and repeated instances after the preview cap', options, async t => {
  const page = await fixture(t, `
    <style>.row {display:flex; gap:7.5px; align-items:center}
    i {display:block; width:10.25px; height:12px; background-color:teal}
    .action {position:relative; left:2.25px; padding:12px 16px; font-weight:bold}
    @media(min-width:600px){.row{gap:16px}}</style>
    <div><div class="row"><i aria-hidden="true"></i>
      <button class="action" data-wss-object="save" id="PRIVATE_ID" aria-label="PRIVATE_LABEL">PRIVATE_COPY</button>
    </div><input value="PRIVATE_VALUE"><a href="#PRIVATE_LINK">PRIVATE_LINK</a></div>
    ${'<p>Sample</p>'.repeat(505)}<button data-wss-object="last">Close</button>`);
  const legacy = await page.evaluate(source);
  assert.ok(!('visualCensus' in legacy));
  assert.equal(legacy.componentInventory.components.some(o => o.tag === 'i'), false);
  const targets = [{selector:'.action',objectId:'save'}, {selector:'.row > i',objectId:'dot'}];
  const sample = await page.evaluate(census(targets));
  assert.doesNotMatch(JSON.stringify(sample), /PRIVATE_/);
  const visual = sample.visualCensus;
  assert.equal(visual.schemaVersion,'visual-census/1');
  assert.deepEqual(visual.gaps, []);
  assert.equal(visual.rootFontSizePx,15.5);
  assert.equal(visual.orientation,'portrait');
  assert.equal(sample.captured,500);
  assert.equal(sample.truncated,true);
  const records = [...sample.componentInventory.components,...sample.buttonInventory.buttons];
  assert.equal(visual.nodes.length, sample.scanned);
  assert.equal(visual.nodes.length, records.length);
  assert.equal(visual.nodes[0].parentSelector,null);
  const keys = new Set();
  for (const node of visual.nodes) {
    assert.ok(!keys.has(node.selector));
    if (node.parentSelector) assert.ok(keys.has(node.parentSelector));
    keys.add(node.selector);
  }
  const [body,wrapper,row,dot,action] = visual.nodes;
  assert.equal(wrapper.parentSelector,body.selector);
  assert.equal(row.parentSelector,wrapper.selector);
  assert.equal(dot.parentSelector,row.selector);
  assert.equal(action.parentSelector,row.selector);
  assert.equal(action.objectId,'save');
  assert.equal(action.targetSelector,'.action');
  assert.equal(dot.objectId,'dot');
  assert.equal(visual.nodes.at(-1).objectId,'last');
  assert.equal(sample.buttonInventory.buttons[1].anchor,'last');
  assert.equal(sample.componentInventory.components.filter(o => o.tag === 'p').length,505);
  const data = new Map(records.map(r => [r.selector,r]));
  assert.equal(data.get(dot.selector).bounds.width,10.25);
  assert.equal(data.get(row.selector).styles.gap,'7.5px');
  assert.equal(data.get(row.selector).styles['align-items'],'center');
  const button = data.get(action.selector);
  assert.equal(button.styles.position,'relative');
  assert.equal(button.styles.left,'2.25px');
  assert.equal(button.styles['font-weight'],'700');
  assert.deepEqual(button.bounds,await page.locator('.action').boundingBox());
  await page.setViewportSize({width:1200,height:720});
  const wide = await page.evaluate(census(targets));
  assert.equal(wide.visualCensus.orientation,'landscape');
  assert.equal(wide.componentInventory.components.find(o => o.selector === row.selector).styles.gap,'16px');
  assert.deepEqual(wide.visualCensus.nodes.map(o => o.objectId),visual.nodes.map(o => o.objectId));
});

test('clipping, hidden controls and inaccessible surfaces stay distinct without reading private content', options, async t => {
  const page = await fixture(t, `
    <style>article{width:40px;height:24px;overflow:hidden}
    aside{width:120px;height:30px}p::before{content:"PRIVATE_DECORATION"}</style>
    <article><aside>PRIVATE_COPY</aside></article>
    <button hidden>PRIVATE_BUTTON</button><input type="password" value="PRIVATE_FIELD">
    <section style="overflow:hidden;height:10px"><div style="margin-top:40px">Out of frame</div></section>
    <aside style="position:fixed;left:-500px">Off screen</aside>
    <p>Sample</p><canvas></canvas><iframe srcdoc="<p>PRIVATE_FRAME</p>"></iframe>
    <div><template shadowrootmode="open"><span>PRIVATE_SHADOW</span></template></div>`);
  const sample = await page.evaluate(census());
  assert.doesNotMatch(JSON.stringify(sample),/PRIVATE_/);
  const {nodes,gaps} = sample.visualCensus;
  for (const gap of ['hidden','generated-content','embedded-content','frame','shadow-root','outside-scrollport','outside-viewport'])
    assert.ok(gaps.includes(gap),gap);
  assert.ok(sample.componentInventory.gaps.includes('frame'));
  assert.ok(sample.buttonInventory.gaps.includes('shadow-root'));
  const [,container,child,hidden] = nodes;
  assert.equal(container.overflowX,true);
  assert.equal(container.overflowY,true);
  assert.equal(child.clipped,true);
  assert.equal(child.overflowX,false);
  assert.equal(hidden.visible,false);
  assert.equal('clipped' in hidden,false);
  assert.equal(sample.buttonInventory.buttons[0].bounds,null);
  assert.deepEqual(sample.buttonInventory.buttons[0].styles,{});
});

test('worksheet targets require unique elements and IDs without disclosing failed selectors', options, async t => {
  const page = await fixture(t, '<div class="first" data-wss-object="one">Title</div><div>Item</div><input value="PRIVATE_FIELD">');
  const first = {selector:'.first',objectId:'one'};
  for (const targets of [
    [{selector:'div',objectId:'multiple'}], [{selector:'.PRIVATE_MISSING',objectId:'absent'}],
    [first,{selector:'div:first-of-type',objectId:'again'}],
    [first,{selector:'div:last-of-type',objectId:'ONE'}], [{...first,objectId:'wrong'}],
    [{selector:'input[value="PRIVATE_FIELD"]',objectId:'probe'}],
    [{selector:'body;PRIVATE_CODE()',objectId:'invalid'}], [{...first,extra:true}],
    [{selector:'html',objectId:'outside'}]
  ]) {
    await assert.rejects(page.evaluate(census(targets)), error => {
      assert.doesNotMatch(error.message,/PRIVATE_/);
      assert.match(error.message,/worksheet/i);
      return true;
    });
  }
  const result = await page.evaluate(census([first]));
  assert.equal(result.visualCensus.nodes[1].objectId,'one');
  assert.doesNotMatch(JSON.stringify(result), /PRIVATE_/);
});
