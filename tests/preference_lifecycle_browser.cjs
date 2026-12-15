// Controlled fixture checks. No application storage, external requests or real submissions.
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
const {pathToFileURL}=require('node:url')
const fixture=pathToFileURL(path.join(__dirname,'preference_lifecycle.html')).href
const out=path.resolve(process.argv[2])
fs.mkdirSync(out)
const stages=['Draft','Saved locally','Pending sync','Synced','Synced']
async function check(page,index,size,width){
  const q=selector=>page.locator(selector)
  assert.equal(await page.getByRole('status').innerText(),stages[index])
  assert.equal(await q('label[for=recipient]').innerText(),'Recipient (required)')
  assert.ok(await q('#recipient').evaluate(n=>n.required && n.labels.length===1))
  assert.equal(await q('#recipient').inputValue(),'Fictional recipient')
  assert.equal(await q('#save').isDisabled(),index!==0)
  assert.equal(await q('#sync').isEnabled(),index===1)
  assert.equal(await q('#size').inputValue(),'10')
  assert.equal(await q('#range').innerText(),'1–10 of 12')
  assert.equal(await q('bdi').innerText(),'1.234,50 €')
  assert.equal(await q('nav a').getAttribute('href'),'#order')
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
  assert.ok(await q('h1').evaluate(n=>n.scrollWidth<=n.clientWidth))
  assert.equal(await q('body').evaluate(n=>getComputedStyle(n).fontSize),size+'px')
  assert.equal(await q('body').evaluate(n=>getComputedStyle(n).backgroundColor),
    size===16?'rgb(242, 245, 245)':'rgb(17, 46, 64)')
  assert.ok(await page.evaluate(()=>matchMedia('(prefers-reduced-motion:reduce)').matches))
  await q('#review').focus()
  await page.keyboard.press('Enter')
  assert.equal(await page.evaluate(()=>document.activeElement.id),'cancel')
  await page.keyboard.press('Tab')
  assert.equal(await page.evaluate(()=>document.activeElement.id),'ok')
  const a=await q('#cancel').boundingBox(),b=await q('#ok').boundingBox()
  assert.ok(a.y+a.height<=b.y || a.x+a.width<=b.x || b.x+b.width<=a.x)
  assert.ok(await q('dialog button').evaluateAll(nodes=>nodes.every(n=>
    n.scrollWidth<=n.clientWidth && n.scrollHeight<=n.clientHeight && n.clientHeight>=44)))
  await page.keyboard.press('Escape')
  assert.equal(await page.evaluate(()=>document.activeElement.id),'review')
  assert.ok(await q('dialog').isHidden())
  await page.screenshot({path:path.join(out,[width,size,index].join('-')+'.png'),fullPage:true})
}
;(async()=>{
  const b=await chromium.launch({executablePath:process.env.WSS_CHROMIUM_BINARY,chromiumSandbox:true})
  try{
    for(const width of [320,390,1280]) for(const size of [16,20]){
      const page=await b.newPage({offline:true,viewport:{width,height:900},reducedMotion:'reduce',
        colorScheme:size===16?'light':'dark',locale:'de-DE'})
      const failures=[]
      page.on('pageerror',e=>failures.push(e.message))
      page.on('request',r=>{if(r.url()!==fixture)failures.push('unexpected request')})
      await page.addInitScript(size=>{
        document.addEventListener('DOMContentLoaded',()=>{
          document.documentElement.style.fontSize=size+'px'
          document.documentElement.dir=size===20?'rtl':'ltr'
        })
      },size)
      await page.goto(fixture)
      await page.locator('#save').click()
      assert.equal(await page.evaluate(()=>document.activeElement.id),'recipient')
      assert.equal(await page.locator('#hint').innerText(),'Enter a recipient')
      await page.locator('#recipient').fill('Fictional recipient')
      await page.locator('#size').selectOption('10')
      const file=page.locator('#upload')
      await file.setInputFiles({name:'local.txt',mimeType:'text/plain',buffer:Buffer.from('fixture')})
      assert.equal(await page.locator('#preview').innerText(),'Attachment selected')
      await file.setInputFiles([])
      assert.equal(await page.locator('#preview').innerText(),'No attachment')
      await check(page,0,size,width)
      await page.locator('#save').click()
      await check(page,1,size,width)
      await page.locator('#sync').click()
      await check(page,2,size,width)
      await page.getByText('Simulate completion').click()
      await check(page,3,size,width)
      await page.reload()
      await check(page,4,size,width)
      await page.emulateMedia({media:'print'})
      assert.ok(await page.locator('nav').isHidden())
      assert.ok(await page.locator('h1').isVisible())
      assert.deepEqual(failures,[])
      await page.close()
      console.log(width,size,b.version(),stages.length,'stages passed')
    }
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
