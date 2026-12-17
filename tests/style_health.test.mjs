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

function open(styleHealth,tabName='Style Health',generationMs){
  const data=metrics.summarize({rows:[],pages:[],warnings:[]});
  data.styleHealth=styleHealth;
  data.generationMs=generationMs;
  const elements={snapshot:{textContent:JSON.stringify(data)},view:new Node('main'),header:new Node('header')};
  const document={createElement:name=>new Node(name),getElementById:id=>elements[id]||new Node(id)};
  const DOMParser=class {parseFromString(){return {documentElement:new Node('svg')}}};
  vm.runInNewContext(source,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class {}});
  const tab=elements.header.all.find(n=>n.tag==='button'&&n.text===tabName);
  assert.ok(tab);
  tab.onclick();
  return elements.view;
}

test('no stale or unverified Style Health numbers',()=>{
  for(const status of ['Unverified','Stale']){
    const view=open({status});
    assert.match(view.text,/Repeat style discovery/);
    assert.doesNotMatch(view.text,/100%|Shared styles/);
  }
});

test('Style Health gives counts, history and linked finding evidence',()=>{
  const prior={metrics:{duplicates:2}};
  const current={metrics:{duplicates:1,attempts:0},revision:'a'.repeat(64),at:'test',gaps:1,
    sources:[],corrections:[],findings:[{path:'site/base.css',line:8,severity:'medium',
      id:'D1',kind:'duplicate-declaration',consumers:['orders']}]};
  const view=open({status:'Partial',current,baseline:prior,history:[prior,current],observations:2});
  assert.match(view.text,/Partial coverage/);
  assert.match(view.text,/Automatic correction attempts 0/);
  assert.match(view.text,/Automatic correction success Unknown/);
  assert.doesNotMatch(view.text,/100%|site\/base/);
  const metric=view.all.find(v=>v.tag==='details'&&v.text.startsWith('Duplicate declarations'));
  metric.open=true;
  metric.ontoggle();
  assert.match(metric.text,/Previous · 2/);
  assert.match(metric.text,/2 → 1/);
  const evidence=metric.all.find(v=>v.tag==='details'&&v.text.startsWith('Records'));
  evidence.open=true;
  evidence.ontoggle();
  assert.match(evidence.text,/medium .*site\/base.css · line 8.*orders.*Record D1.*cascade/);
  metric.open=false;
  metric.ontoggle();
  assert.doesNotMatch(metric.text,/base.css/);
});

test('drill-down distinguishes candidate edits, new issues and actual rollbacks',()=>{
  const current={metrics:{newDeviations:1,candidates:1,rollbacks:1},revision:'a'.repeat(64),at:'test',gaps:0,
    sources:[],corrections:[{id:'R1',status:'rolledBack',path:'a.css',consumers:[]},
                           {id:'R2',status:'verified',path:'b.css',consumers:[]}],
    findings:[{id:'D1',kind:'duplicate-declaration',path:'a.css',classification:'candidate',consumers:[]},
              {id:'D2',kind:'undefined-token',path:'b.css',new:true,consumers:[]}]};
  const view=open({status:'Partial',current,baseline:current,history:[current],observations:1});
  for(const [name,id] of [['New findings','D2'],['Cleanup candidates','D1'],['Automatic rollbacks','R1']]){
    const metric=view.all.find(n=>n.tag==='details'&&n.text.startsWith(name));
    metric.open=true;
    metric.ontoggle();
    const group=metric.all.find(n=>n.tag==='details'&&n.text.startsWith('Records'));
    group.open=true;
    group.ontoggle();
    assert.deepEqual(group.text.match(/Record [DR]\d/g),['Record '+id]);
  }
});

test('generation time describes this render only',()=>{
  const current={metrics:{},revision:'a'.repeat(64),at:'test',gaps:1,sources:[],findings:[],corrections:[]};
  const view=open({status:'Partial',current,baseline:current,history:[current],observations:1},'Style Health',2.75);
  const metric=view.all.find(n=>n.tag==='details'&&n.text.startsWith('Dashboard generation'));
  assert.match(metric.text,/Dashboard generation 2.75 ms/);
  metric.open=true;
  metric.ontoggle();
  assert.match(metric.text,/First observation · Unknown/);
});

test('source gap links point to affected files only',()=>{
  const current={metrics:{unverifiedSources:1},revision:'a'.repeat(64),at:'test',gaps:2,findings:[],corrections:[],
    sources:[{path:'site/orders.html',consumers:[]},{path:'site/base.css',unverified:true,consumers:[]}]};
  const view=open({status:'Partial',current,baseline:current,history:[current],observations:1});
  const metric=view.all.find(n=>n.tag==='details'&&n.text.startsWith('Unverified sources'));
  metric.open=true;
  metric.ontoggle();
  const group=metric.all.find(n=>n.tag==='details'&&n.text.startsWith('Records'));
  group.open=true;
  group.ontoggle();
  assert.match(group.text,/site\/base.css/);
  assert.doesNotMatch(group.text,/orders/);
});
