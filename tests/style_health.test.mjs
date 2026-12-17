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

function open(styleHealth,tabName='Style Health'){
  const data=metrics.summarize({rows:[],pages:[],warnings:[]});
  data.styleHealth=styleHealth;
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
