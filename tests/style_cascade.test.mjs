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

function observe(rows, {inline='',shadow=false,media=true,active=false}={}){
  const el={style:{getPropertyValue:()=>inline},matches:()=>true,getAnimations:()=>active?[1]:[]};
  const cssRules=rows.map(row=>({type:1,selectorText:row.selector,style:{
    getPropertyValue:()=>row.literal??row.value,getPropertyPriority:()=>row.important?'important':''}}));
  const document={styleSheets:[{cssRules,media:{mediaText:'screen'}}],
    querySelectorAll:s=>s==='#save'?[el]:s==='*'&&shadow?[{shadowRoot:{}}]:[]};
  const run=vm.runInNewContext(js+';styleCascade',{document,matchMedia:()=>({matches:media}),
    getComputedStyle:()=>({getPropertyValue:()=>'rgb(255, 255, 255)'})});
  return run([{selector:'#save',property:'color',candidates:rows}]);
}
test('hex values map to their browser RGB forms without merging different selectors',()=>{
  const result=observe([{selector:'button',value:'#000',literal:'rgb(0, 0, 0)'},
                        {selector:'.primary',value:'#ffffff',literal:'rgb(255, 255, 255)'}]);
  assert.equal(result.findings[0].winner,1);
  assert.equal(result.findings[0].matches.length,2);
});
test('author importance outranks an ID, then source order resolves equal specificity',()=>{
  const rows=[{selector:'#save',value:'red'},{selector:'.action',value:'navy',important:true},
              {selector:'.primary',value:'white',important:true}];
  assert.equal(observe(rows).findings[0].winner,2);
  for(const settings of [{inline:'yellow'},{active:true},{media:false}]){
    assert.equal(observe(rows,settings).findings[0].winner,null);
  }
  assert.equal(observe(rows,{shadow:true}).shadows,1);
});
test('ambiguous repeated declarations and unknown selector ranking stay unresolved',()=>{
  for(const selectors of [['.a','.a'],[':where(.a)'],['.a:hover'],['button, div']]){
    assert.equal(observe(selectors.map(selector=>({selector,value:'white'}))).findings[0].winner,null);
  }
});
