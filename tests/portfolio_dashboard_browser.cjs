// V9-14. Run with the approved Playwright runtime and Chromium binary.
const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const output=path.resolve(process.argv[2])
const live = process.argv[3]
const img=file=>'data:image/png;base64,'+fs.readFileSync(file).toString('base64')
const proposed=`<!doctype html><style>
*{box-sizing:border-box}body{margin:0;background:#f2f5f5;color:#112e40;font:15px/1.45 "Segoe UI",system-ui}
header{background:#112e40;color:white}nav,main{width:min(1152px,100% - 64px);margin:auto}nav{padding:18px 0;font-size:17px;font-weight:700}
small{float:right;color:#a1eddb}section{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:16px 0}
article,aside{background:white;border:1px solid #ccdbdd;border-radius:10px;padding:14px}
strong{display:block;color:#005e54;font-size:28px}aside{display:flex;justify-content:space-between;margin:10px auto}
@media(max-width:850px){nav,main{width:calc(100% - 32px)}section{grid-template-columns:repeat(2,1fr);gap:10px}h1{font-size:24px}aside{display:grid;gap:8px}}
</style><header><nav>Web Style System<small>V9 · LOCAL</small></nav></header>
<main><h1>Applications</h1>Local portfolio<section>
<article>Applications<strong>3</strong>2 available</article><article>Fresh proof<strong>67.2%</strong>39 / 58</article>
<article>Open defects<strong>6</strong>1 high</article><article>Decisions<strong>3</strong>2 overdue</article></section>
All applications ▾　 Platform ▾　 Severity ▾　 Status ▾　 Age ▾
<aside><b>Harbor Maintenance</b>Web · iOS　21/26　4 min ago　2 defects<b>Review ›</b></aside>
<aside><b>Papertrail Documents</b>Web · Android　18/24　2 hrs ago　3 defects<b>Preview ›</b></aside>
<aside><b>Cedar Catalog</b>Web　0/8　Unavailable　1 defect<b>Details ›</b></aside>
<h2>Priority attention</h2><aside>Harbor　Missing required-field feedback<b>Inspect ›</b></aside></main>`
;(async()=>{
 const browser=await chromium.launch({headless:true,chromiumSandbox:true,executablePath:process.env.WSS_CHROMIUM_BINARY})
 const errors=[],records=[]
 try {
  for(const [width,height] of [[1280,900],[390,844],[320,710]]){
   const page=await browser.newPage({viewport:{width,height},offline:true})
   page.on('console',msg=>{if(msg.type()==='error')errors.push(msg.text())})
   page.on('pageerror',e=>errors.push(String(e)))
   await page.goto(pathToFileURL(live||path.join(output,'portfolio.html')).href)
   await page.waitForSelector('h1',{timeout:3000})
   const layout=async()=>assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
   await layout()
   await page.screenshot({path:path.join(output,'summary'+width+'.png')})
   const rows=page.locator('tbody tr')
   assert.equal(await rows.count(),3)
   if(!live) assert.deepEqual(await page.locator('#portfolio .stats strong').allTextContents(),['3','21 / 58','6','3'])
   for(let n=0;n<5;n++) await page.keyboard.press('Tab')
   assert.ok(await page.locator('select:first-of-type').first().evaluate(el=>el===document.activeElement))
   if(width<850) await page.locator('.expand').click()
   if(live){
    const data=JSON.parse(await page.locator('#snapshot').textContent())
    assert.deepEqual(data.totals,{fresh:9,required:null,defects:1,decisions:0})
    assert.equal(data.apps.flatMap(a=>a.coverage).filter(c=>c.platform==='web').reduce((sum,c)=>sum+c.required,0),12)
    assert.equal(await page.locator('.issue a').count(),4)
    assert.deepEqual(await page.locator('#portfolio .stats strong').allTextContents(),['3','9 fresh','1','0'])
   }
   const variants=live ? [[0,'Papertrail Documents · 2',1],[1,'iOS',1],[2,'high',0],[3,'Match',2],[4,'current',3]] : [[0,'Papertrail Documents · 2',1],[1,'iOS',1],[2,'high',1],[3,'Unverified',2],[4,'unavailable',1]]
   for(const [i,value,n] of variants){
    await page.locator('select').nth(i).selectOption(value)
    assert.equal(await rows.count(),n)
    await page.getByText('Reset',{exact:true}).click()
   }
   if(live){
    const choices=page.locator('select')
    await choices.nth(1).selectOption('iOS')
    assert.equal(await choices.nth(4).locator('option[value="never-verified"]').count(),1)
    await choices.nth(4).selectOption('never-verified')
    assert.equal(await rows.count(),1)
    await choices.nth(4).selectOption('current')
    assert.equal(await rows.count(),0)
    await page.getByText('Reset',{exact:true}).click()
   }
   await rows.first().locator('a').click()
   await page.waitForSelector('#detail h1:focus')
   await layout()
   if(!live){
   assert.match(await page.locator('#detail').innerText(), /Attempted repairs.*3/)
   assert.match(await page.locator('#detail').innerText(), /Oldest decision.*Unknown/)
   assert.match(await page.locator('#detail').innerText(), /Recurring defects.*0/)
   } else {
    assert.ok((await page.locator('#detail').innerText()).includes('never-verified'))
    assert.ok((await page.locator('#detail').innerText()).includes('3 fresh'))
   }
   await page.screenshot({path:path.join(output,'detail'+width+'.png')})
   const data=JSON.parse(await page.locator('#snapshot').textContent())
   assert.ok(data.apps[0].comparisons.length)
   for (const [i,app] of data.apps.entries()){
    if(i){
     await page.locator('#detail a').first().click()
     await page.waitForSelector('#portfolio h1:focus')
     await rows.nth(i).locator('a').click()
     await page.waitForSelector('#detail h1:focus')
    }
    await page.locator('#detail summary').click()
    const identity=await page.locator('#detail details').innerText()
    for (const key of ['id','checkout','receipt','source']) assert.ok(identity.includes(app[key]??'Unknown'))
    await layout()
    await page.locator('#detail summary').click()
    const proofs=page.locator('.comparisons a')
    assert.equal(await proofs.count(),app.comparisons.length)
    for(const [j,proof] of app.comparisons.entries()){
     await proofs.nth(j).click()
     const chosen=page.locator('.comparisons article:focus')
     await chosen.waitFor()
     const text=await chosen.innerText()
     for(const key of ['task','rule','evidence','status','property','observed','approved']) assert.ok(text.includes(proof[key]))
     assert.ok(text.includes(proof.decision??'Unknown'))
     const boxes=await chosen.locator('.comparison > div').evaluateAll(nodes=>nodes.map(el=>el.getBoundingClientRect()))
     assert.ok(width<=390 ? boxes[0].bottom<=boxes[1].top : boxes[0].right<=boxes[1].left)
     if(!i&&!j) await page.screenshot({path:path.join(output,'proof'+width+'.png')})
     await layout()
    }
   }
   await page.locator('#detail a').first().click()
   await page.waitForSelector('#portfolio h1:focus')
   for(const target of await page.locator('.issue a').all()){
    const hash=await target.getAttribute('href')
    await target.click()
    await page.waitForSelector('#detail article:focus')
    assert.equal(new URL(page.url()).hash,hash)
    const [,app,caseId] = hash.split('/')
    if (!live) assert.match(await page.locator('#detail article:focus').innerText(),new RegExp('Example '+app.slice(-1)))
    assert.ok((await page.locator('#detail article:focus').innerText()).includes(caseId))
    await page.locator('#detail summary').click()
    assert.ok((await page.locator('#detail').innerText()).includes(app))
    assert.equal(await page.locator('#detail img, a[href^="javascript"]').count(),0)
    await layout()
    await page.goBack()
    await page.waitForSelector('#portfolio h1:focus')
   }
   if(!live){
   await page.goto(pathToFileURL(path.join(output,'missing.html')).href)
   await page.waitForSelector('h1')
   assert.ok((await page.locator('#portfolio .stats').innerText()).includes('21 fresh'))
   assert.ok((await rows.last().innerText()).includes('never-verified'))
   assert.ok((await rows.last().innerText()).includes('0 fresh'))
   await layout()
   }
   for(const href of ['#standards','#decisions','#measures','#portfolio']){
    await page.locator('nav a[href="'+href+'"]').click()
    await page.waitForSelector('h1:focus')
    await layout()
    if(live && href==='#measures'){
     const metrics=await page.locator('#detail').innerText()
     assert.match(metrics,/Independently confirmed native deliveries · Unknown/)
     assert.match(metrics,/Eligible edits · 2/)
     assert.match(metrics,/Fresh deliveries · 2/)
    }
   }
   await page.close()
   const ref=await browser.newPage({viewport:{width,height},offline:true})
   for(const capture of ['summary','detail']){
   await ref.setViewportSize({width,height})
   const detail = proposed.split('<main>')[0] + `<main>‹ All applications<h1>Harbor Maintenance</h1>Application A · develop · Revision a83f21b
   <aside>Approved corrections · Web and iOS · 16 px body</aside>
   <h2>Platform coverage</h2><aside>Web 18/18 Verified</aside><aside>iOS 3/8 Partial evidence</aside>
   <h2>Approved design</h2><aside>Approved reference · Request title (required)</aside>
   <aside>Current implementation · Request title (required)</aside>
   <h2>Open decisions</h2>Required fields standard · Awaiting review</main>`
   const prefix = capture==='summary'?'':'app-'
   await ref.setContent(prefix?detail:proposed)
   await ref.screenshot({path:path.join(output,prefix+'proposal'+width+'.png')})
   await ref.setViewportSize({width:width*2+14,height:height+62})
   await ref.setContent(`<!doctype html><style>body{margin:0;display:flex;gap:14px;background:#ccdbdd}h1{font:600 16px "Segoe UI";color:white;background:#112e40;margin:0;height:62px;padding:12px}img{display:block}</style>`+
     [prefix+'proposal',capture].map((file,i)=>`<section><h1>${i?'Chromium · Fictional test':'Proposal · Reconstructed'}</h1><img src="${img(path.join(output,file+width+'.png'))}"></section>`).join(''))
   await ref.screenshot({path:path.join(output,prefix+'pair'+width+'.png')})
   }
   await ref.close()
   records.push({width,height,filters:5,links:live?4:6,comparisons:data.apps.reduce((n,a)=>n+a.comparisons.length,0)})
  }
  fs.writeFileSync(path.join(output,'validation.json'),JSON.stringify({version:browser.version(),records,errors}))
  assert.deepEqual(errors,[])
 } finally { await browser.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
