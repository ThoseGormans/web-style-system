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

test('object IDs, device scopes and measured properties are checked before launching a browser', async t => {
  const {file,plan,save} = await fixture(t);
  const page = plan.pages[0];
  const run = async () => { await save(); return capture(file('plan.json')); };
  const title = {objectId:'title',selector:'h1',properties:['font-size']};
  page.viewId = '../detail';
  await assert.rejects(run(),/view ID/);
  page.viewId = 'detail';
  for (const bad of [null, {}, [null], [{...title,objectId:'<title>'}], [{...title,selector:'h1; body'}],
    [{...title,devices:['Phone']}], [{...title,devices:[]}], [{...title,properties:undefined}],
    [{...title,properties:['color','color']}], [{...title,value:'private'}],
    [title,{...title,objectId:'TITLE',selector:'button',devices:['Mobile']}],
    [title,{...title,objectId:'other',devices:['Tablet']}],
    ...['content','--private','cursor','background','background-image','not-a-style'].map(k => [{...title,properties:[k]}])]) {
    page.objects = bad;
    await assert.rejects(run(),/object|device/i);
  }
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
      assert.equal('objects' in p,false);
      assert.equal('viewId' in p.context,false);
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

test('each requested object retains exact geometry and safe styles from both renders, scoped by device and view',
  {skip,timeout:60000},async t => {
    const {file,plan,save} = await fixture(t);
    const first = '.row > span:first-child';
    const peer = {objectId:'peer',selector:'.row > span:last-child',properties:[]};
    const layout = ('position top right bottom left inset inset-inline inset-block inset-block-start inset-block-end ' +
      'inset-inline-start inset-inline-end z-index aspect-ratio overflow overflow-x overflow-y').split(' ');
    plan.pages[0].viewId = 'details';
    plan.pages[0].objects = [
      {objectId:'title',selector:'h1',properties:['font-size','color']},
      {objectId:'item',selector:first,properties:['margin-left','width']},
      {objectId:'container',selector:'.row',properties:layout},
      {...peer,devices:['Tablet','Desktop']},
      {...peer,devices:['Mobile'],selector:'.row > span + span'},
      {objectId:'action',selector:'button',properties:['padding'],devices:['Mobile']}
    ];
    await save();
    await appendFile(file('base.css'),'h1{font-size:28px;color:rgb(20,30,40)}.row{position:relative;inset:0;z-index:1}'+
      first+'{margin-left:.25px;width:52.5px}');
    await appendFile(file('proposed.css'),'html{font-size:18px}.row{z-index:2}'+first+'{margin-left:5.5px;width:68.75px}');
    const index = await capture(file('plan.json'),{channel});
    const raw = await readFile(file('captured/preview.json'),'utf8');
    assert.deepEqual(JSON.parse(raw),index);
    assert.doesNotMatch(raw,/Private synthetic copy|>One<|>Two<|data-state|onload/);
    for (const page of index.pages) {
      const mobile = page.device === 'Mobile';
      assert.equal(page.context.viewId,'details');
      assert.deepEqual(page.objects.map(o=>o.objectId),['title','item','container','peer',...(mobile?['action']:[])]);
      const [title,item,container,neighbor] = page.objects;
      assert.deepEqual(title.current.styles,{'font-size':'28px',color:'rgb(20, 30, 40)'});
      assert.deepEqual(title.proposed.styles,page.specimens[0].styles);
      assert.deepEqual(Object.keys(item).sort(),['current','objectId','proposed','selector']);
      assert.equal(item.selector,first);
      assert.equal(neighbor.selector,mobile?'.row > span + span':peer.selector);
      for (const side of ['current','proposed']) {
        const {box,styles} = item[side];
        assert.deepEqual(Object.keys(item[side]).sort(),['box','rootFontSizePx','styles']);
        for (const obj of page.objects) assert.equal(obj[side].rootFontSizePx,side==='current'?16:18);
        assert.deepEqual(Object.keys(container[side].styles),layout);
        assert.equal(container[side].styles['z-index'],side==='current'?'1':'2');
        assert.equal(box.x,side==='current'?8.25:13.5);
        assert.equal(box.width,side==='current'?52.5:68.75);
        assert.deepEqual(styles,{'margin-left':box.x-8+'px',width:box.width+'px'});
        assert.deepEqual(neighbor[side].styles,{});
        assert.equal(neighbor[side].box.x-box.x-box.width,8);
        assert.equal(neighbor[side].box.y,box.y);
      }
    }
  });

test('missing, ambiguous, aliased or clipped objects and unsafe computed values prevent publication',
  {skip,timeout:90000},async t => {
    const {file,plan,save} = await fixture(t);
    const first = {objectId:'item',selector:'.row > span:first-child',properties:[]};
    const cases = [
      [[{...first,selector:'.missing'}],'',/missing, hidden or ambiguous/],
      [[{...first,selector:'.row span'}],'',/missing, hidden or ambiguous/],
      [[first,{...first,objectId:'again',selector:'.row span:nth-child(1)'}],'',/duplicate/],
      [[first],'.row{overflow:hidden}.row span:first-child{transform:translateX(-5px)}',/clipped/],
      [[first],'.row{clip-path:inset(100%)}',/clipped/],
      [[first],'.row{filter:opacity(0)}',/hidden/],
      [[{...first,selector:'p:last-of-type'}],'p:last-of-type{opacity:0}',/missing, hidden or ambiguous/],
      [[{...first,properties:['fill']}],'.row{fill:url(#private)}',/computed object style/],
      [[{...first,selector:'html:not(:has(head style)) h1,html:has(head style) button'}],'',/changed targets/]
    ];
    for (const [i,[objects,extra,expected]] of cases.entries()) {
      plan.pages[0].objects = objects;
      await save();
      await writeFile(file('proposed.css'),css+extra);
      const out = 'bad-'+i;
      await assert.rejects(capture(file('plan.json'),{channel,out}),expected);
      assert.equal(existsSync(file(out+'/preview.json')),false);
    }
    // A proposed rule that reveals a previously hidden neighbor cannot supply the missing original.
    plan.pages[0].objects = [first];
    await save();
    await appendFile(file('base.css'),'.row{filter:opacity(0)}');
    await writeFile(file('proposed.css'),css+'.row{filter:none}');
    await assert.rejects(capture(file('plan.json'),{channel}),/hidden/);
    assert.equal(existsSync(file('captured/preview.json')),false);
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
