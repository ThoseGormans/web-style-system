/*
 * Read-only browser inspection expression. Evaluate only through a browser tool
 * that permits DOM inspection, on a user-authorized page. Returns structural
 * styles only: no text, HTML, field values, URLs, cookies, or storage.
 * Review the result before saving it. This is a page sample, not an audit verdict.
 */
(() => {
  // BEGIN button geometry (also loaded by verify_capture)
  function buttonFacts(n) {
    // No text, selectors or image bytes leave the document.
    try {
      const s=getComputedStyle(n), b=n.getBoundingClientRect();
      if (!b.width || !b.height || n.localName==='input' || n.shadowRoot ||
          document.fonts.status!=='loaded' || s.writingMode!=='horizontal-tb') return null;
      const sides=['Left','Right','Top','Bottom'];
      const padding=sides.map(k=>parseFloat(s['padding'+k]));
      const [l,r,t,d]=sides.map(k=>parseFloat(s['border'+k+'Width']));
      const inner=[b.left+l,b.right-r,b.top+t,b.bottom-d];
      const labels=[],icons=[],canvas=document.createElement('canvas').getContext('2d');
      let intrinsic=0, clipped=false, overflow=false;
      function visit(el) {
        const css=getComputedStyle(el);
        if(css.display==='none'||css.visibility==='hidden'||Number(css.opacity)===0) return;
        if(css.transform!=='none'||css.clipPath!=='none'||el.shadowRoot||
            ['::before','::after'].some(p=>!['none','normal','""'].includes(getComputedStyle(el,p).content)))
          throw Error('Unsupported content');
        const icon=el!==n && el.matches('svg,img,[role="img"],[data-button-icon]');
        if(icon) {
          const rect=el.getBoundingClientRect();
          if(rect.width && rect.height) icons.push(rect);
          return;
        }
        if(el.clientWidth && (el.scrollWidth>el.clientWidth+1 || el.scrollHeight>el.clientHeight+1)) {
          overflow=true;
          if([css.overflowX,css.overflowY].some(v=>v!=='visible')) clipped=true;
        }
        for(const child of el.childNodes) {
          if(child.nodeType===1) {visit(child);continue;}
          if(child.nodeType!==3||!child.data.trim()) continue;
          if(!css.font||css.textTransform!=='none'||css.writingMode!=='horizontal-tb')
            throw Error('Unsupported text');
          const range=document.createRange();
          range.setStart(child,child.data.length-child.data.trimStart().length);
          range.setEnd(child,child.data.trimEnd().length);
          const boxes=[...range.getClientRects()].filter(q=>q.width && q.height);
          canvas.font=css.font;
          canvas.direction=css.direction;
          canvas.textAlign='left';
          canvas.letterSpacing=css.letterSpacing==='normal'?'0px':css.letterSpacing;
          canvas.wordSpacing=css.wordSpacing==='normal'?'0px':css.wordSpacing;
          const metrics=canvas.measureText(child.data.trim().replace(/\s+/g,' '));
          intrinsic+=metrics.width;
          for(const q of boxes) {
            // Include punctuation, overhanging glyphs and the complete rendered type box.
            const single=boxes.length===1;
            labels.push({left:q.left-(single?Math.max(0,metrics.actualBoundingBoxLeft):0),
              right:q.right+(single?Math.max(0,metrics.actualBoundingBoxRight-metrics.width):0),
              top:q.top,bottom:q.bottom});
          }
        }
      }
      visit(n);
      if(icons.length>1 || !icons.length&&!labels.length) return null;
      const edges=items=>[Math.min(...items.map(o=>o.left)),Math.max(...items.map(o=>o.right)),
        Math.min(...items.map(o=>o.top)),Math.max(...items.map(o=>o.bottom))];
      const [left,right,top,bottom]=edges([...labels,...icons]);
      const clear=[left-inner[0],inner[1]-right,top-inner[2],inner[3]-bottom];
      if(Math.min(...clear)<-0.5) overflow=true;
      for(let a=n;a;a=a.parentElement) {
        const style=getComputedStyle(a), rect=a.getBoundingClientRect();
        if(style.transform!=='none') return null;
        // Scrollports clip inside borders and scrollbars. Inline boxes have no scrollport.
        if(style.display==='inline'||style.display==='contents') continue;
        const x=rect.left+(a.clientLeft??0), y=rect.top+(a.clientTop??0);
        if(style.overflowX!=='visible' && (left<x-.5||right>x+a.clientWidth+.5) ||
           style.overflowY!=='visible' && (top<y-.5||bottom>y+a.clientHeight+.5)) clipped=true;
      }
      let gap=null,iconOffset=null;
      if(icons.length && labels.length) {
        const i=icons[0], [x1,x2,y1,y2]=edges(labels);
        gap=Math.max(x1-i.right,i.left-x2);
        iconOffset=(i.top+i.bottom-y1-y2)/2;
      }
      const rows=[];
      for(const q of labels) {
        const center=(q.top+q.bottom)/2;
        if(!rows.some(y=>Math.abs(y-center)<2)) rows.push(center);
      }
      const lines=Math.max(1,rows.length);
      const available=inner[1]-inner[0]-padding[0]-padding[1]-(icons[0]?.width||0)-Math.max(0,gap||0);
      return {width:b.width,height:b.height,padding,clear,gap,iconOffset,lines,
        avoidable:lines>1&&intrinsic<=available+.5,clipped,overflow};
    } catch {return null;}
  }
  // END button geometry
  const properties = ['color', 'background-color', 'font-family', 'font-size', 'font-weight', 'line-height', 'letter-spacing', 'padding-top', 'padding-right', 'padding-bottom', 'padding-left', 'margin-top', 'margin-right', 'margin-bottom', 'margin-left', 'border-radius', 'border-width', 'border-style', 'border-color', 'box-shadow', 'display', 'gap', 'max-width', 'width', 'height', 'object-fit', 'aspect-ratio'];
  const selection = 'h1,h2,h3,h4,h5,h6,p,a,button,input,select,textarea,label,table,th,td,nav,header,footer,main,section,article,aside,img,figure,[role="button"],[role="dialog"],[role="alert"],[role="tab"],[role="status"],[role="switch"],[role="checkbox"],[aria-sort],[data-list-control],#range,#current';
  // Discovery hints only. Never copy field contents, IDs or labels into the report.
  const listCandidate = (element, tag) => {
    const words = ['id','role','aria-label','rel','type','data-list-control']
      .map(key => element.getAttribute(key)).join(' ').toLowerCase().split(/[^a-z]+/);
    let role = ['clear','size','sort','results','filter','search','previous','next','range','current','page']
      .find(key => words.includes(key));
    if (words.includes('prev')) role = 'previous';
    if ((words.includes('per') && words.includes('page')) || words.includes('pagesize')) role = 'size';
    if (element.hasAttribute('aria-sort')) role = 'sort';
    if (!role) return null;
    const type = ['size','sort','filter','search'].includes(role) ? role : ['clear','results'].includes(role) ? 'filter' : 'pagination';
    return {type, role, tag};
  };
  const counters = {};
  const components = [];
  let scanned = 0;
  let eligible = 0;
  const maxSamples = 500;
  for (const element of document.querySelectorAll(selection)) {
    scanned += 1;
    const box = element.getBoundingClientRect();
    const style = getComputedStyle(element);
    if (style.display === 'none' || style.visibility === 'hidden' || box.width === 0 || box.height === 0) continue;
    eligible += 1;
    if (components.length >= maxSamples) continue;
    const tag = element.tagName.toLowerCase();
    const listControl = listCandidate(element, tag);
    counters[tag] = (counters[tag] || 0) + 1;
    const selector = (node) => {
      const parts = [];
      while (node && node.nodeType === 1 && node !== document.documentElement) {
        const name = node.tagName.toLowerCase();
        const peers = node.parentElement ? [...node.parentElement.children].filter(x => x.tagName === node.tagName) : [node];
        parts.unshift(`${name}:nth-of-type(${peers.indexOf(node) + 1})`);
        node = node.parentElement;
      }
      return 'html > ' + parts.join(' > ');
    };
    const allowedRole = ['button', 'dialog', 'alert', 'tab', 'status', 'switch', 'checkbox', 'navigation', 'main', 'banner', 'contentinfo'].includes(element.getAttribute('role')) ? element.getAttribute('role') : null;
    const rawType = tag === 'input' ? element.getAttribute('type') || 'text' : undefined;
    const inputType = ['text', 'email', 'password', 'number', 'date', 'checkbox', 'radio', 'search', 'tel', 'url', 'file', 'hidden', 'range', 'color', 'submit', 'button'].includes(rawType) ? rawType : undefined;
    components.push({
      id: `${tag}-${counters[tag]}`,
      tag,
      ...(listControl ? { listControl } : {}),
      role: allowedRole,
      ...(tag==='button'||allowedRole==='button'||['button','submit','reset'].includes(rawType)
        ? {buttonFacts:buttonFacts(element)} : {}),
      selector: selector(element),
      ...(inputType ? { inputType } : {}),
      styles: Object.fromEntries(properties.map(name => [name, style.getPropertyValue(name)])),
      bounds: { x: box.x, y: box.y, width: box.width, height: box.height },
      disabled: 'disabled' in element ? Boolean(element.disabled) : false,
      accessibleNamePresent: Boolean(element.getAttribute('aria-label')?.trim() || element.getAttribute('aria-labelledby')?.trim() || element.labels?.length || (tag === 'img' && element.hasAttribute('alt')) || (tag !== 'input' && tag !== 'select' && tag !== 'textarea' && element.textContent?.trim())),
      ...(tag === 'img' ? { altPresent: element.hasAttribute('alt'), decorativeAlt: element.getAttribute('alt') === '' } : {})
    });
  }
  return {
    schemaVersion: 'dom-sample-1.0',
    viewport: { width: window.innerWidth, height: window.innerHeight },
    scroll: { x: window.scrollX, y: window.scrollY },
    pixelRatio: window.devicePixelRatio,
    scanned,
    captured: components.length,
    truncated: eligible > maxSamples,
    limitations: ['Current document and visible elements only.', 'No iframe or shadow-root traversal.', 'Text, URLs, HTML, and input values excluded.', 'Boolean name presence is not an accessibility pass.', 'Hover, focus, themes, and other routes require separate inspections.'],
    components
  };
})()
