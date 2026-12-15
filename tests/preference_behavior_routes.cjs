// Independent delivery and lifecycle evidence. Never a native editor receipt.
const {chromium}=require('playwright')
const assert=require('node:assert/strict')
const origin='http://127.0.0.1:9894'
const stages=['Draft','Saved','Pending sync','Synced','Synced']
function documentFor(path) {
  const list=path==='/orders.html'
  return `<!doctype html><html lang="en"><meta charset="utf-8"><title>Order</title>
  <style>body{font:16px/1.5 Arial,sans-serif;color:#122e41;background:#f2f6f5}
  a{color:#005951}button{font:inherit;padding:.7rem}</style>
  <h1>${list?'Orders':'Order 142'}</h1><output></output>
  ${list?`<a href="/details.html">View details ›</a>
  <button popovertarget="filters">Filter</button><aside popover id="filters">Active</aside>
  <label>Date <input type="date"></label><button id="advance">Advance fictional state</button>`:
    '<article>Delivery Thursday</article><a href="/orders.html">Return to list</a>'}
  <script>
    function show(){
      document.querySelector('output').textContent=['Draft','Saved','Pending sync','Synced'][Number(sessionStorage.step||0)]
    }
    show()
    document.querySelector('#advance')?.addEventListener('click',()=>{
      sessionStorage.step=String(Number(sessionStorage.step||0)+1)
      show()
    })
  </script></html>`
}
async function run(){
  const browser=await chromium.launch({executablePath:process.env.WSS_CHROMIUM_BINARY,headless:true})
  try {
    assert.match(browser.version(),/^151\./)
    for(const width of [320,390,1280]){
      const context=await browser.newContext({viewport:{width,height:844},serviceWorkers:'block'})
      const denied=[]
      await context.route('**/*',route=>{
        const req=route.request(),url=new URL(req.url())
        if(req.method()!=='GET'||!req.isNavigationRequest()||url.origin!==origin||
           !['/orders.html','/details.html'].includes(url.pathname)||url.search){
          denied.push(req.resourceType())
          return route.abort()
        }
        return route.fulfill({contentType:'text/html',body:documentFor(url.pathname)})
      })
      const page=await context.newPage()
      await page.goto(origin+'/orders.html')
      for(const [i,state] of stages.entries()){
        if(i===4)await page.reload()
        else if(i)await page.locator('#advance').click()
        assert.equal(await page.locator('output').textContent(),state)
        assert.equal(await page.locator('article').count(),0)
        await page.locator('button[popovertarget]').click()
        assert.ok(await page.locator('#filters').isVisible())
        await page.keyboard.press('Escape')
        assert.ok(await page.locator('#filters').isHidden())
        await page.getByLabel('Date').fill('2026-01-05')
        assert.equal(await page.getByLabel('Date').inputValue(),'2026-01-05')
        assert.equal(await page.locator('article').count(),0)
        await page.evaluate(()=>{window.listDocument=true})
        const link=page.getByRole('link')
        await Promise.all([page.waitForURL(origin+'/details.html'),i%2?link.click():link.press('Enter')])
        assert.equal(await page.evaluate(()=>window.listDocument),undefined)
        assert.equal(await page.locator('output').textContent(),state)
        assert.equal(await page.locator('article').innerText(),'Delivery Thursday')
        assert.ok(await page.locator('article').isVisible())
        await Promise.all([page.waitForURL(origin+'/orders.html'),page.getByRole('link').press('Enter')])
        assert.equal(await page.locator('output').textContent(),state)
      }
      assert.deepEqual(denied,[])
      await context.close()
      console.log(width,'PASS five states with routed view, date, drawer and keyboard return')
    }
  } finally {await browser.close()}
}
run().catch(error=>{console.error(error);process.exitCode=1})
