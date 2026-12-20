// Only generated fragment IDs, validated inline PNGs and text enter the document.
const data = JSON.parse(document.querySelector('#snapshot').textContent)
const {apps, kpis:k} = data
const main = document.querySelector('main')
const show = value => value == null ? 'Unknown' : typeof value === 'object'
  ? Object.entries(value).map(([key,v])=>key+' '+show(v)).join(' · ') || 'N/A' : String(value)
function el(tag,...children){
  const node=document.createElement(tag)
  node.append(...children.map(c=>c instanceof Node ? c : show(c)))
  return node
}
function box(cls,...children){
  const node=el('div',...children)
  node.className=cls
  return node
}
function link(text,id){
  const a=el('a',text)
  a.href='#'+id
  return a
}
const routes=['Overview','Applications','Policies','Decisions','Exceptions','Audit']
document.querySelector('nav').append(...routes.map(name=>link(name,name.toLowerCase())))
const appLink=a=>link(a.name+' ›','app-'+apps.indexOf(a))
const count=outcome=>apps.filter(a=>a.outcome===outcome).length
const caption=()=>el('small','Local snapshot · ',data.generated,' · ',data.simulated?'Simulated identity':data.window??'Current review')
function rate(name,r){
  const card=el('article',el('h3',link(name,'audit')))
  if(typeof r?.rate==='number'){
    const bar=el('progress')
    bar.max=100
    bar.value=r.rate
    bar.setAttribute('aria-label',name)
    card.append(bar)
  }
  card.append(el('strong',typeof r?.rate==='number'?r.rate+'%':r?.rate),
    ' · ',show(r?.numerator),' / ',show(r?.denominator))
  return card
}
function summary(){
  const cards=[['Blocked',count('Blocked'),count('Blocked')===1?'application':'applications','blocked'],
    ['Incomplete',count('Incomplete'),count('Incomplete')===1?'application':'applications','incomplete'],
    ['Decisions',k.pending,'awaiting review','decisions'],['Expiring',k.expiring,'exceptions','exceptions']]
  main.append(box('stats',...cards.map(([title,value,hint,id])=>
    el('article',link(el('div',title,el('strong',value),el('small',hint)),id)))),
    box('rates',rate('Policy adoption',k.adoption),rate('Verification coverage',k.coverage),
      rate('Raw conformance',k.conformance)),
    el('small','Full snapshot · ',k.gaps,' evidence gaps · applications affected ',apps.filter(a=>a.counts.gaps||a.incomplete||a.unavailable).length,' · ',k.exceptions,' current exceptions · ',k.advisories,' advisory findings'))
}
function row(a){
  const checks=a.obligations.filter(o=>o.mandatory)
  const measured=checks.filter(o=>['Match','Adjust'].includes(o.raw)).length
  const card=el('article',appLink(a),el('strong',a.outcome),
    el('div',el('small','Coverage '),a.incomplete||a.unavailable?'Unknown':checks.length?measured+'/'+checks.length:
      a.outcome==='Outside scope'?'N/A':'Unknown'),
    el('div',el('small','Failures '),a.counts.failures),el('div',el('small','Decisions '),a.counts.pending))
  card.className='app'
  card.children[1].className=a.outcome==='Blocked'?'bad':a.outcome==='Incomplete'?'warn':''
  return card
}
function browse(initial){
  const controls=box('controls')
  const results=el('section')
  const info=el('small')
  info.setAttribute('role','status')
  const filters=[]
  const add=(name,values,value,test)=>{
    const input=el('select',new Option('All',''))
    for(const text of new Set(values.filter(Boolean))) input.add(new Option(text,text))
    input.value=value
    input.onchange=draw
    controls.append(el('label',name,input))
    filters.push({input,test})
  }
  function draw(){
    const selected=apps.filter(a=>(a.obligations.length?a.obligations:[{}]).some(o=>
      filters.every(({input,test})=>!input.value||test(a,o,input.value))))
    if(sort.value==='Name')selected.sort((a,b)=>a.name.localeCompare(b.name))
    else selected.sort((a,b)=>Number(b.outcome==='Blocked')-Number(a.outcome==='Blocked')||b.counts.gaps-a.counts.gaps)
    info.textContent=selected.length+' of '+apps.length+' applications · Counts retain full application scope'
    results.replaceChildren(...selected.map(row))
  }
  add('Application',apps.map(a=>a.name),'',(a,o,v)=>a.name===v)
  const expand=el('button','Filters')
  expand.className='expand'
  expand.setAttribute('aria-expanded','false')
  expand.onclick=()=>expand.setAttribute('aria-expanded',String(controls.classList.toggle('expanded')))
  controls.append(expand)
  for(const [key,label] of [['platform','Platform'],['policy','Policy'],['severity','Severity'],['role','Role']])
    add(label,apps.flatMap(a=>a.obligations.map(o=>o[key])),'',(a,o,v)=>o[key]===v)
  add('Status',apps.map(a=>a.outcome),initial,(a,o,v)=>a.outcome===v)
  add('Review period',['7 days','30 days','90 days','Unknown'],'',(a,o,v)=>{
    const days=(Date.parse(data.generated)-Date.parse(o.evidence?.at))/86400000
    return v==='Unknown'?!Number.isFinite(days):days>=0&&days<=parseInt(v,10)
  })
  const sort=el('select',new Option('Priority'),new Option('Name'))
  sort.onchange=draw
  controls.append(el('label','Sort',sort))
  main.append(controls)
  if(!initial && location.hash!=='#applications')summary()
  main.append(el('h2','Application governance'),info,results)
  draw()
}
function panels(){
  main.append(box('grid',el('article',el('h3','Decisions by role'),
    ...apps.flatMap(a=>a.decisions.map(d=>el('p',appLink(a),' ',d.role,' · ',d.reason))),
    link('Review queue ›','decisions')),
    el('article',el('h3','Since the last comparable review'),
      ...apps.map(a=>el('p',appLink(a),' ',a.change)))))
}
function picture(title,value,source){
  const panel=el('div',el('strong',title),el('p',value))
  panel.className=title==='Approved reference'?'approved':'actual'
  if(typeof source==='string'&&/^data:image\/png;base64,iVBORw0KGgo[A-Za-z0-9+/]+=*$/.test(source)){
    const image=el('img')
    image.alt=title
    image.src=source
    panel.append(image)
  }else panel.append(el('small','Capture unavailable in this view'))
  return panel
}
function obligation(o){
  return el('article',el('h3',o.rule,' · ',o.component,' · ',o.raw),
    el('p',o.platform,' · ',o.policy,' ',o.version,' · ',o.mandatory?'Mandatory':'Advisory',' · ',o.severity),
    el('strong',o.blocked?'Blocked':o.excepted?'Current exception':o.raw),
    box('grid',picture('Approved reference',o.approved,o.images?.reference),
      picture('Actual implementation',o.observed,o.images?.actual)),
    el('p','Next action · ',o.remedy),el('p','Responsible · ',o.role),
    el('p','Recurring · ',o.recurring,' · Age in days · ',o.ageDays),
    el('details',el('summary','Decision and evidence'),el('p',o.decision),el('p','History · ',o.history),el('p',o.evidence),
      el('p','Exception · ',o.exception??'None recorded')))
}

function detail(a){
  main.append(link('‹ Applications','applications'),el('h1',a.name),caption(),
    el('h2',a.outcome),el('p',a.counts.failures,' mandatory failures · ',a.counts.gaps,
      ' evidence gaps · ',a.counts.pending,' pending decisions'))
  const blocked=a.obligations.filter(o=>o.blocked)
  if(blocked.length){
    main.append(el('article',el('strong','Affected pages'),
      el('p',[...new Set(blocked.map(o=>o.component))].join(' · ')),
      el('strong','Next action'),el('p',blocked[0].remedy),
      el('small','Responsible · ',blocked[0].role)))
  }
  main.append(el('p','Evidence status · ',a.status,' · Correction permission · ',a.mode),
    el('p','Change · ',a.change),el('h2','Obligations'),box('stack',...a.obligations.map(obligation)),
    el('h2','Review record'),el('small','Checkout · ',a.checkout,' · Revision · ',a.revision),
    el('p',a.counts))
  for(const key of ['decisions','exceptions','comparisons']){
    if(a[key]?.length)main.append(el('h2',key[0].toUpperCase()+key.slice(1)),...a[key].map(item=>el('article',item)))
  }
}
function draw(event){
  const id=location.hash.slice(1)
  main.replaceChildren()
  if(/^app-\d+$/.test(id)&&apps[id.slice(4)])detail(apps[id.slice(4)])
  else {
    const title=routes.find(r=>r.toLowerCase()===id)
    main.append(el('h1',!title||title==='Overview'?'Executive overview':title),caption())
    if(['decisions','exceptions','policies','audit'].includes(id)){
      if(id==='audit')main.append(...Object.entries(k).map(([label,value])=>el('article',el('strong',label),' · ',value)))
      for(const a of apps){
        const records=['decisions','exceptions'].includes(id)?a[id]:a.obligations
        main.append(el('h2',appLink(a)),el('p',a.outcome))
        if(!records.length)main.append(el('small','No records in scope'))
        for(const r of records)main.append(records===a.obligations?obligation(r):el('article',r))
      }
    }else{
      browse(({blocked:'Blocked',incomplete:'Incomplete'})[id]||'')
      panels()
    }
  }
  main.dataset.view=id||'overview'
  if(event)main.focus({preventScroll:true})
  window.scrollTo(0,0)
}
window.addEventListener('hashchange',draw)
draw()
