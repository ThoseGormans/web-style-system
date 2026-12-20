// Read only the selected CSS properties on a sanitized Verify page.
// Never export text, URLs, runtime selectors, or custom property contents.
function styleCascade(probes) {
  const sheets=[...document.styleSheets,...(document.adoptedStyleSheets||[])];
  let incomplete=false, order=0, runtime=0;
  const rules=[];
  // CSSOM serializes opaque hex colors as rgb(). Never evaluate page-supplied CSS.
  function sameValue(source,literal){
    if(source===literal)return true;
    if(!/^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/i.test(source))return false;
    const hex=source.length===4 ? source.slice(1).split('').map(x=>x+x).join('') : source.slice(1);
    return 'rgb('+hex.match(/../g).map(x=>parseInt(x,16)).join(', ')+')'===literal;
  }
  function walk(sheet) {
    try {
      if(sheet.disabled || (sheet.media?.mediaText && !matchMedia(sheet.media.mediaText).matches))return;
      for(const rule of sheet.cssRules) {
        if(rule.type===1) {
          if(rule.cssRules?.length) incomplete=true;
          rules.push({rule,order:order++});
        } else if(rule.type===4) {
          if(matchMedia(rule.conditionText).matches) walk(rule);
        } else if(rule.type===12) {
          if(CSS.supports(rule.conditionText))walk(rule);
        } else if(rule.type===3||rule.cssRules) incomplete=true;
      }
    } catch {incomplete=true}
  }
  for(const sheet of sheets) walk(sheet);
  let shadows=0;
  for(const n of document.querySelectorAll('*'))if(n.shadowRoot)shadows++;
  runtime=document.querySelectorAll('style,[style]').length;
  const findings=probes.map(({selector,property,candidates})=>{
    try {
      const nodes=document.querySelectorAll(selector);
      if(nodes.length!==1)return null;
      const el=nodes[0], css=getComputedStyle(el);
      const value=css.getPropertyValue(property);
      if(!value||property.startsWith('--')||/url\(|["'<>]|@|[\\/]/i.test(value)||value.length>100)return null;
      const matches=[];
      let uncertain=incomplete || el.style.getPropertyValue(property)!=='' ||
        (typeof el.getAnimations==='function' ? el.getAnimations().length>0 :
         css.animationName!=='none'||css.transitionDuration!=='0s') || sheets.some(s=>s.ownerNode?.localName==='link' && !s.href);
      for(const {rule,order} of rules) {
        const literal=rule.style.getPropertyValue(property);
        if(!literal||!el.matches(rule.selectorText)) continue;
        // Rank only an unambiguous, simple author cascade. Other contexts need browser inspection.
        const simple=/^(?:[a-zA-Z][\w-]*|\*)?(?:[.#][\w-]+)*$/;
        const indices=candidates.flatMap((c,i)=>c.selector===rule.selectorText &&
          sameValue(c.value,literal) && !!c.important===(rule.style.getPropertyPriority(property)==='important')?[i]:[]);
        if(indices.length!==1||!simple.test(rule.selectorText)||/^(inherit|revert|unset|initial)/.test(literal)) {
          uncertain=true;
          continue;
        }
        const index=indices[0];
        const rank=[+!!candidates[index].important,(rule.selectorText.match(/#/g)||[]).length,
          (rule.selectorText.match(/\./g)||[]).length,+/^[a-z]/i.test(rule.selectorText),order];
        matches.push({index,rank});
      }
      matches.sort((a,b)=>{for(let i=0;i<5;i++){if(a.rank[i]!==b.rank[i])return b.rank[i]-a.rank[i]}return 0});
      return {value,winner:uncertain||!matches.length?null:matches[0].index,matches};
    }catch{return null}
  });
  return {findings,shadows,runtime,sheets:sheets.length,incomplete};
}
