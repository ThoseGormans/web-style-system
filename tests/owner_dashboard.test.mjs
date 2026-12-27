import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import vm from 'node:vm';
import * as metrics from '../skills/web-style-system/scripts/verify_metrics.mjs';

const scripts = new URL('../skills/web-style-system/scripts/', import.meta.url);
const script = readFileSync(new URL('verify_dashboard.mjs', scripts), 'utf8');
const meter = (checked, total) => ({ checked, total });
const documents = 'final-results/' + 'e'.repeat(32) + '/';
const visualDocuments = 'final-results/' + 'e'.repeat(64) + '/';
const base = {
  rows: [], pages: [], warnings: [], updated: '2026-12-27T21:00:00Z', fictional: true,
};
const earlier = {
  startedAt: '2026-12-27T17:00:00Z', edits: 0, affected: 0, manual: 0, automatic: 0,
  recorded: 0, coverage: null, shared: 0, corrected: 0, returned: 0, matched: 0, differences: 0, unverified: 0,
  delivery: { result: 'prepared', approvedChanges: 2, open: null, customer: 'unknown' },
  instructions: { status: 'pending' }, outputs: [],
};
const review = {
  workflowVersion: 12, phase: 4, app: 'Cedar Workshop',
  milestones: ['complete','complete','complete','on hold','waiting'].map((status,i) =>
    ({phase:i+1,status,milestones:i<3?2:i===3?1:0})),
  scope: 'Improve label spacing and alignment on the reservation form.',
  candidate: 'a'.repeat(64),
  source: 'b'.repeat(64),
  implementation: {
    status: 'Complete',
    coverage: {pages:meter(2,2),views:meter(3,3),states:meter(4,4),objects:meter(8,8),relationships:meter(4,4),measurements:meter(12,12)},
    findings: [{label:'Updated the label spacing',note:'The original desktop check matched the approved design.'}],
  },
  independent: {
    status: 'Open checks',
    coverage: {pages:meter(2,2),views:meter(3,3),states:meter(4,null),objects:meter(7,8),relationships:meter(3,4),measurements:meter(10,12)},
    findings: [{label:'Mobile label spacing differs',note:'Measured 3 px. Approved spacing is 8 px.'}],
    limits: ['One validation message needs an independent capture.'],
  },
  choices: {retained:2,exceptions:1,details:[{label:'Invoice title',note:'Existing size retained'}]},
  observedAt: '2026-12-27T21:00:00Z',
  timing:{phase1:35,phase2:73,phase3:156,phase4:22,phase5:null,total:286},
  release:{eligible:false,permission:'none',outcome:'Independent checks remain open.'},
  next:{text:'Confirm access to the validation state.',prompt:'Please allow a local review of the validation message.'},
  links:{overviewPdf:documents+'overview.pdf',detailPdf:documents+'report.pdf',
    visualPdf:visualDocuments+'visual-review.pdf',comparison:visualDocuments+'comparison.html'},
};

class Node {
  children=[];
  constructor(tag) { this.tag=tag; }
  setAttribute(key,value) { this[key]=value; }
  add(option) { this.selectedOptions??=[option]; }
  append(...kids) { this.children.push(...kids); }
  replaceChildren(...kids) { this.children=kids; }
  get all() { return [this,...this.children.flatMap(kid=>kid instanceof Node?kid.all:[])]; }
  get text() { return this.children.map(kid=>kid instanceof Node?kid.text:kid).join(' '); }
  focus() {}
  select() {}
}

function render(ownerReview) {
  const snapshot=metrics.summarize({...base,phase4:earlier,ownerReview});
  const nodes={snapshot:{textContent:JSON.stringify(snapshot)},view:new Node('main'),header:new Node('header')};
  const document={getElementById:key=>nodes[key]||new Node('div'),createElement:tag=>new Node(tag)};
  const DOMParser=class { parseFromString() { return {documentElement:new Node('svg')}; }};
  vm.runInNewContext(script,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class{}});
  return nodes.view;
}

test('V12 shows five stable milestones and separate measured coverage',()=>{
  const view=render(review);
  assert.equal(view.all.filter(node=>node.tag==='progress').length,5);
  const current=view.all.find(node=>node['aria-current']==='step');
  assert.match(current.text,/Phase 4.*Independent Cross-Validation.*On hold.*1 of 2 milestones/s);
  assert.match(view.text,/Implementation checks.*12 of 12 checked.*Independent checks.*4 checked · Total unknown.*10 of 12 checked/s);
  assert.match(view.text,/Elapsed time.*Independent Cross-Validation 22 s.*Release and Protect Unknown.*Total · 4 min 46 s/s);
  assert.match(view.text,/Retained choices · 2.*Approved exceptions · 1/s);
  assert.match(view.text,/Mobile label spacing differs.*3 px.*Approved spacing is 8 px/s);
  assert.match(view.text,/Snapshot · 27 Dec 2026.*21:00 UTC/s);
  assert.match(view.text,/Retained choices and approved exceptions.*Invoice title.*Existing size retained/s);
  assert.match(render({...review,audit:{coverage:{pages:meter(4,null)}}}).text,/Application audit.*4 checked · Total unknown/s);
});

test('pending authority, genuine permission and an unavailable total use different states',()=>{
  assert.match(render(review).text,/Release eligibility on hold.*No release permission recorded/s);
  const later=render({...review,phase:5,release:{eligible:true,permission:'none'}});
  assert.match(later.text,/Eligible for the release step.*No release permission recorded/s);
  assert.match(render({...review,release:{eligible:true,permission:'preparation'}}).text,/Preparation only/);
  assert.match(render({...review,release:{eligible:true,deliveryEligible:false,permission:'none'}}).text,/Eligible for local preparation/);
  assert.match(render({...review,release:{eligible:true,permission:'delivery'}}).text,/Delivery authorized/);
  const invalid=meter(5,3);
  const limited=render({...review,implementation:{coverage:{pages:invalid,views:meter(null,0),states:meter(0,0)}}});
  assert.match(limited.text,/Implementation checks.*Pages Unknown.*Views Unknown.*States None in scope/s);
  assert.doesNotMatch(limited.text,/5 of 3|0 of 0|NaN|undefined/);
});

test('owner text is inert and each document pair must come from its own review folder',()=>{
  const content='<img src=x onerror=alert(1)>';
  const payload={...review,app:content,scope:content,source:'../../bad',next:{text:content,prompt:content},
    independent:{findings:[{label:content,note:content}]},
    links:{...review.links,comparison:'javascript:alert(1)',visualPdf:documents+'../visual-review.pdf'}};
  const view=render(payload);
  assert.ok(view.text.includes(content));
  assert.ok(view.all.some(n=>n.tag==='textarea'&&n.readOnly&&n.value===content));
  assert.ok(view.all.every(n=>!['script','img','iframe'].includes(n.tag)));
  assert.deepEqual(view.all.filter(n=>n.href).map(n=>n.href),[review.links.overviewPdf,review.links.detailPdf]);
  assert.deepEqual(render(review).all.filter(n=>n.href).map(n=>n.href),Object.values(review.links));
  assert.deepEqual(render({...review,links:{...review.links,detailPdf:review.links.detailPdf.replace('e'.repeat(32),'f'.repeat(32))}})
    .all.filter(n=>n.href).map(n=>n.href),[review.links.visualPdf,review.links.comparison]);
  assert.doesNotMatch(render(undefined).text,/Review milestones|Independent checks|Copy prompt/);
  assert.match(render(undefined).text,/Phase 4 · Fictional data.*Design changes/s);
});

const channel = process.env.WSS_TEST_BROWSER_CHANNEL;
let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch {}
const baseline=process.env.WSS_PHASE6_BASELINE;
const evidenceFolder=process.env.WSS_PHASE6_VISUAL_DIR;
const legacyWithOutputs={...earlier,outputs:Array.from({length:5},(_,i)=>({
  id:String(i+1).repeat(64),kind:'email',label:'Sample confirmation '+(i+1),component:'Message heading',
  outcome:'Adjust',fictional:true,at:base.updated,
  description:'The heading is ready for a new capture.',
}))};

function asset(name,revision) {
  return revision?execFileSync('git',['show',revision+':skills/web-style-system/scripts/'+name],{encoding:'utf8'}):
    readFileSync(new URL(name,scripts),'utf8');
}

function html(snapshot,revision) {
  const bundle=(asset('verify_metrics.mjs',revision)+'\n'+asset('verify_dashboard.mjs',revision)).replaceAll('\r\n','\n');
  const digest=createHash('sha256').update(bundle).digest('base64');
  return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
    '<meta http-equiv="Content-Security-Policy" content="default-src \'none\';script-src \'sha256-'+digest+'\';style-src \'unsafe-inline\';form-action \'none\';base-uri \'none\'">'+
    '<style>'+asset('verify_dashboard.css',revision)+'</style><body><header id="header"></header><main id="view" tabindex="-1"></main>'+
    '<section id="findings" hidden></section><script type="application/json" id="snapshot">'+
    JSON.stringify(metrics.summarize(snapshot)).replaceAll('<','\\u003c')+'</script><script type="module">'+bundle+'</script>';
}

test('offline Chrome verifies owner layout, keyboard navigation and the manual copy fallback',
  {skip:!channel||!chromium}, async()=>{
    const browser=await chromium.launch({channel,headless:true});
    try {
      const context=await browser.newContext({offline:true,serviceWorkers:'block',timezoneId:'UTC',deviceScaleFactor:1,
        forcedColors:'none',colorScheme:'light'});
      const page=await context.newPage();
      const errors=[],requests=[];
      page.on('pageerror',error=>errors.push(error.message));
      page.on('console',message=>{if(message.type()==='error')errors.push(message.text());});
      page.on('request',request=>requests.push(request.url()));
      async function open(snapshot,revision) {
        await page.goto('about:blank');
        await page.emulateMedia({colorScheme:'light',forcedColors:'none'});
        await page.setContent(html(snapshot,revision));
      }
      if(evidenceFolder)mkdirSync(evidenceFolder,{recursive:true});
      const results=[];
      for(const [width,height] of [[1440,960],[768,1024],[390,844],[320,720]]){
        await page.setViewportSize({width,height});
        await open({...base,phase4:earlier,ownerReview:review});
        await page.getByRole('heading',{name:'Cedar Workshop'}).waitFor();
        const progress=page.getByLabel('Independent Cross-Validation milestones');
        assert.equal(await progress.evaluate(el=>el.value),1);
        assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
        if(evidenceFolder&&(width===1440||width===390)){
          await page.screenshot({path:evidenceFolder+'/owner-'+width+'.png'});
          await page.getByRole('heading',{name:'Implementation checks'}).evaluate(el=>el.scrollIntoView({block:'start'}));
          await page.screenshot({path:evidenceFolder+'/owner-'+width+'-coverage.png'});
        }
        if(baseline){
          for(const scrollY of [0,410]){
            const renders=[];
            for(const [label,revision] of [['baseline',baseline],['implementation',undefined]]){
              await open({...base,phase4:legacyWithOutputs},revision);
              await page.getByRole('heading',{name:'Design changes'}).waitFor();
              const actual=await page.evaluate(y=>{scrollTo(0,y);return scrollY;},scrollY);
              const image=await page.screenshot({path:evidenceFolder?evidenceFolder+'/'+label+'-'+width+'-'+scrollY+'.png':undefined});
              renders.push({actual,digest:createHash('sha256').update(image).digest('hex')});
            }
            assert.deepEqual(renders[0],renders[1]);
            assert.equal(renders[0].actual,scrollY);
            results.push({width,height,scrollY,sha256:renders[0].digest});
          }
        }
      }
      await open({...base,phase4:earlier,ownerReview:review});
      await page.getByRole('heading',{name:'Cedar Workshop'}).waitFor();
      const candidate=page.getByText('Candidate and source',{exact:true});
      await candidate.focus();
      await page.keyboard.press('Enter');
      assert.ok(await page.getByText(review.candidate,{exact:true}).isVisible());
      await page.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true}));
      await page.getByRole('button',{name:'Copy prompt'}).focus();
      await page.keyboard.press('Enter');
      assert.match(await page.getByRole('status').textContent(),/Prompt selected/);
      assert.deepEqual(await page.getByLabel('Suggested reply').evaluate(el=>[el.selectionStart,el.selectionEnd]),[0,review.next.prompt.length]);
      await open({...base,phase4:earlier,ownerReview:{...review,app:'<svg onload="throw 1">'}});
      await page.getByRole('heading',{name:'<svg onload="throw 1">'}).waitFor();
      assert.equal(await page.locator('svg[onload]').count(),0);
      if(baseline&&evidenceFolder){
        const atRelease={...earlier,workflowVersion:12,releasePhase:5};
        const validated={...review,phase:5,release:{eligible:true,permission:'none',outcome:'Independent checks complete.'},
          milestones:review.milestones.map(item=>item.phase===4?{...item,status:'complete',milestones:2}:item),
          independent:{...review.implementation,findings:[]},
          next:{text:'Confirm whether to prepare the test release.',prompt:'Please prepare the release for review.'}};
        await page.setViewportSize({width:390,height:844});
        await open({...base,phase4:atRelease},baseline);
        await page.getByRole('heading',{name:'Design changes'}).waitFor();
        await page.screenshot({path:evidenceFolder+'/v12-baseline-390.png'});
        await open({...base,phase4:atRelease,ownerReview:validated});
        await page.getByRole('heading',{name:'Cedar Workshop'}).waitFor();
        await page.screenshot({path:evidenceFolder+'/v12-implementation-390.png'});
      }
      assert.deepEqual(errors,[]);
      assert.deepEqual(requests,[]);
      if(evidenceFolder)writeFileSync(evidenceFolder+'/dashboard-browser.json',JSON.stringify({
        browser:browser.version(),state:'Dashboard overview',deviceScaleFactor:1,
        timezone:'UTC',offline:true,comparisons:results, rendering:await page.evaluate(()=>({
          forcedColors:matchMedia('(forced-colors: active)').matches,
          background:getComputedStyle(document.body).backgroundColor,
        })),
      },null,2));
    }finally{
      await browser.close();
    }
  });
