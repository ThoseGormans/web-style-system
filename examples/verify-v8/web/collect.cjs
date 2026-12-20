// Local Chromium exercise. All resources come from the three fictional files.
'use strict';
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const os = require('node:os');
const path = require('node:path');
const fs = require('node:fs');

const origin = 'http://127.0.0.1:8288/';
const files = ['index.html','style.css','app.js'];
const mime = ['text/html','text/css','text/javascript'];
const read = () => files.map(name => fs.readFileSync(path.join(__dirname,name)));
const content = read();
const sha = buffer => createHash('sha256').update(buffer).digest('hex');
const source = sha(Buffer.concat(content.map(bytes => Buffer.from(sha(bytes),'hex'))));
const ids = ['doc-01','doc-02','doc-03','doc-04','doc-05','doc-06','doc-07','doc-08','doc-09'];
const draft = {title:'Repair shelf', location:'North workshop', description:'Replace the damaged shelf bracket.'};
const profiles = [
  [320,710], [390,844], [1280,900], [844,390], [320,710,2,'dark']
];
const violations = [];
const launch = () => chromium.launch({headless:true, executablePath:process.env.WSS_CHROMIUM_BINARY});
const state = page => page.evaluate(() => ({
  request: JSON.parse(localStorage.getItem('maintenance-1.request')),
  service: JSON.parse(localStorage.getItem('maintenance-1.service')),
  errors: [...document.querySelectorAll('[aria-invalid]')].map(el => el.id),
  active: document.activeElement.id,
  feedback: document.getElementById('feedback').dataset.state,
}));
const recordIds = page => page.locator('[data-record]').evaluateAll(nodes => nodes.map(n => n.dataset.record));

async function open(browser, settings) {
  const context = await browser.newContext({locale:'en-US', serviceWorkers:'block', reducedMotion:'reduce', ...settings});
  await context.route('**/*', route => {
    const url = new URL(route.request().url());
    const i = files.indexOf(url.pathname.slice(1));
    if (url.origin + '/' !== origin || i < 0 || route.request().method() !== 'GET') {
      violations.push('Unexpected resource');
      return route.abort();
    }
    return route.fulfill({body:content[i], contentType:mime[i]+';charset=utf-8'});
  });
  const page = await context.newPage();
  page.setDefaultTimeout(4000);
  page.on('pageerror', error => violations.push(error.message));
  return page;
}

async function visit(page, search, scale=1) {
  await page.goto(origin+'index.html?'+search+'&scale='+scale);
  await page.evaluate(() => document.fonts.ready);
}

async function capture(page, folder, task, stateName) {
  await page.mouse.move(0,0);
  await page.evaluate(() => scrollTo(0,0));
  const measurements = await page.locator('#'+task).evaluate(section => {
    const controls = [...section.querySelectorAll('label, input, textarea, select, a, button, [role], h1, .metadata, .error')];
    const boxes = controls.filter(el => el.getClientRects().length).map(el => ({
      control:el.id || el.htmlFor || el.dataset.record || el.tagName, box:el.getBoundingClientRect().toJSON(),
      font:getComputedStyle(el).fontSize, color:getComputedStyle(el).color,
    }));
    const canvas = document.createElement('canvas').getContext('2d');
    const selects = [...section.querySelectorAll('select')].filter(el => el.getClientRects().length).map(el => {
      const style = getComputedStyle(el);
      canvas.font = style.fontSize+' '+style.fontFamily;
      const width = Math.max(...[...el.options].map(option => canvas.measureText(option.text).width));
      // Reserve the Chromium disclosure area in addition to both paddings.
      return {control:el.id, required:width+20,
        available:el.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight)};
    });
    return {boxes, selects, unit:'CSS px', overflow:document.documentElement.scrollWidth > innerWidth, scroll:scrollY};
  });
  assert.equal(measurements.overflow,false);
  assert.equal(measurements.scroll,0);
  for (const s of measurements.selects) assert(s.available>=s.required, s.control+' selection clipped');
  const accessibility = {
    snapshot:await page.locator('#'+task).ariaSnapshot(),
    focus:await page.evaluate(() => document.activeElement.id),
    speech:'Unverified'
  };
  const file = task+'.png';
  const png = await page.screenshot({path:path.join(folder,file)});
  return {task,state:stateName,file,sha256:sha(png),measurements:{...measurements,source},accessibility};
}

async function fill(page) {
  await page.fill('#title',draft.title);
  await page.selectOption('#location',draft.location);
  await page.fill('#description',draft.description);
}

async function twice(page) {
  // Two synchronous activations, including the case where the first disables Save.
  await page.evaluate(() => {
    const button = document.getElementById('save');
    button.click();
    button.click();
  });
}

async function formCase(page, folder, scale) {
  await visit(page,'view=request',scale);
  await page.fill('#description',draft.description);
  await page.click('summary');
  await page.selectOption('#attachment','Broken.pdf');
  assert(await page.isVisible('#file-error'));
  await page.selectOption('#attachment','Bracket.pdf');
  assert(!await page.isVisible('#file-error'));
  await page.click('#remove');
  assert.equal(await page.inputValue('#attachment'),'');
  await page.selectOption('#attachment','Bracket.pdf');
  await page.click('summary');
  await page.focus('#save');
  await page.keyboard.press('Enter');
  const failed = await state(page);
  assert.deepEqual(failed.errors,['title','location']);
  assert.equal(failed.active,'title');
  assert.equal(failed.service,null);
  assert.equal(failed.request.admissions,0);
  await page.fill('#title',draft.title);
  const partial = await state(page);
  assert.deepEqual(partial.errors,['location']);
  assert.equal(partial.request.draft.description,draft.description);
  assert.equal(partial.request.draft.attachment,'Bracket.pdf');
  assert.equal(partial.active,'title');
  assert.equal(partial.request.calls,0);
  await page.selectOption('#location',draft.location);
  assert.deepEqual((await state(page)).errors,[]);
  await page.fill('#title','');
  await page.click('#save');
  const invalid = await state(page);
  assert.deepEqual(invalid.errors,['title']);
  assert.equal(invalid.active,'title');
  assert.equal(await page.getAttribute('#title','aria-describedby'),'title-error');
  assert.equal(invalid.request.calls,0);
  const visibility = await page.evaluate(() => {
    const rect = document.querySelector('#title').getBoundingClientRect();
    const label = document.querySelector('h1');
    const text = document.createRange();
    text.selectNodeContents(label);
    const token = label.textContent.indexOf('maintenance');
    text.setStart(label.firstChild,token);
    text.setEnd(label.firstChild,token+'maintenance'.length);
    return {field:rect.top>3 && rect.bottom<innerHeight-3,
            error:document.querySelector('#title-error').getBoundingClientRect().bottom<=innerHeight,
            wholeWord:text.getClientRects().length===1};
  });
  assert.deepEqual(visibility,{field:true,error:true,wholeWord:true});
  await page.screenshot({path:folder+'-focused.png'});
  const view = await capture(page,folder,'request','invalid');
  view.accessibility.focusVisibility = visibility;
  await page.fill('#title',draft.title);
  assert.equal((await state(page)).request.calls,0);
  await twice(page);
  const final = await state(page);
  assert.deepEqual(final.service,{...draft,id:'request-01',attachment:'Bracket.pdf'});
  assert.equal(final.request.calls,1);
  assert.equal(final.feedback,'synced');
  view.actions = {invalid:invalid.request.calls, saved:Number(!!final.service),
    duplicates:final.request.calls-1, lost:Number(final.service.description !== draft.description),
    firstFocus:failed.active, remainingErrors:partial.errors, attachment:final.service.attachment};
  return view;
}

async function serviceCase(browser, settings, mode, scale) {
  const page = await open(browser,settings);
  try {
    await visit(page,'view=request&mode='+mode,scale);
    if (mode === 'denied') {
      assert(await page.isDisabled('#save'));
      await page.evaluate(() => document.querySelector('form').requestSubmit());
      const denied = await state(page);
      assert.equal(denied.request.calls,0);
      assert.equal(denied.service,null);
      return denied;
    }
    await fill(page);
    await twice(page);
    const initial = await state(page);
    assert.equal(initial.feedback,mode === 'offline' ? 'queued' : mode);
    assert.deepEqual(initial.request.draft,draft);
    if (mode !== 'uncertain') assert.equal(initial.service,null);
    if (mode === 'offline') {
      assert.equal(initial.request.admissions,1);
      assert.equal(initial.request.calls,0);
      const storageState = await page.context().storageState();
      await page.context().close();
      // A different browser process receives the persisted fictional store only.
      const restarted = await launch();
      try {
        const fresh = await open(restarted,{...settings,storageState});
        await visit(fresh,'view=request&mode=offline',scale);
        assert.deepEqual((await state(fresh)).request.queued,draft);
        assert.equal((await state(fresh)).feedback,'queued');
        await fresh.click('#recover');
        await fresh.reload();
        const final = await state(fresh);
        assert.equal(final.feedback,'synced');
        assert.deepEqual(final.service,{...draft,id:'request-01'});
        assert.equal(final.request.calls,1);
        assert.equal(final.request.queued,null);
        return {initial,final};
      } finally { await restarted.close(); }
    }
    if (mode === 'rejected') {
      assert.deepEqual(initial.errors,['title']);
      assert.equal(initial.active,'title');
      assert.equal(await page.textContent('#title-error'),'Choose a different title.');
      await page.fill('#title','');
      await page.click('#save');
      assert.equal(await page.textContent('#title-error'),'Enter a title.');
      assert.equal((await state(page)).request.calls,1);
      await page.fill('#title','Repair storage shelf');
    } else {
      assert(await page.isDisabled('#save'));
      await page.click('#recover');
    }
    if (mode !== 'uncertain') await page.click('#save');
    const final = await state(page);
    assert.equal(final.feedback,'synced');
    assert.equal(final.request.calls,mode === 'uncertain' ? 1 : 2);
    assert.equal(final.service.description,draft.description);
    return {initial,final};
  } finally { await page.context().close(); }
}

async function listCase(page,folder,scale) {
  for (const n of [0,1,5,6,9]) {
    await visit(page,'view=list&count='+n,scale);
    const actual = await recordIds(page);
    assert.deepEqual(actual,ids.slice(0,Math.min(n,5)));
    assert.equal(await page.isEnabled('#next'),n>5);
    assert.equal(await page.isEnabled('#previous'),false);
    assert.equal(await page.textContent('#range'),n ? '1–'+Math.min(n,5)+' of '+n : 'No documents found');
    if (n>5) {
      await page.click('#next');
      actual.push(...await recordIds(page));
      assert.deepEqual(actual,ids.slice(0,n));
      assert.equal(await page.textContent('#range'),'6–'+n+' of '+n);
      await page.click('#previous');
    }
  }
  const view = await capture(page,folder,'list','loaded');
  const actual = await recordIds(page);
  await page.click('#next');
  await page.click('[data-record="doc-06"]');
  await page.goBack();
  await page.reload();
  actual.push(...await recordIds(page));
  assert.deepEqual(actual,ids);
  await page.fill('#query','missing phrase');
  assert.deepEqual(await recordIds(page),[]);
  await page.fill('#query','inspection');
  await page.selectOption('#sort','Name');
  assert.deepEqual(await recordIds(page),['doc-01','doc-07']);
  await page.fill('#query','');
  await page.selectOption('#filter','South workshop');
  const filtered = await recordIds(page);
  assert.deepEqual(filtered,['doc-04','doc-06','doc-02','doc-08']);
  await page.reload();
  assert.deepEqual(await recordIds(page),filtered);
  view.actions = {ids:actual, filtered};
  return view;
}

async function cardCase(page,folder,scale) {
  const lines = () => page.locator('.metadata').evaluate(node => {
    const children = [...node.children];
    const styles = getComputedStyle(node);
    const extent = children.reduce((sum,n) => sum+n.getBoundingClientRect().width,parseFloat(styles.columnGap));
    return {available:node.clientWidth, required:extent, rows:new Set(children.map(n => n.offsetTop)).size,
      overflow:node.scrollWidth>node.clientWidth};
  });
  await visit(page,'view=cards',scale);
  const compact = await lines();
  assert.equal(compact.overflow,false);
  if (scale === 1) assert.equal(compact.rows,1);
  const view = await capture(page,folder,'cards','detail');
  const before = await page.textContent('#workshop');
  await page.click('#delete');
  assert.equal((await state(page)).active,'keep');
  await page.screenshot({path:folder+'-dialog.png'});
  await page.keyboard.press('Enter');
  await page.locator('dialog').waitFor({state:'hidden'});
  assert.equal((await state(page)).active,'delete');
  await page.reload();
  const after = await page.textContent('#workshop');
  assert.equal(before,after);
  await visit(page,'view=cards&long=1',scale);
  const long = await lines();
  assert.equal(long.overflow,false);
  await page.screenshot({path:folder+'-long.png'});
  if (scale === 1) assert.equal(long.rows,long.required>long.available ? 2 : 1);
  if (page.viewportSize().width === 320 && scale === 1) assert.equal(long.rows,2);
  view.actions = {cancelPreserved:before===after,compact,long};
  return view;
}

async function run() {
  assert.equal(process.argv.length,3,'Pass a fresh output directory outside the repository');
  const output = path.resolve(process.argv[2]);
  const root = path.resolve(__dirname,'../../..');
  const parent = fs.realpathSync(path.dirname(output));
  assert(path.relative(root,parent).split(path.sep)[0] === '..' || path.isAbsolute(path.relative(root,parent)));
  fs.mkdirSync(output);
  const browser = await launch();
  const summary = {source, browser:browser.version(), runner:require('playwright/package.json').version,
    collector:sha(fs.readFileSync(__filename)), profiles:[], violations};
  try {
    for (const [width,height,fontScale=1,theme='light'] of profiles) {
      const settings = {viewport:{width,height},colorScheme:theme};
      const folder = path.join(output,width+'x'+height+'-'+theme);
      fs.mkdirSync(folder);
      const page = await open(browser,settings);
      const result = {width,height,fontScale,theme,events:[],services:{}};
      summary.profiles.push(result);
      try {
        const views = [];
        for (const test of [formCase,listCase,cardCase]) {
          views.push(await test(page,folder,fontScale));
          result.events.push(views.at(-1).task);
        }
        for (const mode of ['denied','rejected','interrupted','uncertain','offline']) {
          result.services[mode] = await serviceCase(browser,settings,mode,fontScale);
        }
        const actual = await page.evaluate(() => ({
          width:innerWidth,height:innerHeight,density:devicePixelRatio,locale:navigator.language,
          fontScale:parseFloat(getComputedStyle(document.documentElement).fontSize)/16,
          theme:matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
        }));
        assert.deepEqual(actual,{width,height,density:1,locale:'en-US',fontScale,theme});
        assert.deepEqual(violations,[]);
        assert.deepEqual(read(),content);
        const manifest = {schema:'platform-evidence/1',platform:'web',fixture:'maintenance-1',build:'web-1',
          revision:'r1',device:'browser',captured:new Date().toISOString(),
          context:{...actual,os:os.type()+' '+os.release(),runtime:'Chromium '+browser.version(),
            model:'Desktop browser viewport',orientation:width>height?'landscape':'portrait',
            display:'CSS px, reduced motion, desktop keyboard',keyboard:false,scroll:0,safeArea:'0 0 0 0'},views};
        fs.writeFileSync(path.join(folder,'manifest.json'),JSON.stringify(manifest,null,2));
      } catch (error) {
        result.failure = error.stack;
        console.error(width,height,error);
      } finally { await page.context().close(); }
    }
  } finally {
    await browser.close();
    fs.writeFileSync(path.join(output,'checks.json'),JSON.stringify(summary,null,2));
  }
  assert.deepEqual(violations,[]);
  assert(summary.profiles.every(p => !p.failure));
  console.log('All fictional profiles passed',summary.profiles.length,source);
}
run().catch(error => {console.error(error); process.exitCode=1;});
