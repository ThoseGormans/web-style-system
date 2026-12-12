
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {metrics, history, selectPeriod, summarize} from '../skills/web-style-system/scripts/verify_metrics.mjs';

const fixture = JSON.parse(readFileSync(new URL('../examples/verify-v3/scenarios.json', import.meta.url)));
function rows(statuses) {
  return statuses.map((status,i) => ({
    id: String(i), eligible: true, at: '2026-12-' + String(i+1).padStart(2,'0') + 'T01:00:00Z',
    observer:'PostToolUse', origin:status==='Missing' ? null : 'Stop', outcome:status==='Match'?'Verified':status,
    checks:fixture.pages.map(page => ({page, rule: fixture.rule, group:'heading-size', status,
      measured:['Adjust','Match'].includes(status), differences:status==='Adjust'?['font-size']:[]})),
    affected:fixture.pages, kind:'shared', internal:4000+i, duplicates:0
  }));
}

test('V2 trial counts include a delivered outage and a distinct interrupted edit',()=>{
  for (const [scope,eligible,rate] of [['completed',3,100],['combined',4,75]]) {
    const edits=rows(fixture.scenarios[scope]);
    edits.unshift({...edits[0],id:'baseline',eligible:false,origin:'manual'});
    const m=metrics(edits);
    assert.deepEqual([m.eligible,m.native,m.nativeRate,m.missing,m.duplicates],[eligible,3,rate,eligible-3,0]);
    assert.deepEqual([m.measured,m.expected,m.Match,m.Adjust,m.Unverified,m.missingChecks,m.verified],
                     [6,eligible*3,3,3,3,(eligible-3)*3,1]);
    assert.equal(m.compliance,eligible===3?33.33:25);
  }
});
test('ten edits count shared returns only after confirmed resolutions',()=>{
  const edits=rows(fixture.scenarios.demo);
  const m=metrics(edits);
  assert.deepEqual([m.nativeRate,m.missing,m.verified,m.Adjust],[90,1,6,9]);
  const [issue]=history(edits);
  assert.equal(history(edits).length,1);
  assert.deepEqual([issue.occurrences,issue.returns,issue.pages.length],[3,2,3]);
  assert.deepEqual(issue.events.map(e=>e.type),['First seen','Fixed','Returned','Fixed','Returned']);
  assert.equal(metrics(edits.slice(0,8)).missingChecks,3);
});
test('incomplete, unchanged and repeated reviews cannot resolve or duplicate a problem',()=>{
  const edits=rows(['Adjust','Unverified','Missing','Adjust','Match','Adjust']);
  edits[4].checks[1].status='Unverified';
  assert.equal(history(edits)[0].occurrences,1);
  edits[4].checks[1].status='Match';
  edits.at(-1).checks.forEach(c=>c.group='changed-approval');
  assert.deepEqual(history(edits).map(x=>x.returns),[0,0]);
});
test('empty history is unknown and producer and observer remain independent',()=>{
  const damaged=rows(['Match']);
  damaged[0].inventoryUnknown=true;
  assert.equal(metrics(damaged).automaticRate,null);
  assert.equal(summarize({rows:damaged}).current,null);
  const outage=rows(['Match','Unverified']);
  outage[1].eligible=false;
  outage[1].retryOf='0';
  assert.equal(summarize({rows:outage}).current,'1');
  assert.equal(metrics([]).nativeRate,null);
  assert.equal(metrics([]).browserRate,null);
  const ed=rows(['Match','Match','Match','Match','Missing']);
  ed[0].origin='manual';
  ed[1].origin='watch';
  ed[2].observer='Stop';
  ed[2].duplicates=1;
  ed[3].origin='unknown';
  ed[4].outcome='Pending';
  const m=metrics(ed);
  assert.deepEqual([m.automatic,m.native,m.stopOnly,m.watcher,m.manual,m.unknown,m.missing,m.pending,m.duplicates],
                   [2,1,1,1,1,1,0,1,1]);
});
test('selection keeps order and compares equal windows, missing scope never implies success',()=>{
  const ed=rows(fixture.scenarios.demo);
  ed[7].scopeUnknown=true;
  assert.equal(metrics(ed).browserRate,null);
  assert.equal(metrics(ed).compliance,null);
  const {current,previous}=selectPeriod(ed,{from:'2026-12-08',to:'2026-12-10'});
  assert.deepEqual(current,ed.slice(7));
  assert.deepEqual(previous,ed.slice(4,7));
  assert.equal(metrics(current).missing,1);
  assert.equal(selectPeriod(ed,{trigger:'manual'}).current.length,0);
});

test('summarizing twice is stable, reviews without a new edit cannot introduce another return',()=>{
  const data={rows:rows(['Adjust','Match','Adjust'])};
  data.rows[2].eligible=false;
  const first=structuredClone(summarize(data));
  assert.deepEqual(summarize(data),first);
  assert.equal(first.issues[0].returns,0);
});

test('independent properties of the same rule have separate issue histories',()=>{
  const edits=rows(['Adjust','Adjust','Adjust']);
  for(const [i,row] of edits.entries()) for(const c of row.checks){
    c.expected={'font-size':'16px',color:'black'};
    c.differences=[i===1?'color':'font-size'];
    c.fit='Confirmed';
    c.reference='approved.png';
  }
  assert.deepEqual(history(edits).map(x=>x.returns),[1,0]);
});
