// All project values enter the document as text. Only fixed local icons are parsed as SVG.
const glyph={
 logo:'<path d="m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5"/>',
 pass:'<circle cx="12" cy="12" r="9.2"/><path d="m7.7 12 3 3 5.9-6"/>',
 blank:'<circle cx="12" cy="12" r="9.2"/><path d="M8 12h8"/>',
 adjust:'<path d="m10.3 4-8 14a2 2 0 0 0 1.7 3h16a2 2 0 0 0 1.7-3l-8-14a2 2 0 0 0-3.4 0ZM12 9v4.4m0 3.4v.1"/>',
 offline:'<circle cx="12" cy="12" r="9.35" stroke-dasharray="40 3 5.2 3 4.5 3" transform="rotate(12 12 12)"/><path d="M12 7.4V13m0 3.5v.1"/>',
 missing:'<circle cx="12" cy="12" r="9.2"/><path d="m8.8 8.8 6.4 6.4m0-6.4-6.4 6.4"/>',
 flask:'<path d="M8 3h8m-7 0v7L3.7 18.5A1.7 1.7 0 0 0 5.2 21h13.6a1.7 1.7 0 0 0 1.5-2.5L15 10V3M6.8 14.5h10.4"/>',
 doc:'<path d="M5 3h9l5 5v13H5zM14 3v6h5M9 13h6m-6 4h4"/>',
 browser:'<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M2 9h20M6 6.5h.1m3 0h.1"/>',
 menu:'<path d="M3 6h18M3 12h18M3 18h18"/>',
 bolt:'<path d="m13.2 2-10 12h7.6L10 22l10.8-13H13z"/>',
 clock:'<circle cx="12" cy="12" r="9.2"/><path d="M12 6.8v5.6l3.5 2"/>',
 past:'<path d="M3 10a9 9 0 1 1 1 7M3 4v6h6m3-3v5.4l3.5 2"/>',
 calendar:'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18M7 14h2m3 0h2m-7 3h2"/>',
 filter:'<path d="M3 7h3m4 0h11M3 17h11m4 0h3"/><circle cx="8" cy="7" r="2.3"/><circle cx="16" cy="17" r="2.3"/>',
 down:'<path d="m6 9 6 6 6-6"/>',arrow:'<path d="m9 6 6 6-6 6"/>',right:'<path d="M4 12h16m-6-6 6 6-6 6"/>',left:'<path d="M4 12h16m-10-6-6 6 6 6"/>', external:'<path d="M8 16 18 6m-9 0h9v9"/>',
 code:'<path d="m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16"/>',
};


const data=JSON.parse(document.getElementById('snapshot').textContent);
const view=document.getElementById('view');
const details=document.getElementById('findings');
const demo=data.example==='demo';
const byId=new Map(data.rows.map(r=>[r.id,r]));
const state={page:'Overview',window:'10',from:'',to:'',trigger:'',filters:false,index:0};
const finalResults=data.phase4?.finalResults;
const ownerReview=data.ownerReview?.workflowVersion===12?data.ownerReview:null;
const pages=['Overview','Pages','Issues','Trends','Performance','Findings'];
const corrections=data.corrections;
if(data.styleHealth)pages.splice(1,0,'Style Health');
if(corrections)pages.splice(3,0,'Corrections');
if(data.listControls)pages.splice(3,0,'List controls');
const hasUsability=data.usability!==undefined;
if(hasUsability)pages.splice(pages.indexOf('Trends'),0,'Usability');
const hasPlatforms=data.platforms!==undefined;
if(hasPlatforms)pages.splice(pages.indexOf('Trends'),0,'Cross-platform');
const typeOf=s=>({Match:'pass',Verified:'pass',Adjust:'adjust','Needs adjustment':'adjust',
  Unverified:'offline',Incomplete:'offline',Pending:'clock',Missing:'missing',Invalid:'missing'})[s]||'blank';
const color={pass:'good',adjust:'warn',offline:'warn',blank:'muted',clock:'muted',missing:'bad'};
const pad=n=>String(n).padStart(2,'0');
const title=s=>s.charAt(0).toUpperCase()+s.slice(1);
const num=v=>Number.isFinite(v)?v:'Unknown';
const seconds=v=>Number.isFinite(v)?(v/1000).toFixed(2)+' s':'Unknown';
const pct=v=>Number.isFinite(v)?v+'%':'Unknown';
const editLabel=r=>r.number?'Edit '+pad(r.number):title(r.kind);
const source=r=>Object.keys(r.changes).join(', ') || title(r.kind);
const list=xs=>new Intl.ListFormat('en-GB').format(xs.map(title));
const stamp=t=>new Date(t).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit'});
// A saved snapshot may have been edited. Only use local files from the stated run.
function runAsset(url,run,documentName){
  if(typeof url!=='string'||typeof run!=='string'||!/^[a-f0-9]{32}$/.test(run))return null;
  const folder=url.startsWith('exports/')&&documentName!=='page-verification.json'?'exports/':'runs/';
  const prefix=folder+run+'/';
  if(!url.startsWith(prefix))return null;
  const name=url.slice(prefix.length);
  if(documentName)return name===documentName?prefix+documentName:null;
  return /^[\w-]+\.(?:png|jpe?g|webp)$/i.test(name)?prefix+name:null;
}
const fileLink=(name,url)=>{
  if(typeof url!=='string'||!/^(?:runs|exports|output-reviews|usability|platforms|required-fields|final-results)\/(?:[\w-]+\/)?[\w-]+\.(?:png|jpe?g|webp|md|pdf|json|html)$/i.test(url))
    return meta(name+' unavailable');
  const a=h('a','link',name,icon('external',16));
  a.href=url;
  return a;
};
function h(tag,cls,...kids){
  const el=document.createElement(tag);
  if(cls) el.className=cls;
  el.append(...kids.flat(Infinity).filter(k=>k!==null && k!==undefined && k!==false));
  return el;
}
const div=(cls,...kids)=>h('div',cls,...kids);
const span=(cls,...kids)=>h('span',cls,...kids);
const p=(...kids)=>h('p','',...kids);
const b=(...kids)=>h('b','',...kids);
const heading=(...kids)=>h('h2','',...kids);
const meta=(...kids)=>div('meta',...kids);
function icon(key,size=19){
  const svg=new DOMParser().parseFromString('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">'+glyph[key]+'</svg>','image/svg+xml').documentElement;
  svg.setAttribute('width',size);
  svg.setAttribute('height',size);
  svg.setAttribute('stroke-width',size>30?1.9:2);
  svg.setAttribute('class',key);
  svg.setAttribute('aria-hidden','true');
  return svg;
}
function button(cls,action,...kids){
  const el=h('button',cls,...kids);
  el.type='button';
  el.onclick=action;
  return el;
}
function link(name,action,which='arrow',cls=''){
  return button('link '+cls,action,name,icon(which,16));
}
const symbol=(type,size=19)=>span('ico '+color[type],icon(type,size));
const badge=(type,word)=>span('iconlabel '+color[type],icon(type,18),word);
function evidence(r){
  const files={Report:'PAGE-VERIFICATION.md',PDF:'PAGE-VERIFICATION.pdf',Evidence:'page-verification.json','Correction prompt':'AI-FIX-PROMPT.md'};
  return Object.entries(files).flatMap(([label,file])=>{
    const url=runAsset(r.links?.[label],r.run,file);
    return url?[fileLink(label,url)]:[];
  });
}
function control(name,choices,key){
  const select=h('select','');
  select.setAttribute('aria-label',name);
  for(const [v,label] of choices) select.add(new Option(label,v));
  select.value=state[key];
  select.onchange=()=>{state[key]=select.value; state.index=0; paint(name)};
  return select;
}
function dateField(key){
  const input=h('input','');
  input.type='date';
  input.value=state[key];
  input.setAttribute('aria-label',key);
  input.onchange=()=>{state[key]=input.value;state.index=0;paint(key)};
  return h('label','',title(key)+' (UTC)',input);
}
function reset(){
  Object.assign(state,{window:'10',from:'',to:'',trigger:'',index:0});
  document.querySelector('form').reset();
  paint('Filters');
}
function toolbar(name,sub){
  const choices=[['10','Last 10 edits'],['all','All history']];
  const select=control('History window',choices,'window');
  const filter=button('button',()=>{state.filters=!state.filters;paint('Filters')},icon('filter',17),span('desk','Filters'),span('mobile','Filter'));
  filter.setAttribute('aria-label','Filters');
  filter.setAttribute('aria-expanded',String(state.filters));
  return div('toolbar',name && heading(name),sub && span('meta desk',sub),div('grow'),
    h('label','button selectrange',span('',icon('calendar',17)),select.selectedOptions[0].text,icon('down',15),select),filter);
}
function scope(){
  const fields=state.filters?div('controls',dateField('from'),dateField('to'),
    h('label','','Producer',control('Producer',[['','All'],['Stop','Stop'],['PostToolUse','PostToolUse'],['manual','Manual'],['watch','Watcher'],['none','No report'],['unknown','Unknown']],'trigger')),
    button('',reset,'Reset'),button('',()=>go('Findings'),'Filter findings')):null;
  const active=[state.from||'Start',state.to||'Today'].join(' – ');
  const badge=state.from||state.to||state.trigger?div('row statusbar',state.from||state.to?active+' UTC':'',state.trigger && 'Producer · '+state.trigger,link('Reset',reset)):null;
  return [fields,badge];
}
function go(page,id,sub=0){
  if(page!=='Findings') state.single=null;
  if(page==='Edit') state.back=state.page==='Edit'?state.back:state.page;
  Object.assign(state,{page,id,sub});
  paint();
  window.scrollTo(0,0);
  view.focus({preventScroll:true});
}
function nav(){
  const menu=div('tray wrap row');
  menu.hidden=true;
  const active=state.page==='Edit'?state.back:state.page==='Final results'?'Overview':state.page;
  const extended=data.styleHealth||corrections||data.listControls||hasUsability||hasPlatforms;
  const entries=(governance||extended?pages:pages.slice(0,5)).map(name=>span(name===active?'selected':'',button('',()=>go(name),name)));
  if(extended){
    const mobile=disclosure(active+' · Browse sections',div('row',pages.map(name=>button('',()=>go(name),name))));
    const classes=['top correctionNav'];
    if(data.listControls||hasUsability||hasPlatforms)classes.push('listNav');
    if(hasUsability||hasPlatforms)classes.push('usNav');
    if(hasPlatforms)classes.push('platformNav');
    if(data.styleHealth)classes.push('healthNav');
    document.getElementById('header').replaceChildren(div(classes.join(' '),
      h('nav','wrap row spread',button('logo',()=>go('Overview'),'Web Style System'),
        div('menu',entries),span('eyebrow',ownerReview||data.phase4?.workflowVersion===12?'V12 LOCAL':
          data.phase4?'V11.3 LOCAL':data.styleHealth?'V11.2 LOCAL':hasPlatforms?'V8 LOCAL':hasUsability?'V7 LOCAL':'V6 LOCAL')),mobile));
    return;
  }
  const toggle=button('mobile',()=>{menu.hidden=!menu.hidden;toggle.setAttribute('aria-expanded',String(!menu.hidden))},icon('menu',22));
  toggle.setAttribute('aria-label','Navigation');
  toggle.setAttribute('aria-expanded','false');
  menu.append(...pages.map(name=>button('',()=>go(name),name)));
  const bar=div(governance?'top governed':'top',div('wrap row',button('logo',()=>go('Overview'),!governance&&icon('logo',28),'Web Style System'),
    div('menu',entries),governance?span('flag','V5 OVERVIEW'):span('flag',icon('flask',17),data.fictional?'Fictional data':'Local evidence'),toggle),menu);
  document.getElementById('header').replaceChildren(bar);
}
function action(r){
  if(!r.origin){
    if(r.outcome==='Pending')return 'Wait for completion, then reload. Check the trigger if the report is still absent.';
    return 'Check the trigger and recheck the current source. Keep the original gap visible.';
  }
  if(r.outcome==='Incomplete' && r.checks.some(c=>c.reason?.includes('Browser capture failed')))
    return 'Reconnect the driver and recheck '+(r.affected.length===3?'all three pages.':'the affected pages.');
  return r.action;
}
function hero(){
  const r=byId.get(data.current);
  const prev=byId.get(data.lastVerified);
  const open=()=>go('Edit',r.id);
  const measured=r?.checks.filter(c=>c.measured).length;
  const auto=['Stop','PostToolUse','watch'].includes(r?.origin);
  const delivered=r?.origin?(auto?'Automatic':r.origin==='manual'?'Manual':'Unknown origin ·')+' report received':'No valid receipt';
  const info=r?div('',div('identity',span('eyebrow',r.number?'Latest edit · '+pad(r.number):'Latest review · '+r.kind),h('code','',source(r)),h('code','',r.source.slice(0,8))),
    h('h1','',icon(typeOf(r.outcome),39),r.outcome),
    p(b(measured+' of '+r.checks.length+' checks measured'),span('desk',' on '+list(r.affected)+'.'),span('mobile',list(r.affected))),
    h('p','next',action(r))):div('',span('eyebrow','Current project'),h('h1','',data.rows.length||data.warnings.length?'Current result unknown':'No eligible edits'),p('Open Pages for the declared plan and available evidence. Earlier results are historical.'));
  const right=r?div('delivery',div('row delivered',icon(auto?'bolt':'doc',22),delivered,link('Details',open,'arrow','mobile')),
    div('facts desk',span('','Observed by'),b(r.observer),span('','Reported by'),b(r.origin||'Unknown'),span('','Verifier time'),b(seconds(r.internal))),
    div('row notes desk',r.origin?evidence(r).slice(0,3):link('Recovery steps',open)),
    div('native mobile',r.observer,icon('right',16),r.origin||'Unknown',' \u00a0 · \u00a0 '+seconds(r.internal)+' verifier time')):null;
  const date=new Date(data.updated);
  const day=date.toLocaleDateString('en-GB',{day:'2-digit',month:'short',year:'numeric'});
  const clock=date.toLocaleTimeString('en-US',{hourCycle:'h23',hour:'2-digit',minute:'2-digit',second:'2-digit',timeZoneName:'short'});
  const past=prev && prev!==r;
  const showPrevious=()=>go('Edit',prev.id);
  const pastValue=past?valueOf(prev.checks[0]?.observed):'';
  return [div('hero',div('wrap',info,right)),div('refresh',div('wrap row spread',
    span('inline',icon('clock',16),data.freshness,span('desk',' · '+day+', '+clock)),
    span('mobile',day+' · '+clock.replace(/:\d\d /,' ')),
    past && span('inline desk',icon('past',16),'Last verified \u00a0 ',b(editLabel(prev)),' · '+pastValue+' · Historical \u00a0',link('View edit',showPrevious))),
    past && div('wrap mobile earlier',span('inline',icon('past',16),'Last verified · '+editLabel(prev)),link(pastValue+' · Historical',showPrevious)))];
}
function stat(ic,title,number,small,note,cls=''){
  return div('stat',div('row',icon(ic,18),title),div('big '+cls,number,span('meta',small)),meta(note));
}
function stats(m){
  const group=m.performance.find(g=>g.key.includes(' · fresh · '))||m.performance[0];
  const sample=group?.internal;
  const summary=group?title(group.key.split(' · ')[1])+' '+group.kind+' edit · n = '+sample.n:'No comparable time';
  return div('stats sheet',
    stat('bolt','Native delivery',pct(m.nativeRate),m.native+' / '+m.eligible+' edits',m.duplicates+' duplicate receipts','good'),
    stat('missing','Missing results',m.missing,'of '+m.eligible+' edits',m.pending+' pending'+(m.invalid||m.uncertain?' · '+m.invalid+' invalid · '+m.uncertain+' unknown':'')),
    stat('browser','Browser checks',m.measured+' / '+m.expected,m.scopeKnown?'measured':'known',m.Unverified+' unverified'+(m.missingChecks?' · '+m.missingChecks+' missing':'')),
    stat('clock','Median runtime',seconds(sample?.median),'',summary));
}
function strip(edits,selected){
  if(!edits.length) return div('notice','No eligible edits in this scope. ',link('Reset filters',reset));
  const compact=edits.length>3;
  const start=Math.max(0,edits.length-10-state.index);
  const visible=edits.slice(start,edits.length-state.index);
  const items=visible.map(r=>{
    const type=typeOf(r.outcome);
    const item=button((compact?'tile':'edit')+(selected===r.id?' active':''),()=>go('Edit',r.id),
      ...(compact?[symbol(type,18),b(pad(r.number))]:[span('n',span('mobile',symbol(type,17)),editLabel(r)),
        span('desk',symbol(type,20)),span('iconlabel '+color[type],r.outcome),span('meta desk',stamp(r.at))]));
    item.title=editLabel(r)+' · '+r.outcome;
    item.setAttribute('aria-label',item.title);
    item.setAttribute('aria-pressed',String(selected===r.id));
    return item;
  });
  const totals=metrics(edits);
  const count=s=>edits.filter(e=>e.outcome===s).length;
  const sums=div('row sums',...['Verified','Needs adjustment','Missing','Incomplete','Pending','Unknown','Invalid'].filter(count).map(
    s=>badge(typeOf(s),count(s)+' '+(s==='Needs adjustment'?'need adjustment':s.toLowerCase()))));
  return [div(compact?'tiles':'editline',items),compact&&div('row spread legend',span('inline rate','Native delivery ',b(pct(totals.nativeRate)+' · '+totals.native+' / '+totals.eligible+' edits')),sums),
    edits.length>10&&div('row spread',start>0&&link('Earlier edits',()=>{state.index+=10;paint()},'left'),state.index>0&&link('Later edits',()=>{state.index-=10;paint()}))];
}
const valueOf=obj=>Object.values(obj||{}).join(', ').replace(/(\d)(px|em|rem)/g,'$1 $2')||'Unknown';
const conditions=ctx=>[title(ctx.role),title(ctx.theme),ctx.viewport.width+' × '+ctx.viewport.height].join(' · ');
function lastEvidence(pg,last){
  const index=last.checks.findIndex(c=>c.page===pg.id && c.measured);
  go('Edit',last.id,Math.max(index,0));
}
function inventory(){
  const head=div('pad',div('heading',heading('Page inventory'),link('View all '+data.pages.length,()=>go('Pages'))),
    div('sub','Known plan only · '+(new Set(data.pages.map(p=>conditions(p.context))).size===1?conditions(data.pages[0].context):'Multiple contexts')));
  const rows=[],mobile=[];
  for(const page of data.pages){
    const last=byId.get(page.evidence);
    const check=last?.checks.find(c=>c.page===page.id && c.measured);
    const excluded=page.status==='Excluded';
    const count=page.measured+' / '+page.required;
    const open=()=>go('Pages',page.id);
    const status=()=>div('',badge(typeOf(page.status),page.status),
      !excluded&&page.status!=='Stale'&&page.objectOpen>0&&meta(page.objectOpen+' open'));
    rows.push(h('tr','',h('td','page',button('',open,title(page.id)),span('route',page.route)),
      h('td','',status()),h('td','',excluded?'Outside scope':count),h('td','',last?link(editLabel(last)+' · '+valueOf(check.observed),()=>lastEvidence(page,last),'past'):span('dim',page.hasRules?'None':'No rule')),
      h('td','',icon('arrow',16))));
    mobile.push(button('mobile item',open,div('row spread',b(title(page.id)),status()),div('row spread meta',page.route,span('',excluded?'Outside scope':count+' measured'))));
  }
  const label=data.latest && data.latest===data.current?editLabel(byId.get(data.latest)):'Latest review';
  const table=h('table','desk',h('thead','',h('tr','',...['Page',label,'Measured','Last evidence',''].map(v=>h('th','',v)))),
    h('tbody','',rows));
  return div('sheet',head,table,mobile,div('foot desk','Excluded pages have no mapped dependency on this change. ',link('View dependency paths',()=>go('Pages'))));
}
function attention(){
  const latest=byId.get(data.current);
  const tasks=[];
  function add(type,name,text,cta,open){
    tasks.push(div('callout',symbol(type,21),div('',b(name),p(text),link(cta,open,'right'))));
  }
  const gaps=data.rows.filter(r=>r.eligible && !r.origin);
  for(const gap of gaps.sort((a,b)=>b.affected.length-a.affected.length).slice(0,3))
    add(typeOf(gap.outcome),editLabel(gap)+' · '+gap.outcome,action(gap),'Review edit',()=>go('Edit',gap.id));
  if(latest?.outcome==='Incomplete'){
    const outage=latest.checks.every(c=>c.reason?.includes('Browser capture failed'));
    add('offline',outage?'Restore browser access':'Resolve missing evidence',outage && latest.affected.length===3 && data.fictional?
      'All three pages use the same header. No current capture is available.':action(latest),'Recovery steps',()=>go('Edit',latest.id));
  }
  for(const issue of data.issues.filter(i=>i.pages.length).sort((a,b)=>b.pages.length-a.pages.length).slice(0,3))
    add('adjust','Review '+issue.rule,list(issue.pages)+' · '+issue.occurrences+' occurrences','Inspect findings',()=>go('Issues'));
  if(latest?.owner==='pending') add('doc','Owner acceptance pending',latest.version && latest.checks.every(c=>c.approval==='applicable')?'Rule '+latest.checks[0]?.rule+' is approved in '+latest.version+'. This edit still needs review.':'Review unresolved approvals separately.','Review scope',()=>go('Pages'));
  return div('sheet aside',div('pad',heading('Needs attention'),tasks.length?tasks:p('No recorded actions. Owner acceptance remains separate.')));
}

function reviewPages(){
  const rows=data.pages.map(pg=>{
    const last=byId.get(pg.latest);
    const previous=byId.get(pg.evidence);
    const paths=last?.paths[pg.id]||[];
    const excluded=pg.status==='Excluded';
    const problem=pg.deleted?(pg.renamed?'Possible rename to '+pg.renamed:'Declared source missing'):'';
    const report=reportPath(last);
    const box=div('sheet pad',div('heading',heading(title(pg.id)+' · '+pg.route),badge(typeOf(pg.status),pg.status)),
      meta(conditions(pg.context)+' · '+pg.context.state+' · '+pg.context.engine+' · '+pg.contextId.slice(0,10)),
      problem&&div('notice',problem),excluded && p('Outside the latest review. No changed dependency mapped to this page.'),
      p('Latest relevant result · '+pg.result+' · '+countLabel(pg.unresolved,'unresolved rule')),
      !excluded&&pg.status!=='Stale'&&Number.isSafeInteger(pg.objectOpen)&&
        div('row',b(countLabel(pg.objectOpen,'open object')),
          pg.objectScopeKnown!==true&&meta('Partial worksheet coverage'),
          pg.objectOpen>0&&report&&fileLink('Review measurements and images',report)),
      p('Known dependencies · '+(pg.dependencies.join(', ')||'None recorded')),
      ...paths.map(chain=>p('Included via '+chain.join(' → '))),
      div('row',last&&link(editLabel(last),()=>go('Edit',last.id,Math.max(0,last.checks.findIndex(c=>c.page===pg.id)))),previous?link('Last evidence · '+editLabel(previous),()=>lastEvidence(pg,previous)):'No browser evidence recorded'));
    return [box,pg.id];
  });
  rows.sort((a,b)=>Number(b[1]===state.id)-Number(a[1]===state.id));
  return div('stack',p('Limited to the active plan. Unmapped inputs · '+(data.gaps.join(', ')||'None recorded')),rows.map(([node])=>node));
}
function issueList(){
  return div('stack',data.issues.length?data.issues.map(issue=>div('sheet pad',
    heading(issue.rule+' · '+issue.properties.join(', ')),
    meta('Approval · '+(byId.get(issue.events[0].id).version||'Unknown')+' · Rule and context '+issue.key.slice(0,10)),
    p((issue.component||'Unknown component')+' · '+issue.occurrences+' occurrences · '+issue.returns+' returns · '+issue.pages.length+' open pages'),
    p(issue.pages.length?list(issue.pages):'Resolved for this approval and context'),
    div('row',issue.events.map(e=>link(editLabel(byId.get(e.id))+' · '+e.type,()=>go('Edit',e.id,e.index)))))):
    p('No confirmed differences in the recorded checks.'),link('Browse all findings',()=>go('Findings')));
}
function measurements(m){
  const cells=[
    ['Native',m.native+' / '+m.eligible+' · '+pct(m.nativeRate)],
    ['All automatic',(m.automatic)+' / '+m.eligible+' · '+pct(m.automaticRate)],
    ['Missing',m.missing],['Unverified',m.Unverified],['Missing checks',m.missingChecks],
    ['Browser coverage',m.measured+' / '+m.expected+' · '+pct(m.browserRate)],
    ['Match / required',m.Match+' / '+m.expected+' · '+pct(m.compliance)],
    ['Adjust',m.Adjust],['Returned issues',m.returns],['Verified edits',m.verified],
    ['Required artifacts',m.validArtifacts+' / '+m.requiredArtifacts+' · '+pct(m.completeness)],
    ['Approval gaps',m.unresolved]
  ];
  return div('sheet pad',div('compact-grid',cells.map(([name,value])=>div('',name,b(value)))),
    p('Stop-only recoveries '+m.stopOnly+' · Watcher '+m.watcher+' · Manual '+m.manual+' · Unknown producer '+m.unknown+
      ' · Pending '+m.pending+' · Unknown status '+m.uncertain+' · Invalid '+m.invalid+' · Duplicate receipts '+m.duplicates),
    !m.scopeKnown&&div('notice','Unknown expected scope. Only the known checks are counted.'));
}
function table(headers,rows){
  return h('table','history-table sheet',h('thead','',h('tr','',headers.map(x=>h('th','',x)))),
    h('tbody','',rows.map(row=>h('tr','',row.map((cell,i)=>{
      const td=h('td','',cell);
      td.dataset.label=headers[i];
      return td;
    })))));
}
function qualityView(rows){
  const q=quality(rows);
  if(!q.groups&&!q.required&&!q.human)return null;
  return div('stack',heading('Visual and accessibility evidence'),
    div('sheet pad',p('Selected journal entries and validated receipts · '+rows.length+' edits. Counts use recorded conditions. Missing or invalid records leave totals incomplete.'),
      div('compact-grid',[
        ['Compared views',q.valid+' / '+q.required],['Missing references',q.missingReferences],['Unstable captures',q.unstable],
        ['Groups reviewed',q.groups],['Avoidable stacks',q.avoidable],['Label wraps',q.wraps],['Justified stacks',q.stacks],
        ['Clipped',q.clipped],['Overlap or order',q.overlap],['Affected views',q.affected],['Distinct failing rules',q.causes],
        ['First in window',q.first],['Recurring',q.recurring],['Unresolved',q.unresolved],['Confirmed fixes',q.corrected],
        ['Owner-confirmed false findings','Unknown'],['Fresh measurements',q.fresh],['Reused in all history',data.v4.reused]
      ].map(([k,v])=>div('',k,b(String(v))))),
      p('Issue counts use per-condition history within this window. Rules group related findings across views. Human review pending for '+q.human+' accessibility scopes.')),
    q.human?table(['Criterion and priority','Pass','Fail','Unverified'],Object.entries(q.criteria).map(([k,v])=>
      [k,String(v.Match),String(v.Adjust),String(v.Unverified)])):null);
}
function trends(current,previous){
  const m=metrics(current);
  return div('stack',heading('Selected edits'),measurements(m),
    qualityView(current),
    p(data.basis+' Updated '+data.updated+'. A delivered Incomplete report counts for delivery only.'),
    p('A valid measurement needs current browser evidence. Compliance counts Match over all required checks. A return requires a confirmed resolution.'),
    previous.length?[heading('Previous equivalent period'),measurements(metrics(previous))]:p('No previous equivalent window available.'),
    table(['Edit','Observed (UTC)','Producer','Result','Checks measured','Returns','Verifier'],current.map(r=>[
      link(editLabel(r),()=>go('Edit',r.id)),r.at.slice(0,16).replace('T',' '),r.origin||'None',r.outcome,
      r.checks.filter(c=>c.measured).length+' / '+r.checks.length,r.returns,seconds(r.internal)])));
}
function timings(groups){
  const timing=t=>t.n?seconds(t.median)+' · n = '+t.n+' · '+seconds(t.min)+'–'+seconds(t.max):'Unknown';
  return groups.map(g=>div('sheet pad',h('h3','',g.key),p('Reused checks · '+g.reused),
    div('compact-grid',['internal','receipt','turn','generation'].map((k,i)=>div('',b(['Verifier','Edit to receipt','Editing turn','Dashboard'][i]),timing(g[k]))))));
}
function performanceView(current){
  const all=!state.from&&!state.to&&!state.trigger && state.window==='all';
  const rows=all?data.rows:current;
  const usage=rows.filter(r=>r.usage);
  return div('stack',p('Current dashboard preparation · '+num(data.generationMs)+' ms. Excludes final serialization and file writes.'),
    p('Select All history for full reviews and repeats. Each group shows workload, mode, check count, engine and context. Times are median, sample count and range.'),
    p('Verifier time comes from the ledger. Receipt time uses a single-edit observation or an estimate from the journal and receipt file time. Turn time needs a separate observation.'),
    timings(performanceGroups(rows)),p('Local lookup time · Unknown. The read-only command writes no timing record.'),
    heading('Usage and cost'),usage.length?usage.map(r=>{
      const u=r.usage;
      return p(editLabel(r)+' · '+u.model+' · Input '+u.input+' (includes '+u.cached+' cached) · Output '+u.output+
        ' · Cost '+(u.cost===undefined?'Unknown':u.cost+' '+u.currency+' · '+u.pricingSource+' · '+u.pricingDate));
    }):p('Input, cached input, output, cost and savings · Unknown. No exclusive usage record.'),
    p('Targets · 80% faster unchanged passing repeats and 60% fewer tokens. Savings require comparable observations.'));
}
function missing(r){
  const count=r.checks.length;
  const reason=r.outcome==='Missing'?'The source changed and the turn ended without a receipt. Later edits have their own evidence. They cannot fill this gap.':action(r);
  const recovery=r.outcome==='Missing'?['Check the project’s hook status and the Stop event for edit '+pad(r.number)+'.','Restore the trigger if needed. Recheck the current revision.','Keep edit '+pad(r.number)+' in the missed count.']:[reason];
  return div('work',div('sheet gap',div('pad',div('heading',heading('Missing evidence'),badge(typeOf(r.outcome),count+' '+r.outcome.toLowerCase())),
    div('sub',source(r)+' · '+(r.checks[0]?.rule||'Unknown rule')+' · No browser measurements')),
    r.checks.map(c=>div('absent',div('row',b(title(c.page)),span('meta desk',data.pages.find(p=>p.id===c.page)?.route)),
      span('meta desk',demo?'Approved 16 px':'Current evidence unavailable'),badge(typeOf(r.outcome),r.outcome))),
    div('pad note',b('Why this edit still counts'),p(reason))),
    div('sheet recovery',div('pad',heading('Check the trigger'),recovery.map((text,i)=>div('step',b(i+1),span('',text))),
      link('Open recovery guide',()=>go('Recovery'),'right'))));
}
function extended(c,run){
  if(!c.visual&&!c.access&&!c.highlight)return null;
  const v=c.visual;
  const images=v?.tiles||(c.highlight?[{reference:c.reference,current:c.current,diff:c.highlight,offset:c.context.scroll.y}]:[]);
  const tiles=images.map(t=>{
    const panes=div('proofGrid');
    for(const [key,label] of [['reference','Approved reference'],['current','After this edit'],['diff','Differences']]){
      const src=runAsset(t[key],run);
      if(!src){
        panes.append(div('',b(label),meta('Image unavailable')));
        continue;
      }
      const img=h('img','');
      img.src=src;
      img.alt=label+' · '+c.page+' · scroll '+t.offset;
      panes.append(div('',fileLink(label,src),img));
    }
    const zoom=button('button',()=>{
      const full=panes.classList.toggle('full');
      scroller.classList.toggle('zoomed',full);
      zoom.setAttribute('aria-pressed',String(full));
      zoom.textContent=full?'Fit images':'Actual size';
    },'Actual size');
    zoom.setAttribute('aria-pressed','false');
    const scroller=div('proofScroll',panes);
    scroller.tabIndex=0;
    scroller.setAttribute('role','region');
    scroller.setAttribute('aria-label','Synchronized comparison');
    return div('stack',div('heading',b('Scroll '+t.offset+(v?' · '+t.changed+' changed pixels · '+t.ignored+' ignored':'')),zoom),
      scroller,meta(v?'Pink marks changed pixels. Region in image pixels · '+(t.region?.join(', ')||'None'):
        'Highlighted pixels include content changes. Use the recorded measurements to judge the rule.'));
  });
  return div('sheet pad stack',v&&[heading('Visual comparison · '+v.status),p(v.reason)],...tiles,
    v?.policy&&p('Tolerance · '+v.policy.pixels+' pixels per view · '+v.policy.geometry+' CSS px geometry · Exclusions '+JSON.stringify(v.policy.ignore||[])),
    c.access&&[heading('Accessibility observations'),...c.access.map(a=>div('note',b(a.criterion+' · '+a.check+' · '+a.status),
      p(a.severity+' priority · '+a.method+' · '+String(a.observed??'Unknown')),p(a.action))),
      p('Keyboard behavior, assistive technology and usability require separate review.')]);
}
function finding(r,c){
  const issues=data.issues.filter(x=>x.key.startsWith(c.group+'/'));
  const tabs=div('tabs',r.checks.map((check,i)=>span(i===state.sub?'on':'',
    button('',()=>{state.sub=i;paint('Page '+i)},title(check.page)+(r.checks.filter(x=>x.page===check.page).length>1?' · '+check.rule:'')))));
  for(const [i,el] of [...tabs.querySelectorAll('button')].entries()){
    el.dataset.focus='Page '+i;
    el.setAttribute('aria-pressed',String(i===state.sub));
  }
  const example=data.fictional && c.rule==='TABLE-01' && c.context.fixture==='training';
  function image(ref){
    const src=runAsset(ref?c.reference:c.current,r.run);
    const label=ref?'Approved reference':'After this edit';
    const img=h('img','');
    img.alt=label;
    if(src) img.src=src;
    if(!example) img.style.width='100%';
    return div('figure',div('heading',label,b(valueOf(ref?c.expected:c.observed))),
      src?div(example?'crop':'',img):div('placeholder','No matching '+(ref?'approved image':'browser capture')+'.'));
  }
  const ctx=c.context;
  const summary=example?'First table heading':c.component||c.rule||'Unresolved rule';
  const tolerance=Object.keys(c.tolerance).length?JSON.stringify(c.tolerance):'Exact match required';
  const pics=div('pictures',image(true),image(false));
  pics.querySelectorAll('b').forEach((v,i)=>v.className=i?color[typeOf(c.status)]:'good');
  const strip=div('sheet comparisons',div('pad',div('heading',heading(summary),badge(typeOf(c.status),c.status)),
    div('sub',(c.rule||'No rule')+' · '+(Object.keys(c.expected||{}).join(', ')||'Unknown property')+' · '+tolerance)),
    tabs,c.visual?.tiles.length||c.highlight?extended(c,r.run):pics,div('inset',meta([title(c.page),title(ctx.role),title(ctx.state),title(ctx.theme),ctx.engine==='chrome'?'Chromium':ctx.engine,
      ctx.viewport.width+' × '+ctx.viewport.height,example&&!c.highlight?'Same-scale crops':'Same scale'].join(' · ')),
      div('proofLinks',c.current&&link('Full images',()=>openFindings(r),'external'),
        c.before&&fileLink('Before this edit',runAsset(c.before,r.run)),link('All '+r.checks.length+' findings',()=>openFindings(r),'right'))));
  function timeline(issue){
    const property=issue.properties[0];
    const label=c.button||c.visual||c.access||Object.keys(c.expected||{}).length>1?'Issue history · '+property:'Issue history';
    const events=issue.events.map((event,i)=>{
      const row=byId.get(event.id);
      const selected=event.index;
      const result=row.checks[selected];
      const observed=property==='buttonGeometry'?result?.button?.status:property==='actionGroup'?result?.layout?.arrangement:property==='image'?result?.visual?.status:
        result?.access?.find(a=>property===('WCAG '+a.criterion+' '+a.check))?.status||result?.observed?.[property];
      return button('event '+(i===issue.events.length-1?'last':''),()=>go('Edit',row.id,selected),
        symbol(event.type==='Fixed'?'pass':'adjust',18),span('meta',editLabel(row)),b(event.type),
        span('meta tail',observed?valueOf({observed}):'Unknown'));
    });
    return div('pad',heading(label),div('sub',issue.occurrences+' occurrences · '+issue.returns+' returns · '+(issue.pages.length?1:0)+' open'),events);
  }
  const aside=div('sheet timeline',issues.map(timeline),
    c.button&&div('pad',heading('Button geometry · '+c.button.status),
      p(c.button.problems.join(', ')),c.button.facts&&p('Inside clearance in px (left, right, top, bottom) · '+
        c.button.facts.clear.map(x=>x.toFixed(1)).join(' / '))),
    c.layout&&div('pad',heading('Action pair'),p(c.reason)),
    div('pad decision',h('h3','',example && c.status==='Adjust'?'Review the shared header':'Next action'),
      p(example&&demo?'All three pages import header.css through table.css. Check the first heading against the approved size.':action(r)),
      link('Inspect dependency paths',()=>go('Pages',c.page),'right')));
  return div('work',strip,aside);
}
function openFindings(r){
  state.single=r.id;
  resetFindings();
  document.querySelector('form').elements.run.value=r.run||r.id;
  go('Findings');
}
function resetFindings(){
  for(const f of document.querySelectorAll('form select')) f.value='';
}
function editView(r,current){
  const latest=r.id===data.latest;
  const automatic=['Stop','PostToolUse','watch'].includes(r.origin);
  const caption=demo&&r.outcome==='Missing'?'No receipt for the observed edit. Three expected checks have no result.':
    demo&&r.outcome==='Needs adjustment'?'One shared issue affects Orders, Returns and Shipments.':'Affected · '+list(r.affected);
  const top=div('selection',div('',div('eyebrow',editLabel(r)+' · '+(latest?'Latest edit':'Historical')),h('h1','',r.outcome==='Missing'?'Missing result':r.outcome),div('mt',caption)),
    div('selectedMeta',div('',r.origin?span('iconlabel good',icon(automatic?'bolt':'doc'),(automatic?'Automatic · ':'')+r.origin):badge(typeOf(r.outcome),r.outcome==='Missing'?'No report produced':'No valid report')),
      meta('Observed by '+r.observer+' · '+(r.version||'Approval unknown'))));
  const sub=r.checks[state.sub]||r.checks[0];
  return div('wrap detail',top,r.origin&&sub?finding(r,sub):missing(r),
    r.origin&&sub&&!sub.visual?.tiles.length&&!sub.highlight?extended(sub,r.run):null,
    div('stack',heading('Edit evidence'),div('sheet pad',
      p('Source · '+source(r)+' · '+r.source),p('Recorded '+r.at+' · '+r.kind+' · Verifier '+seconds(r.internal)),
      p('Edit to receipt · '+seconds(r.receipt)+(r.estimated?' estimated from first observation':'')+' · Turn '+seconds(r.turn)),
      p('Excluded · '+(list(r.excluded)||'None')+' · '+(r.approvalScope||'No recorded approval scope')),
      p('Fit · '+(sub?.fit||'Unknown')+' · '+(sub?.reason||action(r))),
      p('Tests · '+(r.notes?.tests||'Unknown')+' · PDF pages inspected · '+(r.notes?.inspection||'Unknown')+' · Owner acceptance · '+(r.owner||'Unknown')),
      p('Exceptions · '+JSON.stringify(r.exceptions||[])+' · Deferrals · '+JSON.stringify(r.deferrals||[])),
      div('proofLinks',evidence(r)),link('Recovery guide',()=>go('Recovery')))));
}
// V5 is a read-only projection. Resolve every evidence action through the
// validated V3 rows. Never use a decision, path or proposal as a URL.
const governance=data.governance;
const countLabel=(n,one,many=one+'s')=>Number.isFinite(n)?n+' '+(n===1?one:many):'Unknown';
const ratio=(n,d,unit)=>Number.isFinite(n)&&d>0?n+' / '+d+' '+unit:'Unknown';
const disclosure=(name,...body)=>h('details','',h('summary','',name),...body);
function governanceMetrics(g){
  const m=g.metrics;
  const scopes=['Active','Expiring','Expired','Revoked','Inapplicable'].map(status=>
    [status,g.exceptions.filter(e=>e.status===status).length]);
  const group=(label,cells,note)=>div('sheet pad',h('h3','',label),
    div('compact-grid',cells.map(([key,value])=>div('',key,b(value??'Unknown')))),p(note));
  return disclosure('How counts work',div('stack',
    p('Snapshot at '+g.time+'. Governance covers the active plan. History filters below apply to edit history only.'),
    group('Coverage and conformance',[
      ['Evaluated',ratio(m.evaluated,m.required,'conditions')],['Match',m.match],['Adjust',m.adjust],['Unverified',m.unverified]],
      'Count each known required condition once at its latest review. Unmapped scope is separate. Raw conformance divides Match by Match plus Adjust, including exceptions.'),
    group('Drift',[['New',m.new],['Open',m.open],['Resolved',m.resolved],['Recurring',m.recurring],['Affected pages',m.affectedPages]],
      'Comparable review history by cause and rule. A fresh correction closes the affected condition.'),
    group('Decisions',[['Pending',m.pending],['Oldest pending (days)',m.oldestDays],['Duplicate requests',m.duplicates],['Decisions reused',m.reusedDecisions]],
      'A shared choice appears once across its affected pages. Deferred choices stay visible.'),
    group('Exceptions',scopes,'Expiring scopes remain active for up to seven days. Counts are separate at evaluation time. Check expiry again with local lookup.'),
    group('Automation',[['Eligible edits',m.eligible],['Fresh receipts',m.fresh],['Valid reuse',m.reuse],['Missed edits',m.missed],['Duplicate receipts',m.duplicateReceipts]],
      'All eligible journal edits on this branch. Passing repeats count separately. Edits outside the journal need an independent observer.'),
    group('Performance',[['Review median',seconds(m.reviewMs)],['Fresh reviews',m.reviewCount],
      ['Lookup median',seconds(m.lookupMs)],['Lookup samples',m.lookupCount],['Added cost vs V4',pct(m.overheadPercent)]],
      'Fresh receipt timings. Lookup needs independent timing. Added cost requires comparable V4 and V5 samples.')));
}
function changeTitle(change){
  const sizes=/^font-size (\d+(?:\.\d+)?)px → font-size (\d+(?:\.\d+)?)px$/.exec(change);
  const checks=byId.get(data.current)?.checks;
  if(sizes&&checks?.length&&checks.every(c=>c.measured&&/^th(?:$|[:.#])/.test(c.component)
      &&c.observed?.['font-size']===sizes[2]+'px')){
    return 'Table headings changed from '+sizes[1]+' px to '+sizes[2]+' px';
  }
  return change||'Review of governed rules';
}
function governanceView(g){
  const m=g.metrics;
  const current=g.schema==='governance/5'&&g.status==='Current'&&m;
  const time=new Date(g.time||data.updated);
  const when=Number.isFinite(time.valueOf())?time.toLocaleString('en-GB',{timeZone:'UTC',day:'numeric',month:'short',
    year:'numeric',hour:'2-digit',minute:'2-digit'})+' UTC':'Time unknown';
  const missing=g.gaps?.length===1&&m?.unverified===1?g.gaps[0].split(' · ')[0]:'';
  const gapLabel=data.pages.some(p=>p.id===missing)?title(missing)+' unverified':countLabel(m?.unverified,'unverified view');
  const hero=div('governanceHero',div('wrap',
    span('eyebrow',(data.fictional?'Fictional':'Local project')+'   /   '+(g.outcome||'Unknown')),
    h('h1','',current?changeTitle(g.change):'Governance unknown'),
    current&&p((g.change?.includes('→')?'Since the last comparable review · ':'')+countLabel(m.affectedPages,'page')+' affected · '+gapLabel),
    p('Revision '+(g.revision?.slice(0,8)||'unknown')+' · '+when+' · Snapshot')));
  const refresh=disclosure('Check current status locally',
    p('From the project root, read the current decision and expiry status.'),
    h('code','','python -B .agents/skills/web-style-system/scripts/local-result.py'),
    p('To refresh this snapshot, run the dashboard command and reload.'),
    h('code','','python -B .agents/skills/web-style-system/scripts/verify.py dashboard'));
  if(!m||g.schema!=='governance/5')return [hero,div('wrap notice',p('Current decisions cannot be established. Recheck the saved evidence and decisions.'),
    (g.gaps||[]).map(s=>p(s)),refresh)];
  const rows=new Map(data.rows.filter(r=>r.run&&!r.reused).map(r=>[r.run,r]));
  function proof(v){
    const row=rows.get(v.run);
    const index=row?.checks.findIndex(c=>c.page===v.page&&c.rule===v.check);
    const check=row?.checks[index];
    const open=check?()=>go('Edit',row.id,index):null;
    const show=open?button('link',open,'View evidence'):meta('Evidence unavailable');
    if(open)show.setAttribute('aria-label','View evidence for '+v.page+' · '+v.check);
    return {check,open,line:div('govView',b(title(v.page)),
      span('',check?valueOf(check.observed)+' · '+check.status:'Unverified',v.excepted&&' · Exception',v.resolved&&' · Resolved'),show)};
  }
  function work(c){
    const views=c.views.map(proof);
    const affected=views.filter(v=>v.check?.status==='Adjust').length;
    const compare=views.find(v=>v.open)?.open;
    const headingText=c.status==='Resolved'?'Correction verified':
      !c.confirmed?'Possible shared cause':c.property==='font-size'&&views.length>1?'Restore the shared font size':'Review '+c.rule;
    const context=[...new Set(c.views.map(v=>v.context))].join(' · ').replaceAll(' × ',' × ');
    return div('sheet govWork',span('eyebrow','Developer work   /   '+c.status),
      div('heading',heading(headingText),span('govCount',affected+' Adjust')),
      p([c.rule,c.version,context].filter(Boolean).join(' · ')),
      div('govFix',b(c.action),c.confirmed&&c.status!=='Resolved'&&' Recheck every affected view. The existing decision covers this fix.'),
      views.map(v=>v.line),
      div('govLinks',compare&&button('button fill',compare,'Compare renders'),
        disclosure('Measurements',p('Expected · '+c.expected),p('Observed · '+c.actual),
          p('First seen · '+c.first),p('Last observation · '+c.last)),
        disclosure('Source decision',p(c.decision||'Unknown decision'),p(c.rule+' · '+c.version),
          c.source&&p('Source · '+c.source),p('Scope · '+context)),
        c.resolution?.length>0&&disclosure(c.status==='Recurring'?'Previous resolution':'Resolution evidence',c.resolution.map(v=>proof(v).line))));
  }
  const pending=g.causes.filter(c=>c.status!=='Resolved');
  const resolved=g.causes.filter(c=>c.status==='Resolved');
  const queue=g.owner.map(item=>div('govEntry',h('h3','',(item.deferred?'Deferred':'Pending')+' · '+item.id),
    p(item.reason),p(list(item.pages)),p(item.action),
    disclosure('Review choice',p('Expected · '+item.expected),p('Observed · '+item.actual),
      p('First seen · '+item.first),p('Options · '+item.choices.join(' · ')),
      item.views.map(v=>proof(v).line),p('Record a decision separately through guided review.'))));
  const card=(label,...body)=>h('aside','sheet govCard',span('eyebrow',label),...body);
  const decided=Number.isFinite(m.adjust)?m.match+m.adjust:null;
  const stats=div('sheet govStats',[
    ['Developer fixes',countLabel(m.activeCauses,'cause')],['David’s decisions',countLabel(m.pending,'pending','pending')],
    ['Coverage',ratio(m.evaluated,m.required,'views')],['Raw conformance',ratio(m.match,decided,'match')]
  ].map(([name,value])=>div('',name,b(value))));
  return [hero,div('wrap governance',!current&&div('notice','Decisions or coverage are uncertain. Review the evidence before relying on any result.'),stats,
    div('govColumns',div('',pending.length?pending.map(work):card('Developer work',heading(current?'No active correction recorded':'Active work unknown'),
      p('See coverage and exceptions before relying on this result.'),link('Review pages',()=>go('Pages'))),
      resolved.length>0&&disclosure('Resolved causes · '+resolved.length,resolved.map(work))),
      div('',card('David’s queue',queue.length?queue:current?[h('h3','','No new decision needed'),p('No unresolved choices were recorded.')]:p('Pending choices unknown.')),
        card('Unverified   /   '+countLabel(m.unverified,'view'),g.gaps.map(gap=>h('h3','',title(gap))),
          p(g.gaps.length||m.unverified?'Coverage is incomplete.':'Review coverage against the known plan.'),link('Inspect coverage',()=>go('Pages'),'right')),
        card('Exceptions',g.exceptions.length?g.exceptions.map(e=>div('govEntry',h('h3','',e.status+' · '+e.rule+' · '+e.version),
          p(list(e.pages)+' · '+e.reason),p('Expiry · '+e.expiry))):h('h3','','None active at review time'),refresh))),
    div('govFooter',button('link',()=>document.querySelector('.content .toolbar button').focus(),'Review history'),
      button('link',()=>go('Trends'),'Automation'),button('link',()=>go('Performance'),'Performance'),
      governanceMetrics(g)))];
}

function requiredFieldsView(summary){
  const panel=div('sheet pad stack',heading('Required fields'),meta('Isolated synthetic cases · Excluded from application edit totals'));
  if(!summary){
    panel.append(p('Unverified · Evidence missing, changed or out of date. Recheck the fixture.'));
    return panel;
  }
  const counts=summary.events;
  panel.append(b(summary.tested+' of '+summary.applicable+' cases fully tested'),
    table(['Evidence','Tested / applicable','Adjust','Unverified'],
      Object.entries(summary.byType).map(([kind,v])=>[title(kind),v.tested+' / '+v.applicable,String(v.adjust),String(v.unverified)])),
    p('Target zero · Invalid submissions '+(counts.invalidSubmissions??'Unknown')+
      ' · Invalid queue admissions '+(counts.invalidQueue??'Unknown')+' · Duplicates '+(counts.duplicates??'Unknown')),
    fileLink('Review synthetic evidence','required-fields/dashboard.html'));
  return panel;
}

function reportPath(record){
  return runAsset(record?.links?.Report,record?.run,'PAGE-VERIFICATION.md');
}

function objectCoverage(review){
  const panel=div('sheet pad designObjects',heading('Buttons and other objects'));
  if(review?.latestRecheck===true)panel.append(meta('Latest recheck · '+(review.full?'Full check':'Checked views only')));
  else if(review?.latestEdit===true)panel.append(meta('Latest edit · Only the affected views checked in this run'));
  const fields=['total','verified','open','kept','exceptions','buttons','buttonsVerified','buttonsOpen'];
  if(fields.some(k=>!Number.isSafeInteger(review?.[k])||review[k]<0||review[k]>review.total)||
      Math.max(review.buttonsVerified,review.buttonsOpen)>review.buttons){
    panel.append(p('Object and button counts are unverified. Check the recorded evidence.'));
    return panel;
  }
  const {verified,total,buttons,buttonsVerified,buttonsOpen,kept,exceptions}=review;
  panel.append(div('objectTotals',
    div('',b(buttons?buttonsVerified+' of '+countLabel(buttons,'button')+' verified':'No buttons recorded'),
      meta(countLabel(buttonsOpen,'button')+' unverified')),
    div('',b(total?verified+' of '+countLabel(total,'object')+' verified':'No objects recorded'),meta(review.open+' open')),
    div('',b('Kept current style · '+kept),meta('Approved exceptions · '+exceptions))));
  if(review.scopeKnown!==true)panel.append(badge('offline','Partial coverage. Page coverage still needs evidence.'));
  const samples=Array.isArray(review.openRows)?review.openRows:
    Array.isArray(review.examples)?review.examples.slice(0,3):[];
  const rows=samples.filter(row=>row&&typeof row==='object'&&!Array.isArray(row));
  if(rows.length){
    const fields=[['Page','page'],['Object ID','objectId'],['Style ID','styleId'],['State','state'],['Result','status']];
    panel.append(disclosure('Object and style IDs · '+countLabel(rows.length,'row'),rows.map(row=>div('objectExample',fields.map(([name,key])=>{
      const value=typeof row[key]==='string'?row[key].trim():'';
      return div('',meta(name),span('',value||'Unknown'));
    })))));
  }
  if(review.open>0){
    const report=review.observationId===data.current&&reportPath(byId.get(data.current));
    panel.append(div('objectAction',b('Review '+countLabel(review.open,'open object')),
      report?fileLink('Review measurements and images',report):meta('Check the Phase 1 worksheet and repeat the missing checks.')));
  }
  return panel;
}

// The release overview projects existing receipts and cannot grant consent or write project files.
function designOverview(info){
  const d=info.delivery, status=info.instructions;
  const protection=info.protection||{status:'Manual',action:'Confirm the current setup.'};
  const k=info.metrics||{};
  const tone=protection.status==='Active'?'on':protection.status==='Attention required'?'attention':'waiting';
  const receipt=protection.observed?protection.source+' · '+(protection.complete?'Complete comparison':'Incomplete comparison'):'';
  const health=div('designProtection '+tone,
    div('stack',div('row',icon(tone==='on'?'pass':tone==='attention'?'adjust':'clock'),b('Automatic checks · '+protection.status)),
      p(protection.action)),receipt&&meta(receipt));
  const labels={prepared:'Awaiting a separate release decision',authorized:'Permission recorded · Delivery unconfirmed',
    simulated:'Practice run only',
    'not authorized':'Sharing on hold',blocked:'Update blocked',unverified:'Availability unconfirmed',
    alert:'Customer site changed unexpectedly. Stop and check it now.',pending:'Checks still open',
    verified:'Verified at the approved destination'};
  const settings={installed:'Instructions installed',ready:'Waiting for permission to install instructions',
    pending:'Instruction review pending',review:'Review existing design rules',held:'Existing instructions kept',
    restricted:'Instruction changes are restricted',unknown:'Instruction status unverified',changed:'Review changed project instructions'};
  const count=(n,unit,plural=unit+'s')=>num(n)+' '+(n===1?unit:plural);
  const total=status.counts;
  const summary=div('designStatus',
    div('',heading('Project instructions'),p(settings[status.status]||settings.unknown),
      status.verifyOff>0&&p('Automatic checks off in '+count(status.verifyOff,'instruction file')+'.'),
      total&&meta(num(total.installed)+' of '+count(total.files,'file')+' · Kept '+num(total.kept)+
        ' · Replaced '+num(total.replaced)+' · Deferred '+num(total.deferred)+' · Pending '+num(total.pending))),
    div('',heading('Last release check'),p(labels[d.result]||labels.unverified),
      meta(count(d.approvedChanges,'approved change')+' · Open checks '+num(d.open)+
        (d.ownerPending?' · Owner review pending':'')+' · Customer impact '+(d.customer||'unknown'))));
  const phase=info.workflowVersion===12?info.releasePhase:4;
  const header=div('designBanner',div('wrap resultBanner',div('',span('eyebrow','Phase '+phase+' · '+(data.fictional?'Fictional data':'Private dashboard')),
    h('h1','','Design changes'),p(info.edits?count(info.edits,'page edit')+' since setup · '+
      count(info.affected,'affected view')+' · '+count(info.shared,'shared change'):'No page edits recorded since setup.',
    !info.configured?' Set up a Verify plan to check pages.':''),
    meta('Since '+info.startedAt.slice(0,10)+' · Last refresh '+data.updated.slice(0,19).replace('T',' ')+' UTC')),
    finalResults&&button('resultAction',()=>go('Final results'),'Final results',icon('right',18))));
  const outputs=info.outputs;
  const content=div('wrap designBody',
    d.result==='alert'&&div('notice bad',labels.alert),
    health,!ownerReview&&quickDesignView(data.quickDesign),
    div('stats sheet',
      stat('doc','Edits checked',pct(info.coverage),'',num(k.checked)+' of '+count(info.edits,'edit')+' fully checked'),
      stat('bolt','Automatic',pct(k.automaticCoverage),'',num(k.autoChecked)+' complete · '+count(info.manual,'manual result')),
      stat('adjust','Rule differences',num(info.differences),'',count(info.matched,'match','matches')+' · '+info.unverified+' unverified'),
      stat('past','Fixed',num(info.corrected),'',count(info.returned,'repeat problem'))),
    info.objectReview!==undefined&&objectCoverage(info.objectReview),
    summary);
  if(data.warnings.length)content.append(div('notice','Partial history. Review the gaps before using these totals.'));
  function comparison(kind,ref,current,before,after,root){
    function side(caption,url,value,file){
      const path=file?root+file:runAsset(url,latest?.run);
      let preview=meta('Image unavailable');
      if(root&&path&&path===url&&path.startsWith(root)){
        const img=h('img','');
        img.alt=caption;
        img.loading='lazy';
        img.src=path;
        preview=h('a','',img);
        preview.href=path;
      }
      return h('figure','',h('figcaption','',caption),value&&p(value),preview);
    }
    return div('pair designPair',side('Approved design',ref,before,kind==='page'?null:'approved.png'),
      side('Current '+kind,current,after,kind==='page'?null:'current.png'));
  }
  const latest=byId.get(data.current);
  const findings=latest?.checks.filter(c=>c.status==='Adjust')||[];
  if(findings.length && Date.parse(latest.at)>=Date.parse(info.startedAt)){
    const box=div('sheet pad stack',heading('Web Style System found a design difference'));
    const report=reportPath(latest);
    const root=report?report.slice(0,report.lastIndexOf('/')+1):null;
    for(const [i,c] of findings.entries()){
      const pair=comparison('page',c.reference,c.current,valueOf(c.expected),valueOf(c.observed),root);
      const name=title(c.page)+' · '+(c.component||c.rule||'Control');
      const reason=p(c.description||c.reason||'Review the rendered control against the approved example.');
      box.append(i===0?div('stack',h('h3','',name),reason,pair):disclosure(name,reason,pair));
    }
    if(root)box.append(fileLink('Review all differences',report));
    content.append(box);
  }
  if(outputs.length){
    const list=div('sheet pad stack',heading('Reports and emails'),
      meta(count(outputs.filter(o=>o.kind==='report').length,'report view')+' · '+
        count(outputs.filter(o=>o.kind==='email').length,'email view')+' · '+
        count(outputs.filter(o=>o.outcome==='Adjust').length,'difference')+' · '+
        outputs.filter(o=>o.outcome==='Unverified').length+' unverified'));
    for(const o of outputs){
      const root=typeof o.id==='string'&&/^[a-f0-9]{64}$/.test(o.id)?'output-reviews/'+o.id+'/':null;
      const name=o.label+' · '+o.component+' · '+o.outcome;
      const items=[meta(o.fictional?'Fictional data · ':'',o.at),p(o.description),
        comparison(o.kind,o.reference,o.current,null,null,root),
        root&&o.path===root+'PAGE-VERIFICATION.md'&&fileLink('Review '+o.kind,o.path)];
      list.append(o.outcome==='Adjust'?div('stack',h('h3','',name),...items):disclosure(name,...items));
    }
    content.append(list);
  }
  content.append(div('sheet designHelp',disclosure('How we counted',
    div('stack',
      p(count(info.recorded,'result')+' received · '+num(info.automatic)+' automatic. Only complete comparisons count toward coverage.'),
      p('Edit coverage counts completed comparisons. The worksheet shows which objects matched on the latest check.'),
      p('Approved styles matched · '+pct(k.compliance)+' of measurements on fully checked edits.'),
      p('Single-page checks · Median '+seconds(k.medianMs)+' · 95th percentile '+seconds(k.p95Ms)),
      meta(count(k.samples,'timed result')+' · Goal under 10 seconds. Excludes estimated times, demos and retries.'),
      Number.isFinite(k.verifiedFixes)?
        p(count(k.verifiedFixes,'verified fix','verified fixes')+' · '+num(k.restored)+' of '+count(k.rollbacks,'rollback')+' confirmed'):
        p('No confirmed automatic correction history.'),
      p('Active means the latest edit has a complete automatic comparison at refresh. It does not grant release approval.')))));
  return [header,content];
}

function duration(s){
  if(!Number.isFinite(s)||s<0)return 'Unknown';
  const ms=Math.round(s*1000);
  const hours=Math.floor(ms/3600000),minutes=Math.floor(ms%3600000/60000);
  return [hours&&hours+' h',minutes&&minutes+' min',ms%60000/1000+' s'].filter(Boolean).join(' ');
}

const reviewPhases=['Define Visual Standards','Audit Application','Implement and Verify',
  'Independent Cross-Validation','Release and Protect'];
const coverageLabels={pages:'Pages',views:'Views',states:'States',objects:'Objects',
  relationships:'Relationships',measurements:'Measurements'};
const ownerText=(value,fallback='Unknown')=>typeof value==='string'&&value.trim()?value:fallback;
const ownerCount=value=>Number.isSafeInteger(value)&&value>=0?value:null;
const ownerList=xs=>Array.isArray(xs)?xs:[];

function ownerMilestones(review){
  const labels={complete:'Complete',waiting:'Waiting','in progress':'In progress',paused:'Paused',
    'on hold':'On hold','needs recheck':'Needs recheck','evidence unavailable':'Evidence unavailable',
    'evidence open':'Evidence unavailable','outcome recorded':'Outcome recorded'};
  return h('section','sheet pad ownerPanel',heading('Review milestones'),
    meta('Tracks decisions and evidence handoffs.'),
    h('ol','ownerPhases',reviewPhases.map((name,i)=>{
      const phase=i+1;
      const step=ownerList(review.milestones).find(row=>row?.phase===phase);
      const status=ownerText(step?.status,'').toLowerCase();
      const label=Object.hasOwn(labels,status)?labels[status]:'Unknown';
      const count=ownerCount(step?.milestones);
      const meter=count!==null&&count<=2?h('progress','',count+' of 2 milestones'):null;
      if(meter){
        meter.max=2;
        meter.value=count;
        meter.setAttribute('aria-label',name+' milestones');
      }
      const current=phase===review.phase;
      const card=h('li',current?'ownerCurrent':'',span('ownerPhaseNumber','Phase '+phase),
        h('h3','',name),meta(label),meter);
      if(current)card.setAttribute('aria-current','step');
      return card;
    })));
}

function measuredCoverage(name,stage){
  const limits=ownerList(stage?.limits).filter(s=>ownerText(s,''));
  const findings=ownerList(stage?.findings).filter(item=>ownerText(item?.label,''));
  return h('section','sheet pad ownerPanel',heading(name),meta(ownerText(stage?.status,'Measurements pending')),
    h('dl','ownerCoverage',Object.entries(coverageLabels).map(([key,label])=>{
      const checked=ownerCount(stage?.coverage?.[key]?.checked);
      const total=ownerCount(stage?.coverage?.[key]?.total);
      let count='Unknown';
      if(checked!==null){
        if(total===null)count=checked+' checked · Total unknown';
        else if(checked<=total)count=total?checked+' of '+total+' checked':'None in scope';
      }
      return div('',h('dt','',label),h('dd','',count));
    })),
    limits.length>0&&div('ownerLimits',h('h3','','Remaining limits'),h('ul','',limits.map(note=>h('li','',note)))),
    findings.length>0&&disclosure('Findings · '+findings.length,
      h('ul','ownerFindings',findings.map(item=>h('li','',b(item.label),item.note&&p(ownerText(item.note,'')))))));
}

function ownerPrompt(prompt){
  const value=ownerText(prompt,'');
  if(!value)return null;
  const field=h('textarea','ownerPrompt');
  field.value=value;
  field.readOnly=true;
  field.id='owner-prompt';
  field.rows=Math.min(6,Math.max(3,Math.ceil(value.length/85)));
  const feedback=meta();
  feedback.setAttribute('role','status');
  const copy=button('button',async()=>{
    try{
      await navigator.clipboard.writeText(value);
      feedback.textContent='Prompt copied.';
    }catch{
      field.focus();
      field.select();
      feedback.textContent='Prompt selected. Use your device’s copy command.';
    }
  },'Copy prompt');
  const label=h('label','','Suggested reply');
  label.htmlFor=field.id;
  return div('ownerPromptArea',label,field,div('row',copy,feedback));
}

function ownerDocuments(links){
  const pairs=[
    [['overviewPdf','Overview PDF','overview.pdf'],['detailPdf','Full report PDF','report.pdf']],
    [['visualPdf','Visual review PDF','visual-review.pdf'],['comparison','Visual comparison','comparison.html']],
  ];
  const documents=pairs.flatMap(pair=>{
    const records=pair.flatMap(([key,label,file])=>{
      const path=links?.[key];
      if(typeof path!=='string')return [];
      const match=/^final-results\/((?:[0-9a-f]{32}){1,2})\/([a-z.-]+)$/.exec(path);
      return match?.[2]===file?[{label,path,folder:match[1]}]:[];
    });
    // The outcome and visual packages have separate identities. Each pair keeps its own folder.
    if(new Set(records.map(item=>item.folder)).size>1)return [];
    return records.map(({label,path})=>fileLink(label,path));
  });
  return documents.length?div('ownerDocuments row',documents):null;
}

// A snapshot describes only the checked scope. It cannot change any release decision.
function quickSample(values,total){
  const names=ownerList(values).filter(name=>ownerText(name,''));
  const more=ownerCount(total)-names.length;
  return names.join(', ')+(names.length&&more>0?' (+'+more+' more)':'');
}

function quickChanges(changes){
  if(!changes)return null;
  const fields=[['nowMatch','Now matching','good'],['new',changes.new===1?'New difference':'New differences','warn'],
    ['still','Still different','warn'],['same','Still matching',''],['unverified','Not compared','muted']];
  if(fields.some(([key])=>ownerCount(changes[key])===null)||
     !(changes.nowMatch||changes.new||changes.still||changes.same))return null;
  return div('quickChanges',b('Since the last check'),
    h('dl','',fields.filter(([key])=>changes[key]).map(([key,name,tone])=>
      div('',h('dt','',name),h('dd',tone,changes[key])))));
}

function quickHeading(items,total){
  const first=items[0];
  if(items.length===1&&!(total>1)&&ownerText(first.rule,'')&&ownerText(first.expected,'')&&ownerText(first.actual,'')){
    return first.rule+' · '+first.actual+' instead of '+first.expected;
  }
  return 'Grouped differences · '+items.length+(total>items.length?' of '+total:'');
}

function quickDifference(item){
  const pages=quickSample(item.pages,item.locationCount);
  const count=ownerCount(item.count);
  const expected=ownerText(item.expected,''),actual=ownerText(item.actual,'');
  return h('li','',item.priority==='High'&&b('High priority · '),b(item.label),item.rule&&span('',' · ',ownerText(item.rule)),
    expected&&actual?p('Approved · ',expected,' / Observed · ',actual):
      p('See the full check for the comparison.'),
    meta(num(count),count===1?' occurrence':' occurrences',pages?' · '+pages:''));
}

function quickDesignView(report){
  if(!report||typeof report!=='object'||Array.isArray(report))return null;
  const files=[];
  function note(value,filename,label){
    if(value!==filename)return;
    const anchor=h('a','link',label,icon('doc',17));
    anchor.href=filename;
    files.push(anchor);
  }
  note(report.checkFile,'QUICK-CHECK.md','Quick checklist');
  note(report.handoffFile,'SESSION-HANDOFF.md','Session handoff');
  const edit=byId.get(data.current);
  const evidence=runAsset(report.evidence,edit?.run,'PAGE-VERIFICATION.md');
  if(evidence&&evidence===edit.links?.Report)files.push(fileLink('Verification report',evidence));
  const pages=quickSample(report.pages,report.pageCount);
  const gaps=quickSample(report.gaps,report.gapCount);
  const recheck=quickSample(report.recheck,report.recheckCount);
  const choices=quickSample(report.protected,report.protectedCount);
  const differences=ownerList(report.differences).filter(item=>ownerText(item?.label,''));
  const labels=new Set();
  const checks=ownerList(report.categories).map(item=>{
    const match=ownerCount(item?.match),adjust=ownerCount(item?.adjust),open=ownerCount(item?.unverified);
    const valid=match!==null&&adjust!==null&&open!==null;
    const status=adjust?'Adjust':valid&&match&&!open&&item.status==='Match'?'Match':'Unverified';
    const counts=valid&&[match&&match+(match===1?' match':' matches'),adjust&&adjust+' to adjust',
      open&&open+' unverified'].filter(Boolean).join(' · ');
    const detail=status==='Unverified'&&!open?'Unverified':counts||status;
    const name=ownerText(item?.label);
    labels.add(name);
    return {status,row:div('',h('dt','',name),h('dd','',badge(typeOf(status),detail)))};
  });
  const complete=labels.size===checks.length&&['Typography','Horizontal spacing','Vertical spacing',
    'Cards and alignment','Buttons and icons','Responsive layouts','Approved exceptions'].every(name=>labels.has(name));
  const clear=Array.isArray(report.differences)&&!report.differences.length&&(report.groupCount===undefined||report.groupCount===0)
    &&!gaps&&!report.gapCount&&!report.paused;
  const outcome=report.outcome==='Adjust'||checks.some(c=>c.status==='Adjust')?'Adjust':
    report.outcome==='Match'&&complete&&clear&&checks.every(c=>c.status==='Match')?'Match':'Unverified';
  const priority=outcome==='Adjust'&&differences[0]?.priority==='High'&&!report.paused;
  const action=ownerText(report.next,'Check the saved review.');
  return h('section','sheet pad ownerPanel quickDesign',
    div('row spread',heading('Quick Design Check'),badge(typeOf(outcome),outcome)),
    meta(ownerText(report.scope,'Scope unverified'),pages?' · '+pages:''),
    !report.paused&&quickChanges(report.changes),
    priority&&p(b('Review first · '),action),
    gaps&&div('quickGap',b('Still to check'),span('',gaps)),
    recheck&&!report.paused&&div('quickGap',b('Earlier differences to recheck'),span('',recheck)),
    checks.length?h('dl','quickChecks',checks.map(c=>c.row)):p('No category checks available.'),
    differences.length>0&&disclosure(quickHeading(differences,ownerCount(report.groupCount)),
      h('ul','ownerFindings',differences.map(quickDifference))),
    choices&&meta(b('Keep as approved · '),choices),
    report.guidedReview===true&&meta('This page check is separate from your saved guided review.'),
    !priority&&p(b('Next step · '),action),
    files.length>0&&div('ownerDocuments row',files));
}

function ownerReviewView(review){
  const phase=reviewPhases[review.phase-1];
  const releases={none:'No release permission recorded',preparation:'Preparation only',delivery:'Delivery authorized'};
  const release=review.release||{};
  const permission=Object.hasOwn(releases,release.permission)?releases[release.permission]:'Permission unverified';
  const eligibility=release.eligible!==true?'Release eligibility on hold':
    release.deliveryEligible===false?'Eligible for local preparation':'Eligible for the release step';
  const scope=ownerText(review.scope,'Approved scope unavailable');
  const captured=typeof review.observedAt==='string'?Date.parse(review.observedAt):NaN;
  const refreshed=Number.isFinite(captured)?new Date(captured).toLocaleString('en-GB',{
    dateStyle:'medium',timeStyle:'short',timeZone:'UTC',
  })+' UTC':null;
  const identity=(label,value)=>div('',h('dt','',label),h('dd','',
    typeof value==='string'&&/^[0-9a-f]{64}$/.test(value)?h('code','',value):'Unknown'));
  const header=div('designBanner',div('wrap resultBanner',div('',
    span('eyebrow',review.fictional||data.fictional?'Fictional data · Private dashboard':'Private dashboard'),
    h('h1','',ownerText(review.app,'Visual review')),
    p(phase?'Phase '+review.phase+' · '+phase:'Review phase unknown'),
    refreshed&&meta('Snapshot · '+refreshed)),
    finalResults&&button('resultAction',()=>go('Final results'),'Final results',icon('right',18))));
  const next=div('sheet pad ownerPanel ownerNext',heading('What happens next'),
    p(ownerText(review.next?.text,'Check the saved review for the next step.')),ownerPrompt(review.next?.prompt));
  const authority=div('sheet pad ownerPanel',heading('Release and permissions'),b(eligibility),
    p(permission),ownerText(release.outcome,'')&&meta(release.outcome));
  const choices=ownerList(review.choices?.details).filter(item=>ownerText(item?.label,''));
  const approved=div('sheet pad ownerPanel',heading('Approved scope'),p(scope),
    div('ownerChoices',span('', 'Retained choices · '+num(ownerCount(review.choices?.retained))),
      span('', 'Approved exceptions · '+num(ownerCount(review.choices?.exceptions)))),
    choices.length>0&&disclosure('Retained choices and approved exceptions',
      h('ul','ownerFindings',choices.map(item=>h('li','',b(item.label),item.note&&p(ownerText(item.note,'')))))),
    ownerDocuments(review.links),disclosure('Candidate and source',
      h('dl','ownerIdentity',identity('Accepted candidate',review.candidate),identity('Source checkpoint',review.source))));
  const times=reviewPhases.map((name,i)=>div('',h('dt','',name),h('dd','',duration(review.timing?.['phase'+(i+1)]))));
  const time=div('sheet pad ownerPanel',heading('Elapsed time'),meta('Includes time waiting for decisions and checks.'),
    h('dl','ownerCoverage',times),b('Total · '+duration(review.timing?.total)));
  const body=div('wrap designBody ownerReview',ownerMilestones(review),div('ownerGrid',next,authority),
    quickDesignView(data.quickDesign),
    div('ownerGrid',measuredCoverage('Implementation checks',review.implementation),
      measuredCoverage('Independent checks',review.independent)),div('ownerGrid',approved,time),
    review.audit&&measuredCoverage('Application audit',review.audit));
  return [header,body];
}

// Final results describe one completed review. Edit-history filters must not change its totals.
function resultsView(report){
  const m=report.metrics||{}, times=report.timing||{}, styles=report.styles||{};
  const text=s=>typeof s==='string'&&s.trim()?s:'Unknown';
  const rows=list=>Array.isArray(list)?list.filter(row=>row&&typeof row==='object'&&!Array.isArray(row)):[];
  const count=v=>Number.isSafeInteger(v)&&v>=0?v:null;
  const percent=v=>Number.isFinite(v)&&v>=0&&v<=100?v:null;
  const value=v=>num(count(v));
  const amount=(v,one)=>countLabel(count(v),one);
  const before=count(m.comparable)?percent(m.complianceBefore):null;
  const after=count(m.comparable)?percent(m.complianceAfter):null;
  const coverage=count(m.discovered)&&count(m.verified)!==null&&m.verified<=m.discovered?percent(m.verificationCoverage):null;
  function date(iso){
    const time=typeof iso==='string'?Date.parse(iso):NaN;
    return Number.isFinite(time)?new Date(time).toLocaleString('en-GB',{dateStyle:'medium',timeStyle:'short',timeZone:'UTC'})+' UTC':'Unknown';
  }
  function documents(){
    const {overviewPdf,detailPdf}=report;
    const valid=url=>typeof url==='string'&&/^final-results\/(?:[a-f0-9]{32}){1,2}\/(overview|report)\.pdf$/.test(url);
    const same=!(valid(overviewPdf)&&valid(detailPdf))||overviewPdf.split('/')[1]===detailPdf.split('/')[1];
    function pdf(label,file,url){
      if(!same||!valid(url)||!url.endsWith('/'+file+'.pdf'))return meta(label+' unavailable');
      const a=h('a','resultAction',icon('doc',18),label);
      a.href=url;
      return a;
    }
    return div('resultActions',pdf('Overview PDF','overview',overviewPdf),pdf('Full report PDF','report',detailPdf));
  }
  function bar(n,max,cls=''){
    if(!Number.isFinite(n)||n<0||n>max||!Number.isFinite(max)||max<=0)return null;
    const meter=h('progress',cls);
    meter.max=max;
    meter.value=n;
    meter.setAttribute('aria-hidden','true');
    return meter;
  }
  const unit=(name,label,meter)=>span('resultMeasure',span('row spread',span('',name),b(label)),meter);
  const facts=(source,fields)=>h('dl','resultFacts',Object.entries(fields).map(([key,label])=>
    div('',h('dt','',label),h('dd','',value(source[key])))));
  const panel=(name,...body)=>h('section','sheet pad resultPanel',heading(name),...body);
  const notes=list=>Array.isArray(list)?list.filter(s=>typeof s==='string'&&s.trim()).map(s=>p(s)):[];
  const gaps=notes(report.limitations),next=notes(report.nextSteps);
  const header=div('designBanner',div('wrap resultBanner',
    div('',span('eyebrow',report.fictional||data.fictional?'Fictional data · ':'',text(report.app)),
      h('h1','','Final results'),p(text(report.delivery)),meta('Review completed · '+date(report.completed))),
    div('resultTools',button('resultAction back',()=>go('Overview'),icon('left',18),'Back to dashboard'),documents())));
  const totals=div('sheet stats',
    stat('browser','Pages',value(m.pages),'',count(m.views)===null?'Other views · Unknown':amount(m.views,'other view')),
    stat('doc','Objects updated',value(m.updated),'',count(m.verifiedUpdates)===null?'Verified updates · Unknown':amount(m.verifiedUpdates,'update')+' verified'),
    stat('pass','Findings resolved',value(m.resolved),'','Remaining · '+value(m.remaining)),
    stat('flask','Verification coverage',pct(coverage),'',count(m.discovered)===0?'No objects recorded':
      count(m.verified)===null?'Verified count unknown':count(m.discovered)===null?amount(m.verified,'object')+' verified':
        value(m.verified)+' of '+amount(m.discovered,'object')+' verified'));
  const alerts=div('resultAlerts',
    (report.limited!==false||gaps.length>0)&&div('notice',
      b(report.limited||gaps.length?'Limited review':'Coverage unknown'),gaps.length?gaps:p('Check the missing evidence before relying on these totals.')),
    next.length>0&&div('resultNext',b('What to do next'),next));
  const matching=panel('Match with approved styles',
    meta('Only objects assessed both times · '+amount(m.comparable,'object')),
    unit('Before changes',pct(before),bar(before,100,'before')),
    unit('After changes',pct(after),bar(after,100)),
    disclosure('How we counted',p('Verification coverage includes unchanged objects. A match means the object followed the approved styles. Unknown means there was no reliable measurement.')));
  const severities=rows(report.severity);
  const findings=panel('Findings by severity',
    meta('Total across all levels · '+amount(m.findings,'finding')),
    severities.length?severities.map(row=>unit(text(row.name),
      row.findings===0?'No findings':value(row.remaining)+' of '+value(row.findings)+' remaining',
      bar(count(row.remaining),count(row.findings),'open'))):p('Breakdown unknown.'));
  const categories=rows(report.categories);
  const fields={discovered:'Found',inspected:'Inspected',updated:'Updated',verified:'Verified',findings:'Findings'};
  function breakdown(){
    const chart=panel('Objects by type');
    if(!categories.length){chart.append(p('No category measurements available.'));return chart;}
    const select=h('select','');
    for(const [key,label] of Object.entries(fields))select.add(new Option(label,key));
    select.value='updated';
    const list=div('resultCategories');
    function compare(){
      const key=select.value;
      const max=categories.reduce((n,row)=>Math.max(n,count(row[key])||0),0);
      const bars=categories.map(row=>h('details','',h('summary','',span('',text(row.name)),
        bar(count(row[key]),max),b(value(row[key]))),facts(row,fields)));
      list.replaceChildren(...bars);
    }
    select.onchange=compare;
    compare();
    chart.append(h('label','inline','Compare',select),meta('Bars compare counts across types. Expand a row for all measurements.'),list);
    return chart;
  }
  const surfaces=rows(report.surfaces);
  const scope=panel('Review scope',meta('Counts from the initial review, before changes.'),
    facts(m,{discovered:'Objects found',inspected:'Objects inspected',compliant:'Already matched',requiresCorrection:'Needed changes',
      inaccessible:'Blocked by access',unverified:'Unverified',exceptions:'Approved exceptions',sharedComponents:'Shared components'}),
    surfaces.length>0&&h('table','resultSurfaces',
      h('caption','','Pages, views and outputs'),
      h('thead','',h('tr','',h('th','','Type'),h('th','','Found'),h('th','','Updated'))),
      h('tbody','',surfaces.map(row=>h('tr','',h('td','',text(row.name)),h('td','',value(row.discovered)),h('td','',value(row.updated)))))),
    disclosure('Changes by area',facts(m,{pagesAffected:'Pages affected',componentsUpdated:'Shared components updated',sharedStyleUpdates:'Objects updated by shared styles',
      outputsUpdated:'Other outputs updated',accessibility:'Objects verified for accessibility improvements',responsive:'Objects verified for screen size improvements'})));
  const phases=report.workflowVersion===12?(Array.isArray(report.phaseLabels)?report.phaseLabels.map(text):[]):
    ['Define styles','Review the app','Make changes','Protection and delivery'];
  const phaseTimes=phases.map((_,i)=>times['phase'+(i+1)]);
  const longest=Math.max(...phaseTimes.map(s=>Number.isFinite(s)?s:0));
  const timing=panel('Elapsed time',meta('Includes time waiting for decisions and checks.'),
    phases.map((name,i)=>unit(i+1+' · '+name,duration(phaseTimes[i]),bar(phaseTimes[i],longest))),
    unit('Review and implementation',duration(times.reviewAndImplementation)),unit('Total time',duration(times.total)));
  const css=panel('Style sheets',meta('A shared style can change many objects at once.'),
    unit('Files · before → after',value(styles.sheetsBefore)+' → '+value(styles.sheetsAfter)),
    unit('Rules · before → after',value(styles.rulesBefore)+' → '+value(styles.rulesAfter)),
    facts(styles,{added:'Rules added',modified:'Modified',consolidated:'Consolidated',removed:'Removed',duplicates:'Original duplicates',conflicts:'Original conflicts'}));
  const tests=rows(report.tests);
  const checks=panel('Tests and evidence',tests.length?tests.map(row=>unit(text(row.name),value(row.count))):p('Test totals unknown.'),
    unit('Visual comparisons',value(report.visuals)),p(b('Future checks · '),text(report.protection)),p(b('Dashboard · '),text(report.dashboard)));
  const history=rows(report.history);
  const timeline=panel('Review history',history.length?[
    meta('Each review can cover different objects. Expand a date for the counts behind that review.'),
    [...history,{...m,complianceAfter:after,completed:report.completed}].map((row,i)=>disclosure(
      unit((i===history.length?'This review · ':'')+date(row.completed),percent(row.complianceAfter)===null?'Match unknown':pct(row.complianceAfter)+' match',
        bar(percent(row.complianceAfter),100,i===history.length?'':'before')),
      facts(row,{updated:'Objects updated',remaining:'Findings remaining'})))]:p('No earlier results available.'));
  return [header,div('wrap designBody finalResults',totals,alerts,
    div('resultGrid',matching,findings,breakdown(),scope,timing,css,checks,timeline))];
}

function paint(focus){
  nav();
  const {current,previous}=selectPeriod(data.rows,state);
  const sub=state.page==='Edit';
  const active=state.page;
  const body=div('wrap content');
  const m=metrics(current);
  const intro=div('demoStrip',div('wrap',toolbar(sub?(demo?'Demo edits':'Edit history'):active),scope()));
  const notices=data.warnings.map(w=>div('notice',w));
  if(sub){
    intro.firstChild.firstChild.prepend(link(state.back||'Overview',()=>go(state.back||'Overview'),'left','desk'),span('sep desk'));
    intro.firstChild.append(...[strip(current,state.id)].flat(Infinity).filter(Boolean));
    view.replaceChildren(intro,editView(byId.get(state.id),current));
  }else if(active==='Final results'){
    view.replaceChildren(...resultsView(finalResults));
  }else if(active==='Style Health'){
    view.replaceChildren(styleHealthView(data.styleHealth));
  }else if(active==='Cross-platform'){
    view.replaceChildren(platformView(data.platforms));
  }else if(active==='Usability'){
    view.replaceChildren(usabilityView(data.usability));
  }else if(active==='List controls'){
    view.replaceChildren(...listView(data.listControls));
  }else if(active==='Corrections'){
    view.replaceChildren(...correctionView(corrections));
  }else if(active==='Overview'){
    const note=m.eligible+' eligible edits · Manual baseline excluded';
    if(!ownerReview&&!data.phase4&&data.quickDesign){
      const quick=quickDesignView(data.quickDesign);
      if(quick)body.append(quick);
    }
    body.append(toolbar('Edit history',note));
    body.append(...scope().filter(Boolean),...notices,stats(m),...[strip(current,data.latest)].flat(Infinity).filter(Boolean),
      div('low',inventory(),attention()),div('meta statusbar row','Source · Edit journal, validated receipts and browser evidence',link('Metric definitions',()=>go('Trends')),link('Browse findings',()=>go('Findings'))));
    if(data.buttons){
      const k=data.buttons;
      const ratio=(n,total)=>total?n+' / '+total+' ('+Math.round(n*100/total)+'%)':'Unknown';
      body.append(div('sheet pad',heading('Button quality · all fresh checks'),
        p('Alignment compliance · '+ratio(k.aligned,k.measured)+' · Padding compliance · '+ratio(k.padded,k.measured)),
        p('Clipping · '+(k.measured?k.clipped:'Unknown')+' · Avoidable wraps · '+(k.measured?k.wrapped:'Unknown')+
          ' · Unverified · '+k.unknown),
        p('Verified automatic repairs / attempts · '+ratio(k.verified,k.attempts))));
    }
    if(data.requiredFields!==undefined)body.append(requiredFieldsView(data.requiredFields));
    if(ownerReview){
      const panels=ownerReviewView(ownerReview);
      if(data.phase4){
        const [,review]=designOverview(data.phase4);
        const technical=data.phase4.configured?[...(governance?governanceView(governance):hero()),body]:[];
        panels.push(div('wrap designDiagnostics ownerDiagnostics',disclosure('Project protection and verification history',
          review,...technical)));
      }
      view.replaceChildren(...panels);
    }else if(data.phase4){
      const history=data.phase4.configured?[...(governance?governanceView(governance):hero()),body]:[];
      const panels=designOverview(data.phase4);
      if(history.length){
        const diagnostics=disclosure('Edit history and technical details',...history);
        diagnostics.open=!!state.expandedHistory;
        diagnostics.ontoggle=()=>{state.expandedHistory=diagnostics.open};
        panels.push(div('wrap designDiagnostics',diagnostics));
      }
      view.replaceChildren(...panels);
    }else if(governance){
      body.append(disclosure('Latest verification details',...hero()));
      view.replaceChildren(...governanceView(governance),body);
    }else view.replaceChildren(...hero(),body);
  }else{
    const content={Pages:reviewPages,Issues:issueList,Trends:()=>trends(current,previous),
      Performance:()=>performanceView(current),
      Recovery:()=>div('stack',p('Check the project preference, trusted commands and matching installation with doctor. Restore the local build and dedicated browser driver.'),
      p('After restoring access, check the current revision. Rebuild the dashboard if publishing failed. Keep the old receipt and approval records intact.'),
      link('Back to overview',()=>go('Overview')))};
    body.append(...notices);
    if(active==='Issues'||active==='Pages')body.append(meta(active==='Issues'?'Issue history · All recorded edits. Your time and producer filters are retained for Trends.':'Current plan · All contexts. History filters apply to the edit list.'));
    if(content[active])body.append(content[active]());
    view.replaceChildren(intro,body);
  }
  details.hidden=active!=='Findings';
  if(!details.hidden){
    const selection=new Set(current.map(e=>e.id));
    if(state.window==='all'&&!state.from&&!state.to&&!state.trigger)
      for(const r of data.rows) selection.add(r.id);
    const single=byId.get(state.single);
    const outside=single && !selection.has(single.id);
    if(single) selection.add(single.id);
    for(const el of details.querySelectorAll('article'))el.dataset.outside=selection.has(el.dataset.id)?'no':'yes';
    filter();
    document.getElementById('findingsScope').replaceChildren(meta(outside?'Selected record outside the current window. ':'Choose All history to include baselines and unchanged reviews. ',
      single?link('Return to '+editLabel(single),()=>go('Edit',single.id)):link('Reset selection',reset)));
  }
  const footer=div('wrap credits',(data.fictional&&!finalResults?'Fieldnotes · Fictional data · ':'')+'Read-only snapshot. Reload this file after the next check. '+data.updated);
  view.append(footer);
  if(focus) [...view.querySelectorAll('[aria-label],[data-focus]')].find(el=>el.getAttribute('aria-label')===focus||el.dataset.focus===focus)?.focus();
}
paint();

function correctionFigure(label,url,note,caution=false){
  let tile='Image unavailable';
  if(/^(?:runs|exports)\/[a-f0-9]{32}\/[\w-]+\.(?:png|jpe?g|webp)$/i.test(url)){
    const img=h('img','');
    img.src=url;
    img.alt=label+' · '+note;
    img.loading='lazy';
    tile=h('a','',img);
    tile.href=url;
  }
  return h('figure','',h('figcaption','',label),div('corrTile',tile),h('em',caution?'warn':'',note));
}

function correctionProof(v,event){
  const ctx=v.context||{};
  const info=[v.rule,title(ctx.state||'unknown'),ctx.viewport&&ctx.viewport.width+' × '+ctx.viewport.height,
    ctx.scroll&&'Scroll '+ctx.scroll.y,ctx.theme&&title(ctx.theme)+' theme'].filter(Boolean);
  const different=Object.keys(v.expected||{}).filter(k=>v.observed?.[k]!==v.expected[k]);
  const describe=values=>different.length===1?valueOf({value:values?.[different[0]]}):valueOf(values);
  const px=/^\d+(?:\.\d+)?px$/;
  const key=different[0],from=v.observed?.[key],to=v.expected?.[key];
  const delta=key==='font-size'&&px.test(from)&&px.test(to)?parseFloat(to)-parseFloat(from):0;
  const change=delta?' · '+Number(Math.abs(delta).toFixed(3))+' px too '+(delta>0?'small':'large'):'';
  const exact=v.matched&&Object.keys(v.expected||{}).every(k=>v.expected[k]===v.actual?.[k]);
  const label=event.status==='verified'&&!event.evidenceGap?'Corrected render':event.attempted?'Attempted render':'Recheck';
  const original=correctionFigure('01　Original defect',v.original,describe(v.observed)+' · '+(v.status||'Unknown')+change,true);
  if(v.highlight&&/^(?:runs|exports)\/[a-f0-9]{32}\/[\w-]+\.png$/i.test(v.highlight)){
    const preview=h('img','');
    preview.src=v.highlight;
    preview.alt='';
    preview.loading='lazy';
    const highlight=h('a','link',preview,'Highlighted differences',icon('external',16));
    highlight.href=v.highlight;
    original.append(highlight);
  }
  return [p(span('muted',info.join(' · '))),
    div('corrProof',
      original,
      correctionFigure('02　Approved reference',v.reference,describe(v.expected)+' · Approved for this state'),
      correctionFigure('03　'+label,v.corrected,describe(v.actual)+' · '+(v.result||'No recheck')+(exact?' · No difference':''),!v.matched))];
}

function correctionRecord(event){
  const links=[];
  for(const [key,label] of [['original','Original'],['corrected','Recheck'],['restored','Restored']]){
    const id=event[key];
    if(/^[a-f0-9]{32}$/.test(id)&&event.evidence?.includes(id))
      links.push(fileLink(label+' ledger','runs/'+id+'/page-verification.json'));
  }
  return [p(event.at,' · ',event.rule,' · ',event.file||'Unmapped source',' · ',event.status),
    p(event.affected.join(', '),' · ',event.reason),
    event.changes.map(c=>h('pre','',c.property+'\n− '+c.from+'\n+ '+c.to)),
    p('Detection ',seconds(event.detectionMs),' · Patch ',seconds(event.patchMs),' · Recheck ',seconds(event.recheckMs)),
    div('row',links)];
}

function correctionView(c){
  const m=c.metrics, e=c.latest, v=e?.views[0];
  const known=c.schema==='corrections/6'&&c.status==='Current'&&m;
  const mode=({verify:'Verify only',preview:'Preview',automatic:'Automatic'})[c.mode]||'Unknown';
  const row=byId.get(data.current);
  const current=known&&row&&row.id===e?.edit&&row.run===e.corrected&&row.source===data.revision&&
    data.freshness==='Current at refresh'&&governance?.status==='Current'&&governance.revision===data.revision;
  const verified=current&&e?.credited;
  const historical=e?.credited&&!current;
  const label=e?.evidenceGap?'Evidence incomplete':historical?'Historical correction':verified?'Verified in scope':e?.status||'No correction recorded';
  const pageNames=e?.affected.length>3?countLabel(e.affected.length,'affected view'):e?list(e.affected):'';
  const shared=verified&&e.affected.length>1;
  const change=e?.changes[0];
  const component=v?.component?.startsWith('#')?v.rule:v?.component;
  const headline=verified?component+(change?' '+change.property.replaceAll('-',' ')+' restored to '+valueOf({to:change.to}):' restored'):known?label:'Corrections unknown';
  const gaps=[...(governance?.gaps||[]),...(data.gaps||[])];
  const hero=div('corrHead',div('wrap',span('eyebrow',data.fictional?'Fictional data':'Local evidence','　/　',mode),
    h('h1','',headline),[shared&&'One shared edit',pageNames,gaps[0],c.nextAction].filter(Boolean).join(' · ')));
  if(!known)return [hero,div('wrap notice','Unknown · Check the policy, source and journal before relying on this snapshot.')];
  const stat=(name,value)=>div('',name,h('strong','',value));
  const latest=e?.views||[];
  const stats=div('corrStats',
    stat('Verified corrections',m.eligible?m.verified+' of '+m.eligible+' · '+pct(m.rate):'Unknown'),
    stat(historical?'Historical recheck':'Latest recheck',latest.some(w=>w.result)?latest.filter(w=>w.matched).length+' of '+latest.length+' match':'Unknown'),
    stat('Rollbacks',m.attempted?m.rollbacks+' of '+m.attempted:num(m.rollbacks)),
    stat('Owner decisions',countLabel(governance?.metrics?.pending,'pending','pending')));
  const proof=e&&h('article','',
    div('row spread',heading('Latest correction · '+(component||e.rule)),span('eyebrow',label)),
    v&&correctionProof(v,e),
    div('corrNote',b(shared?'One shared edit':e.rule),' · ',historical?'Earlier evidence only. Check the latest source and governance before relying on this result.':e.reason),
    disclosure('Inspect patch, measurements and recovery',correctionRecord(e),
      p('Recovery requires a matching source hash. Preserve intervening edits.'),
      latest.map((w,i)=>disclosure(w.page+' · '+w.rule,
        i>0&&correctionProof(w,e),h('pre','',JSON.stringify({expected:w.expected,original:w.observed,recheck:w.actual},null,2))))));
  const scope=div('corrLower',
    h('article','',span('eyebrow','Write permission　 /　 ',data.fictional?'Fictional project':'Local project'),
      h('h3','',c.mode==='automatic'?[...c.files,...c.rules].join(' · '):'No source writes'),
      p('The dashboard cannot change source files. Owner acceptance is separate.'),
      e&&disclosure('Affected views',p(e.affected.join(' · ')))),
    h('article','',span('eyebrow warn','Next action　 /　 Developer'),
      h('h3','',gaps[0]||e?.evidenceGap&&'Rebuild missing evidence'||c.nextAction||'Review the evidence'),
      p(gaps.slice(1).join(' · ')||'Keep uncovered states unverified.')));
  const t=m.typography;
  const history=h('article','',span('eyebrow','Branch history　 /　 ',countLabel(c.events.length,'cause')),
    c.excluded>0&&p(c.excluded+' from other branches excluded.'),
    h('h3','',num(m.eligible)+' eligible · '+num(m.attempted)+' attempted · '+num(m.verified)+' verified · '+num(m.failed)+' failed'),
    Object.entries(m.skipped).map(([reason,n])=>p(n+' skipped · '+reason)),
    p('Rejected patches ',num(m.rejected),' · Duplicate repairs ',num(m.duplicateRepairs),' · Interruptions ',num(m.interruptions),' · Evidence gaps ',num(m.evidenceGaps)),
    disclosure('Typography by field and state',p(ratio(t.match,t.required,'match'),' · Recurrences ',num(t.recurrences)),
      (t.fields||[]).map(f=>p([f.page,f.component,f.rule,f.property,f.state,f.match?'Match':'Not confirmed'].join(' · ')))),
    disclosure('Evidence limits and metric definitions',
      p('The correction journal counts one cause per edit. Verified corrections require compatible measurements in every affected view. Divide these by all eligible automatic causes, including rejected attempts. Target 90%.'),
      p('A rollback counts against attempts. Previews cannot earn repair credit. Typography counts each equivalent rule, property, state and view once per edit in this history. A recurrence follows an earlier confirmed repair.'),
      p('Unauthorized writes ',num(m.unauthorizedWrites),' · False passes ',num(m.falsePasses),' · New regressions ',num(m.newRegressions),' · Owner requests avoided ',num(m.ownerRequestsAvoided)),
      p('Agents ',num(m.agents),' · Lookup ',seconds(m.lookupMs),' · End to end ',seconds(m.endToEndMs)),
      link('Receipt delivery and misses',()=>go('Trends')),link('Timings, token usage and cost',()=>go('Performance'))),
    disclosure('Correction history',c.events.slice().reverse().map(item=>div('corrRecord',correctionRecord(item)))));
  return [hero,div('wrap corrBody',stats,proof,scope,history)];
}

function listView(snapshot){
  const hero=div('listHero',div('wrap',span('eyebrow','Web Style System　 /　 V6'),
    h('h1','','List controls'),p(data.fictional?'Fictional data':'Local evidence',' · Branch history · ',snapshot.status)));
  if(snapshot.schema!=='list-controls/6'||!snapshot.metrics)
    return [hero,div('wrap notice','Unknown · Check list evidence and refresh the dashboard.')];
  const names={pagination:'Pagination',size:'Page size',search:'Search',filter:'Filters',sort:'Sorting'};
  const headers=['Control','Checked / required','Mismatches','Verified fixes','Recurring','Behavior failures','Unknown','Variants'];
  const labels=['','Views','Mismatches','Verified fixes','Recurring','Behavior fails','Unknown','Variants'];
  const rows=[],sections=[];
  const history=data.rows.filter(r=>!r.reused&&r.listControls?.length).reverse();
  const events=new Map((corrections?.events||[]).map(e=>[e.id,e]));
  for(const [kind,label] of Object.entries(names)){
    const m=snapshot.metrics[kind];
    if(!m)continue;
    const a=h('a','',label);
    a.href='#list-'+kind;
    const values=[a,m.required?m.checked+' / '+m.required:'No required views',m.mismatches,num(m.verified),
      num(m.recurring),m.behaviorFailures,m.unknown,m.variants];
    rows.push(h('tr','',values.map((value,i)=>{
      const td=h('td','',value&&[2,4,5,6].includes(i)?h('strong','',value):value);
      td.setAttribute('data-label',labels[i]);
      return td;
    })));
    const name=heading(label+' · Evidence');
    name.id='list-'+kind;
    name.setAttribute('tabindex','-1');
    const records=[];
    for(const row of history){
      const groups=row.listControls.filter(v=>v.type===kind);
      if(!groups.length)continue;
      const views=groups.map(v=>{
        const c=row.checks.find(c=>c.rule===v.rule&&c.page===v.page);
        const ctx=c?.context||{}, vp=ctx.viewport;
        const info=[v.component,v.variant,ctx.state,vp&&vp.width+' × '+vp.height].filter(Boolean);
        const roles=v.roles.map(r=>p(b(title(r.role)),' · ',r.status==='Absent'?'Optional · Absent':
          'Style '+r.status+' · Behavior '+r.behavior,
          r.differences?.length?' · '+r.differences.join(', '):null,
          r.failures?.length?' · Failed '+r.failures.join(', '):null));
        return h('section',v.verified?.length?'listFixed':'',h('h3','',title(v.page),' · ',v.rule),
          p(info.join(' · ')),v.discoveryGap&&b('Confirm control coverage and approval'),
          v.recurring&&b('Recurring defect'),roles,
          correctionFigure('Rendered evidence',c?.current,v.page+' · '+info.join(' · ')),
          !v.discoveryGap&&c?.reference&&disclosure('Reference',correctionFigure('Approved reference',c.reference,v.page)),
          (v.attempted||[]).map(id=>{
            const event=events.get(id);
            if(event)return disclosure(v.verified.includes(id)?'Verified fix':'Repair attempt',correctionRecord(event),
              event.views.filter(w=>w.page===v.page).map(w=>correctionProof(w,event)));
          }));
      });
      const ledger=/^[a-f0-9]{32}$/.test(row.run)&&fileLink('Evidence ledger','runs/'+row.run+'/page-verification.json');
      const body=[div('row',row.at,ledger),div('listPair',views)];
      records.push(records.length?disclosure(row.at+' · '+groups.map(v=>v.page).join(', '),body):body);
    }
    sections.push(name,p(num(m.attempts),' views with repair attempts · ',num(m.verified),' verified views across ',
      countLabel(m.verifiedCauses,'cause'),' · ',num(m.absent),' optional views absent'),records);
  }
  const table=h('table','',h('thead','',h('tr','',headers.map(n=>h('th','',n)))),h('tbody','',rows));
  table.setAttribute('aria-label','Control coverage');
  const note=snapshot.status==='Incomplete'?'Incomplete coverage · Review unverified views and evidence gaps.':
    'Recorded views only · A verified fix does not establish owner acceptance.';
  const compare=h('a','','Compare views ↓');
  compare.href='#list-'+Object.keys(names).find(key=>snapshot.metrics[key]);
  return [hero,div('wrap corrBody listBody',heading('Control coverage'),
    h('article','coverage',table,div('listNote',note,'　',compare)),
    snapshot.gaps.length&&p(snapshot.gaps.length,' edits with missing evidence. Totals cover readable receipts only.')||null,
    disclosure('Counting rules and time window',
      p(snapshot.start,' – ',snapshot.end,' · All recorded branch receipts, including baselines. Reused reviews and edit filters are excluded.'),
      p('One view per control type, list rule, page and receipt. Optional absent roles are excluded. Checked views require both presentation and behavior results. Missing required roles may have both a mismatch and unknown behavior.'),
      p('Style mismatches and behavior failures count separately on the primary receipt. Verified fixes count affected views with a credited correction and matching final receipt. Recurring defects return after a prior mismatch cleared in the same role and context. Variants count views with a separate approved layout.')),
    sections)];
}

// These are read-only projections. Only the review engine may count, resolve or approve a finding.
function usabilityView(report){
  const root=div('wrap usReview');
  if(report?.schema!=='usability/1'||!report.period||!report.metrics||!Array.isArray(report.findings)){
    root.append(h('h1','','Usability review'),p('Unverified · Rebuild the local report before reviewing recommendations.'));
    return root;
  }
  const {findings,metrics,period}=report;
  const open=findings.filter(f=>f.outcome!=='Resolved');
  const contexts=f=>f.views.length?f.views:[f];
  const views=rows=>new Set(rows.flatMap(f=>f.views).map(v=>v.id)).size;
  const pending=open.filter(f=>f.decision==='Pending'&&!f.historical&&f.revision===report.revision);
  const revision=span('meta','Revision '+report.revision.slice(0,12));
  revision.title=report.revision;
  const card=(name,value,note)=>div('sheet',b(name),div('big',value??'Unknown'),meta(note));
  const header=div('usHead',div('row spread',span('eyebrow',report.fixture?'Fictional project':'Project evidence'),meta(period.end)),
    h('h1','','Usability review'),div('row',p(report.scope),revision));
  const stats=div('usCards',
    card('Review coverage',metrics.K01?.value,metrics.K01?.unit||'Unknown'),
    card('Recommendations',open.length,countLabel(views(open),'affected view')),
    card('Owner decisions',pending.length,'Awaiting you'),
    card('Task blockers',open.filter(f=>f.priority==='blocker').length,'Open findings'));
  const reports=div('row',b('Reports'),fileLink('JSON','usability/report.json'),fileLink('Markdown','usability/report.md'),
    report.pdf===true&&fileLink('PDF','usability/report.pdf'));
  const row=(name,value)=>div('row spread usFact',name,b(value??'Unknown'));
  const quality=div('sheet pad',heading('Review quality'),['K02','K03','K04','K05'].map(key=>{
    const m=metrics[key];
    return row(m?.name||key,m?.value);
  }));
  const history=div('sheet pad',heading('Finding history'),['New','Recurring','Unresolved','Resolved'].map(status=>
    row(status,findings.filter(f=>f.outcome===status).length)));
  const gaps=report.gaps.length?div('usGaps',b('Unverified · ',countLabel(report.gaps.length,'evidence gap')),report.gaps.map(g=>p(g))):null;

  const results=div('usResults');
  const count=span('meta');
  count.setAttribute('role','status');
  const fields=['page','task','component','priority','outcome','decision'];
  const controls={};
  const filters=disclosure('Filter results',div('usFilters',fields.map(field=>{
    const select=controls[field]=h('select','');
    const options=new Set(findings.flatMap(f=>contexts(f).map(v=>v[field]??f[field])));
    select.add(new Option('All',''));
    for(const value of [...options].sort())select.add(new Option(value,value));
    select.onchange=()=>render(true);
    return h('label','',field==='decision'?'Decision status':title(field),select);
  }),button('button',()=>{
    for(const select of Object.values(controls))select.value='';
    render(true);
  },'Clear filters')));
  const more=button('link',()=>{render(true);results.focus()},'View all '+findings.length,icon('arrow',16));
  const summary=div('usSummary',stats,heading('Most useful improvements'),
    div('usOptions',filters,more,count),results,gaps,
    div('usPair',quality,history),usabilityMeasures(report),reports,
    meta('Advisory only · Decisions do not grant implementation or release permission.'));
  root.append(header,summary);
  function render(all){
    const filtered=findings.filter(f=>contexts(f).some(v=>fields.every(k=>!controls[k].value||controls[k].value===(v[k]??f[k]))));
    const ranks=['blocker','high','medium','low'];
    const rows=all?filtered:pending;
    rows.sort((a,b)=>ranks.indexOf(a.priority)-ranks.indexOf(b.priority));
    const shown=all?rows:rows.slice(0,3);
    count.replaceChildren(shown.length+' of '+findings.length+' findings');
    const cards=shown.map((f,i)=>{
      const review=link('Review evidence',()=>{
        const back=link('Back to results',()=>{root.replaceChildren(header,summary);review.focus()},'left');
        root.replaceChildren(header,back,usabilityFinding(f,report));
        window.scrollTo(0,0);
        back.focus({preventScroll:true});
      });
      review.setAttribute('aria-label','Review evidence for '+f.id);
      const priority=f.priority==='blocker'?'bad':f.priority==='high'?'warn':'good';
      return h('article','usItem',div('usRank '+priority,pad(i+1)),div('',div('meta',b(title(f.priority)),' · ',f.id,' · ',f.decision,' · ',f.outcome),
        h('h3','',f.recommendation),p(f.impact)),meta(countLabel(views([f]),'affected view')),review);
    });
    const empty=all?'No findings match these filters.':'No pending recommendations.';
    more.hidden=all||findings.length<=shown.length;
    results.tabIndex=-1;
    results.replaceChildren(div('sheet',cards.length?cards:div('pad',empty)));
  }
  render(false);
  return root;
}

function usabilityMeasures(report){
  const period=p=>p?p.start+' – '+p.end+' · '+countLabel(p.samples,'sample'):'No comparable period';
  const measure=m=>div('',b(m?.value??'Unknown'),m&&span('muted',' ',m.unit),m&&p(m.detail),m&&meta('Source · ',m.source));
  return disclosure('Compare periods · All 10 measures',
    p('Full review totals. Filters change only the list of findings.'),
    div('usPair',...[report,report.prior].map((r,i)=>div('',b(i?'Prior':'Current'),p(period(r?.period))))),
    Array.from({length:10},(_,i)=>{
      const key='K'+pad(i+1);
      return div('usMeasure',h('h3','',key,' · ',report.metrics[key]?.name??'Unknown'),
        div('usPair',measure(report.metrics[key]),measure(report.prior?.metrics[key])));
    }));
}

function usabilityFinding(f,report){
  const figure=(label,path)=>{
    if(typeof path!=='string'||!/^usability\/[a-f0-9]{64}\.png$/.test(path))return div('',b(label),meta('Unverified · Capture unavailable'));
    const img=h('img','');
    img.alt=label+' for '+f.id;
    const box=div('',fileLink(label,path),img);
    img.onerror=()=>box.replaceChildren(b(label),meta('Unverified · Capture could not load'));
    img.src=path;
    return box;
  };
  const historical=f.historical||f.revision!==report.revision;
  const evidence=v=>div('usEvidence',p(v.page,' · ',v.task,' · ',v.component,' · ',v.role,' · ',v.state,' · ',v.viewport),
    disclosure('Measurements',Object.entries(v.measurement||f.measurement).map(([k,value])=>div('row spread',k,b(JSON.stringify(value))))),
    v.comparison&&p('Before → proposed · ',Object.entries(v.comparison).map(([k,values])=>k+' '+values.join(' → ')).join(' · ')),
    div('usPair',figure('Approved reference',v.reference),figure(historical?'Historical render':'Current render',v.evidence)),
    v.proposed?div('usProposed',figure('Proposed',v.proposed)):meta('Proposed · No preview captured'));
  const fact=(name,value)=>div('usFact',b(name),p(value||'Unknown'));
  return h('article','sheet pad',meta(f.id,' · ',title(f.priority),' · ',f.outcome,' · Style ',f.style),
    heading(f.task),p(f.component,' · ',f.page,' · ',f.role,' · ',f.state,' · ',f.viewport),
    historical&&div('usGaps','Historical evidence · Revision ',f.revision),
    fact('Observation',f.observation),
    fact('Comparison source',f.rule||'No applicable standard'),fact('User impact',f.impact),
    f.views.length?f.views.map(evidence):p('Unverified · No affected views captured'),
    fact('Proposal',f.recommendation),fact('Confidence',f.confidence),fact('Assessment',f.assessment),
    fact('Preserve',f.protect.join(' · ')),fact('Tradeoff',f.tradeoff),fact('Verify',f.verify),
    fact('Decision · '+f.decision,report.scope),f.scope&&disclosure('Decision scope ID',p(f.scope)),
    f.ownerResponse&&fact('Owner response',f.ownerResponse),f.expiry&&fact('Expiry',f.expiry),
    f.nextAction&&fact('Next allowed action',f.nextAction),
    !historical&&f.decision==='Pending'&&f.outcome!=='Resolved'&&div('usDecision',b('David’s decision for ',f.id),
      p('Reply in Codex with this ID and one choice.'),
      p('Approve proposal · Revise · Keep current design · Defer'),
      meta('Approval records a design decision only. Implementation needs separate permission.')));
}

function platformView(report){
  const root=div('wrap usReview platforms');
  const header=h('h1','','Cross-platform consistency');
  if(report?.schema!=='platform-summary/1'||!Array.isArray(report.rows)||
     !Array.isArray(report.metrics)||!Array.isArray(report.findings)){
    root.append(div('usHead',header),div('usGaps','Unverified · Rebuild the cross-platform report from current evidence.'));
    return root;
  }
  const names={web:'Web',ios:'iOS',android:'Android'};
  const keys=Object.keys(names);
  const {rows,findings}=report;
  const status=value=>['Match','Adjust','Excluded','Planned','Missing'].includes(value)?value:'Unverified';
  const mark=value=>{
    const word=status(value);
    return word==='Adjust'?span('iconlabel bad',icon('adjust',18),word):badge(typeOf(word),word);
  };
  const measure=id=>report.metrics.find(m=>m.id===id);
  const value=m=>{
    if(!Number.isFinite(m?.value))return 'Unknown';
    if(m.unit==='%')return m.denominator>0?pct(m.value):'Unknown';
    return m.value+(m.unit&&m.unit!=='count'?' '+m.unit:'');
  };
  const total=m=>ratio(m?.numerator,m?.denominator,'').trim();
  const duration=ms=>Number.isFinite(ms)?ms+' ms':'Unknown';
  const card=(name,amount,detail)=>div('sheet',b(name),div('big',amount),meta(detail));
  const cards=div('usCards',...['Mapping','Evidence','Consistency'].map((name,i)=>{
    const m=measure('K'+pad(i+1));
    return card(name,value(m),total(m));
  }),card('Open issues',new Set(findings.map(f=>f.group||f.id)).size,countLabel(findings.length,'finding')));
  const measures=disclosure('All 10 measures · Sources and exclusions',Array.from({length:10},(_,i)=>{
    const id='K'+pad(i+1);
    const m=measure(id);
    return div('usMeasure',div('row spread',b(id,' · ',m?.name||'Unknown'),b(value(m))),
      m&&meta('Count · ',total(m),' · Source · ',m.source||'Unknown',' · Window · ',m.window||'Unknown'),
      m&&p('Exclusions · ',m.exclusions?.join(', ')||'None'),
      id==='K10'&&div('',p('Last import · ',duration(report.lastImportMs),' · Dashboard generation · ',duration(data.generationMs)),
        p('Lookup · ',duration(report.lookupMs),' · Editor receipt · ',duration(report.receiptMs)),
        p('Model calls · ',num(report.modelCalls),' · Tokens · ',num(report.tokens),' · Cost · ',report.cost??'Unknown')));
  }));
  const project=report.scope==='Project'?'Project evidence':'Fictional project';
  // Local file downloads may navigate away instead. Export the exact visible
  // snapshot even if the next review has already replaced the sibling file.
  const download=button('link',()=>{
    const json=document.getElementById('snapshot').textContent;
    const url=URL.createObjectURL(new Blob([json],{type:'application/json'}));
    const a=h('a','');
    a.href=url;
    a.download='dashboard-summary.v3.json';
    a.click();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
  },'Export report',icon('doc',16));
  const generated=new Date(report.generated);
  const stamp=Number.isFinite(generated.getTime())?generated.toISOString().slice(0,16).replace('T',' ')+' UTC':'Time unknown';
  const top=div('usHead',div('row spread',span('eyebrow',project),download),
    header,meta(report.fixture,' · ',stamp),
    report.outcomes&&meta('Shared tasks · ',countLabel(report.outcomes.Match||0,'match','matches'),' · ',
      report.outcomes.Adjust||0,' failed · ',report.outcomes.Unverified||0,' incomplete'));
  const results=div('platformResults');
  const count=span('meta');
  count.setAttribute('role','status');
  const fields={};
  const select=(name,options)=>{
    const input=fields[name]=h('select','');
    input.setAttribute('aria-label',name);
    input.add(new Option(name==='Platform'?'All platforms':'All',''));
    for(const v of [...new Set(options.filter(Boolean))].sort())input.add(new Option(v,v));
    input.onchange=()=>render(false);
    return name==='Platform'?input:h('label','',name,input);
  };
  const platform=select('Platform',Object.values(names));
  platform.className='button';
  const cells=rows.flatMap(row=>keys.map(k=>row[k]).filter(Boolean));
  const introduced=h('input','');
  introduced.type='checkbox';
  introduced.onchange=()=>render(false);
  const filters=disclosure('Filter results',div('usFilters',
    select('Feature',rows.map(r=>r.feature)),select('State',rows.map(r=>r.state)),
    select('Priority',findings.map(f=>f.priority)),select('Evidence source',cells.map(c=>c.source)),
    select('Revision',cells.map(c=>c.revision)),
    h('label','platformNew',introduced,'Only new differences since the prior verified result'),
    button('button',()=>{
      for(const field of Object.values(fields))field.value='';
      introduced.checked=false;
      render(false);
    },'Clear filters')));
  const summary=div('',top,cards,div('usOptions',platform,filters,count),results,measures,
    meta('Totals cover this snapshot. Filters narrow tasks and findings only. Speech remains Unverified.'));
  root.append(summary);
  const compare=(row,key,opener)=>{
    const back=link('Back to tasks',()=>{root.replaceChildren(summary);opener.focus()},'left');
    const panel=div('sheet pad');
    const controls=div('platformSwitch');
    controls.setAttribute('role','group');
    controls.setAttribute('aria-label','Inspect platform');
    const views=div('platformViews');
    const buttons={},previews={};
    function choose(active){
      for(const k of keys){
        buttons[k].setAttribute('aria-pressed',String(k===active));
        previews[k].className='sheet platformPreview'+(k===active?' current':'');
      }
      panel.replaceChildren(...platformEvidence(row[active]||{},names[active]));
    }
    for(const k of keys){
      const cell=row[k]||{};
      buttons[k]=button('button',()=>choose(k),names[k]);
      controls.append(buttons[k]);
      previews[k]=div('',div('row spread',h('h3','',names[k]),mark(cell.status)),
        meta(cell.screen||'Unmapped',' · ',cell.source||'Source unknown'),
        div('usPair',platformCapture('Approved reference',cell.reference,names[k]),
          platformCapture('Actual render',cell.actual,names[k])),
        cell.proposed&&platformCapture('Proposed',cell.proposed,names[k]));
      views.append(previews[k]);
    }
    choose(key);
    root.replaceChildren(back,div('usHead',span('eyebrow',project,' · ',row.feature),
      h('h1','',row.task),div('row',row.state,' · Overall ',mark(row.status),' · Shared outcome ',mark(row.outcome))),
      controls,views,panel);
    window.scrollTo(0,0);
    back.focus({preventScroll:true});
  };
  const action=(row,key,label,...children)=>{
    const open=button('link',()=>compare(row,key,open),...children);
    open.setAttribute('aria-label',label);
    return open;
  };
  function task(row,targets){
    const priority=targets.find(k=>row[k]?.status==='Adjust')||targets.find(k=>row[k]?.status==='Unverified')||targets[0];
    const next=row[priority]?.next||'Compare platforms';
    return h('article','platformRow',div('',h('h3','',row.task),meta(row.feature===row.task?'':row.feature+' · ',row.state)),
      keys.map(k=>{
        const cell=row[k]||{};
        const label=[row.task,names[k],status(cell.status)].join(' · ');
        return div('platformCell',span('platformLabel',names[k]),action(row,k,label,mark(cell.status)),
          meta(cell.age||'Age unknown'));
      }),
      div('platformCell',span('platformLabel','Overall'),mark(row.status),meta('Task · ',status(row.outcome))),
      action(row,priority,[next,row.task,names[priority]].join(' · '),next,icon('arrow',16)));
  }
  function render(all){
    const matches=(name,v)=>!fields[name].value||fields[name].value===v;
    const inScope=(row,k)=>matches('Feature',row.feature)&&matches('State',row.state)&&matches('Platform',names[k])&&
      matches('Revision',row[k]?.revision)&&matches('Evidence source',row[k]?.source);
    const byTask=new Map(rows.map(r=>[r.id,r]));
    const rank={High:0,Medium:1,Low:2};
    const filtered=findings.filter(f=>byTask.has(f.task)&&keys.includes(f.platform)&&
      inScope(byTask.get(f.task),f.platform)&&matches('Priority',f.priority)&&
      (!introduced.checked||f.introduced===true))
      .sort((a,b)=>rank[a.priority]-rank[b.priority]);
    const onlyFindings=fields.Priority.value||introduced.checked;
    const targets=new Map(rows.map(r=>[r.id,keys.filter(k=>inScope(r,k)&&
      (!onlyFindings||filtered.some(f=>f.task===r.id&&f.platform===k)))]));
    const tasks=rows.filter(r=>targets.get(r.id).length);
    count.replaceChildren(countLabel(tasks.length,'task'),' · ',countLabel(filtered.length,'finding'));
    const columns=['Task','Web','iOS','Android','Overall','Next action'];
    const table=div('sheet platformTasks',div('platformRow platformColumns',columns.map(name=>span('',name))),
      tasks.map(r=>task(r,targets.get(r.id))));
    const list=all?filtered:filtered.slice(0,3);
    const issues=list.map((f,i)=>h('article','usItem',
      div('usRank '+(f.priority==='High'?'bad':'warn'),pad(i+1)),
      div('',meta(f.priority,' · ',names[f.platform],' · ',byTask.get(f.task).task),h('h3','',f.message)),
      meta(f.id.slice(0,12)),action(byTask.get(f.task),f.platform,'Inspect '+f.id,'Inspect',icon('arrow',16))));
    const more=button('link',()=>{render(!all);results.focus()},all?'Show top 3':'View all '+filtered.length);
    results.tabIndex=-1;
    results.replaceChildren(tasks.length?table:div('sheet pad','No tasks match these filters.'),
      div('row spread',heading('Priority findings'),filtered.length>3?more:meta(countLabel(list.length,'finding'))),
      div('sheet',issues.length?issues:div('pad','No findings in this selection.')));
  }
  render(false);
  return root;
}

function platformCapture(label,path,name){
  const gap=()=>div('platformGap',b(label),meta('Unverified · No capture'));
  if(typeof path!=='string'||!/^platforms\/artifacts\/[0-9a-f]{64}\.png$/.test(path))return gap();
  const img=h('img','');
  const tile=fileLink(label,path);
  tile.setAttribute('aria-label',name+' · '+label);
  img.alt=name+' · '+label;
  const box=div('',tile,img);
  img.onerror=()=>box.replaceChildren(gap());
  img.src=path;
  return box;
}

function platformEvidence(cell,name){
  const fact=(key,value)=>div('usFact',b(key),p(value??'Unknown'));
  const display=v=>v==null?'Unknown':typeof v==='string'?v:JSON.stringify(v);
  const entries=Object.entries(cell.context||{});
  const checks=Object.entries(cell.checks||{});
  const findings=cell.findings||[];
  const decisions=cell.decisions||[];
  return [heading(name,' · ',cell.screen||'Unmapped'),meta('Build ',cell.build||'Unknown',' · Revision ',
    cell.revision||'Unknown',' · ',cell.source||'Unknown',' · ',cell.age||'Age unknown'),
    p('Availability · ',cell.availability||'Unknown',' · Outcome · ',cell.outcome||'Unverified',' · Speech · Unverified'),
    cell.exclusion&&p('Exclusion · ',cell.exclusion),
    cell.variation&&p('Approved variation · ',cell.variation),
    fact('Next action',cell.next),fact('Owner',cell.owner),
    findings.map(f=>div('usFact',b(f.id,' · ',f.priority,' · ',f.message),
      f.introduced===true&&p('New difference · Prior evidence ',f.prior||'Unknown'),
      f.introduced===false&&p('Existing difference · Prior evidence ',f.prior||'Unknown'),
      p('Cause · ',f.cause),p('Evidence or gap · ',f.evidence||'Unknown'),meta('Recurrence · ',num(f.recurrence)))),
    disclosure('Check results',checks.length?checks.map(([key,value])=>{
      const sample=cell.observations?.[key];
      return div('usFact',div('row spread',b(key),value),
        sample&&div('usPair',p('Expected · ',display(sample.expected)),p('Observed · ',display(sample.actual))));
    }):p('Unverified'),meta('V7 advice · ',cell.advice||'See separate usability review')),
    disclosure('Capture conditions',fact('Evidence ID',cell.evidence),fact('Reference version',cell.referenceVersion),
      fact('Device',cell.device),fact('Captured',cell.captured),entries.map(([k,v])=>fact(k,display(v)))),
    disclosure('Decision history',decisions.length?decisions.map(d=>div('usFact',
      b(d.id,' · ',d.choice),p(d.scope),meta('Recorded · ',d.at||'Unknown',' · Expiry · ',d.expiry||'None recorded'))):p('No recorded decisions.')),
    disclosure('Platform handoff',p(cell.handoff||'No handoff available.'))].flat();
}

function styleHealthView(snapshot){
  const root=div('wrap content health',h('h1','','Style Health'));
  if(!snapshot.current){
    root.append(div('notice',b(snapshot.status==='Stale'?'Source changed':'Evidence unavailable'),
      p('Repeat style discovery and refresh the dashboard. Do not approve cleanup from this report.')));
    return root;
  }
  const {current,history,baseline}=snapshot;

  const ratios={tokenAdoption:['sharedTokens','eligibleTokens'],componentAdoption:['sharedComponents','eligibleComponents'],
    compliance:['compliant','assessed'],coverage:['verifiedPages','affectedPages'],
    visualEquivalence:['equivalentPages','verifiedPages'],repairSuccess:['verified','attempts']};
  const groups=[
    ['Shared styles',{compliance:'Centralized style compliance',tokenAdoption:'Shared token adoption',
      componentAdoption:'Shared component adoption',sourceCount:'Inventoried sources',stylesheets:'Stylesheets',
      ownedStylesheets:'Application-owned stylesheets',declarations:'CSS declarations',selectors:'Selectors',
      tokens:'Design token definitions',approvedExceptions:'Approved exceptions',expiredExceptions:'Expired exceptions',
      unverifiedSources:'Unverified sources'}],
    ['Cleanup review',{conflicts:'Confirmed conflicts',duplicates:'Duplicate declarations',candidates:'Cleanup candidates',unusedCandidates:'Unused CSS candidates',
      provenUnused:'Proven unused CSS',unapprovedHardcoded:'Unapproved hardcoded values',unapprovedInline:'Unapproved inline styles',
      unnecessaryImportant:'Unnecessary !important',highSpecificity:'Excessive specificity',undefinedTokens:'Undefined tokens',
      orphanedStylesheets:'Orphaned stylesheets',newDeviations:'New findings since previous scan'}],
    ['Verification',{coverage:'Affected page coverage',capturedPages:'Pages captured before cleanup',
      verifiedPages:'Pages verified after cleanup',unverifiedPages:'Unverified pages',visualEquivalence:'Visual equivalence in verified cases',
      unexpectedPixels:'Unexpected pixel differences',layoutShifts:'Layout shifts',functionalRegressions:'Functional regressions',
      accessibilityRegressions:'Accessibility regressions',approvedDifferences:'Approved differences',approvedPixels:'Approved pixels',
      attempts:'Automatic correction attempts',repairSuccess:'Automatic correction success',rollbacks:'Automatic rollbacks',
      regressions:'New regressions'}],
    ['Size and performance',{beforeBytes:'CSS before cleanup',afterBytes:'CSS after cleanup',savedBytes:'CSS reduction',
      cssBytes:'CSS size',gzipBytes:'Local gzip size',transferBytes:'Compressed transfer size',discoveryMs:'Initial discovery',
      incrementalMs:'Incremental verification',dependencyMs:'Dependency analysis',cleanupMs:'Cleanup',
      captureMs:'Browser capture',verificationMs:'Verification',dashboardMs:'Dashboard generation',
      memoryBytes:'Memory',costUsd:'Local cost',aiCalls:'AI calls',tokenCount:'Token consumption'}]
  ];
  function format(row,key){
    const v=row.metrics[key];
    if(!Number.isFinite(v))return 'Unknown';
    const suffix=ratios[key]?'%':key.endsWith('Bytes')?' B':key.endsWith('Ms')?' ms':key==='costUsd'?' USD':'';
    return String(v)+suffix;
  }
  root.append(meta('Source '+current.revision.slice(0,12)+' · '+current.at+' · '+snapshot.observations+(snapshot.observations===1?' observation':' observations')),
    current.complete?meta('All declared conditions measured.'):div('notice',b('Partial coverage'),p((current.gaps?current.gaps+' recorded gaps. ':'')+'Complete the missing checks before cleanup.')));
  const kinds={duplicates:'duplicate-declaration',conflicts:'confirmed-conflict',unapprovedInline:'inline-style',
    unapprovedHardcoded:'hardcoded-value',unnecessaryImportant:'important',highSpecificity:'high-specificity',
    undefinedTokens:'undefined-token',orphanedStylesheets:'orphaned-stylesheet'};
  const tips={'duplicate-declaration':'Check the cascade and preserve fallback rules.',
    'competing-values':'Compare the winning declaration in each affected state.',
    'undefined-token':'Check inherited definitions and fallback values.',
    'orphaned-stylesheet':'Check dynamic imports and protected routes before removal.',
    'hardcoded-value':'Check for a shared token with the same purpose.',
    'inline-style':'Check whether the value depends on runtime state.',
    'high-specificity':'Review the selector against the approved component rule.'};
  function evidence(key){
    if(key==='unverifiedSources')return current.sources.filter(s=>s.unverified===true);
    if(key==='rollbacks')return current.corrections.filter(r=>r.status==='rolledBack');
    if(['attempts','repairSuccess'].includes(key))return current.corrections;
    if(key==='newDeviations')return current.findings.filter(f=>f.new===true);
    if(key==='candidates')return current.findings.filter(f=>f.classification==='candidate');
    if(key==='unusedCandidates')return current.findings.filter(f=>f.kind?.startsWith('unused-'));
    if(kinds[key])return current.findings.filter(f=>f.kind===kinds[key]);
    if(['provenUnused','compliance'].includes(key))return current.findings;
    return current.sources;
  }
  function rowDetails(r){
    const title=[r.severity,r.kind,r.status,r.ownership,r.property].filter(Boolean).join(' · ');
    return div('healthEvidence',b(title||'Source'),p(r.path+(r.line?' · line '+r.line:'')),
      meta(r.consumers.length?'Pages · '+r.consumers.join(', '):'Page mapping unknown'),
      r.id&&meta('Record '+r.id),r.kind&&r.severity&&p(tips[r.kind]||'Review the applicable rule and rendered evidence.'));
  }
  function metric(key,name){
    const pair=ratios[key];
    const details=div('healthDetails');
    // The current dashboard rendering has its own timing. Do not rewrite the scan history.
    const live=key==='dashboardMs'&&Number.isFinite(data.generationMs)&&data.generationMs>=0;
    const item=h('details','healthMetric',h('summary','',span('',name),
      b(live?data.generationMs+' ms':format(current,key))),details);
    item.ontoggle=()=>{
      if(!item.open){details.replaceChildren();return;}
      const rows=evidence(key);
      const trend=history.map(r=>format(r,key)).join(' → ');
      const nodes=[p('First observation · '+format(baseline,key)),
        p('Previous · '+(history.length>1?format(history[history.length-2],key):'Unknown')),
        meta('Recent observations · '+trend)];
      if(live)nodes.push(meta('This dashboard render excludes final serialization and file writes.'));
      if(pair)nodes.push(p('Measured count · '+format(current,pair[0])+' / '+format(current,pair[1])));
      nodes.push(meta('Revision · '+current.revision));
      if(current.evidence)nodes.push(meta('Evidence · '+current.evidence));
      if(rows.length){
        nodes.push(b('Related records · '+rows.length));
        for(let i=0;i<rows.length;i+=15){
          const list=div('stack');
          const part=disclosure('Records '+(i+1)+'–'+Math.min(i+15,rows.length),list);
          part.ontoggle=()=>list.replaceChildren(...(part.open?rows.slice(i,i+15).map(rowDetails):[]));
          nodes.push(part);
        }
      }else nodes.push(meta('No linked records in this snapshot.'));
      details.replaceChildren(...nodes);
    };
    return item;
  }
  root.append(p('Expand a measurement to compare prior scans and inspect related records. Unknown means the evidence is incomplete.'));
  for(const [name,entries] of groups){
    root.append(div('sheet healthSection',heading(name),Object.entries(entries).map(([key,label])=>metric(key,label))));
  }
  return root;
}
