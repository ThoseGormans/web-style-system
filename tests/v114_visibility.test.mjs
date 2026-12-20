import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import * as metrics from '../skills/web-style-system/scripts/verify_metrics.mjs';

const source=readFileSync(new URL('../skills/web-style-system/scripts/verify_dashboard.mjs',import.meta.url),'utf8');
class Node {
  children=[];
  constructor(tag){this.tag=tag}
  setAttribute(k,v){this[k]=v}
  add(opt){this.selectedOptions??=[opt]}
  append(...children){this.children.push(...children)}
  replaceChildren(...children){this.children=children}
  focus(){}
  get all(){return [this,...this.children.flatMap(v=>v instanceof Node?v.all:[])]}
  get text(){return this.children.map(v=>v instanceof Node?v.text:v).join(' ')}
}

const run='e'.repeat(32), id='a'.repeat(32);
const path='exports/'+run+'/PAGE-VERIFICATION.md';
const openRows=Array.from({length:5},(_,i)=>({page:'orders',objectId:'button-'+i,styleId:'primary',
  state:'ready',status:'style changed'}));
openRows[3].objectId='<img src="https://invalid.example">';
const review={total:5,verified:0,open:5,kept:1,exceptions:1,buttons:5,buttonsVerified:0,buttonsOpen:5,
  scopeKnown:true,examples:openRows.slice(0,3),openRows,latestRecheck:true,full:true,observationId:id};

function render(report=path,revision='new'){
  const phase4={startedAt:'2026-01-01T12:00:00+00:00',edits:0,recorded:0,automatic:0,manual:0,
    coverage:null,corrected:0,returned:0,matched:0,differences:0,unverified:0,objectReview:review,
    delivery:{result:'prepared',customer:'unknown'},instructions:{status:'pending'},outputs:[]};
  const row={id,run,kind:'full',full:true,at:'2026-01-02T00:00:00Z',changes:{},eligible:false,
    source:'new',affected:['orders'],origin:'manual',links:{Report:report},outcome:'Incomplete',checks:[]};
  const data=metrics.summarize({rows:[row],revision,pages:[],warnings:[],updated:row.at,phase4});
  const nodes={snapshot:{textContent:JSON.stringify(data)},header:new Node('header'),view:new Node('main')};
  const document={createElement:tag=>new Node(tag),getElementById:key=>nodes[key]||new Node(key)};
  const DOMParser=class{parseFromString(){return {documentElement:new Node('svg')}}};
  vm.runInNewContext(source,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class{}});
  return nodes.view;
}

test('the latest recheck distinguishes edits from matches and exposes every open worksheet row',()=>{
  const view=render();
  assert.match(view.text,/No page edits recorded/);
  assert.match(view.text,/Latest recheck.*0 of 5 buttons verified.*5 open/s);
  const detail=view.all.find(n=>n.tag==='details'&&n.text.includes('Object and style IDs'));
  assert.ok(detail&&!detail.open);
  assert.match(detail.text,/button-0.*button-4/s);
  assert.ok(!detail.all.some(n=>['script','img','iframe'].includes(n.tag)));
  assert.ok(view.all.some(n=>n.href===path));
});
test('worksheet reports can only link to the current verified local run',()=>{
  for(const report of ['javascript:bad()',path.replace(run,id),path.replace('exports/','../')]){
    assert.ok(!render(report).all.some(n=>n.href===report));
  }
  assert.ok(!render(path,'different').all.some(n=>n.href===path));
});
