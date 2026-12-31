import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';
import * as metrics from '../skills/web-style-system/scripts/verify_metrics.mjs';

const source=readFileSync(new URL('../skills/web-style-system/scripts/verify_dashboard.mjs',import.meta.url),'utf8');
class Element {
  children=[];
  constructor(tag){ this.tag=tag }
  append(...nodes){ this.children.push(...nodes) }
  replaceChildren(...nodes){ this.children=nodes }
  setAttribute(key,value){ this[key]=value }
  focus(){}
  add(option){ this.selectedOptions??=[option] }
  get all(){return [this,...this.children.flatMap(child=>child instanceof Element?child.all:[])]}
  get text(){return this.children.map(child=>child instanceof Element?child.text:child).join(' ')}
}

test('list dashboard exposes measured coverage and only safe rendered links',()=>{
  const prefix='runs/'+'a'.repeat(32)+'/';
  const totals={checked:0,required:1,mismatches:1,verified:0,recurring:0,behaviorFailures:0,unknown:1,variants:0};
  const data=metrics.summarize({rows:[],pages:[],warnings:[]});
  data.listControls={schema:'list-controls/6',status:'Incomplete',metrics:{pagination:totals},gaps:[]};
  data.rows=[{id:'test',run:'a'.repeat(32),affected:['orders'],links:{Evidence:prefix+'page-verification.json'},
    checks:[{page:'orders',rule:'pager',current:prefix+'orders.png',reference:'javascript:bad()',context:{state:'first'}}],
    listControls:[{page:'orders',rule:'pager',component:'table',type:'pagination',variant:'shared',
      roles:[{role:'next',status:'Adjust',behavior:'Unverified'}]}]}];
  const view=new Element('main'), header=new Element('header');
  const elements={snapshot:{textContent:JSON.stringify(data)},view,header};
  const document={createElement:key=>new Element(key),getElementById:key=>elements[key]||new Element(key)};
  const DOMParser=class {parseFromString(){return {documentElement:new Element('svg')}}};
  vm.runInNewContext(source,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class {}});
  const tab=header.all.find(n=>n.tag==='button'&&n.text==='List controls');
  assert.ok(tab);
  tab.onclick();
  assert.match(view.text,/0 \/ 1/);
  assert.match(view.text,/orders/i);
  assert.match(view.text,/Unverified/);
  const links=new Set(view.all.filter(n=>'href' in n).map(n=>n.href));
  assert.deepEqual(links,new Set(['#list-pagination',prefix+'orders.png',prefix+'page-verification.json']));
  assert.deepEqual(view.all.filter(n=>'src' in n).map(n=>n.src),[prefix+'orders.png']);
});
