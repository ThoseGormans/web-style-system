const {apps, mode, generated, totals, measures: overall} = JSON.parse(document.querySelector('#snapshot').textContent)
const portfolio = document.querySelector('#portfolio')
const detail = document.querySelector('#detail')
function el(tag, ...items) {
  const node = document.createElement(tag)
  node.append(...items.map(item => item ?? 'Unknown'))
  return node
}
function box(name, ...items) {
  const node = el('div', ...items)
  node.className = name
  return node
}
function link(label, href) {
  const a = el('a', label)
  a.href = href
  return a
}
const unique = items => [...new Set(items)]
const platforms = new Map([['web','Web'],['android','Android'],['ios','iOS']])
const platform = p => platforms.get(p) ?? p
const short = value => value ? value.slice(0,10) : 'Unknown'
const count = n => n ?? 'Unknown'
const coverage = row => row.required==null ? count(row.fresh)+' fresh' : count(row.fresh)+' / '+row.required
function timestamp(value) {
  const time = Date.parse(value)
  if (!Number.isFinite(time)) return 'Unknown'
  return new Date(time).toISOString().slice(0,16).replace('T',' ')+' UTC'
}
const age = t => {
  const minutes = Math.floor((Date.parse(generated)-Date.parse(t))/60000)
  if (!(minutes >= 0)) return 'Unknown'
  return minutes < 60 ? minutes + ' min ago' : minutes < 1440 ? Math.floor(minutes/60)+' h ago' : Math.floor(minutes/1440)+' d ago'
}
const caption = () => box('note', mode === 'snapshot' ? 'Saved snapshot · ' : 'Validated at · ', timestamp(generated))
function stats(data, title, value) {
  return box('stats', ...[[title,value],['Fresh evidence',coverage(data)],['Open defects',count(data.defects)],['Decisions',count(data.decisions)]]
    .map(([name,n],i) => el('article',name,el('strong',n),
      i===1 && data.required==null ? el('small','Total unknown') : '')))
}
function destination(app, finding) {
  // Never resolve a stale bookmark by row number in a regenerated portfolio.
  const id = encodeURIComponent(app.id)
  return '#app/'+id+(finding ? '/'+encodeURIComponent(finding.id) : '')
}
const controls = box('controls')
function filter(title, options) {
  const select = el('select',new Option('All',''),...unique(options).map(s=>new Option(s,s)))
  controls.append(el('label',title,select))
  select.addEventListener('change', refresh)
  return select
}
const application = filter('Application',apps.map((a,i)=>a.name+' · '+(i+1)))
const system = filter('Platform',apps.flatMap(a=>a.platforms.map(platform)))
const severity = filter('Severity',['high','medium','low'])
const outcome = filter('Verification',['Match','Adjust','Unverified'])
const freshness = filter('Freshness',apps.flatMap(a=>[a.status,...a.coverage.map(c=>c.status)]))
const expand = el('button','Filters')
expand.setAttribute('aria-expanded','false')
expand.className = 'expand'
expand.onclick = () => {
  const opened = controls.classList.toggle('expanded')
  expand.setAttribute('aria-expanded',String(opened))
}
controls.firstChild.after(expand)
const clear = el('button','Reset')
clear.onclick = () => {
  for (const select of controls.querySelectorAll('select')) select.selectedIndex = 0
  refresh()
}
controls.append(clear)
const results = el('div')
const feedback = box('note')
feedback.setAttribute('role','status')
portfolio.append(box('kicker','Local portfolio'),el('h1','Applications'),caption(),
  stats(totals,'Applications',apps.filter(a=>a.status!=='archived').length),controls,feedback,results)

function matches(f) {
  return (!system.value || platform(f.platform)===system.value) &&
    (!severity.value || severity.value===f.severity) &&
    (!outcome.value || outcome.value===f.status)
}
function refresh() {
  const headings = ['Application','Platform coverage','Last check','Defects','Decisions','Next action']
  const body = el('tbody')
  const issues = []
  apps.forEach((a,i) => {
    if (application.selectedIndex && application.selectedIndex!==i+1) return
    if (freshness.value && !(system.value==='' && freshness.value===a.status) &&
        !a.coverage.some(c=>(!system.value || platform(c.platform)===system.value) && c.status===freshness.value)) return
    if (system.value && !a.platforms.map(platform).includes(system.value)) return
    const findings = a.findings.filter(matches)
    if (severity.value && !findings.length) return
    if (outcome.value && !findings.length && !a.coverage.some(c=>
      (!system.value || system.value===platform(c.platform)) && c.counts?.[outcome.value]>0)) return
    const row = el('tr')
    const target = destination(a)
    const fields = [el('div',el('strong',a.name),box('state '+a.status,a.status)),
      el('div',a.platforms.map(platform).join(' · '),el('small',coverage(a)+(a.required==null?' · Total unknown':''))),
      el('div',age(a.verified),el('small','Seen '+age(a.observed))),
      a.defects,a.decisions,link(a.next+' ›',target)]
    fields.forEach((item,j)=>{
      const td = el('td',item)
      if (j>0 && j<5) td.dataset.title=headings[j]
      row.append(td)
    })
    body.append(row)
    a.findings.forEach(f=>{
      if (matches(f)) issues.push({f,node:box('issue '+(f.severity==='high'?'high':''),
        el('article',el('strong',a.name+' · '+f.task),el('small',platform(f.platform)+' · '+f.severity+' · '+f.status),
          link('Inspect '+short(f.id)+' ›',destination(a,f))))})
    })
  })
  feedback.textContent = body.children.length+' of '+apps.length+' applications · '+issues.length+' findings · Active totals'
  issues.sort((a,b)=>['high','medium','low'].indexOf(a.f.severity)-['high','medium','low'].indexOf(b.f.severity))
  results.replaceChildren(el('table',el('thead',el('tr',...headings.map(h=>el('th',h)))),body),
    el('h2','Priority attention'),box('stack',...issues.map(x=>x.node)))
}

function metrics(title, pairs) {
  return el('article',el('h3',title),...pairs.map(([name,value])=>el('p',name,' · ',el('strong',count(value)))))
}
function measures(app) {
  const {delivery, repairs} = app
  return box('stack',
    metrics('Governance', [
      ['Recurring defects',app.recurring],['Oldest decision (days)',app.decisionAgeDays],
      ['Scoped exceptions',app.exceptions]]),
    metrics('Recorded hook and watcher events', [
      ['Eligible edits',delivery?.eligible],['Fresh deliveries',delivery?.fresh],
      ['Missed',delivery?.missed],['Duplicate receipts',delivery?.duplicateReceipts],
      ['Interruptions',delivery?.interrupted],['Manual reviews of edits',delivery?.manual],
      ['Independently confirmed native deliveries',delivery?.nativeConfirmed]]),
    metrics('Corrections', [
      ['Attempted repairs',repairs?.attempted],['Verified',repairs?.verified],
      ['Failed',repairs?.failed],['Rollbacks',repairs?.rollbacks],['Interruptions',repairs?.interruptions]]))
}
const sections = {
  standards:['Shared standards',app=>el('p',app.shared)],
  decisions:['Decisions',app=>el('p','Pending ',app.decisions,' · Oldest (days) ',app.decisionAgeDays,' · Scoped exceptions ',app.exceptions)],
  measures:['Measures',measures]
}
const nav = el('nav',link('Applications','#portfolio'),
  ...Object.entries(sections).map(([id,[label]])=>link(label,'#'+id)))
nav.setAttribute('aria-label','Portfolio')
document.querySelector('header').append(nav)
function proofURL(app,c) {
  return destination(app)+'/proof/'+encodeURIComponent(JSON.stringify([c.task,c.rule,c.property,c.evidence]))
}
function comparisons(app) {
  const pairs = (app.comparisons||[]).map(c=>{
    const target = proofURL(app,c)
    return el('article',link(c.task+' · '+c.rule+' ›',target),box('comparison',
      box('approved',el('h3','Approved design'),el('small',c.property),el('strong',c.approved)),
      box('actual',el('h3','Current evidence'),el('small',c.property),el('strong',c.observed))),
      el('p',el('strong',c.status),' · ',c.evidence),el('small','Decision · ',c.decision))
  })
  return box('stack comparisons',...pairs.length?pairs:[el('p','No comparable design evidence. Review the application dashboard.')])
}
function show() {
  const panel = Object.entries(sections).find(([id])=>location.hash==='#'+id)
  const proof = /^#app\/([^/]+)\/proof\/([^/]+)$/.exec(location.hash)

  const match = proof || /^#app\/([^/]+)(?:\/([^/]+))?$/.exec(location.hash)
  const app = match && apps.find(a=>destination(a)==='#app/'+match[1])
  const index = app && match[2] ? app.findings.findIndex(f=>destination(app,f)===location.hash) : -1
  detail.hidden = !app && !panel
  portfolio.hidden = !!app || !!panel
  if (panel) {
    const [, [title,content]]=panel
    const summary = []
    if (overall && panel[0]==='measures') {
      summary.push(el('h2','Active portfolio'),el('p','Scoped journal through the snapshot date. Recorded events can include simulations.'),
        measures(overall))
    }
    if (overall && panel[0]==='standards') {
      const decisions = Object.entries(overall.adoption || {})
      summary.push(el('p',overall.adoption == null ? 'Portfolio decisions unknown' :
        decisions.map(([key,n])=>key+' · '+n).join(' / ') || 'No shared decisions'))
    }
    detail.replaceChildren(el('h1',title),caption(),...summary,...apps.map(a=>
      el('section',el('h2',link(a.name+' ›',destination(a))),el('small',a.status),content(a))))
  }
  if (app) {
    detail.replaceChildren(link('‹ All applications','#portfolio'),el('h1',app.name),caption(),
      el('p',app.status+' · '+app.policy),el('small','Branch ',app.branch,' · Revision ',short(app.revision)),
      el('small','Checkout ',short(app.checkout),' · Source ',short(app.source)),
      el('details',el('summary','Identity and evidence'),
        el('small','Application ',app.id),el('small','Checkout ',app.checkout),
        el('small','Revision ',app.revision),el('small','Source ',app.source),el('small','Receipt ',app.receipt),
      el('small','Last verified ',timestamp(app.verified)),el('small','Last observed ',timestamp(app.observed))),
      el('h2','Platform coverage'),
      box('stack',...app.coverage.map(c=>el('article',el('strong',platform(c.platform)), ' · '+coverage(c)+' · '+c.status,el('small',c.counts ? ['Match','Adjust','Unverified'].map(k=>k+' '+count(c.counts[k])).join(' · '):'Check counts unavailable')))),
      el('h2','Design comparisons'),comparisons(app),el('h2','Shared standards'),el('p',app.shared))
    detail.append(stats(app,'Platforms',app.platforms.length))
    detail.append(measures(app))
    detail.append(el('h2','Task comparisons and decisions'))
    if (!proof && match[2] && index<0) detail.append(el('p','The selected finding is absent from this report.'))
    const cards = app.findings.map(f=>el('article',el('h3',f.task),
      el('small',platform(f.platform)+' · '+f.severity+' · '+f.id),
      el('strong',f.status),el('p',f.detail),el('h3','Evidence'),el('p',f.evidence),
      el('h3','Decision history'),el('p',f.history)))
    detail.append(box('stack',...cards))
  }
  const selected = app && proof ? detail.querySelectorAll('.comparisons article')[(app.comparisons||[]).findIndex(c=>proofURL(app,c)===location.hash)] :
    detail.querySelectorAll('.stack:last-child article')[index]
  if (app && proof && !selected) detail.append(el('p','The selected comparison is absent from this report.'))
  const focus = selected ?? (app||panel ? detail : portfolio).querySelector('h1')
  focus.tabIndex = -1
  focus.focus()
  focus.scrollIntoView({block:'center'})
}
refresh()
window.addEventListener('hashchange',show)
if (location.hash) show()
