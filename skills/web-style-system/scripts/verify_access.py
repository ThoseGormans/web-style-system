"""Scoped DOM observations, deliberately separate from keyboard and AT review."""
from verify_layout import number

CONTRAST_MINIMUM = 4.5

# Criterion, priority for review, expected result. These are partial tests.
CHECKS={
    'name':('4.1.2','High','Give the control a programmatic name.'),
    'role':('4.1.2','High','Use the approved semantic role.'),
    'state':('4.1.2','High','Expose the approved expanded state.'),
    'label':('2.5.3','High','Include visible words in the accessible name.'),
    'relationships':('1.3.1','High','Resolve the naming and description references.'),
    'contrast':('1.4.3','High','Use 4.5 to 1 contrast for ordinary text.'),
    'target':('2.5.8','Medium','Provide 24 CSS pixels or review spacing and exceptions.'),
    'keyboard':('2.1.1','High','Provide a keyboard path and test activation.'),
    'visibleFocus':('2.4.7','High','Show a visible keyboard focus indicator.'),
    'obscured':('2.4.11','High','Keep the focused control in view.'),
    'heading':('1.3.1','Medium','Expose the expected heading level.'),
    'landmark':('1.3.1','Medium','Expose the expected main region.'),
    'alternative':('1.1.1','High','Provide an appropriate text alternative.'),
    'announcement':('4.1.3','Medium','Expose the status region and test announcements.'),
    'reflow':('1.4.10','High','Check horizontal overflow at 320 CSS pixels.'),
    'fit':('1.4.4','High','Keep text visible at the tested size.'),
    'modal':('4.1.2','High','Name the active modal.'),
}

MEASURE_ACCESS="""
function access(n,s,b,rule,fit){
  if(!n.checkVisibility({opacityProperty:true,visibilityProperty:true})||n.closest('[aria-hidden="true" i],[inert]'))return {};
  const modals=document.querySelectorAll('dialog:modal');
  if(modals.length && (modals.length!==1 || !modals[0].contains(n)))return {};
  const text=v=>(v||'').trim().replace(/\\s+/g,' ').toLowerCase();
  const ids=k=>textIds(n.getAttribute(k)).map(id=>document.getElementById(id));
  function textIds(v){return (v||'').trim().split(/\\s+/).filter(Boolean)}
  const labels=ids('aria-labelledby'), descriptions=ids('aria-describedby');
  const visible=text(n.innerText);
  const named=labels.length?text(labels.map(a=>a?.textContent).join(' ')):text(n.getAttribute('aria-label'));
  const button=n.matches('button')&&!n.hasAttribute('role');
  const disabled=n.matches(':disabled');
  const name=named||(button?visible:'')||text(n.title);
  const focused=n===document.activeElement;
  const tag=n.localName;
  const role=n.getAttribute('role')||({button:'button',main:'main',dialog:'dialog',output:'status'})[tag];
  const references=[...labels,...descriptions];
  const unwrap=v=>v.match(/^rgb\\((\\d+), (\\d+), (\\d+)\\)$/)?.slice(1).map(Number);
  function luminance(rgb){
    const [r,g,b]=rgb.map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
    return .2126*r+.7152*g+.0722*b;
  }
  function contrast(){
    const fg=unwrap(s.color),bg=unwrap(s.backgroundColor);
    if(!visible||!fg||!bg||n.childElementCount||disabled||s.textShadow!=='none'||s.webkitTextFillColor!==s.color||
       s.backgroundImage!=='none'||parseFloat(s.fontSize)>=(parseFloat(s.fontWeight)>=700?18.6667:24))return null;
    for(let a=n;a;a=a.parentElement){
      const cs=getComputedStyle(a);
      if(cs.opacity!=='1'||cs.filter!=='none'||cs.mixBlendMode!=='normal')return null;
    }
    const f=luminance(fg),g=luminance(bg);
    return (Math.max(f,g)+.05)/(Math.min(f,g)+.05);
  }
  const expanded=n.getAttribute('aria-expanded');
  const hit=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);
  function outline(){
    const ink=unwrap(s.outlineColor);
    if(!focused||!ink||parseFloat(s.outlineWidth)<=0||s.outlineStyle==='none'||parseFloat(s.outlineOffset)<0)return null;
    for(let a=n.parentElement;a;a=a.parentElement){
      const st=getComputedStyle(a),bg=unwrap(st.backgroundColor);
      if(st.backgroundImage!=='none'||st.opacity!=='1')return null;
      if(!bg){if(st.backgroundColor==='rgba(0, 0, 0, 0)')continue;return null}
      const x=luminance(ink),y=luminance(bg);
      return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)>=3?true:null;
    }
    return null;
  }
  const values={
    name: name?true:button&&!n.childElementCount?false:null,
    label: visible&&name?name.includes(visible):null,
    role:rule.role?role===rule.role:null,
    state:typeof rule.expanded==='boolean'?expanded===String(rule.expanded):null,
    relationships:references.length?references.every(a=>!!text(a?.textContent)):null,
    contrast:contrast(),target:b.width>=24&&b.height>=24?true:null,
    keyboard:button&&!disabled&&n.tabIndex>=0?true:null,
    visibleFocus:outline(),
    obscured:focused&&n.contains(hit)?true:null,
    heading:rule.level?tag==='h'+rule.level&&!n.hasAttribute('role')&&!!visible:null,
    landmark:role==='main'&&document.querySelectorAll('main,[role=main]').length===1?true:null,
    alternative:tag==='img'&&!n.closest('[aria-hidden=true]')&&!['presentation','none'].includes(role)?
      (text(n.alt)||named?true:n.hasAttribute('alt')?null:false):null,
    announcement:['status','alert'].includes(role)||['polite','assertive'].includes(n.getAttribute('aria-live'))?true:null,
    reflow:innerWidth===320&&document.documentElement.scrollWidth<=320?true:null,
    fit:fit?true:null,
    modal:n.matches('dialog:modal')?!!name:null
  };
  return Object.fromEntries(Object.keys(values).filter(k=>rule.access.includes(k)).map(k=>[k,values[k]]));
}
"""


def grade(keys,facts):
    if not isinstance(keys,list) or not keys or any(not isinstance(k,str) or k not in CHECKS for k in keys):
        keys=['unknown']
    results=[]
    for key in dict.fromkeys(keys):
        criterion,severity,action=CHECKS.get(key,('Unknown','Review','Review unsupported check.'))
        value=facts.get(key) if isinstance(facts,dict) and key in CHECKS else None
        if key=='contrast':
            value=value if number(value) and 1<=value<=21 else None
            passed=None if value is None else value>=CONTRAST_MINIMUM
        else:
            value=value if type(value)==bool else None
            passed=value
        status='Unverified' if passed is None else 'Match' if passed else 'Adjust'
        results.append(dict(check=key,criterion=criterion,severity=severity,observed=value,
                            status=status,action=action,method='DOM and computed style'))
    return results
