import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const source=readFileSync(new URL('../skills/web-style-system/scripts/collect-dom.js',import.meta.url),'utf8');
const measure=source.slice(source.indexOf('  function buttonFacts('),source.indexOf('  // END button geometry'));
const rect=(left,top,width,height)=>({left,top,width,height,right:left+width,bottom:top+height});

function inspect(label,{icon=false,width=120,disabled=false,clip=false,size=16,offset=0,clipper=null}={}) {
  const css={display:'flex',visibility:'visible',opacity:'1',writingMode:'horizontal-tb',font:size+'px sans-serif',
    transform:'none',clipPath:'none',content:'none',textTransform:'none',overflowX:clip?'hidden':'visible',overflowY:'visible'};
  for(const side of ['Left','Right','Top','Bottom']){
    css['padding'+side]=['Left','Right'].includes(side)?'16px':'10px';
    css['border'+side+'Width']='2px';
  }
  const height=Math.max(44,24+size), textWidth=label.length*6;
  const start=(width-textWidth-(icon?(label?24:16):0))/2;
  const childNodes=[];
  if(icon)childNodes.push({nodeType:1,matches:()=>true,getBoundingClientRect:()=>rect(start,height/2-8+offset,16,16)});
  if(label)childNodes.push({nodeType:3,data:' '+label+' '});
  const n={parentElement:clipper,childNodes,disabled,clientWidth:width-4,scrollWidth:width-4,localName:'button',
    getBoundingClientRect:()=>rect(0,0,width,height)};
  const document={fonts:{status:'loaded'},createRange:()=>({
    setStart(_,i){assert.equal(i,1)},setEnd(_,i){assert.equal(i,label.length+1)},
    getClientRects:()=>[rect(start+(icon?24:0),(height-size)/2,textWidth,size)]
  }),createElement:()=>({getContext:()=>({measureText(value){
    assert.equal(value,label);
    return {width:textWidth,actualBoundingBoxLeft:0,actualBoundingBoxRight:textWidth};
  }})})};
  return vm.runInNewContext(measure+'\nbuttonFacts(n)',{document,n,getComputedStyle:el=>clipper&&el===clipper?{...css,overflowX:'hidden'}:css});
}

for(const [name,label,options] of [
  ['short','OK'],['long','Save all selected documents!',{width:240}],['icon','',{icon:true}],
  ['full width','Send →',{width:360}],['pair left','Cancel'],['pair right','Delete'],
  ['loading','Saving…',{icon:true,disabled:true}],['disabled','Remove',{disabled:true}],
  ['localized','¿Guardar?'],['enlarged','Save',{size:32}]
])test('Synthetic button geometry · '+name,()=>{
  const f=inspect(label,options);
  assert.equal(f.clear[0],f.clear[1]);
  assert.equal(f.clear[2],f.clear[3]);
  assert.equal(f.clear[0],(f.width-4-label.length*6-(options?.icon?(label?24:16):0))/2);
  assert.equal(f.gap,options?.icon&&label?8:null);
  assert.equal(f.overflow,false);
});
test('Synthetic negative controls',()=>{
  assert.equal(inspect('...',{icon:true,offset:4}).iconOffset,4);
  const f=inspect('Too long!',{width:40,clip:true});
  assert.ok(f.clipped&&f.overflow);
});

test('Clipping starts at the ancestor padding edge, inside its border',()=>{
  const clipper={clientLeft:8,clientTop:0,clientWidth:30,clientHeight:44,
    getBoundingClientRect:()=>rect(48,0,46,44)};
  assert.equal(inspect('OK',{clipper}).clipped,true);
});
