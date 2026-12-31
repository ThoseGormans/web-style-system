import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {mkdirSync,readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import vm from 'node:vm';
import * as metrics from '../skills/web-style-system/scripts/verify_metrics.mjs';

const scripts=fileURLToPath(new URL('../skills/web-style-system/scripts/',import.meta.url));
const source=readFileSync(join(scripts,'verify_dashboard.mjs'),'utf8');
const base={rows:[],pages:[],warnings:[],updated:'2026-12-31T12:00:00Z',fictional:true};
const ownerReview={workflowVersion:12,app:'Cedar Workshop',phase:3,
  milestones:['complete','complete','on hold','waiting','waiting'].map((status,i)=>
    ({phase:i+1,status,milestones:i<2?2:i===2?1:0})),
  next:{text:'Compare the two card layouts with the approved reference.'},
  release:{eligible:false,permission:'none',outcome:'Independent checks are still pending.'}};
const category=(label,match,adjust=0,unverified=0)=>({
  label,status:adjust?'Adjust':unverified||!match?'Unverified':'Match',match,adjust,unverified,
});
const quick={scope:'Changed pages only',outcome:'Adjust',
  changes:{nowMatch:3,new:1,still:1,same:12,unverified:1},
  pages:['Listings','Guides'],pageCount:2,gaps:['Guides (768px)'],gapCount:1,protected:['Orange video heading'],
  categories:[category('Typography',12),category('Horizontal spacing',6),category('Vertical spacing',4,2),
    category('Cards and alignment',3),category('Buttons and icons',8),category('Responsive layouts',2,0,1),
    category('Approved exceptions',1)],
  differences:[{label:'Vertical spacing',rule:'Card gap',expected:'16 px',actual:'10 px',count:2,pages:['Listings','Guides']}],
  next:'Check the tablet layout and review the spacing difference.',
  checkFile:'QUICK-CHECK.md',handoffFile:'SESSION-HANDOFF.md'};

class Node {
  constructor(tag){this.tag=tag;this.children=[];}
  add(option){this.selectedOptions??=[option];}
  setAttribute(name,value){this[name]=value;}
  replaceChildren(...items){this.children=items;}
  append(...items){this.children.push(...items);}
  get all(){return [this,...this.children.flatMap(child=>child instanceof Node?child.all:[])];}
  get text(){return this.children.map(child=>child instanceof Node?child.text:child).join(' ');}
}

function render(quickDesign,extra={}){
  const snapshot=metrics.summarize({...base,...extra,quickDesign});
  const nodes={view:new Node('main'),header:new Node('header'),snapshot:{textContent:JSON.stringify(snapshot)}};
  const document={getElementById:id=>nodes[id]||new Node(id),createElement:tag=>new Node(tag)};
  class DOMParser {parseFromString(){return {documentElement:new Node('svg')};}}
  vm.runInNewContext(source,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class{}});
  return nodes.view;
}

test('one checklist covers the checked scope without changing the release decision',()=>{
  const phase4={startedAt:base.updated,instructions:{status:'pending'},delivery:{result:'prepared'},outputs:[]};
  for(const extra of [{},{phase4},{ownerReview,phase4}]){
    const view=render(quick,extra);
    assert.equal(view.all.filter(n=>n.tag==='h2'&&n.text==='Quick Design Check').length,1);
    assert.match(view.text,/Quick Design Check.*Adjust.*Changed pages only.*12 matches.*4 matches · 2 to adjust.*1 unverified/s);
    assert.match(view.text,/Card gap · 10 px instead of 16 px.*Approved ·\s+16 px.*Observed ·\s+10 px.*2\s+occurrences.*Listings, Guides.*Check the tablet/s);
    assert.deepEqual(view.all.filter(n=>n.href).map(n=>n.href),[quick.checkFile,quick.handoffFile]);
    assert.doesNotMatch(render(undefined,extra).text,/Quick Design Check|Session handoff/);
  }
  const clean={...quick,outcome:'Match',categories:quick.categories.map(c=>category(c.label,1)),differences:[],gaps:[],gapCount:0};
  assert.match(render({...quick,groupCount:9}).text,/Grouped differences · 1 of 9/);
  const view=render(clean,{ownerReview});
  assert.match(view.text,/Quick Design Check\s+Match/);
  assert.match(view.text,/Release eligibility on hold.*No release permission recorded/s);
  assert.doesNotMatch(view.text,/Grouped differences/);
  for(const broken of [{categories:Array(7).fill(clean.categories[0])},{groupCount:1},{paused:true},{gaps:['Guides']}])
    assert.match(render({...clean,...broken}).text,/Quick Design Check\s+Unverified/);
});

test('owners see only complete change counts and one clear first step',()=>{
  const view=render({...quick,differences:[{...quick.differences[0],priority:'High'}]});
  assert.match(view.text,/Since the last check.*Now matching\s+3.*New difference\s+1.*Still different\s+1.*Still matching\s+12.*Not compared\s+1/s);
  assert.match(render({...quick,recheck:['Checkout'],recheckCount:3}).text,/Earlier differences to recheck\s+Checkout \(\+2 more\)/);
  assert.match(view.text,/Review first.*High priority/s);
  assert.equal(view.text.split(quick.next).length,2);
  for(const changes of [undefined,{}, {...quick.changes,still:-1},{...quick.changes,same:'12'},
                        {nowMatch:0,new:0,still:0,same:0,unverified:4}]){
    assert.doesNotMatch(render({...quick,changes}).text,/Since the last check/);
  }
  assert.doesNotMatch(render({...quick,paused:true}).text,/Since the last check/);
});

test('owners see the affected views, omitted counts and exceptions without exposing unknown values',()=>{
  const view=render({...quick,gapCount:4,guidedReview:true,
    differences:[{label:'Buttons and icons',rule:'Button alignment',count:2,pages:['Listings'],locationCount:2}]});
  assert.match(view.text,/Listings, Guides.*Still to check.*Guides \(768px\) \(\+3 more\)/s);
  assert.match(view.text,/full check.*Listings \(\+1 more\).*Keep as approved.*Orange video heading.*separate/s);
  assert.doesNotMatch(view.text,/Approved · Unknown/);
});

test('a report link must belong to the current edit and its recorded report',()=>{
  const run='a'.repeat(32),report='runs/'+run+'/PAGE-VERIFICATION.md';
  const row={id:'edit',run,checks:[],links:{Report:report}};
  const links=(evidence,edit=row)=>render({...quick,evidence},{ownerReview,rows:[edit]})
    .all.filter(n=>n.href&&n.text.includes('Verification report')).map(n=>n.href);
  assert.deepEqual(links(report),[report]);
  assert.deepEqual(links(report,{...row,run:'b'.repeat(32)}),[]);
  assert.deepEqual(links(report,{...row,links:{}}),[]);
  assert.deepEqual(links('../'+report),[]);
});

test('untrusted values stay inert, private paths are fixed and missing data cannot pass',()=>{
  const input='<img src=x onerror=alert(1)>';
  const view=render({...quick,outcome:'Match',scope:input,next:input,
    categories:[category('Untested',0),null,{label:input,status:'Match',match:-1,unverified:0,adjust:0}],
    differences:[null,{label:input,count:-1,pages:[input]}],
    checkFile:'../QUICK-CHECK.md',handoffFile:'javascript:alert(1)'});
  assert.ok(view.text.includes(input));
  assert.match(view.text,/Quick Design Check\s+Unverified.*Untested\s+Unverified/s);
  assert.ok(!view.all.some(n=>n.href||['script','img','iframe'].includes(n.tag)));
  assert.match(render({outcome:'Match'}).text,/No category checks available/);
});

const {WSS_TEST_BROWSER_CHANNEL:channel,WSS_QUICK_VISUAL_DIR:folder,WSS_QUICK_REFERENCE:reference}=process.env;
let chromium;
try{({chromium}=createRequire(import.meta.url)('playwright'));}catch{}

function html(directory){
  const read=name=>readFileSync(join(directory,name),'utf8').replaceAll('\r\n','\n');
  const js=read('verify_metrics.mjs')+'\n'+read('verify_dashboard.mjs');
  const hash=createHash('sha256').update(js).digest('base64');
  const snapshot=metrics.summarize({...base,quickDesign:quick,ownerReview});
  return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
    '<meta http-equiv="Content-Security-Policy" content="default-src \'none\';script-src \'sha256-'+hash+'\';style-src \'unsafe-inline\'">'+
    '<style>'+read('verify_dashboard.css')+'</style><body><header id="header"></header><main id="view"></main>'+
    '<section id="findings" hidden></section><script type="application/json" id="snapshot">'+
    JSON.stringify(snapshot).replaceAll('<','\\u003c')+'</script><script type="module">'+js+'</script>';
}

test('the offline dashboard fits small screens and keyboard users can inspect the grouped differences',
  {skip:!channel||!chromium},async()=>{
    const browser=await chromium.launch({channel,headless:true});
    try{
      const page=await browser.newPage({offline:true,forcedColors:'none',colorScheme:'light',deviceScaleFactor:1,timezoneId:'UTC'});
      const errors=[];
      page.on('pageerror',error=>errors.push(error.message));
      page.on('request',request=>errors.push(request.url()));
      if(folder)mkdirSync(folder,{recursive:true});
      for(const [width,height,y] of [[1440,960,255],[768,1024,375],[390,844,850],[320,720,900]]){
        await page.setViewportSize({width,height});
        for(const [label,directory] of [['before',reference],['after',scripts]]){
          if(!directory)continue;
          await page.goto('about:blank');
          await page.setContent(html(directory));
          await page.getByRole('heading',{name:ownerReview.app}).waitFor();
          assert.equal(await page.evaluate(y=>{scrollTo(0,y);return scrollY;},y),y);
          if(folder)await page.screenshot({path:join(folder,label+'-'+width+'.png')});
          if(label==='before')continue;
          const panel=page.locator('.quickDesign');
          assert.ok(await panel.getByText('Since the last check',{exact:true}).isVisible());
          assert.equal(await panel.locator('.quickChanges dd').allTextContents().then(values=>values.join(',')),'3,1,1,12,1');
          assert.ok(await panel.getByText('Guides (768px)',{exact:true}).isVisible());
          assert.ok(await panel.getByText('Orange video heading',{exact:false}).isVisible());
          const toggle=panel.locator('summary');
          await toggle.focus();
          await page.keyboard.press('Enter');
          assert.ok(await panel.getByText('Approved · 16 px / Observed · 10 px',{exact:true}).isVisible());
          await page.keyboard.press('Tab');
          assert.equal(await page.evaluate(()=>document.activeElement.getAttribute('href')),quick.checkFile);
          await page.keyboard.press('Tab');
          assert.equal(await page.evaluate(()=>document.activeElement.getAttribute('href')),quick.handoffFile);
          assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width);
          if(folder)await panel.screenshot({path:join(folder,'expanded-'+width+'.png')});
        }
      }
      assert.deepEqual(errors,[]);
    }finally{await browser.close();}
  });
