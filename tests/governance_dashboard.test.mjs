import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';
import * as metrics from '../skills/web-style-system/scripts/verify_metrics.mjs';

const script=readFileSync(new URL('../skills/web-style-system/scripts/verify_dashboard.mjs',import.meta.url),'utf8');

// Exercise the embedded dashboard with the same metric functions used by the publisher.
class Element {
  children=[];
  constructor(tag){this.tag=tag}
  setAttribute(key,value){this[key]=value}
  append(...args){this.children.push(...args)}
  replaceChildren(...args){this.children=args}
  add(option){this.selectedOptions??=[option]}
  get text(){return this.children.map(c=>c instanceof Element?c.text:c).join(' ')}
  get all(){return [this,...this.children.flatMap(c=>c instanceof Element?c.all:[])]}
}
function render(governance,rows=[]){
  const data=metrics.summarize({rows,pages:[],warnings:[],updated:'2026-12-12T15:00:00Z',governance});
  const view=new Element('main');
  const snapshot={textContent:JSON.stringify(data)};
  const document={
    createElement:name=>new Element(name),
    getElementById:id=>({snapshot,view})[id]||new Element(id)
  };
  const DOMParser=class {parseFromString(){return {documentElement:new Element('svg')}}};
  vm.runInNewContext(script,{...metrics,document,DOMParser,Option:class {constructor(text){this.text=text}}});
  return view;
}
const pages=['orders','returns','shipments'];
const views=pages.map(page=>({page,run:'render',check:'TABLE-01',context:'390 × 844',excepted:page==='returns'}));
const cause={id:'cause-1',rule:'TABLE-01',version:'v2',decision:'D1',expected:'16px',actual:'14px',
  status:'New',confirmed:true,source:'site/header.css',views,action:'Restore the shared font size.'};
const snapshot={schema:'governance/5',status:'Current',time:'2026-12-12T15:00:00Z',revision:'abc1234',
  outcome:'Needs adjustment',change:'Headings changed from 16 px to 14 px',causes:[cause],owner:[],
  exceptions:[{rule:cause.rule,version:cause.version,pages:['returns'],expiry:'2027-01-01T00:00:00Z',
    reason:'Temporary trial',status:'Active'}],gaps:['About lacks evidence'],
  metrics:{required:4,evaluated:3,match:0,adjust:3,unverified:1,activeCauses:1,affectedPages:3,pending:0}};

test('one cause keeps all raw results, an exception and a gap visible together',()=>{
  const checks=pages.map(page=>({page,rule:'TABLE-01',observed:{'font-size':'14px'},status:'Adjust'}));
  const view=render(snapshot,[{id:'first',kind:'full',run:'render',checks,source:'other',changes:{},affected:pages}]);
  for(const pattern of [/Headings changed/,/1 cause/,/0 pending/,/3 \/ 4 views/,/0 \/ 3 match/,/3 Adjust/,
    /About lacks evidence/,/Temporary trial/,/2027-01-01/,/Orders/,/Returns/,/Shipments/])assert.match(view.text,pattern);
  assert.equal(view.all.filter(el=>el.text==='View evidence'&&el.tag==='button').length,3);
});

test('invalid governance or an empty denominator never implies clearance',()=>{
  const unknown=render({schema:snapshot.schema,status:'Unknown',gaps:['Decision mismatch']});
  assert.match(unknown.text,/Governance unknown/i);
  assert.match(unknown.text,/Decision mismatch/);
  assert.doesNotMatch(unknown.text,/No new decision needed/);
  const empty=render({...snapshot,causes:[],metrics:{required:0,evaluated:0,match:0,adjust:0,pending:0}});
  assert.match(empty.text,/Raw conformance Unknown/);
  assert.doesNotMatch(empty.text,/100%/);
  assert.doesNotMatch(render().text,/Raw conformance|Developer fixes/);
});

test('a deferred choice stays visible as text and cannot grant approval',()=>{
  const reason='<img src=x onerror=alert(1)>';
  const view=render({...snapshot,owner:[{id:'D2',reason,pages,deferred:true,action:'Review scope',
    expected:'Normal',actual:'Compact',choices:['Approve','Defer'],views:[]}]});
  assert.match(view.text,/Deferred/);
  assert.ok(view.text.includes(reason));
  assert.ok(!view.all.some(el=>el.tag==='img'||el.tag==='button'&&/Approve|Defer/.test(el.text)));
});

test('uncertain scope preserves open work, raw exceptions and resolution evidence',()=>{
  const item={...cause,resolution:[{...views[0],page:'restored'}]};
  const view=render({...snapshot,status:'Unknown',causes:[item]});
  for(const pattern of [/Governance unknown/i,/Restore the shared/,/Restored/,/Temporary trial/])assert.match(view.text,pattern);
  assert.doesNotMatch(view.text,/No new decision needed/);
});

test('a table headline requires evidence of a measured change in table headings',()=>{
  const sample={...snapshot,change:'font-size 16px → font-size 14px'};
  const checks=pages.map(page=>({page,rule:'TABLE-01',observed:{'font-size':'14px'},
    component:'th:first-child',measured:true,status:'Adjust'}));
  const rows=[{id:'first',kind:'full',run:'render',checks,source:'other',changes:{},affected:pages}];
  assert.match(render(sample,rows).text,/Table headings changed from 16 px to 14 px/);
  checks[0].component='p';
  assert.doesNotMatch(render(sample,rows).text,/Table headings changed/);
});

test('unknown statuses never become a 100% rate',()=>{
  const partial={...snapshot,metrics:{match:1,adjust:null,required:1,evaluated:1}};
  assert.match(render(partial).text,/Raw conformance Unknown/);
});
