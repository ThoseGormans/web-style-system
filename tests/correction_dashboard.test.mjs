import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import * as metrics from '../skills/web-style-system/scripts/verify_metrics.mjs';

const source=readFileSync(new URL('../skills/web-style-system/scripts/verify_dashboard.mjs',import.meta.url),'utf8');
class Node {
  children=[];
  constructor(tag){ this.tag=tag }
  append(...nodes){ this.children.push(...nodes) }
  replaceChildren(...nodes){ this.children=nodes }
  setAttribute(key,value){ this[key]=value }
  focus(){}
  add(option){ this.selectedOptions??=[option] }
  get all(){return [this,...this.children.flatMap(child=>child instanceof Node?child.all:[])]}
  get text(){return this.children.map(child=>child instanceof Node?child.text:child).join(' ')}
}

function open(corrections,context={},tabName='Corrections'){
  const data=metrics.summarize({rows:[],pages:[],warnings:[],corrections});
  Object.assign(data,context);
  const elements={snapshot:{textContent:JSON.stringify(data)},view:new Node('main'),header:new Node('header')};
  const document={createElement:name=>new Node(name),getElementById:id=>elements[id]||new Node(id)};
  const DOMParser=class {parseFromString(){return {documentElement:new Node('svg')}}};
  vm.runInNewContext(source,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class {}});
  const tab=elements.header.all.find(n=>n.tag==='button'&&n.text===tabName);
  assert.ok(tab);
  tab.onclick();
  return elements.view;
}

test('uncertain records cannot grant clearance',()=>{
  const page=open({schema:'corrections/6',status:'Unknown',mode:'verify'});
  assert.match(page.text,/Unknown/);
  assert.doesNotMatch(page.text,/100%|Verified in scope/i);
});

test('trusted image links only and no owner or repair action on the dashboard',()=>{
  const prefix='runs/'+'a'.repeat(32)+'/';
  const view={rule:'DOC-02',page:'docs',context:{state:'saved',viewport:{width:390,height:844}},
    expected:{'font-size':'16px'},observed:{'font-size':'13px'},actual:{'font-size':'16px'},
    original:'javascript:alert(1)',reference:prefix+'reference.png',corrected:prefix+'../elsewhere.png'};
  const event={rule:'DOC-02',affected:['docs'],file:'site/cards.css',status:'verified',
    changes:[],reason:'<script>unsafe()</script>',views:[view],eligible:true,attempted:true};
  const page=open({schema:'corrections/6',mode:'automatic',status:'Current',rules:['DOC-02'],files:['site/cards.css'],
    events:[event],latest:event,metrics:{eligible:1,verified:1,rate:100,skipped:{},typography:{}}});
  assert.match(page.text,/1 of 1/);
  assert.match(page.text,/Original defect/);
  assert.match(page.text,/Corrected render/);
  assert.deepEqual(page.all.filter(n=>n.tag==='img').map(n=>n.src),[view.reference]);
  assert.ok(!page.all.some(n=>n.tag==='script'||n.tag==='button'&&/repair|approve/i.test(n.text)));
});

test('a rolled-back patch shows attempted renders in every affected view',()=>{
  const event={rule:'DOC-02',affected:['docs','recent'],status:'rolledBack',attempted:true,
    changes:[],views:['docs','recent'].map(page=>({page,rule:'DOC-02',result:'Adjust'}))};
  const page=open({schema:'corrections/6',mode:'automatic',status:'Current',rules:[],files:[],
    events:[event],latest:event,metrics:{eligible:1,attempted:1,rollbacks:1,verified:0,rate:0,skipped:{},typography:{}}});
  assert.doesNotMatch(page.text,/Corrected render/);
  assert.equal(page.text.match(/Attempted render/g)?.length,2);
});

test('a later edit, stale source or unknown governance keeps verified history separate',()=>{
  const event={rule:'DOC-02',affected:['docs'],edit:'repair',corrected:'run',status:'verified',credited:true,
    changes:[],reason:'Measured at repair time',views:[{component:'Caption',rule:'DOC-02',page:'docs'}]};
  const corrections={schema:'corrections/6',mode:'automatic',status:'Current',rules:[],files:[],
    events:[event],latest:event,metrics:{eligible:1,verified:1,rate:100,skipped:{},typography:{}}};
  const context={current:'repair',revision:'old',freshness:'Current at refresh',
    rows:[{id:'repair',run:'run',source:'old',checks:[],changes:{},affected:[],kind:'full',outcome:'Verified'}],
    governance:{schema:'governance/5',status:'Current',revision:'old',causes:[],gaps:[]}};
  assert.match(open(corrections,context).text,/Verified in scope/i);
  for(const change of [{current:'another'},{freshness:'Unknown'},{revision:'new'},
    {governance:{...context.governance,status:'Unknown'}},{rows:[{...context.rows[0],run:'another'}]}]){
    const page=open(corrections,{...context,...change});
    assert.match(page.text,/Historical correction/);
    assert.doesNotMatch(page.text,/Verified in scope|Caption restored/i);
    assert.match(page.text,/1 of 1/);
  }
});

test('button overview reports compliance, defects and no credit for unattempted repairs',()=>{
  const buttons={measured:4,aligned:3,padded:2,clipped:1,wrapped:2,unknown:1,attempts:0,verified:0};
  const page=open(undefined,{buttons},'Overview');
  assert.match(page.text,/Alignment compliance · 3 \/ 4 \(75%\)/);
  assert.match(page.text,/Padding compliance · 2 \/ 4 \(50%\)/);
  assert.match(page.text,/Clipping · 1 · Avoidable wraps · 2 · Unverified · 1/);
  assert.match(page.text,/repairs \/ attempts · Unknown/);
});
