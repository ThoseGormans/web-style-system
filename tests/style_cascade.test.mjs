import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
const js=readFileSync(new URL('../skills/web-style-system/scripts/style_cascade.js',import.meta.url),'utf8');
function query(duration='0s'){
  const el={style:{getPropertyValue:()=>''},matches:()=>true};
  const candidates=['button','.go','#send'].map((selector,i)=>({selector,value:(14+i)+'px',important:false}));
  const cssRules=candidates.map(c=>({type:1,selectorText:c.selector,
    style:{getPropertyValue:()=>c.value,getPropertyPriority:()=>''}}));
  const document={styleSheets:[{cssRules}],querySelectorAll:s=>s==='#send'?[el]:[]};
  const getComputedStyle=()=>({getPropertyValue:()=>'16px',animationName:'none',transitionDuration:duration});
  const run=vm.runInNewContext(js+';styleCascade',{document,getComputedStyle});
  return run([{selector:'#send',property:'font-size',candidates}]).findings[0];
}
test('rank static rules when animation API is absent',()=>assert.equal(query().winner,2));
test('withhold the winner during a possible transition',()=>assert.equal(query('2s').winner,null));
