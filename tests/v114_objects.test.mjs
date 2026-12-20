import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const source=readFileSync(new URL('../skills/web-style-system/scripts/collect-dom.js',import.meta.url),'utf8');
function run(anchors) {
  const html={tagName:'HTML',nodeType:1};
  const body={tagName:'BODY',nodeType:1,parentElement:html};
  html.children=[body];
  body.children=anchors.map((token,index)=>({
    nodeType:1, tagName:index===anchors.length-1?'BUTTON':'A', parentElement:body,
    childNodes:[],children:[],textContent:'PRIVATE_TEXT',hasAttribute(){return false;},
    getAttribute(key){return {'data-wss-object':token,'aria-label':'PRIVATE_NAME',id:'PRIVATE_ID'}[key]??null;},
    getBoundingClientRect(){return {x:0,y:50*index,width:120,height:44};}
  }));
  const document={documentElement:html,readyState:'complete',fonts:{status:'loaded'},
    querySelectorAll(query){return query==='*'?[html,body,...body.children]:body.children;}};
  const getComputedStyle=()=>({display:'block',opacity:'1',visibility:'visible',
    getPropertyValue(key){return key==='display'?'inline-flex':'16px';}});
  const window={innerWidth:370,innerHeight:800,devicePixelRatio:1,scrollX:0,scrollY:0};
  return JSON.parse(JSON.stringify(vm.runInNewContext(source,{document,window,getComputedStyle})));
}

test('uncapped census covers buttons and non-button objects after 500 generic examples',()=>{
  const result=run([...Array(500).fill(null),'more','save']);
  assert.equal(result.captured,500);
  assert.equal(result.truncated,true);
  assert.equal(result.componentInventory.captured,501);
  assert.equal(result.componentInventory.truncated,false);
  assert.equal(result.componentInventory.components.at(-1).anchor,'more');
  const button=result.buttonInventory.buttons[0];
  assert.equal(button.anchor,'save');
  assert.equal(button.buttonFacts,null); // Unsupported text measurement remains explicit.
  assert.doesNotMatch(JSON.stringify(result),/PRIVATE_/);
});

test('duplicate and invalid optional anchors remain unresolved without exposing values',()=>{
  for (const anchors of [['same','same'],['PRIVATE_+INVALID',null]]) {
    const result=run(anchors);
    assert.ok(result.componentInventory.gaps.length || result.buttonInventory.gaps.length);
    assert.doesNotMatch(JSON.stringify(result),/PRIVATE_/);
  }
});
