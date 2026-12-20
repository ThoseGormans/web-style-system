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
  focus(){this.focused=true}
  add(option){this.selectedOptions??=[option]}
  get all(){return [this,...this.children.flatMap(child=>child instanceof Node?child.all:[])]}
  get text(){return this.children.map(child=>child instanceof Node?child.text:child).join(' ')}
  find(name){return this.all.find(n=>n.tag==='button'&&(n['aria-label']||n.text.trim())===name)}
}
function dashboard(platforms){
  const data=metrics.summarize({rows:[],pages:[],warnings:[]});
  const snapshot={textContent:JSON.stringify({...data,platforms})};
  const nodes={snapshot,view:new Node('main'),header:new Node('header')};
  const document={createElement:name=>new Node(name),getElementById:id=>nodes[id]||new Node(id)};
  class DOMParser {parseFromString(){return {documentElement:new Node('svg')}}}
  vm.runInNewContext(script,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class {}});
  const tab=nodes.header.find('Cross-platform');
  if(platforms===undefined)assert.equal(tab,undefined);
  else tab.onclick();
  return nodes.view;
}
const image='platforms/artifacts/'+'a'.repeat(64)+'.png';
const gap={status:'Unverified',screen:'New request',source:'Missing',next:'Collect evidence',findings:[],decisions:[]};
const web={...gap,status:'Match',source:'Direct run',build:'w-3',revision:'rev3',actual:image,reference:image,age:'1 h'};
const invalid={...gap,actual:'javascript:alert(1)',reference:image+'/../x.png',proposed:'//invalid.invalid'};
const findings=['Low','Medium','High','Low'].map((priority,i)=>({
  priority,platform:'ios',task:'save',id:'F'+i,message:'Issue '+i,cause:'capture',group:i<2?'shared':'cause'+i,evidence:'E'+i
}));
const ios={...invalid,status:'Adjust',source:'Simulation',revision:'rev2',findings,
  handoff:'<script>unsafe()</script>',decisions:[{id:'D1',scope:'iOS only',choice:'Defer'}]};
const row={id:'save',feature:'Requests',task:'Save request',state:'Invalid',outcome:'Adjust',web,ios,android:gap};
const report={schema:'platform-summary/1',fixture:'Demo',generated:'2026-12-13',rows:[row],findings,
  metrics:[{id:'K01',name:'Mapping',value:100,unit:'%',numerator:3,denominator:3},
    {id:'K02',name:'Evidence',value:100,unit:'%',numerator:0,denominator:0}]};

test('opt-in navigation keeps missing and incompatible evidence unverified',()=>{
  assert.doesNotMatch(dashboard().text,/Cross-platform/);
  for(const input of [null,{}, {...report,schema:'unknown'}])assert.match(dashboard(input).text,/Unverified/);
  const page=dashboard(report);
  assert.match(page.text,/Mapping.*100%.*3 \/ 3.*Evidence.*Unknown.*Consistency.*Unknown.*Open issues.*3/);
  assert.match(page.text,/Issue 2.*Issue 1.*Issue 0/);
  assert.doesNotMatch(page.text,/Issue 3/);
  page.find('View all 4').onclick();
  assert.match(page.text,/Issue 3/);
});

test('revision, priority and source must match the same platform, totals stay in scope',()=>{
  const page=dashboard(report);
  const fields=page.all.filter(n=>n.tag==='select');
  assert.equal(fields.length,6);
  const change=(name,value)=>{
    const field=fields.find(n=>n['aria-label']===name);
    field.value=value;
    field.onchange();
  };
  change('Evidence source','Direct run');
  change('Priority','High');
  assert.match(page.text,/100%.*No tasks match/);
  change('Evidence source','Simulation');
  assert.match(page.text,/Issue 2/);
  change('Revision','rev3');
  assert.match(page.text,/No tasks match/);
  page.find('Clear filters').onclick();
  assert.match(page.text,/Save request/);
});

test('desktop headers align to cells and passing task outcomes cannot erase missing visual proof',()=>{
  const gapWithResult={...gap,outcome:'Match',checks:{visual:'Unverified','outcomes.saved':'Match'},
    observations:{'outcomes.saved':{expected:1,actual:1}},evidence:'id-A',availability:'supported'};
  const task={...row,status:'Unverified',outcome:'Match',ios:gapWithResult,android:web};
  const page=dashboard({...report,findings:[],rows:[task],modelCalls:0,lastImportMs:2.5,
    metrics:[...report.metrics,{id:'K10',name:'Local comparison',unit:'ms',value:8}]});
  const titles=page.all.find(n=>n.className?.includes('platformColumns'));
  assert.equal(titles.children.filter(n=>n instanceof Node).length,6);
  assert.match(page.text,/Local comparison.*8 ms.*2.5 ms.*Model calls.*0/);
  page.find('Save request · iOS · Unverified').onclick();
  assert.match(page.text,/Overall.*Unverified.*Shared outcome.*Match/);
  assert.match(page.text,/visual.*Unverified.*outcomes.saved.*Match.*Expected.*1.*Observed.*1/);
  assert.match(page.text,/id-A/);
});

test('platform switch retains state, shows scoped history and handoff and rejects unsafe paths',()=>{
  const page=dashboard(report);
  const open=page.find('Save request · iOS · Adjust');
  open.onclick();
  assert.match(page.text,/Save request.*Invalid.*D1.*iOS only.*<script>unsafe/);
  assert.equal(page.all.filter(n=>n.tag==='script').length,0);
  assert.deepEqual(page.all.filter(n=>n.href).map(n=>n.href),[image,image]);
  assert.deepEqual(page.all.filter(n=>n.src).map(n=>n.src),[image,image]);
  page.find('Android').onclick();
  assert.match(page.text,/Save request.*Invalid.*Collect evidence/);
  assert.doesNotMatch(page.text,/unsafe/);
  page.find('Back to tasks').onclick();
  assert.ok(open.focused);
});

test('filtering to a platform also scopes the suggested next action',()=>{
  const page=dashboard(report);
  const select=page.all.find(n=>n['aria-label']==='Platform');
  select.value='Android';
  select.onchange();
  page.find('Collect evidence · Save request · Android').onclick();
  assert.equal(page.find('Android')['aria-pressed'],'true');
  page.find('Back to tasks').onclick();
  assert.equal(select.value,'Android');
});

test('introduced differences use only confirmed history and retain the prior evidence ID',()=>{
  const next=findings.map((f,i)=>i===0?{...f,introduced:true,prior:'previous-id',recurrence:1}:f);
  const page=dashboard({...report,findings:next,rows:[{...row,ios:{...ios,findings:next}}]});
  const fresh=page.all.find(n=>n.type==='checkbox');
  fresh.checked=true;
  fresh.onchange();
  assert.match(page.text,/Issue 0/);
  assert.doesNotMatch(page.text,/Issue [123]/);
  page.find('Inspect F0').onclick();
  assert.match(page.text,/New difference.*previous-id/);
  page.find('Back to tasks').onclick();
  page.find('Clear filters').onclick();
  assert.equal(fresh.checked,false);
});
