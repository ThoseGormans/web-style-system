const {chromium}=require('playwright'), assert=require('node:assert/strict')
const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url')
const out=path.resolve(process.argv[2]),file=name=>path.join(out,name+'.png')
const image=name=>'data:image/png;base64,'+fs.readFileSync(file(name)).toString('base64')
const live=process.argv[3]
fs.mkdirSync(out,{recursive:true})
async function inspect(page,check,width){
 const source=await page.evaluate(()=>JSON.parse(document.querySelector('#snapshot').textContent))
 assert.deepEqual(source.apps.map(a=>a.outcome),['Meets policy','Blocked','Incomplete'])
 const go=async hash=>{
   await page.evaluate(h=>location.hash=h,hash)
   await page.waitForFunction(h=>document.querySelector('main').dataset.view===h,hash)
   await check()
 }
 const hrefs=await page.locator('a').evaluateAll(nodes=>nodes.map(a=>a.hash.slice(1)))
 for(const h of new Set(hrefs)){
   assert.match(h,/^(app-[012]|overview|applications|decisions|policies|exceptions|audit|blocked|incomplete)$/)
   await go(h)
   if(h==='blocked'||h==='incomplete')assert.equal(await page.locator('.app').count(),1)
 }
 let pairs=0
 for(const [index,a] of source.apps.entries()){
  await go('app-'+index)
  assert.equal(await page.locator('h1').innerText(),a.name)
  const body=await page.locator('main').innerText()
  assert.ok(body.includes(a.outcome)&&body.includes(a.revision))
  if(a.outcome==='Blocked'){
   assert.ok(body.indexOf('Next action')>=0 && body.indexOf('Next action')<body.indexOf(a.revision),'Prioritize action above technical identifiers')
   assert.ok(body.includes('Affected pages'))
  }
  for(const [j,o] of a.obligations.entries()){
   const proof=page.locator('.stack article').nth(j)
   assert.ok((await proof.innerText()).includes(o.raw))
   if(!o.evidence){assert.equal(await proof.locator('img').count(),0);continue}
   await proof.locator('summary').click()
   const text=await proof.innerText()
   for(const field of [o.evidence.id,o.decision,o.evidence.at,o.evidence.receipt,o.rule,o.version])assert.ok(text.includes(field),field)
   const imgs=proof.locator('img')
   assert.equal(await imgs.count(),2)
   for(const [i,key] of ['reference','actual'].entries()){
    assert.equal(await imgs.nth(i).getAttribute('src')===o.images[key],true)
    assert.ok(await imgs.nth(i).evaluate(async img=>{await img.decode();return img.naturalWidth>0}))
   }
   await check()
   if(j===0)await proof.screenshot({path:file('proof'+index+'-'+width)})
   pairs++
  }
  assert.ok(body.includes(a.status),'Missing freshness label '+a.status)
 }
 assert.equal(pairs,6)
 await go('audit')
 const rows=await page.locator('main > article').allTextContents()
 assert.equal(rows.length,Object.keys(source.kpis).length+source.apps.reduce((n,a)=>n+a.obligations.length,0))
 for(const [key,v] of Object.entries(source.kpis)){
  const row=rows.find(r=>r.startsWith(key+' · '))
  assert.ok(row)
  if(typeof v!=='object')assert.ok(row.endsWith(String(v)))
  else if(v)for(const [name,n] of Object.entries(v))assert.ok(row.includes(name+' '+(n??'Unknown')))
 }
 await go('overview')
}
const proposal=`<!doctype html><style>
body{font:15px/1.5 Segoe UI;margin:0;color:#112e40;background:#f2f5f5;overflow-wrap:anywhere}
header{background:#112e40;color:white;padding:16px 5%;font-weight:bold}
main{margin:auto;width:90%;max-width:1152px}
aside{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
section{background:white;border:1px solid #ccdbdd;border-radius:10px;margin-block:8px;padding:15px}
strong{display:block;font-size:24px;color:#005e54}
@media(max-width:850px){aside{grid-template-columns:1fr 1fr}h1{font-size:24px}}
</style><header>Web Style System · V10<br>Enterprise Governance</header><main>`
function mock(detail){
 return proposal+(detail?`‹ Applications<h1>Papertrail</h1><h2>Blocked</h2>3 mandatory failures · 1 pending decision
 <section>Adopted policy · Enterprise Tables v3.0<br>Platform · Web<br>Verification · Current<br>Responsible role · Application maintainer</section>
 <h2>TABLE-01 · Table header typography</h2><section>Approved reference<strong>16 px</strong></section><section>Actual implementation<strong>14 px</strong></section>
 <h2>Affected pages</h2>Orders · Returns · Shipments<section>Restore the approved table header size to 16 px.</section>Preview only`:
 `<h1>Executive overview</h1>15 Dec 2026 · 09:30 UTC<section>All applications ▾　 Filters ▾</section>
 <aside><section>Blocked<strong>1</strong></section><section>Incomplete<strong>1</strong></section><section>Decisions<strong>3</strong></section><section>Expiring<strong>1</strong></section></aside>
 <section>Policy adoption · 80%<br>Verification coverage · 90%<br>Raw conformance · 96%</section>
 <h2>Application governance</h2><section>Papertrail · Blocked<br>3 mandatory failures · 1 pending decision</section><section>Cedar · Incomplete<br>10 checks lack evidence</section><section>Harbor · Meets policy</section>`)
}
;(async()=>{
 const b=await chromium.launch({headless:true,chromiumSandbox:true,executablePath:process.env.WSS_CHROMIUM_BINARY})
 try{
 for(const width of [320,390,1280]){
 const height=width===320?710:width===390?844:900
 const page=await b.newPage({viewport:{width,height},offline:true})
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push('External request')})
 await page.goto(pathToFileURL(live||path.join(out,'review.html')).href)
 const check=async()=>assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
 await check()
 assert.equal(await page.evaluate(()=>document.activeElement===document.querySelector('main')),false)
 assert.deepEqual(await page.locator('.stats strong').allTextContents(),live?['1','1','0','0']:['1','1','1','0'])
 assert.deepEqual(await page.locator('.rates strong').allTextContents(),live?['100%','Unknown','50%']:['100%','66.67%','50%'])
 for(const view of ['summary','detail']){
 if(view==='detail'){
 await page.locator('.app a').first().click()
 await page.waitForSelector('h1:text("Papertrail")')
 assert.equal(await page.locator('.actual').count(),3)
 await check()
 }
 await page.screenshot({path:file(view+width)})
 const ref=await b.newPage({viewport:{width,height},offline:true})
 await ref.setContent(mock(view==='detail'))
 await ref.screenshot({path:file('proposed-'+view+width)})
 await ref.setViewportSize({width:width*2+12,height:height+55})
 await ref.setContent('<style>body{margin:0;display:flex;gap:12px;background:#ccdbdd}h1{background:#112e40;color:white;margin:0;height:55px;font:600 16px/55px Segoe UI;padding-left:10px}img{display:block}</style>'+
 ['proposed-',''].map(prefix=>'<section><h1>'+(prefix?'Proposal · reconstructed':'Chromium · fictional')+'</h1><img src="'+image(prefix+view+width)+'"></section>').join(''))
 await ref.screenshot({path:file('pair-'+view+width)})
 await ref.close()
 }
 await page.keyboard.press('Tab')
 assert.equal(await page.evaluate(()=>document.activeElement.tagName),'A')
 await page.keyboard.press('Enter')
 await page.waitForSelector('.controls')
 if(width<850)await page.locator('.expand').click()
 const inputs=page.locator('select')
 assert.equal(await inputs.count(),8)
 for(let i=0;i<8;i++){
 await inputs.nth(i).selectOption({index:1})
 assert.ok(await page.locator('.app').count())
 await inputs.nth(i).selectOption({index:0})
 }
 if(live)await inspect(page,check,width)
 await page.addStyleTag({content:'*{font-size:24px!important}'})
 for(const hash of ['overview','applications','app-1','app-2','policies','decisions','exceptions','audit']){
 await page.evaluate(h=>location.hash=h,hash)
 await page.waitForFunction(h=>document.querySelector('main').dataset.view===h,hash)
 await check()
 assert.equal(await page.locator('img[src=x]').count(),0)
 if(hash==='app-2')assert.match(await page.locator('main').innerText(),/Unverified/)
 }
 assert.deepEqual(errors,[])
 await page.close()
 console.log(width,'passed',b.version())
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
