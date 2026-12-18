import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const collector=readFileSync(new URL('../skills/web-style-system/scripts/collect-dom.js',import.meta.url),'utf8');

function inspect(specs) {
  const html={tagName:'HTML',nodeType:1};
  const body={tagName:'BODY',nodeType:1,parentElement:html};
  html.children=[body];
  const nodes=specs.map(({tag='button',role,type,shadow=false,hidden=false,disabled=false,bad=false},index)=>({
    nodeType:1,tagName:tag.toUpperCase(),localName:tag,parentElement:body,hidden,disabled,bad,
    shadowRoot:shadow?{}:null,children:[],childNodes:[],textContent:'PRIVATE_NAME',
    get value(){throw Error('Do not read form values');},
    getAttribute(key){return {role,type,id:'PRIVATE_ID','aria-label':'PRIVATE_LABEL'}[key]??null;},
    hasAttribute(){return false;},
    getBoundingClientRect(){return {x:10,y:index*50,width:80,height:hidden?0:44};}
  }));
  body.children=nodes;
  const document={documentElement:html,readyState:'complete',fonts:{status:'loaded'},
    querySelectorAll(selector){
      if(selector==='*')return [html,body,...nodes];
      return nodes.filter(n=>['button','input','p'].includes(n.localName)||n.getAttribute('role')==='button');
    }};
  const getComputedStyle=node=>({
    display:node.hidden?'none':'block',visibility:'visible',opacity:'1',
    getPropertyValue(property){
      if(node.bad&&property==='font-family')return 'url(file:///PRIVATE_PATH)';
      return ({'font-family':'"Open Sans", sans-serif','color':'rgb(0, 0, 0)',
        'background-color':'rgba(0, 0, 0, 0)','display':'inline-flex','text-align':'center',
        'align-items':'center','justify-content':'center','aspect-ratio':'16 / 9'})[property]??'16px';
    }
  });
  const window={innerWidth:390,innerHeight:844,devicePixelRatio:1,scrollX:0,scrollY:0};
  return JSON.parse(JSON.stringify(vm.runInNewContext(collector,{document,window,getComputedStyle})));
}

test('all repeated buttons survive truncation of the generic sample',()=>{
  const sample=inspect([...Array(502).fill({tag:'p'}),...Array(503).fill({})]);
  assert.equal(sample.captured,500);
  assert.equal(sample.truncated,true);
  const inventory=sample.buttonInventory;
  assert.equal(inventory.schemaVersion,'button-inventory/1');
  assert.equal(inventory.scanned,503);
  assert.equal(inventory.captured,503);
  assert.equal(inventory.truncated,false);
  assert.deepEqual(inventory.gaps,[]);
  assert.equal(new Set(inventory.buttons.map(row=>row.selector)).size,503);
  const last=inventory.buttons.at(-1);
  assert.equal(last.selector,'html > body:nth-of-type(1) > button:nth-of-type(503)');
  assert.equal(last.visible,true);
  assert.equal(last.styles['padding-left'],'16px');
  assert.equal(last.styles['align-items'],'center');
  assert.equal(last.styles['text-align'],'center');
  assert.equal(last.styles['font-family'],'"Open Sans", sans-serif');
  assert.doesNotMatch(JSON.stringify(sample),/PRIVATE_/);
});

test('native and role buttons appear once each, including disabled, hidden and image controls',()=>{
  const sample=inspect([{role:'button',disabled:true},{tag:'div',role:' BUTTON '},
    {tag:'a',role:'button'},{hidden:true},...['SUBMIT','reset','image','button','text'].map(type=>({tag:'input',type}))]);
  const inventory=sample.buttonInventory;
  assert.equal(inventory.scanned,8);
  assert.equal(inventory.buttons[0].visible,true);
  assert.equal(inventory.buttons[0].selector,sample.components[0].selector);
  assert.deepEqual(inventory.buttons[0].bounds,sample.components[0].bounds);
  assert.equal(inventory.buttons[1].role,'button');
  assert.equal(inventory.buttons[3].visible,false);
  assert.equal(inventory.buttons[3].bounds,null);
  assert.deepEqual(inventory.buttons[3].styles,{});
  assert.deepEqual(inventory.buttons.slice(4).map(b=>b.inputType),['submit','reset','image','button']);
  assert.deepEqual(inventory.gaps,[]);
  assert.doesNotMatch(JSON.stringify(sample),/PRIVATE_/);
});

test('frames, shadow hosts, unsupported embeds and incomplete style reads cause structural gaps',()=>{
  for(const [node,gap] of [[{tag:'iframe'},'frame'],[{tag:'frame'},'frame'],
      [{tag:'div',shadow:true},'shadow-root'],[{tag:'x-control'},'unsupported-host'],
      [{tag:'embed'},'unsupported-host'],[{bad:true},'unsupported-style']]){
    const sample=inspect([{},node]);
    assert.ok(sample.buttonInventory.gaps.includes(gap),gap);
    assert.doesNotMatch(JSON.stringify(sample),/PRIVATE_/);
  }
});

test('no buttons is an explicit complete count for this document only',()=>{
  const sample=inspect([{tag:'input',type:'text'},{tag:'p'}]);
  assert.deepEqual(sample.buttonInventory,{schemaVersion:'button-inventory/1',scanned:0,
    captured:0,truncated:false,gaps:[],buttons:[]});
});
