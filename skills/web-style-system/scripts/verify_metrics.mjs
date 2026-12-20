// Pure functions used unchanged by Node for the snapshot and Chromium for filtered views.
const rate = (n,d) => d ? Math.round(n * 10000 / d) / 100 : null;
const eligible = rows => rows.filter(r => r.eligible);

export function selectPeriod(rows, {from='', to='', trigger='', window='10'} = {}) {
  const edits = eligible(rows).filter(e => !trigger || (e.origin || 'none') === trigger);
  if (!from && !to) {
    if (window === 'all') return {current:edits, previous:[]};
    const n = Number(window);
    const current = edits.slice(-n);
    return {current, previous:edits.length >= 2*n ? edits.slice(-2*n,-n) : []};
  }
  // Date inputs and boundaries are UTC, inclusive of the chosen final day.
  const start = from ? Date.parse(from) : -Infinity;
  const end = to ? Date.parse(to)+86400000 : Infinity;
  const between = (a,b) => edits.filter(e => Date.parse(e.at)>=a && Date.parse(e.at)<b);
  const current = between(start,end);
  const previous = from && to && end>start ? between(start-(end-start),start) : [];
  return {current, previous};
}

export function history(rows) {
  const issues = new Map();
  for (const edit of rows) {
    if (edit.reused || (!edit.eligible && !edit.full && !edit.retryOf)) continue;
    const groups = new Map();
    for (const [index,check] of edit.checks.entries()) {
      if (!check.group) continue;
      const properties=Object.keys(check.expected || {'':null});
      if (check.button) properties.push('buttonGeometry');
      if (check.layout) properties.push('actionGroup');
      if (check.visual) properties.push('image');
      for (const a of check.access||[]) properties.push('WCAG '+a.criterion+' '+a.check);
      for (const property of properties) {
        const key = check.group + '/' + property;
        if (!groups.has(key)) groups.set(key,[]);
        let status = check.baseOutcome||check.status;
        const test=check.access?.find(a=>property==='WCAG '+a.criterion+' '+a.check);
        if (test) status=test.status;
        else if (property==='image' && check.visual) status=check.visual.status;
        else if (property==='buttonGeometry' && check.button) status=check.button.status;
        else if (property==='actionGroup' && check.layout) {
          status=check.layout.problems.length?'Adjust':status==='Match'?'Match':'Unverified';
        } else if (property && status==='Adjust' && !check.differences.includes(property)) {
          status = check.fit==='Confirmed' && check.reference ? 'Match' : 'Unverified';
        }
        groups.get(key).push({...check,status,property,index});
      }
    }
    for (const [key, checks] of groups) {
      const failures = checks.filter(c => c.status === 'Adjust');
      if (!issues.has(key)) {
        if (!failures.length) continue;
        issues.set(key,{key,rule:checks[0].rule,component:checks[0].component,
          occurrences:0, returns:0, events:[], pages:[], properties:[]});
      }
      const issue = issues.get(key);
      const open = new Set(issue.pages);
      for (const c of checks) {
        if (c.status === 'Match') open.delete(c.page);
        if (c.status === 'Adjust') open.add(c.page);
      }
      const event = type => {
        const source=type==='Fixed'?checks.find(c=>issue.pages.includes(c.page)&&c.status==='Match'):failures[0];
        issue.events.push({type,id:edit.id,at:edit.at,index:source.index});
      };
      if (!issue.pages.length && open.size) {
        event(issue.occurrences ? 'Returned' : 'First seen');
        issue.occurrences++;
        issue.returns = issue.occurrences-1;
      } else if (issue.pages.length && !open.size) event('Fixed');
      issue.pages = [...open];
      issue.properties = [checks[0].property];
    }
  }
  return [...issues.values()];
}

export function distribution(values) {
  const a = values.filter(v => Number.isFinite(v) && v >= 0).sort((x,y)=>x-y);
  const n = a.length;
  return {n, min:a[0]??null, max:a.at(-1)??null,
    median:n ? (a[Math.floor(n/2)]+a[Math.floor((n-1)/2)])/2 : null};
}

export function performanceGroups(rows) {
  const groups = new Map();
  for (const r of rows) {
    const mode = r.reused ? 'reused' : r.checks.some(c=>c.measured) ? 'fresh' : 'unmeasured';
    const key = [r.kind, mode, r.checks.length, r.engine || 'unknown', r.conditions || 'unknown'].join(' · ');
    if (!groups.has(key)) groups.set(key,[]);
    groups.get(key).push(r);
  }
  return [...groups].map(([key,group]) => ({
    key, kind:group[0].kind, reused:group.reduce((n,e)=>n+(e.reused||0),0),
    ...Object.fromEntries(['internal','generation','receipt','turn'].map(
      k=>[k,distribution(group.map(e=>e[k]))]))
  }));
}

export function metrics(rows) {
  const edits = eligible(rows);
  const checks = edits.flatMap(r=>r.checks);
  const count = predicate => edits.filter(predicate).length;
  const origin = value => count(r=>r.origin===value);
  const native = origin('Stop') + origin('PostToolUse');
  const watcher = origin('watch');
  const complete = !edits.some(r=>r.inventoryUnknown);
  const known = complete && !edits.some(r=>r.scopeUnknown);
  const match = checks.filter(c=>c.status==='Match').length;
  const measured = checks.filter(c=>c.measured).length;
  const sum = field => edits.reduce((n,r)=>n+(r[field] || 0),0);
  const valid = sum('validArtifacts'), required = sum('requiredArtifacts');
  return {
    eligible:edits.length, recorded:count(r=>!!r.origin),
    native, nativeRate:complete ? rate(native,edits.length) : null, automatic:native+watcher,
    automaticRate:complete ? rate(native+watcher,edits.length) : null,
    stopOnly:count(r=>r.observer==='Stop' && r.origin==='Stop'),
    watcher, manual:origin('manual'), unknown:origin('unknown'),
    duplicates:sum('duplicates'), missing:count(r=>r.outcome==='Missing'),
    pending:count(r=>r.outcome==='Pending'), invalid:count(r=>r.outcome==='Invalid'),
    uncertain:count(r=>r.outcome==='Unknown'), verified:count(r=>r.outcome==='Verified'),
    measured, expected:checks.length, scopeKnown:known,
    browserRate:known ? rate(measured,checks.length) : null,
    Match:match, Adjust:checks.filter(c=>c.status==='Adjust').length,
    Unverified:checks.filter(c=>c.status==='Unverified').length,
    missingChecks:checks.filter(c=>c.status==='Missing').length,
    compliance:known ? rate(match,checks.length) : null,
    validArtifacts:valid, requiredArtifacts:required,
    completeness:known ? rate(valid,required) : null,
    unresolved:checks.filter(c=>c.approval==='unresolved').length,
    returns:sum('returns'), performance:performanceGroups(edits)
  };
}

export function quality(rows,issues=history(rows)) {
  const edits=rows.filter(r=>!r.reused);
  const checks=edits.flatMap(r=>r.checks);
  const views=checks.filter(c=>c.visual);
  const layouts=checks.filter(c=>c.layout).map(c=>c.layout);
  const withProblem=word=>layouts.filter(l=>l.problems.some(p=>p.includes(word))).length;
  const criteria={};
  for (const a of checks.flatMap(c=>c.access||[])) {
    const counts=criteria[a.criterion+' '+a.severity]??={Match:0,Adjust:0,Unverified:0};
    counts[a.status]++;
  }
  const events=issues.flatMap(i=>i.events);
  const failures=checks.filter(c=>c.status==='Adjust');
  return {
    required:views.reduce((n,c)=>n+(c.visual.required||1),0),
    valid:views.reduce((n,c)=>n+c.visual.tiles.length,0),
    missingReferences:views.reduce((n,c)=>n+Number(!!c.visual.noReference)+(c.visual.missing?.length||0),0),
    unstable:views.filter(c=>/unstable|changed (during|before) capture|did not settle|changing content/i.test(c.reason)).length,
    groups:layouts.length,stacks:layouts.filter(l=>l.arrangement==='stack'&&!l.problems.length).length,
    avoidable:withProblem('avoidable'),wraps:withProblem('wrapped'),clipped:withProblem('clipping'),overlap:withProblem('overlap'),
    fresh:checks.filter(c=>c.measured).length,reused:rows.filter(r=>r.reused).reduce((n,r)=>n+r.checks.length,0),
    affected:new Set(edits.flatMap(r=>r.affected||[])).size,
    causes:new Set(failures.map(c=>JSON.stringify([c.rule,c.component,c.approval]))).size,
    first:events.filter(e=>e.type==='First seen').length,recurring:events.filter(e=>e.type==='Returned').length,
    corrected:events.filter(e=>e.type==='Fixed').length,unresolved:issues.filter(i=>i.pages.length).length,
    ownerFalse:null,criteria,human:checks.filter(c=>c.access).length
  };
}

export function summarize(data) {
  data = {...data,rows:data.rows.map(row=>({...row,returns:0}))};
  const edits = eligible(data.rows);
  let number=0;
  for (const r of edits) {
    r.number=++number;
    r.returns=0;
  }
  const issues=history(data.rows);
  const byId=new Map(data.rows.map(r=>[r.id,r]));
  for (const issue of issues) {
    for (const event of issue.events) {
      if (event.type==='Returned') {
        const record=byId.get(event.id);
        record.returns=(record.returns||0)+1;
      }
    }
  }
  const last=data.rows.findLast(r=>!r.reused);
  const current=last && !last.inventoryUnknown && (!data.revision || data.revision===last.source) ? last.id : null;
  return {...data,issues,current,v4:quality(data.rows,issues), all:metrics(edits), recent:metrics(edits.slice(-10)),
    performance:performanceGroups(data.rows), latest:edits.at(-1)?.id??null,
    lastVerified:data.rows.findLast(r=>r.outcome==='Verified' && !r.reused)?.id??null};
}
