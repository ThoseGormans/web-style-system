// Run in an empty private output directory with the approved Python and Chromium binaries.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs'), path = require('node:path')
const { pathToFileURL } = require('node:url')
const dir = path.resolve(process.argv[2])
fs.mkdirSync(dir)
const file = name => path.join(dir, name + '.png')
const data = name => 'data:image/png;base64,' + fs.readFileSync(file(name)).toString('base64')
// Reconstructed text proposal, independent of implementation styles and HTML.
function reference(review) {
  return `<style>*{box-sizing:border-box}body{margin:0;background:#f2f5f5;color:#112e40;font:16px/1.45 Segoe UI}
  header{padding:18px;background:#112e40;color:white}main{padding:16px;max-width:900px;margin:auto}
  section,button{padding:12px;background:white;border:1px solid #ccdbdd;border-radius:10px;font:inherit;margin:5px 0}
  aside{display:grid;gap:12px;grid-template-columns:1fr 1fr}img{width:100%}strong{color:#005e54}h1{font-size:24px}
  @media(max-width:620px){aside{display:block}}</style>` + (review ?
    `<header>Design review · Harbor • Web</header><main><h1>Orders • Secondary details</h1>
    Applies to 3 list views • 1 role unavailable<p>Verify only • Source changes off • Existing exceptions preserved</p>
    <aside><section>Current<img src="${data('current')}"></section><section>Proposed<img src="${data('proposed')}"></section></aside>
    <strong>Require inline details in these lists?</strong><p>People can read details without leaving the list.</p>
    This would change navigation. Separate work approval needed.<br><button>Change a choice</button> <button>Defer</button> Included ✓
    <p>Existing inline (required) labels • Keep existing approval</p>
    <button>Approve shown choices</button> <button>Review evidence and limits</button>` :
    `<header>Papertrail • Ordinary edit</header><main><h1>Needs adjustment</h1>
    Inline details appeared in Orders. Use the approved details page.
    <section>1 shared cause • 3 affected views • 2/3 tested • 1 unverified</section>
    Source unchanged <button>Compare</button> <button>Affected views</button>`)
}
;(async () => {
  const b = await chromium.launch({executablePath:process.env.WSS_CHROMIUM_BINARY, chromiumSandbox:true})
  try {
    const proof = await b.newPage({viewport:{width:315,height:112},offline:true})
    for (const expanded of [false,true]) {
      await proof.setContent(`<style>body{margin:12px;font:16px/1.6 Segoe UI;color:#112e40}button{float:right;color:#005e54;background:white;border:1px solid;padding:4px;font:inherit}</style>
      <button>${expanded?'Hide':'View'} details</button><b>Order 142</b><p>${expanded?'Delivery · Thursday<br>Notes · Leave at desk':'Opens another page'}</p>`)
      await proof.screenshot({path:file(expanded?'proposed':'current')})
    }
    await proof.close()
    require('node:child_process').execFileSync(process.argv[3],['-B',path.join(__dirname,'preference_view_fixture.py'),dir])
    for (const [width,height] of [[320,710],[390,844],[1280,900]]) {
      const viewport={width,height}
      const page=await b.newPage({viewport,offline:true})
      const errors=[]
      page.on('pageerror',e=>errors.push(e.message))
      page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push('Unexpected request')})
      const check=async()=>assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
      for(const mode of ['review','result','hostile']){
        const review=mode==='review'
        await page.goto(pathToFileURL(path.join(dir,mode+'.html')).href)
        await check()
        assert.equal(await page.locator('img[src=x]').count(),0)
        if(mode!=='hostile'){
          const id=mode+width
          const ref=await b.newPage({viewport,offline:true})
          await ref.setContent(reference(review))
          const images=await Promise.all([ref,page].map(p=>p.screenshot({fullPage:true})))
          await ref.setViewportSize({width:2*width+12,height})
          await ref.setContent('<style>body{display:flex;margin:0;gap:12px;background:#ccdbdd}section{font:bold 16px Segoe UI;background:#112e40;color:white}p{margin:10px}img{display:block}</style>'+images.map((im,i)=>'<section><p>'+(i?'Chromium • fictional':'Proposal • reconstructed')+'</p><img src="data:image/png;base64,'+im.toString('base64')+'"></section>').join(''))
          await ref.screenshot({path:file('pair-'+id),fullPage:true})
          await ref.close()
        }
        await page.keyboard.press('Tab')
        assert.equal(await page.evaluate(()=>document.activeElement.tagName),mode==='result'?'SUMMARY':'BUTTON')
        if(mode==='result'){
          await page.keyboard.press('Enter')
          assert.equal(await page.locator('details[open] h3').count(),3)
          assert.equal(await page.locator('progress').getAttribute('value'),'2')
        } else {
          assert.equal(await page.locator('img').evaluateAll(xs=>xs.filter(x=>x.naturalWidth).length),2)
          if(review){
            await page.locator('#approve').click()
            assert.match(await page.locator('[role=status]').innerText(),/d{64}/)
            await page.locator('[data-action=defer]').click()
          } else await page.keyboard.press('Enter')
          assert.ok(await page.locator('#approve').isDisabled())
          assert.equal(await page.locator('[role=status]:focus').count(),1)
          assert.match(await page.locator('[role=status]').innerText(),/No decision recorded/)
        }
        await page.addStyleTag({content:'*{font-size:24px!important}'})
        await page.evaluate(()=>document.documentElement.dir='rtl')
        await check()
      }
      for(const [mode,name] of [['rollback','Restore v1'],['disable','Disable preferences']]){
        await page.goto(pathToFileURL(path.join(dir,mode+'.html')).href)
        await check()
        assert.equal(await page.locator('[data-action]').count(),0)
        for (const term of ['Earlier task','Compact','16px']) assert.ok(await page.getByText(term,{exact:false}).isVisible())
        await page.getByRole('button',{name}).click()
        assert.ok((await page.locator('[role=status]').innerText()).includes(name))
      }
      await page.goto(pathToFileURL(path.join(dir,'replacement.html')).href)
      await check()
      assert.ok(await page.getByText('Guest • Default view').isVisible())
      assert.ok(await page.getByText('Existing details page').isVisible())
      assert.equal(await page.locator('[data-action=defer]').count(),1)
      await page.screenshot({path:file('replacement'+width),fullPage:true})
      await page.locator('[data-action=defer]').click()
      assert.ok(await page.locator('#approve').isDisabled())
      assert.match(await page.locator('#count').innerText(),/^0 unchanged/)
      assert.deepEqual(errors,[])
      console.log(width,'passed',b.version())
      await page.close()
    }
  } finally {await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
