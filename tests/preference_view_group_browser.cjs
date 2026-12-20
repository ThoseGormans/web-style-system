// Offline fictional two-rule recommendation. Run as for preference_view_browser.cjs.
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const path=require('node:path'),fs=require('node:fs')
const {pathToFileURL}=require('node:url')
const {execFileSync}=require('node:child_process')
const dir=path.resolve(process.argv[2])
const file=name=>path.join(dir,name+'.png')
fs.mkdirSync(dir)

async function compare(browser,page,viewport) {
  const ref=await browser.newPage({viewport,offline:true})
  const side=name=>'<section>'+name+'<img src="data:image/png;base64,'+fs.readFileSync(file(name.toLowerCase())).toString('base64')+'"></section>'
  await ref.setContent(`<style>body{margin:0;background:#f2f5f5;color:#112e40;font:16px/1.45 Segoe UI}
    header{padding:18px;background:#112e40;color:white}main{padding:16px;max-width:900px;margin:auto}
    section,button{padding:12px;background:white;border:1px solid #ccdbdd;border-radius:10px;font:inherit;margin:5px 0}
    aside{display:grid;gap:12px;grid-template-columns:1fr 1fr}img{width:100%}h1{font-size:24px}
    @media(max-width:620px){aside{display:block}}</style>
    <header>Design review · Papertrail • Web</header><main><h1>Orders • Secondary details</h1>
    Applies to Orders and History<p>Verify only • Source changes off</p>
    <aside>${side('Current')}${side('Proposed')}</aside>
    <strong>Prohibit inline and require navigation?</strong>
    <p>Read details on a separate page. History has a navigation exception until January 2030.</p>
    Changing navigation needs separate work approval.<br>
    <button>Change a choice</button> <button>Defer</button> Included ✓
    <p><button>Approve shown choices</button> <button>Review evidence and limits</button>`)
  const images=await Promise.all([ref,page].map(p=>p.screenshot({fullPage:true})))
  await ref.setViewportSize({...viewport,width:2*viewport.width+12})
  await ref.setContent('<style>body{display:flex;margin:0;gap:12px;background:#ccdbdd}section{font:bold 16px Segoe UI;background:#112e40;color:white}p{margin:10px}img{display:block}</style>'+images.map((im,i)=>'<section><p>'+(i?'Chromium • fictional':'Proposal • reconstructed')+'</p><img src="data:image/png;base64,'+im.toString('base64')+'"></section>').join(''))
  await ref.screenshot({path:file('pair-dual'+viewport.width),fullPage:true})
  await ref.close()
}

;(async()=>{
  const browser=await chromium.launch({executablePath:process.env.WSS_CHROMIUM_BINARY,chromiumSandbox:true})
  try {
    const proof=await browser.newPage({viewport:{width:315,height:112},offline:true})
    for(const name of ['current','proposed']){
      await proof.setContent(`<style>body{margin:12px;font:16px/1.6 Segoe UI;color:#112e40}button{float:right;color:#005e54;background:white;border:1px solid;padding:4px;font:inherit}</style>
        <button>${name==='current'?'Hide details':'Back to list'}</button><b>Order 142</b><p>Delivery · Thursday<br>Notes · Leave at desk</p>`)
      await proof.screenshot({path:file(name)})
    }
    await proof.close()
    execFileSync(process.argv[3],['-B',path.join(__dirname,'preference_view_group_test.py'),'--fixture',dir])
    for(const [width,height] of [[320,710],[390,844],[1280,900]]){
      const viewport={width,height}
      const page=await browser.newPage({viewport,offline:true})
      const errors=[]
      page.on('pageerror',e=>errors.push(e.message))
      page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push('Unexpected request')})
      await page.goto(pathToFileURL(path.join(dir,'dual.html')).href)
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
      assert.equal(await page.locator('[data-choice]').count(),1)
      assert.equal(await page.locator('img').evaluateAll(xs=>xs.filter(x=>x.naturalWidth).length),2)
      assert.deepEqual(await page.locator('h3').allTextContents(),['Prohibited · inline','Required · navigation'])
      assert.match(await page.locator('article').innerText(),/Archive migration/)
      await compare(browser,page,viewport)
      const status=page.locator('[role=status]')
      await page.locator('#approve').click()
      assert.ok((await status.innerText()).includes('a'.repeat(64)))
      for(const action of ['change','defer']){
        const button=page.locator('[data-action='+action+']')
        await button.focus()
        await page.keyboard.press('Enter')
        assert.match(await status.innerText(),new RegExp(action+' details-55a111f1d10c and details-1dc3cf5462db','i'))
        assert.ok(await status.evaluate(el=>el===document.activeElement))
        assert.ok(await page.locator('#approve').isDisabled())
        assert.match(await page.locator('#count').innerText(),/^0 unchanged/)
      }
      assert.deepEqual(errors,[])
      console.log(width,'passed',browser.version())
      await page.close()
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
