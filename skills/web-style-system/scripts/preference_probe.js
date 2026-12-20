// Executed by WebDriver on the exact approved local fixture only.
const [index,focus] = arguments;
return new Promise(resolve => requestAnimationFrame(()=>requestAnimationFrame(()=>{
  const row=document.querySelectorAll('[data-row]')[index];
  const control=row.querySelector('[id^=trigger]');
  const panel=row.querySelector('[id^=panel]');
  const native=control?.closest('details');
  const visible=n=>!!n?.checkVisibility({opacityProperty:true,visibilityProperty:true})
    && n.getClientRects().length>0;
  const shown=visible(panel);
  let leak=false;
  if(!shown && panel){
    const previous=document.activeElement;
    const link=panel.querySelector('a');
    link.focus();
    leak=document.activeElement===link;
    if(leak)previous.focus();
  }
  if(focus)control?.focus();
  resolve({
    keyboardOnly:control?.localName==="span", trigger:visible(control), panel:shown, leak,
    focus:!!control && document.activeElement===control,
    named:!!(control?.getAttribute('aria-label')||control?.textContent.trim()),
    role:control?.getAttribute('role')||control?.localName||'none',
    linked:!!(control && panel && (native?.contains(panel)
      || control.getAttribute('aria-controls')===panel.id
      || control.getAttribute('href')==='#details' && panel.closest('#details'))),
    expanded:native?String(native.open):control?.getAttribute('aria-expanded')??null,
    route:location.hash==='#details', transition:row.getAnimations({subtree:true}).length===0
  });
})));
