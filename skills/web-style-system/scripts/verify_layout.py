"""Opt-in balanced action pairs. Only numeric geometry and flags leave the browser."""
from math import ceil, isfinite


MEASURE_PAIR = """
function select(scope,selector) {
  try { return scope.querySelectorAll(selector) }
  catch (error) { if(error.name==='SyntaxError')return []; throw error }
}
function pair(group, policy) {
  const s=getComputedStyle(group), box=group.getBoundingClientRect();
  const inset=(style,side)=>parseFloat(style['padding'+side])+parseFloat(style['border'+side+'Width']);
  const left=box.left+inset(s,'Left'), right=box.right-inset(s,'Right');
  const canvas=document.createElement('canvas').getContext('2d');
  const order=[...group.querySelectorAll("button")];
  const buttons=policy.members.map(selector=>{
    const nodes=select(group,selector), n=nodes[0];
    if(nodes.length!==1 || (!n.childElementCount && !n.textContent.trim()))return null;
    const style=getComputedStyle(n), r=n.getBoundingClientRect(), range=document.createRange();
    if(style.textTransform!=='none'||style.writingMode!=='horizontal-tb'||!style.font ||
       !['::before','::after'].every(p=>['none','normal'].includes(getComputedStyle(n,p).content)))return null;
    range.selectNodeContents(n);
    const boxes=[...range.getClientRects()];
    canvas.font=style.font;
    canvas.letterSpacing=style.letterSpacing==='normal'?'0px':style.letterSpacing;
    canvas.wordSpacing=style.wordSpacing==='normal'?'0px':style.wordSpacing;
    const intrinsic=canvas.measureText(n.textContent.trim().replace(/\\s+/g,' ')).width;
    const nested=n.childElementCount ? buttonFacts(n) : null;
    if(n.childElementCount && !nested)return null;
    const content=nested ? r.width-inset(style,'Left')-inset(style,'Right')+
      parseFloat(style.paddingLeft)+parseFloat(style.paddingRight)-nested.clear[0]-nested.clear[1] : intrinsic;
    const extra=inset(style,'Left')+inset(style,'Right');
    const clear=Math.max(policy.clearance,parseFloat(style.outlineWidth)+parseFloat(style.outlineOffset));
    let clipLeft=0,clipTop=0,clipBottom=innerHeight,clipRight=innerWidth;
    for(let a=n.parentElement;a;a=a.parentElement){
      const st=getComputedStyle(a),rect=a.getBoundingClientRect();
      if(st.overflowX!=='visible'){clipLeft=Math.max(clipLeft,rect.left+a.clientLeft);clipRight=Math.min(clipRight,rect.left+a.clientLeft+a.clientWidth)}
      if(st.overflowY!=='visible'){clipTop=Math.max(clipTop,rect.top+a.clientTop);clipBottom=Math.min(clipBottom,rect.top+a.clientTop+a.clientHeight)}
    }
    return {x:r.x,y:r.y,w:r.width,h:r.height,intrinsic:content,extra,minimum:style.minWidth.endsWith('px')?parseFloat(style.minWidth):0,
      clearance:clear,lines:nested?nested.lines:new Set(boxes.map(z=>z.top)).size,
      clipped:Boolean(nested?.clipped)||r.left<left||r.right>right||n.scrollWidth>n.clientWidth||n.scrollHeight>n.clientHeight||
        boxes.some(z=>z.left<r.left||z.right>r.right||z.top<r.top||z.bottom>r.bottom),
      offscreen:r.left<0||r.right>innerWidth||r.top<0||r.bottom>innerHeight||!n.checkVisibility({opacityProperty:true,visibilityProperty:true}),
      focusSafe:r.left-clear>=clipLeft&&r.right+clear<=clipRight&&r.top-clear>=clipTop&&r.bottom+clear<=clipBottom,
      order:n.disabled||n.tabIndex!==0||n.closest('[inert]')?-1:order.indexOf(n)};
  });
  return {width:right-left,rtl:s.direction==='rtl',buttons};
}
"""


def number(x):
    return type(x) in (int,float) and isfinite(x)


def valid(policy):
    return (isinstance(policy,dict) and policy.get('layout') in ('auto','row','stack')
            and isinstance(policy.get('members'),list) and len(policy['members'])==2
            and all(isinstance(m,str) and m.strip() for m in policy['members'])
            and len(set(policy['members']))==2
            and all(number(policy.get(k)) and policy[k]>=0 for k in ('minTarget','gap','tolerance','clearance'))
            and policy['minTarget']>0)


def evaluate(policy, facts):
    if not valid(policy) or not isinstance(facts,dict) or not number(facts.get('width')) or facts['width']<=0:
        return None
    buttons=facts.get('buttons')
    if type(facts.get('rtl'))!=bool or not isinstance(buttons,list) or len(buttons)!=2:
        return None
    for b in buttons:
        if (not isinstance(b,dict) or not all(number(b.get(k)) for k in ('x','y','w','h','intrinsic','extra','minimum'))
                or not number(b.get('clearance')) or min(b['clearance'],b['extra'],b['minimum'],b['w'],b['h'])<0 or b['intrinsic']<=0
                or any(type(b.get(k))!=bool for k in ('clipped','offscreen','focusSafe'))
                or any(type(b.get(k))!=int for k in ('lines','order'))):
            return None
    target=policy['minTarget']
    minimum=max(max(target,b['minimum'],ceil(b['intrinsic']+b['extra'])) for b in buttons)
    required=2*minimum+policy['gap']
    tol=policy['tolerance']
    first,second=buttons
    left,right=(second,first) if facts['rtl'] else buttons
    horizontal=right['x']-left['x']-left['w']
    vertical=second['y']-first['y']-first['h']
    stack=vertical>=0
    problems=[]
    if stack:
        if policy['layout']=='row' or (policy['layout']=='auto' and required<=facts['width']):
            problems.append('avoidable stack')
    else:
        if policy['layout']=='stack' or required>facts['width']:
            problems.append('unsafe or unintended row')
        if any(abs(left[k]-right[k])>tol for k in ('y','h','w')):
            problems.append('unbalanced row')
        if horizontal<0:
            problems.append('overlap or reversed order')
    gap=vertical if stack else horizontal
    if abs(gap-policy['gap'])>tol or gap<sum(max(b['clearance'],policy['clearance']) for b in buttons):
        problems.append('gap or focus clearance')
    for i,b in enumerate(buttons):
        if b['order']!=i:
            problems.append('keyboard order')
        if b['lines']!=1:
            problems.append('wrapped or absent label')
        if b['clipped'] or b['intrinsic']+b['extra']>b['w']+tol:
            problems.append('clipping or insufficient label space')
        if b['offscreen'] or not b['focusSafe']:
            problems.append('visibility or focus clearance')
        if min(b['w'],b['h'])<target or b['w']<b['minimum']:
            problems.append('target size')
    return dict(schema='action-pair/1',facts=facts,required=required,gap=gap,
                arrangement='stack' if stack else 'row',problems=list(dict.fromkeys(problems)))


def apply(item, policy, facts):
    layout=evaluate(policy,facts)
    if not layout:
        if item['outcome']!='Adjust':
            item.update(outcome='Unverified',reason='Supply complete action pair measurements.')
        return
    item['layout']=layout
    problems=layout['problems']
    if problems:
        if item['outcome']!='Adjust':
            item['reason']=''
        item['outcome']='Adjust'
        item['reason']+=' Review '+', '.join(problems)+'.'
    item['reason']=(item['reason']+f" {layout['arrangement']}, {facts['width']:g}px available, "
                    f"{layout['required']:g}px required for a row.").strip()
