// Run manually with existing Playwright, Chromium, Python and an empty output path.
// No network listener, editable route, application URL or production content.
'use strict';
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');

const repo = path.resolve(__dirname,'../..');
const out = path.resolve(process.argv[2]);
const skill = 'skills/web-style-system/examples/';
const sources = [skill+'verify-v7/index.html',skill+'required-fields/index.html',
  'examples/verify-v4/site/dialog.html','examples/verify-v4/site/actions.css',
  'examples/verify-v6-lists/demo.py','examples/verify-v6-lists/lists.html',
  skill+'verify-v7/holdout.html','examples/verify-v7/views.json','examples/verify-v7/unseen-views.json',
  'examples/verify-v7/probe.cjs','examples/verify-v7/exercise.cjs'];
const read = name => fs.readFileSync(path.join(repo,name),'utf8');
const hash = data => createHash('sha256').update(data).digest('hex');
const hashes = () => Object.fromEntries(sources.map(file => [file,hash(read(file))]));
const before = hashes();
const results = [];
const violations = [];
fs.mkdirSync(out);
const pages = JSON.parse(execFileSync(process.env.WSS_PYTHON || 'python', ['-B','-c',
  "import sys,json;sys.path[:0]=['examples/verify-v6-lists','skills/web-style-system/scripts'];import demo;print(json.dumps({k[5:]:v.decode() for k,v in demo.inputs().items() if k.endswith('.html')}))"
],{cwd:repo,encoding:'utf8'}));
pages['pager.css'] = '.pager-action { font-size: 16px; }\n';
pages['dialog.html'] = read(sources[2]);
pages['actions.css'] = read(sources[3]);
pages['repair.html'] = read(sources[0]);
pages['museum.html'] = read(sources[6]);
pages['form.html'] = read(sources[1]);
const origin = 'http://127.0.0.1:8231/';
const focus = page => page.evaluate(() => document.activeElement.id);
const screenshot = (page,name) => page.screenshot({path:path.join(out,name+'.png')});

async function dialog(page,width) {
  await page.goto(origin+'dialog.html');
  await page.evaluate(() => document.fonts.ready);
  assert.equal(await focus(page),'cancel');
  const a = await page.locator('#cancel').boundingBox();
  const b = await page.locator('#delete').boundingBox();
  assert.equal(a.y,b.y);
  assert.equal(b.x-a.x-a.width,12);
  assert.equal(a.width,b.width);
  assert.ok(a.height>=44 && b.height>=44);
  const image = await screenshot(page,'dialog-'+width);
  await page.keyboard.press('Tab');
  assert.equal(await focus(page),'delete');
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('dialog').isVisible(),false);
  assert.ok(await page.locator('article:first-child:focus').count());
  await page.keyboard.press('Enter');
  await page.click('#cancel');
  assert.equal(await page.locator('article').count(),6);
  await page.keyboard.press('Enter');
  await page.click('#delete');
  assert.equal(await page.locator('article').count(),5);
  assert.equal(await page.locator('[role=status]').textContent(),'Sample receipt moved to Trash.');
  return {a,b,hash:hash(image)};
}

async function lists(page,name,width) {
  await page.goto(origin+name+'.html');
  const records = [];
  async function check(ids,range) {
    const shown = await page.locator('[data-record]').evaluateAll(nodes =>
      nodes.map(n => [n.dataset.record,...Array.from(n.children,c => c.textContent)]));
    assert.deepEqual(shown,[...ids].map(i => ['r'+i,'r'+i,['Amber','Atlas','Atlas','Atlas','Atlas','Atlas','Birch','Canvas','Dune'][i-1],
      i<=6 ? 'Blue':'Gold']));
    assert.equal(await page.locator('#range').textContent(),range);
    records.push({ids,range,focus:await focus(page)});
  }
  await check('12345','1–5 of 9');
  assert.ok(await page.isDisabled('#previous'));
  await page.click('#next');
  assert.equal(await focus(page),'previous');
  assert.ok(await page.isDisabled('#next'));
  await check('6789','6–9 of 9');
  await screenshot(page,name+'-'+width);
  await page.selectOption('#filter','Gold');
  await check('789','1–3 of 3');
  await page.fill('#search','atlas');
  await check('','0–0 of 0');
  await page.click('#clear');
  await check('12345','1–5 of 9');
  if (name === 'gallery') {
    assert.equal(await page.locator('#sort').count(),0);
    assert.equal(await page.locator('#next').evaluate(e => getComputedStyle(e).borderRadius),'24px');
  } else {
    await page.click('#sort');
    await check('98723','1–5 of 9');
    await page.click('#next');
    await check('4561','6–9 of 9');
    await page.click('#sort');
    await check('12345','1–5 of 9');
  }
  return records;
}

async function form(page,scenario,width) {
  await page.goto(origin+'form.html?scenario='+scenario);
  if (scenario === 'denied') {
    assert.ok(await page.isDisabled('#save'));
    assert.match(await page.textContent('#failure'),/cannot save/);
    await page.evaluate(() => form.requestSubmit());
    const counts = await page.evaluate(() => window.counts);
    assert.ok(Object.values(counts).every(n => n === 0));
    return {counts};
  }
  // Isolated, in-memory queue. Observe only accepted submissions from the shipped double.
  await page.evaluate(() => {
    const submit = submitTask;
    const queue = [], saved = [];
    submitTask = task => {
      const n = counts.queue;
      submit(task);
      if (counts.queue > n) queue.push(structuredClone(task));
    };
    window.syncTest = online => {
      if (online) saved.push(...queue.splice(0));
      return {queue,saved};
    };
  });
  await page.fill('#notes','Draft A');
  await page.check('#attachment');
  await page.click('#save');
  assert.equal(await focus(page),'name');
  assert.equal(await page.locator('.error:visible').count(),2);
  await page.fill('#name','Repair');
  assert.equal(await page.locator('.error:visible').count(),1);
  assert.ok(await page.isVisible('#date-error'));
  const partial = await page.evaluate(() => ({draft,counts}));
  assert.equal(partial.draft.notes,'Draft A');
  assert.ok(partial.draft.attachment);
  assert.equal(partial.counts.requests + partial.counts.queue,0);
  if (scenario === 'basic') await screenshot(page,'partial-'+width);
  await page.fill('#date','23/05/2032');
  await page.evaluate(() => { save.click(); save.click(); form.requestSubmit(); });
  if (scenario === 'server') {
    assert.equal(await focus(page),'name');
    assert.ok(await page.isVisible('#name-error'));
    assert.equal(await page.evaluate(() => counts.requests),1);
    await page.fill('#name','Repair B');
    await page.click('#save');
  }
  const result = await page.evaluate(() => ({draft,counts,snapshot:snapshot(),locked:save.disabled}));
  assert.deepEqual(result.snapshot,result.draft);
  assert.equal(result.snapshot.name,scenario === 'server' ? 'Repair B' : 'Repair');
  assert.equal(result.snapshot.notes,'Draft A');
  assert.ok(result.snapshot.attachment && result.locked);
  const c = result.counts;
  assert.equal(c.requests,scenario === 'queue' ? 0 : scenario === 'server' ? 2 : 1);
  assert.equal(c.navigate,scenario === 'service' ? 0 : 1);
  assert.equal(c.queue,scenario === 'queue' ? 1 : 0);
  assert.equal(c.invalidSubmissions + c.invalidQueue + c.duplicates,0);
  if (scenario === 'queue') {
    const queued = await page.evaluate(() => syncTest(false));
    assert.deepEqual(queued,{queue:[result.draft],saved:[]});
    result.synchronized = await page.evaluate(() => { syncTest(true); return syncTest(true); });
    assert.deepEqual(result.synchronized,{queue:[],saved:[result.draft]});
  } else if (scenario === 'service') {
    assert.equal(await focus(page),'failure');
    assert.match(await page.textContent('#failure'),/could not be confirmed/);
  } else assert.equal(await page.textContent('#result'),'Task saved.');
  return {partial,result};
}

async function workflow(page,id,proposed) {
  await page.goto(origin+'repair.html#case='+id+'&proposed='+Number(proposed));
  await page.reload();
  const trace = [];
  for (const key of id === 'D08' && proposed ? ['start','finish'] : ['start','review','finish']) {
    await page.keyboard.press('Tab');
    const step = page.locator(':focus');
    assert.equal(await step.getAttribute('data-step'),key);
    const required = await step.getAttribute('data-protected') === 'true';
    assert.equal(required,key !== 'review' || id === 'D07');
    await page.keyboard.press('Enter');
    trace.push({key,required,status:await page.textContent('[data-role=status]')});
  }
  assert.equal(await page.locator('main').getAttribute('data-outcome'),'done');
  return trace;
}

async function boundaries(page,width,zoom) {
  const observed = [];
  for (const delta of [-1,0,1]) {
    await page.goto(origin+'repair.html#case=B0'+(delta+2)+'&proposed=1');
    await page.reload();
    const measures = await page.evaluate(zoom => {
      document.body.style.zoom = String(zoom);
      const pair = document.querySelector('[data-role=pair]');
      const [a,b] = [...pair.children];
      const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      const box = pair.getBoundingClientRect();
      a.focus();
      const cs = getComputedStyle(a);
      return {width:box.width,needed:ra.width+rb.width+20*zoom,row:ra.top===rb.top,
        left:ra.left-box.left,right:box.right-rb.right,ring:parseFloat(cs.outlineWidth)+parseFloat(cs.outlineOffset),
        overflow:[a,b].some(n => n.scrollWidth>n.clientWidth)};
    },zoom);
    if (zoom === 1) {
      assert.equal(measures.width-measures.needed,delta);
      assert.equal(measures.row,delta>=0);
    }
    assert.equal(measures.row,measures.width>=measures.needed);
    assert.ok(!measures.overflow && Math.min(measures.left,measures.right) >= measures.ring*zoom);
    observed.push(measures);
  }
  return observed;
}

async function run() {
  const browser = await chromium.launch({executablePath:process.env.WSS_CHROMIUM_BINARY,
    args:['--disable-background-networking']});
  try {
    for (const [width,height] of [[320,710],[390,844],[1280,900]]) {
      const context = await browser.newContext({viewport:{width,height},serviceWorkers:'block'});
      if (context.routeWebSocket) await context.routeWebSocket('**/*',socket => {
        violations.push('Unexpected socket');
        return socket.close();
      });
      await context.route('**/*',route => {
        const url = new URL(route.request().url());
        const key = url.pathname.slice(1);
        if (url.origin+'/' !== origin || !Object.hasOwn(pages,key) || route.request().method() !== 'GET') {
          violations.push('Unexpected request');
          return route.abort();
        }
        return route.fulfill({body:pages[key],contentType:(key.endsWith('.css')?'text/css':'text/html')+';charset=utf-8'});
      });
      const page = await context.newPage();
      page.setDefaultTimeout(3500);
      page.on('pageerror',err => violations.push(err.message));
      async function check(label,fn) {
        try { results.push({width,label,data:await fn()}); }
        catch (err) { results.push({width,label,error:String(err.stack)}); console.error(width,label,err.message); }
      }
      await check('dialog',()=>dialog(page,width));
      for (const name of ['orders','documents','gallery']) await check(name,()=>lists(page,name,width));
      for (const scenario of ['basic','denied','server','service','queue'])
        await check(scenario,()=>form(page,scenario,width));
      for (const id of ['D07','D08']) for (const variant of [false,true])
        await check(id+'-'+variant,()=>workflow(page,id,variant));
      for (const zoom of [1,2]) await check('fit-'+zoom,()=>boundaries(page,width,zoom));
      if (width===1280) {
        const judge = require('./probe.cjs');
        for (const name of ['views','unseen-views']) {
          const manifest = JSON.parse(read('examples/verify-v7/'+name+'.json'));
          await check(name,()=>judge(page,origin,manifest));
        }
      }
      await context.close();
    }
  } finally {
    const after = hashes();
    fs.writeFileSync(path.join(out,'checks.json'),JSON.stringify({browser:browser.version(),before,after,violations,results},null,2));
    await browser.close();
    assert.deepEqual(after,before);
  }
  assert.deepEqual(violations,[]);
  assert.equal(results.filter(r=>r.error).length,0);
  console.log(results.length+' browser checks passed');
}
run().catch(err => { console.error(err); process.exitCode=1; });
