import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync } from 'node:fs';
import { appendFile, link, mkdtemp, open, readFile, rm, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { capture } from '../skills/web-style-system/scripts/design-capture.mjs';

const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const css = ':root{--ink:#14594c} h1{font-size:1.5rem;color:var(--ink)} button{padding:12px 18px}';
const html = `<!doctype html><html lang="en"><head>
  <meta charset="utf-8"><link rel="stylesheet" href="base.css"><script src="app.js"></script>
  </head><body onload="document.body.remove()"><h1>Accounts</h1>
  <a href="detail.html" role="tab" aria-selected="true">Details</a>
  <img src="logo.svg" alt="Studio"><p class="meaning">Reserved</p>
  <div class="row"><span>One</span><span>Two</span></div>
  <button aria-label="Open"><svg width="20" height="20"><circle cx="10" cy="10" r="8"/></svg></button>
  <p>Private synthetic copy</p>
  <script>document.querySelector('h1').remove()</script></body></html>`;

async function fixture(t) {
  const root = await mkdtemp(path.join(tmpdir(),'wss-design-capture-'));
  t.after(() => rm(root,{recursive:true,force:true}));
  const file = name => path.join(root,name);
  const plan = { synthetic:true, assets:['base.css','logo.svg'], pages:[{
    id:'accounts',title:'Account view',file:'index.html',
    context:{system:'public',page:'/accounts',state:'Populated',role:'Visitor',theme:'light',fixture:'Sample workspace'},
    notes:['Compare the size and color of the title.'],
    preserveColors:['.meaning'], align:[{selector:'.row > span',edge:'centerY'}],
    specimens:[{ruleId:'TITLE',selector:'body > h1',ruleSelector:'h1',properties:['font-size','color']},
      {ruleId:'OPEN',selector:'button',properties:['padding']}]
  }] };
  const save = () => writeFile(file('plan.json'),JSON.stringify(plan));
  await save();
  await writeFile(file('index.html'),html);
  await writeFile(file('base.css'),`html{font:16px Arial} body{min-height:1100px} .row{display:flex;gap:8px}
    .meaning{color:maroon} button{display:inline-flex;align-items:center;justify-content:center;border:1px solid}
    [role=tab]{color:green}`);
  await writeFile(file('logo.svg'),'<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20"><rect width="10" height="10"/></svg>');
  await writeFile(file('proposed.css'),css);
  return { file, plan, save };
}

test('requires synthetic data, plain context and a new private output under the selected folder', async t => {
  const {file,plan,save} = await fixture(t);
  const run = out => capture(file('plan.json'),{out});
  await assert.rejects(capture('https://snapshot.invalid/plan.json'),/local JSON/);
  for (const out of ['..','../x','C:\\outside','/root','.git','app/subdir']) await assert.rejects(run(out),/output folder/);
  plan.synthetic = false;
  await save();
  await assert.rejects(run(),/synthetic/);
  plan.synthetic = true;
  plan.pages[0].context.page = '/account?private=123';
  await save();
  await assert.rejects(run(),/plain synthetic/);
  plan.pages[0].context.page = '/account';
  plan.pages[0].notes = ['<script>'];
  await save();
  await assert.rejects(run(),/plain preview notes/);
  plan.pages[0].notes = [];
  plan.pages[0].specimens[0].selector = 'h1);throw Error()//';
  await save();
  await assert.rejects(run(),/selector/);
  assert.equal(existsSync(file('captured')),false);
});

test('refuses traversal, scripts as assets, and obvious private input before starting a browser', async t => {
  const {file,plan,save} = await fixture(t);
  const run = () => capture(file('plan.json'));
  plan.assets = ['../outside.css'];
  await save();
  await assert.rejects(run(),/relative snapshot path/);
  plan.assets = ['app.js'];
  await save();
  await assert.rejects(run(),/local CSS/);
  plan.assets = [];
  await save();
  await writeFile(file('index.html'),'password=synthetic-value');
  await assert.rejects(run(),e => /credential/.test(e.message) && !e.message.includes('synthetic-value'));
  assert.equal(existsSync(file('captured')),false);
});

test('stops if an input changes while its contents are being read', async t => {
  const { file } = await fixture(t);
  const plan = file('plan.json');
  const sample = await open(plan, 'r');
  const prototype = Object.getPrototypeOf(sample);
  await sample.close();
  const read = prototype.read;
  t.mock.method(prototype, 'read', async function (...args) {
    const result = await read.apply(this, args);
    await appendFile(plan, ' ');
    return result;
  }, {times:1});
  await assert.rejects(capture(plan), /changed local input/);
  assert.equal(existsSync(file('captured')),false);
});

test('rejects a hard-linked input before starting a browser', async t => {
  const { file } = await fixture(t);
  try { await link(file('proposed.css'),file('unexpected.css')); }
  catch (error) {
    if (['EPERM','ENOTSUP','EACCES'].includes(error.code)) return t.skip('Hard links unavailable on this filesystem.');
    throw error;
  }
  await assert.rejects(capture(file('plan.json')),/regular file/);
  assert.equal(existsSync(file('captured')),false);
});

let channel = process.env.WSS_TEST_BROWSER_CHANNEL;
let skip = false;
try {
  const {chromium} = createRequire(import.meta.url)('playwright');
  if (!channel && !existsSync(chromium.executablePath())) {
    if (existsSync(path.join(process.env.ProgramFiles ?? '', 'Google/Chrome/Application/chrome.exe'))) channel = 'chrome';
    else skip = 'No local Chromium found. Set WSS_TEST_BROWSER_CHANNEL for an approved system browser.';
  }
} catch { skip = 'Optional Playwright unavailable.'; }

test('offline capture retains script-free states, measured bounds, computed CSS and image integrity at three widths',
  {skip,timeout:60000},async t => {
    const { file } = await fixture(t);
    const index = await capture(file('plan.json'),{channel});
    const raw = await readFile(file('captured/preview.json'),'utf8');
    assert.deepEqual(JSON.parse(raw),index);
    assert.doesNotMatch(raw,/Private synthetic copy|detail\.html|onload|app\.js/);
    assert.equal(index.cssSha256,hash(css));
    assert.deepEqual(index.pages.map(p => p.context.viewport.width),[1440,1024,390]);
    for (const p of index.pages) {
      assert.deepEqual(p.notes,['Compare the size and color of the title.']);
      assert.deepEqual(p.checks,{overflow:true,wrapping:true,alignment:true,preservation:true});
      assert.deepEqual(p.receipt.current,p.receipt.proposed);
      assert.equal(p.receipt.current.tabs,1);
      assert.equal(p.receipt.current.links,1);
      assert.ok(p.receipt.current.icons >= 2);
      assert.equal(p.receipt.alignment[0].deviation,0);
      const [title,button] = p.specimens;
      assert.deepEqual(title.styles,{'font-size':'24px',color:'rgb(20, 89, 76)'});
      assert.deepEqual(title.styles,title.expected);
      assert.equal(title.rootFontSizePx,16);
      assert.equal(title.box.width,p.context.viewport.width - 16);
      assert.deepEqual(button.buttonFacts.padding,[18,18,12,12]);
      assert.notEqual(p.current.sha256,p.proposed.sha256);
      for (const side of [p.current,p.proposed]) {
        const image = await readFile(file('captured/'+side.path));
        assert.equal(hash(image),side.sha256);
        assert.equal(image.readUInt32BE(16),p.context.viewport.width);
        assert.ok(image.readUInt32BE(20)>=1100);
      }
    }
    assert.equal(await readFile(file('index.html'),'utf8'),html);
    assert.equal(await readFile(file('proposed.css'),'utf8'),css);
    await assert.rejects(capture(file('plan.json'),{channel}),/new writable/);
    assert.equal(await readFile(file('captured/preview.json'),'utf8'),raw);
  });

test('a faulty rendering cannot produce a passing preview index', {skip,timeout:90000}, async t => {
  const { file } = await fixture(t);
  const cases = [
    ['body{min-width:1800px}',/overflow|outside the capture/],
    ['p:last-of-type{width:84px}',/wrapping/],
    ['.row span+span{transform:translateY(3px)}',/alignment/],
    ['button{padding:12px 26px 12px 18px}',/alignment/],
    ['[role=tab]{display:none}',/preservation/],
    ['.meaning{color:blue}',/preservation/],
    ['svg circle{fill:red}',/preservation/],
    ['body h1{color:lime!important}',/overridden CSS/],
    ['body{background-image:url(https://absent.invalid/image.png)}',/Blocked resource/]
  ];
  for (const [i,[bad,expected]] of cases.entries()) {
    const out = 'trial-'+i;
    await writeFile(file('proposed.css'),css+bad);
    await assert.rejects(capture(file('plan.json'),{channel,out}),expected,bad);
    assert.equal(existsSync(file(out+'/preview.json')),false);
  }
});
