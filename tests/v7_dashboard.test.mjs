import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import * as metrics from '../skills/web-style-system/scripts/verify_metrics.mjs';

const script=readFileSync(new URL('../skills/web-style-system/scripts/verify_dashboard.mjs',import.meta.url),'utf8');
class Node {
  children=[];
  constructor(tag){this.tag=tag}
  append(...nodes){this.children.push(...nodes)}
  replaceChildren(...nodes){this.children=nodes}
  setAttribute(key,value){this[key]=value}
  focus(){}
  add(option){this.selectedOptions??=[option]}
  get all(){return [this,...this.children.flatMap(child=>child instanceof Node?child.all:[])]}
  get text(){return this.children.map(child=>child instanceof Node?child.text:child).join(' ')}
  find(tag,name){return this.all.find(n=>n.tag===tag&&n.text.trim()===name)}
}
function dashboard(usability){
  const data=metrics.summarize({rows:[],pages:[],warnings:[]});
  const snapshot={textContent:JSON.stringify({...data,usability})};
  const nodes={snapshot,view:new Node('main'),header:new Node('header')};
  const document={createElement:name=>new Node(name),getElementById:id=>nodes[id]||new Node(id)};
  const DOMParser=class {parseFromString(){return {documentElement:new Node('svg')}}};
  vm.runInNewContext(script,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class {}});
  const tab=nodes.header.find('button','Usability');
  if(usability===undefined)assert.equal(tab,undefined);
  else tab.onclick();
  return nodes.view;
}
const image='usability/'+'a'.repeat(64)+'.png';
const view={id:'cards',page:'cards',task:'Find report',role:'reader',state:'ready',viewport:'390x844',
  evidence:image,reference:'javascript:alert(1)',proposed:image+'/../x.png'};
const finding={...view,id:'U-001',revision:'abc123',component:'title',decision:'Pending',outcome:'New',priority:'high',
  recommendation:'Wrap names',measurement:{width:100},style:'Match',observation:'<script>unsafe()</script>',
  protect:['Order'],views:[view,view,{...view,id:'recent',page:'recent',task:'Scan reports'}]};
const period={start:'2026-12-13',end:'2026-12-13',samples:3};
const report={schema:'usability/1',metrics:{K01:{name:'Coverage',value:'2 / 3',unit:'task views'}},
  period,gaps:['Blocked view'],fixture:true,revision:'abc123',findings:[finding]};

test('V6 unchanged without V7 results, invalid or absent measures remain unverified',()=>{
  assert.doesNotMatch(dashboard().text,/Usability/);
  assert.match(dashboard(null).text,/Unverified/);
  const page=dashboard(report);
  assert.match(page.text,/Fictional project.*2 \/ 3.*2 affected views.*Blocked view/);
  assert.match(page.text,/No comparable period.*K10.*Unknown/);
  assert.ok(!page.all.some(n=>n.href?.endsWith('.pdf')));
});
test('same-view filters, no results and reset preserve totals and distinguish prior period',()=>{
  const page=dashboard({...report,prior:{period:{...period,samples:2},metrics:{K01:{value:'1 / 2'}}}});
  const fields=page.all.filter(n=>n.tag==='select');
  assert.equal(fields.length,6);
  fields[0].value='recent';
  fields[0].onchange();
  assert.match(page.text,/Wrap names/);
  fields[1].value='Find report';
  fields[1].onchange();
  assert.match(page.text,/2 affected views.*No findings match.*3 samples.*2 samples.*1 \/ 2/);
  page.find('button','Clear filters').onclick();
  assert.match(page.text,/Wrap names/);
});
test('one decision at a time with text-only observations and exact local image paths',()=>{
  const page=dashboard({...report,findings:[finding,{...finding,id:'U-002',decision:'Kept'}]});
  page.find('button','View all 2').onclick();
  page.find('button','Review evidence').onclick();
  assert.match(page.text,/Style\s+Match.*<script>unsafe.*Approve proposal/);
  assert.doesNotMatch(page.text,/U-002/);
  assert.deepEqual(page.all.filter(n=>n.href).map(n=>n.href),[image,image,image]);
  assert.ok(!page.all.some(n=>n.tag==='script'||n.tag==='button'&&/approve/i.test(n.text)));
  page.find('button','Back to results').onclick();
  page.all.find(n=>n['aria-label']==='Review evidence for U-002').onclick();
  assert.doesNotMatch(page.text,/Approve proposal/);
});

test('old evidence cannot prompt a new decision without a fresh measurement',()=>{
  for(const old of [{historical:true},{revision:'older'}]){
    const page=dashboard({...report,findings:[{...finding,...old}]});
    assert.match(page.text,/No pending recommendations/);
    page.find('button','View all 1').onclick();
    page.find('button','Review evidence').onclick();
    assert.match(page.text,/Historical render/);
    assert.doesNotMatch(page.text,/Approve proposal/);
  }
});
