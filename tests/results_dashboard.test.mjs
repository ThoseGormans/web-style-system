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
  get text(){return this.children.map(v=>v instanceof Node?v.text:v).join(' ').trim()}
  first(tag,label){return this.all.find(n=>n.tag===tag&&(!label||n.text===label))}
}
const folder='final-results/'+'a'.repeat(64)+'/';
const report={
  app:'Cedar Studio',completed:'2026-12-18T16:32:00Z',limited:true,fictional:true,
  limitations:['One view could not be checked.'],nextSteps:['Check the invoice view.'],
  protection:'Manual',delivery:'Sharing on hold',dashboard:'Local report',
  metrics:{pages:3,views:1,discovered:8,updated:2,verifiedUpdates:1,verified:6,verificationCoverage:75,
    comparable:5,complianceBefore:40,complianceAfter:80,findings:3,remaining:1,resolved:2,inaccessible:1},
  timing:{phase1:0,phase2:60,phase3:70,phase4:1,total:131,reviewAndImplementation:130},
  styles:{sheetsBefore:3,sheetsAfter:2,consolidated:4},visuals:2,tests:[{name:'Skipped',count:1}],
  categories:[{name:'Button',discovered:8,inspected:7,updated:2,verified:6,findings:3}],
  severity:[{name:'Medium',findings:3,remaining:1}],history:[{completed:'2026-12-01T09:30:00Z',updated:3,remaining:2,complianceAfter:50}],
  overviewPdf:folder+'overview.pdf',detailPdf:folder+'report.pdf'
};
function overview(finalResults){
  const phase4={startedAt:report.completed,edits:0,delivery:{result:'prepared'},instructions:{status:'pending'},outputs:[],finalResults};
  const data=metrics.summarize({rows:[],pages:[],warnings:[],updated:report.completed,phase4});
  const nodes={view:new Node('main'),snapshot:{textContent:JSON.stringify(data)}};
  const document={createElement:tag=>new Node(tag),getElementById:k=>nodes[k]||new Node(k)};
  const DOMParser=class{parseFromString(){return {documentElement:new Node('svg')}}};
  vm.runInNewContext(source,{...metrics,document,DOMParser,window:{scrollTo(){}},Option:class{}});
  return nodes.view;
}
function open(sample){
  const view=overview(sample);
  view.first('button','Final results').onclick();
  return view;
}
test('four-phase delivery keeps its label while V12 separates both durations',()=>{
  assert.match(open(report).text,/4 · Protection and delivery 1 s/);
  const sample={...report,workflowVersion:12,timing:{...report.timing,phase5:42},
    phaseLabels:['Define Visual Standards','Audit Application','Implement and Verify',
      'Independent Cross-Validation','Release and Protect']};
  const view=open(sample);
  assert.match(view.text,/4 · Independent Cross-Validation 1 s.*5 · Release and Protect 42 s/s);
  assert.doesNotMatch(view.text,/Protection and delivery/);
});
test('the results view preserves the existing dashboard and distinguishes coverage from matched objects',()=>{
  assert.equal(overview().first('button','Final results'),undefined);
  const view=open(report);
  assert.match(view.text,/Fictional data.*Cedar Studio.*Final results.*Sharing on hold/s);
  assert.match(view.text,/1 other view.*1 update verified.*75%.*6 of 8 objects verified.*Limited review.*Check the invoice/s);
  assert.match(view.text,/5 objects.*Before changes.*40%.*After changes.*80%.*1 of 3 remaining/s);
  assert.match(view.text,/Blocked by access 1.*Total time 2 min 11 s.*3 → 2.*Consolidated 4.*Skipped 1.*Visual comparisons 2/s);
  assert.match(view.text,/Review history.*1 Dec 2026.*50% match.*This review.*80% match/s);
  assert.deepEqual(view.all.filter(n=>n.tag==='a').map(n=>n.href),[report.overviewPdf,report.detailPdf]);
  view.first('button','Back to dashboard').onclick();
  assert.ok(view.first('h1','Design changes'));
});
test('changing the compared measure redraws each chart value and preserves the full breakdown',()=>{
  const view=open(report);
  const select=view.first('select');
  const summary=()=>view.all.find(n=>n.tag==='summary'&&n.text.startsWith('Button'));
  assert.equal(summary().first('progress').value,2);
  select.value='verified';
  select.onchange();
  assert.equal(summary().first('progress').value,6);
  assert.match(view.text,/Found 8 Inspected 7 Updated 2 Verified 6 Findings 3/);
});
test('the optional page, view and output breakdown separates unknowns from zero updates',()=>{
  assert.equal(open(report).first('table'),undefined);
  const surfaces=[{name:'Page',discovered:3,updated:1},{name:'Dialog',discovered:1,updated:0},
    {name:'PDF',discovered:2,updated:null},{name:'<script>example</script>',discovered:1,updated:1}];
  const table=open({...report,surfaces}).first('table');
  assert.match(table.text,/Type Found Updated Page 3 1 Dialog 1 0 PDF 2 Unknown/);
  assert.ok(table.text.includes('<script>example</script>'));
  assert.equal(table.first('script'),undefined);
});
test('unknown totals never become 0 or success and legitimate zeroes remain visible',()=>{
  const view=open({...report,metrics:{pages:0,discovered:0,verified:0,comparable:0,
    verificationCoverage:100,complianceAfter:100,complianceBefore:-1},categories:[],severity:[],history:[],timing:{phase1:0}});
  assert.match(view.text,/Pages 0.*Verification coverage Unknown.*Before changes Unknown.*After changes Unknown/s);
  assert.match(view.text,/Define styles 0 s.*No earlier results/s);
  assert.doesNotMatch(view.text,/100%|NaN|undefined|0 of 0|0%/);
  assert.equal(view.first('progress'),undefined);
  assert.match(open({}).text,/Coverage unknown.*No category measurements/s);
});
test('project text stays inert and each document must name the expected local PDF for the same review',()=>{
  const label='<img src=x onerror=alert(1)>';
  const invalid=['javascript:alert(1)','//example.invalid/file.pdf','../'+report.overviewPdf,folder+'../overview.pdf',report.overviewPdf.slice(6),
    folder+'%2foverview.pdf',folder+'report.pdf',report.overviewPdf+'?query',report.overviewPdf+'#other'];
  for(const url of invalid){
    const view=open({...report,app:label,categories:[{name:label}],overviewPdf:url,detailPdf:null});
    assert.ok(view.text.includes(label));
    assert.ok(!view.all.some(n=>['script','img','a','iframe'].includes(n.tag)||n.href||n.src));
  }
  assert.equal(open({...report,detailPdf:'final-results/'+'b'.repeat(64)+'/report.pdf'}).first('a'),undefined);
});
test('short Windows paths still require a complete local report identifier',()=>{
  const compact='final-results/'+'b'.repeat(32)+'/';
  const view=open({...report,overviewPdf:compact+'overview.pdf',detailPdf:compact+'report.pdf'});
  assert.deepEqual(view.all.filter(n=>n.tag==='a').map(n=>n.href),[compact+'overview.pdf',compact+'report.pdf']);
  for(const length of [31,33,63,65]){
    const overviewPdf='final-results/'+'b'.repeat(length)+'/overview.pdf';
    assert.equal(open({overviewPdf}).first('a'),undefined);
  }
});
