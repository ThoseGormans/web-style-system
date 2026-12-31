import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import * as metrics from '../skills/web-style-system/scripts/verify_metrics.mjs';

const source=readFileSync(new URL('../skills/web-style-system/scripts/verify_dashboard.mjs',import.meta.url),'utf8');
class Node {
  children=[];
  style={};
  dataset={};
  constructor(tag){this.tag=tag}
  setAttribute(k,v){this[k]=v}
  add(opt){this.selectedOptions??=[opt]}
  append(...children){this.children.push(...children)}
  prepend(...children){this.children.unshift(...children)}
  get firstChild(){return this.children[0]}
  querySelectorAll(tag){return this.all.filter(n=>n.tag===tag)}
  replaceChildren(...children){this.children=children}
  focus(){}
  get all(){return [this,...this.children.flatMap(v=>v instanceof Node?v.all:[])]}
  get text(){return this.children.map(v=>v instanceof Node?v.text:v).join(' ')}
}
const run='a'.repeat(32);
const outputId='f'.repeat(64);
const folder='output-reviews/'+outputId+'/';
const phase4={startedAt:'2026-01-01T12:00:00+00:00',edits:0,affected:0,manual:0,automatic:0,
  recorded:0,coverage:null,shared:0,corrected:0,returned:0,matched:0,differences:0,unverified:0,sets:1,
  delivery:{result:'prepared',open:null,customer:'unknown',approvedChanges:2},instructions:{status:'pending'},outputs:[]};
function render(overview,rows=[]){
  const data=metrics.summarize({rows,pages:[],warnings:[],updated:'2026-01-02T09:00:00+00:00'});
  const nodes={snapshot:{textContent:JSON.stringify({...data,phase4:overview})},header:new Node('header'),view:new Node('main')};
  const document={createElement:tag=>new Node(tag),getElementById:key=>nodes[key]||new Node(key)};
  const DOMParser=class{parseFromString(){return {documentElement:new Node('svg')}}};
  vm.runInNewContext(source,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class{}});
  return nodes.view;
}
test('the first view shows real scope, opt-outs and gaps without invented success',()=>{
  const initial=render(phase4);
  assert.match(initial.text,/Design changes.*No page edits.*Verify plan.*Unknown/s);
  assert.doesNotMatch(initial.text,/100%|all checks passed|release verified/i);
  assert.doesNotMatch(render(undefined).text,/Design changes/);
  assert.match(render({...phase4,instructions:{status:'held',counts:{kept:1,installed:0,files:1,pending:0,deferred:0,replaced:0}}}).text,/kept 1/i);
  assert.match(render({...phase4,delivery:{result:'alert',customer:'changed'}}).text,/customer site changed/i);
});
test('the release banner retains the original phase in historical dashboards',()=>{
  assert.match(render(phase4).text,/Phase 4 · Private dashboard/);
  assert.match(render({...phase4,workflowVersion:12,releasePhase:5}).text,/Phase 5 · Private dashboard/);
});
test('show measured values, affected page and real evidence together on the overview',()=>{
  const root='runs/'+run+'/';
  const check={status:'Adjust',page:'Orders',rule:'heading',measured:true,component:'Table heading',
    expected:{'font-size':'16px'},observed:{'font-size':'14px'},description:'The smaller text can be harder to read.',
    reference:root+'approved.png', current:root+'current.png'};
  const row={id:run,run,kind:'one page',at:'2026-01-02T00:00:00Z',changes:{'header.css':'updated'},eligible:true,
    source:'abc123',affected:['orders'],origin:'manual',links:{Report:root+'PAGE-VERIFICATION.md'},
    outcome:'Needs adjustment',action:'Review the measured difference.',checks:[check]};
  const view=render({...phase4,configured:true,edits:1,affected:1,manual:1,recorded:1,coverage:100,differences:1},[row]);
  assert.match(view.text,/Web Style System found.*Orders.*Table heading.*smaller text.*Approved design.*16 ?px.*Current page.*14 ?px/s);
  assert.deepEqual(view.all.filter(x=>x.tag==='img').map(x=>x.src),[check.reference,check.current]);
  assert.ok(view.all.some(x=>x.href===row.links.Report));
});
test('email and report comparisons handle unverified and unsafe images without entering markup',()=>{
  const item={id:outputId,kind:'email',outcome:'Adjust',label:'Invoice',component:'Title',at:'2026-01-02T00:00:00Z',
    reference:folder+'approved.png',current:folder+'current.png',path:folder+'PAGE-VERIFICATION.md',description:'The email title has changed.'};
  const view=render({...phase4,outputs:[item,{...item,kind:'report',outcome:'Unverified',label:'<script>bad()</script>',
    reference:'javascript:bad()',current:folder+'../other.png',path:'https://other.invalid'}]});
  assert.match(view.text,/Invoice.*email title has changed.*Approved design.*Current email.*Unverified/s);
  assert.deepEqual(view.all.filter(n=>n.tag==='img').map(n=>n.src),[item.reference,item.current]);
  assert.ok(view.all.every(x=>x.tag!=='script'&&(!x.href||x.href.startsWith(folder))));
});

const exportsRoot='exports/'+run+'/';
const ledger='runs/'+run+'/page-verification.json';
function editSnapshot(images,links){
  const check={status:'Adjust',page:'Orders',rule:'spacing',tolerance:{},measured:true,
    context:{role:'user',state:'open',theme:'light',engine:'chrome',viewport:{width:390,height:844},scroll:{y:0}},...images};
  const row={id:run,run,kind:'page edit',at:'2026-01-02T00:00:00Z',changes:{'style.css':'updated'},eligible:true,
    source:'abc123',affected:['orders'],excluded:[],origin:'manual',links,outcome:'Needs adjustment',action:'Review spacing.',checks:[check]};
  const view=render({...phase4,configured:true},[row]);
  view.all.find(n=>n.tag==='button'&&n.text.includes('Details')).onclick();
  return view;
}
test('edit links keep exported evidence and the original run ledger together',()=>{
  const links={Report:exportsRoot+'PAGE-VERIFICATION.md',PDF:exportsRoot+'PAGE-VERIFICATION.pdf',
    Evidence:ledger,'Correction prompt':exportsRoot+'AI-FIX-PROMPT.md'};
  const images={reference:exportsRoot+'approved.jpg',current:exportsRoot+'current-1.png',before:exportsRoot+'before.webp'};
  const edit=editSnapshot(images,links);
  assert.deepEqual(edit.all.filter(n=>n.tag==='img').map(n=>n.src),[images.reference,images.current]);
  assert.deepEqual(edit.all.filter(n=>n.href).map(n=>n.href),[images.before,...Object.values(links)]);
});
test('edited snapshots cannot direct the browser outside the recorded evidence',()=>{
  const other='runs/'+'b'.repeat(32)+'/';
  const links={Report:other+'PAGE-VERIFICATION.md',PDF:exportsRoot+'other.pdf',
    Evidence:exportsRoot+'page-verification.json','Correction prompt':'https://example.invalid/prompt.md'};
  const edit=editSnapshot({reference:'//example.invalid/a.png',current:exportsRoot+'../other.png',before:'data:,invalid'},links);
  assert.deepEqual(edit.all.filter(n=>n.href||n.src),[]);
  assert.match(edit.text,/No matching approved image/);
  const safe=exportsRoot+'after.png';
  const invalid=[other+'after.png',exportsRoot+'%2e%2e/after.png',exportsRoot+'after.png?x',
    exportsRoot+'after.svg',exportsRoot+'after.png\n',[safe],'https://example.invalid/a.png'];
  const tiles=invalid.map((reference,offset)=>({reference,current:safe,diff:exportsRoot+'a\\other.png',offset}));
  const detail=editSnapshot({visual:{tiles}}, {Evidence:ledger});
  assert.deepEqual(detail.all.filter(n=>n.src).map(n=>n.src),tiles.map(()=>safe));
  assert.deepEqual(detail.all.filter(n=>n.href).map(n=>n.href),[...tiles.map(()=>safe),ledger]);
  assert.match(detail.text,/Image unavailable/);
});

test('a single edit and an instruction opt-out stay legible in the summary',()=>{
  const single=render({...phase4,edits:1,affected:1,recorded:1,manual:1,shared:1,differences:1,matched:1,returned:1,
    delivery:{result:'authorized',approvedChanges:1,open:null,customer:'unknown'},
    instructions:{status:'installed',verifyOff:1,counts:{files:1,installed:1,pending:0,kept:0,replaced:0,deferred:0}}});
  for(const words of ['1 page edit since setup','1 affected view ·','1 shared change','1 manual result',
    '1 match ·','1 repeat problem','1 approved change ·','1 instruction file.','Delivery unconfirmed']){
    assert.ok(single.text.includes(words),words);
  }
  assert.doesNotMatch(single.text,/1 (?:manual results|instruction files|repeat problems|shared changes)/);
});

test('owner summary separates completed checks, attempts, gaps and restoration evidence',()=>{
  const info={...phase4,configured:true,edits:2,automatic:1,recorded:2,coverage:50,manual:1,
    protection:{status:'Attention required',source:'Watcher',observed:true,complete:false,action:'Review missing evidence.'},
    metrics:{checked:1,autoChecked:0,automaticCoverage:0,compliance:100,samples:0,
      medianMs:null,p95Ms:null,rollbacks:2,restored:1,verifiedFixes:3}};
  const view=render(info);
  assert.match(view.text,/Attention required.*Review missing evidence.*1 of 2.*0%/s);
  assert.match(view.text,/3 verified fixes.*1 of 2 rollbacks/s);
  assert.match(view.text,/Median.*Unknown.*95th percentile.*Unknown/s);
  const panels=view.all.filter(e=>e.tag==='details');
  assert.ok(panels.some(n=>n.text.includes('How we counted')&&!n.open));
  assert.ok(panels.some(n=>n.text.includes('Edit history')&&!n.open));
  assert.match(render({...info,protection:{status:'Disabled',action:'Checks are off.'}}).text,/Disabled.*Checks are off/s);
  assert.match(render({...info,protection:{status:'Active',action:'Complete.'}}).text,/Active.*Complete/s);
});

const objectReview={total:8,verified:3,open:2,kept:2,exceptions:1,buttons:4,buttonsVerified:2,buttonsOpen:2,
  scopeKnown:true,examples:[{page:'Orders',objectId:'pay',styleId:'primary',state:'disabled',status:'unverified'}]};

test('object coverage separates open buttons, kept styles and approved exceptions',()=>{
  const view=render({...phase4,objectReview});
  assert.match(view.text,/2 of 4 buttons verified.*2 buttons unverified/s);
  assert.match(view.text,/3 of 8 objects verified.*2 open/s);
  assert.match(view.text,/Kept current style · 2.*Approved exceptions · 1/s);
  const detail=view.all.find(n=>n.tag==='details'&&n.text.includes('Object and style IDs'));
  assert.ok(detail&&!detail.open);
  assert.match(detail.text,/Orders.*pay.*primary.*disabled.*unverified/s);
  assert.doesNotMatch(render(phase4).text,/buttons verified|Object and style IDs/);
});

test('known examples cannot prove page coverage or create markup',()=>{
  const examples=Array.from({length:5},(_,i)=>({page:'<script>sample()</script>',objectId:'object-'+i,
    state:'<img src="bad">',styleId:'javascript:sample()',status:'verified'}));
  const view=render({...phase4,objectReview:{...objectReview,scopeKnown:false,verified:8,buttonsVerified:4,
    open:0,buttonsOpen:0,exceptions:0,kept:0,examples}});
  assert.match(view.text,/4 of 4 buttons verified/);
  assert.match(view.text,/Page coverage still needs evidence/);
  assert.doesNotMatch(view.text,/all buttons verified|full coverage|100%|object-3/i);
  const detail=view.all.find(n=>n.tag==='details'&&n.text.includes('Object and style IDs'));
  assert.match(detail.text,/object-0.*object-2/s);
  assert.ok(detail.all.every(n=>!['script','a','img','iframe'].includes(n.tag)&&!n.href&&!n.src));
});

test('impossible, missing and empty button totals do not imply success',()=>{
  for(const sample of [null,{}, {...objectReview,buttonsVerified:9}, {...objectReview,buttonsOpen:-1},
                       {...objectReview,open:'0'}, {...objectReview,total:1}]){
    const view=render({...phase4,objectReview:sample});
    assert.match(view.text,/Object and button counts are unverified/);
    assert.doesNotMatch(view.text,/buttons verified|Object and style IDs/);
  }
  const empty=render({...phase4,objectReview:{...objectReview,buttons:0,buttonsOpen:0,buttonsVerified:0,examples:[]}});
  assert.match(empty.text,/No buttons recorded/);
  assert.doesNotMatch(empty.text,/0 of 0|Object and style IDs/);
});
