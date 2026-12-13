// Independent targeted checks for only the versioned specimens. No detector import.
'use strict';
const assert = require('node:assert/strict');

async function probe(page,id) {
  const visible = sel => page.locator(sel).isVisible();
  const value = page.locator('[data-role=value]');
  const box = sel => page.locator(sel).boundingBox();
  switch(id) {
    case 'D01': case 'D02': case 'H09':
      return !(await visible('h1'));
    case 'D03': case 'D04':
      return !(await page.getByRole('button',{name:'Save draft'}).isVisible());
    case 'D05': case 'D06': {
      if (id==='D05') assert.deepEqual(await page.locator('button:visible').allTextContents(),['Save draft','Export']);
      const backgrounds = await page.locator('button').evaluateAll(buttons=>buttons.map(b=>getComputedStyle(b).backgroundColor));
      assert.equal(backgrounds.length,2);
      return backgrounds[0] === backgrounds[1];
    }
    case 'D07': case 'D08': case 'H03': {
      const steps = [];
      while (steps.length < 4 && await page.locator('button:enabled').count()) {
        await page.keyboard.press('Tab');
        steps.push(await page.locator('button:focus').textContent());
        await page.keyboard.press('Enter');
      }
      assert.equal(await page.textContent('[data-role=status]'),'Desk');
      if (id !== 'D08') assert.match(steps[1],/^Confirm/);
      return id === 'D08' && steps.length>2;
    }
    case 'D09': case 'D10': case 'H02':
      return page.getByRole('textbox',{name:/^Repeat/}).isVisible();
    case 'D11': case 'D12':
      return visible('h2+h2');
    case 'D13': case 'D14': case 'H04':
      if (id==='D13') assert.ok(await page.getByRole('textbox',{name:'Pier 2'}).isVisible());
      return await value.count()===2 && await value.first().textContent() === await value.last().textContent();
    case 'D15': case 'D16': case 'D39': case 'D40': case 'H01': case 'H12': {
      const [a,b] = await Promise.all([value.first().boundingBox(),value.last().boundingBox()]);
      const pair = await box('[data-role=pair]');
      return b.y > a.y && pair.width>=a.width+b.width+20;
    }
    case 'D17': case 'D18': {
      const a = await value.first().boundingBox(), b = await value.last().boundingBox();
      return b.y-a.y-a.height>24;
    }
    case 'D19': case 'D20':
      return value.evaluate(n=>{
        const r=document.createRange();
        r.selectNodeContents(n);
        return r.getBoundingClientRect().right > n.getBoundingClientRect().right;
      });
    case 'D21': case 'D22': case 'H05': {
      assert.equal(await page.locator('article').count(),3);
      const sizes=await value.evaluateAll(nodes=>nodes.map(n=>parseFloat(getComputedStyle(n).fontSize)));
      if (id !== 'H05') {
        // The smaller 12px text fits one line. Its standard-size counterpart wraps.
        const middle = (await value.nth(1).boundingBox()).height;
        assert.equal(Math.round(middle/(1.4*sizes[1])),sizes[1]===12?1:2);
      }
      return sizes.some(px=>px!==(id==='H05'?18:16));
    }
    case 'D23': case 'D24': case 'H11': {
      const a=await value.first().boundingBox(),b=await value.last().boundingBox();
      return id==='H11'?a.x+a.width!==b.x+b.width:a.x!==b.x;
    }
    case 'D25': case 'D26': case 'H08':
      return await visible('input:required') && !(await page.textContent('label')).includes('(required)');
    case 'D27': case 'D28':
      assert.equal(await page.locator('[aria-invalid=true]').count(),2);
      assert.equal(await page.locator('[data-role=error]:visible').count(),2);
      return !await page.getByRole('textbox',{name:/Job/}).evaluate(n=>n.matches(':focus'));
    case 'D29': case 'D30':
      return page.getByRole('button',{name:'',exact:true}).isVisible();
    case 'D31': case 'D32': case 'H06':
      return value.evaluate(n=>{
        const color = getComputedStyle(n);
        const light = s => s.match(/[0-9]+/g).reduce((sum,t,i)=>{
          const c=Number(t)/255;
          return sum+[.2126,.7152,.0722][i]*(c<=.04045?c/12.92:((c+.055)/1.055)**2.4);
        },.05);
        return light(color.backgroundColor)/light(color.color)<4.5;
      });
    case 'D33': case 'D34': case 'H10':
      await page.keyboard.press('Tab');
      for (let i=0;i<2 && !(await page.locator('button:focus').count());i++) await page.keyboard.press('Tab');
      assert.equal(await page.locator('button:focus').count(),1);
      return page.locator('button').evaluate(n=>{
        // Chromium may compute a nonzero width even when the style suppresses painting.
        const s=getComputedStyle(n);
        return s.outlineStyle==='none' || parseFloat(s.outlineWidth)===0;
      });
    case 'D35': case 'D36': {
      const b=await box('button');
      return Math.min(b.width,b.height)<44;
    }
    case 'D37': case 'D38': case 'H07':
      if (id==='H07') assert.ok(await page.getByText('Pending',{exact:true}).isVisible());
      try { await page.locator('button').click({trial:true,timeout:700}); return false; }
      catch(err) { if (/intercepts pointer events/.test(err.message)) return true; throw err; }
    default: throw Error('Unknown case');
  }
}

module.exports = async function judge(page,origin,manifest) {
  const observations=[];
  for (const item of manifest) {
    const [width,height] = item.viewport.split('x').map(Number);
    await page.setViewportSize({width,height});
    const values=[];
    for (const proposed of [false,true]) {
      await page.goto('about:blank');
      await page.goto(origin+(item.id.startsWith('H')?'museum':'repair')+'.html#case='+item.id+'&proposed='+Number(proposed));
      assert.equal(await page.locator('main').getAttribute('data-review'),item.id);
      values.push(await probe(page,item.id));
    }
    observations.push({id:item.id,current:values[0],proposal:values[1]});
  }
  return observations;
};
