/*
 * Read-only browser inspection expression. Evaluate only through a browser tool
 * that permits DOM inspection, on a user-authorized page. Returns structural
 * styles only: no text, HTML, field values, URLs, cookies, or storage.
 * Review the result before saving it. This is a page sample, not an audit verdict.
 */
(() => {
  // Opt in only in a trusted in-memory copy. Bind reviewed worksheet targets
  // as JSON. Page content, query parameters and storage cannot enable this.
  const includeVisualCensus = false;
  const visualTargets = [];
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
  const selection = [
    'h1,h2,h3,h4,h5,h6,p,a,button,input,select,textarea,label,table,tr,th,td,caption,nav,header,footer,main',
    'section,article,aside,img,figure,figcaption,summary,details,legend,fieldset,output,progress,meter,dialog',
    'li,dt,dd,canvas,video,svg,span,strong,em,small,div[class],div[style],[role],[aria-sort]',
    '[data-list-control],[data-wss-object],#range,#current'
  ].join(',');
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
  const gaps = new Set();
  const visualGaps = new Set();
  const nodes = [];
  const targets = new Map();
  const identities = new Set();
  const sensitive = /(?:password|passwd|access[_-]?token|refresh[_-]?token|id[_-]?token|secret|api[_-]?key|cookie|authorization|storageState)["']?\s*[:=]|\bBearer\s+\S{8,}|\bauth0\||-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:gh[pousr]|github_pat)_[a-z0-9_]{20,}/i;
  const validId = value => typeof value === 'string' && /^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$/.test(value) && !sensitive.test(value);
  if (includeVisualCensus) {
    // Never evaluate target strings or return a failed selector in diagnostics.
    const invalid = () => { throw Error('Use unique, safe worksheet targets with one match each.'); };
    if (!Array.isArray(visualTargets)) invalid();
    for (const item of visualTargets) {
      if (!item || !Object.hasOwn(item, 'selector') || !Object.hasOwn(item, 'objectId') ||
          Object.keys(item).length !== 2 || !validId(item.objectId)) invalid();
      const query = item.selector;
      if (typeof query !== 'string' || !/^[\w*.#\-:\[\]=() +>,'"]{1,4096}$/.test(query) ||
          /\[(?!(?:role|type|disabled|aria-disabled|aria-selected|data-wss-object)\s*[=\]])/i.test(query) ||
          sensitive.test(query)) invalid();
      let matches;
      try { matches = document.querySelectorAll(query); } catch { invalid(); }
      if (matches.length !== 1 || targets.has(matches[0])) invalid();
      targets.set(matches[0], item);
    }
  }
  const positions = new WeakMap();
  function selector(node) {
    const parts = [];
    while (node && node.nodeType === 1 && node !== document.documentElement) {
      const parent = node.parentElement;
      const name = node.tagName.toLowerCase();
      if (!parent || !/^[a-z][a-z0-9-]{0,63}$/.test(name) ||
          (includeVisualCensus && (sensitive.test(name) || node.localName !== name))) throw Error('Unsupported structure');
      if (!positions.has(node)) {
        const counts = new Map();
        for (const peer of parent.children) {
          const key = peer.tagName.toLowerCase();
          counts.set(key, (counts.get(key) || 0) + 1);
          positions.set(peer, counts.get(key));
        }
      }
      if (!positions.has(node)) throw Error('Detached control');
      parts.unshift(name + ':nth-of-type(' + positions.get(node) + ')');
      node = parent;
    }
    if (node !== document.documentElement || !parts.length) throw Error('Unsupported root');
    const path = 'html > ' + parts.join(' > ');
    if (includeVisualCensus && path.length > 4096) throw Error('Unsupported structure');
    return path;
  }
  const required = ('color background-color font-family font-size font-weight line-height text-align display ' +
    'width height align-items justify-content padding-left padding-right padding-top padding-bottom').split(' ');
  const buttonProperties = new Set([...properties, ...required, ...(
    'font-style font-variant-numeric vertical-align text-transform text-decoration white-space overflow-wrap ' +
    'word-break min-width min-height max-height column-gap row-gap justify-items justify-self align-content ' +
    'align-self flex-direction flex-wrap flex-basis border border-top border-right border-bottom border-left ' +
    'border-inline-start border-inline-end opacity outline outline-offset outline-color outline-style outline-width ' +
    'box-sizing object-position fill stroke stroke-width padding padding-block padding-inline padding-block-start ' +
    'padding-block-end padding-inline-start padding-inline-end margin margin-block margin-inline margin-block-start ' +
    'margin-block-end margin-inline-start margin-inline-end').split(' ')]);
  function styles(style, fields, button = false) {
    const result = {};
    for (const name of fields) {
      const value = style.getPropertyValue(name);
      if (!value && button) continue; // Compound properties may have no single computed value.
      if (typeof value !== 'string' || value.length > 1024 || (includeVisualCensus && sensitive.test(value)) ||
          !/^[\p{L}\p{N}\p{M} _.,'"#%()+*\/-]*$/u.test(value) ||
          value.replace(/ \/ (?=[0-9.])/g, ' ').includes('/') ||
          /(?:url|attr|expression|image-set|var)\s*\(/i.test(value)) {
        if (button) gaps.add('unsupported-style');
        else result[name] = '';
      } else result[name] = value;
    }
    if (button && required.some(key => !result[key]?.trim())) gaps.add('unsupported-style');
    return result;
  }
  const bounds = box => ({x:box.x, y:box.y, width:box.width, height:box.height});
  const inputButtons = ['button','submit','reset','image'];
  // The optional project anchor is a reviewed, nonpersonal worksheet ID. Never infer
  // identity from DOM IDs, form values, labels, link targets or text.
  const anchors = new Set();
  function binding(element) {
    const anchor = element.getAttribute('data-wss-object');
    if (anchor == null) return {};
    if (!/^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$/.test(anchor) || anchors.has(anchor) ||
        (includeVisualCensus && !validId(anchor))) {
      gaps.add('ambiguous-anchor');
      return {};
    }
    anchors.add(anchor);
    return {anchor};
  }
  function visibleAt(element, box, style) {
    return !element.hidden && box.width > 0 && box.height > 0 && style.display !== 'none' &&
      !['hidden','collapse'].includes(style.visibility) && Number(style.opacity) !== 0 &&
      style.contentVisibility !== 'hidden' && element.checkVisibility?.({
        checkOpacity:true, checkVisibilityCSS:true, opacityProperty:true, visibilityProperty:true,
        contentVisibilityAuto:includeVisualCensus
      }) !== false;
  }
  function surfaceGaps(element, tag, gap) {
    if (['iframe','frame','fencedframe'].includes(tag)) gap('frame');
    if (element.shadowRoot) gap('shadow-root');
    else if (tag.includes('-') || ['object','embed','portal'].includes(tag) ||
             element.hasAttribute?.('is') || element.hasAttribute?.('shadowrootmode')) gap('unsupported-host');
  }
  // Rectangles are viewport-relative CSS pixels, exactly as in the inventories.
  // Keep relationships in DOM order even for hidden and boxless containers.
  function visualNode(element, record, style, box) {
    const {selector, tag, anchor, visible} = record;
    const parent = selector.slice(0, selector.lastIndexOf(' > '));
    const node = {selector, parentSelector:parent === 'html' ? null : parent, visible, gaps:[]};
    const target = targets.get(element);
    const objectId = target?.objectId ?? anchor;
    if (objectId) {
      if ((anchor && anchor !== objectId) || identities.has(objectId.toLowerCase()))
        throw Error('Worksheet IDs and project anchors must agree and identify distinct objects.');
      identities.add(objectId.toLowerCase());
      node.objectId = objectId;
    }
    if (target) {
      node.targetSelector = target.selector;
      targets.delete(element);
    }
    function gap(reason) {
      node.gaps.push(reason);
      visualGaps.add(reason);
    }
    surfaceGaps(element, tag, gap);
    if (!visible) {
      gap(style.display === 'contents' ? 'boxless-container' : 'hidden');
      return node;
    }
    if (['canvas','video','audio'].includes(tag)) gap('embedded-content');
    if (tag === 'img' && (!element.complete || !element.naturalWidth)) gap('image-unavailable');
    if (['::before','::after'].some(p => !['none','normal'].includes(getComputedStyle(element,p).content)) ||
        (style.display === 'list-item' && style.listStyleType !== 'none')) gap('generated-content');
    if (style.clipPath !== 'none' || style.maskImage !== 'none' || style.clip !== 'auto') gap('masked-content');
    if (style.position === 'fixed' && (box.right <= 0 || box.bottom <= 0 ||
        box.left >= window.innerWidth || box.top >= window.innerHeight)) gap('outside-viewport');
    if (record.buttonFacts === null) gap('button-geometry');
    const overflowX = element.clientWidth > 0 && element.scrollWidth > element.clientWidth + 1;
    const overflowY = element.clientHeight > 0 && element.scrollHeight > element.clientHeight + 1;
    let clipped = (overflowX && ['clip','hidden'].includes(style.overflowX)) ||
                  (overflowY && ['clip','hidden'].includes(style.overflowY));
    for (let p = element.parentElement; p && p !== document.documentElement; p = p.parentElement) {
      const css = getComputedStyle(p);
      if (css.display === 'inline' || css.display === 'contents' ||
          (css.overflowX === 'visible' && css.overflowY === 'visible')) continue;
      const rect = p.getBoundingClientRect();
      const x = rect.left + p.clientLeft, y = rect.top + p.clientTop;
      if ((css.overflowX !== 'visible' && (box.right <= x || box.left >= x+p.clientWidth)) ||
          (css.overflowY !== 'visible' && (box.bottom <= y || box.top >= y+p.clientHeight))) {
        gap('outside-scrollport');
        clipped = true;
        break;
      }
      if ((css.overflowX !== 'visible' && (box.left < x-.5 || box.right > x+p.clientWidth+.5)) ||
          (css.overflowY !== 'visible' && (box.top < y-.5 || box.bottom > y+p.clientHeight+.5))) {
        clipped = true;
        break;
      }
    }
    return {...node, clipped, overflowX, overflowY};
  }
  const buttons = [];
  const measuredButtons = new WeakMap();
  const objects = [];
  const objectProperties = new Set([...buttonProperties, 'text-overflow', 'border-collapse',
    'border-spacing', 'table-layout', 'grid-template-columns', 'grid-template-rows']);
  if (includeVisualCensus) {
    for (const key of ('position top right bottom left inset inset-inline inset-block inset-inline-start ' +
      'inset-inline-end inset-block-start inset-block-end z-index overflow overflow-x overflow-y').split(' ')) {
      objectProperties.add(key);
    }
  }
  const addresses = new Set();
  let buttonCount = 0;
  // This inventory has no sampling limit. Include hidden controls without claiming a measurement.
  if (document.readyState && document.readyState !== 'complete') gaps.add('document-loading');
  if (document.fonts && document.fonts.status !== 'loaded') gaps.add('fonts-loading');
  for (const element of document.querySelectorAll('*')) {
    try {
      const tag = element.tagName.toLowerCase();
      surfaceGaps(element, tag, reason => gaps.add(reason));
      const role = (element.getAttribute?.('role') || '').toLowerCase().split(/\s+/).includes('button') ? 'button' : null;
      const type = tag === 'input' ? (element.getAttribute('type') || '').toLowerCase() : '';
      const inputType = inputButtons.includes(type) ? type : null;
      if (tag !== 'button' && !role && !inputType) continue;
      buttonCount++;
      const path = selector(element);
      if (addresses.has(path)) throw Error('Duplicate structure');
      addresses.add(path);
      const style = getComputedStyle(element);
      const box = element.getBoundingClientRect();
      if (!Object.values(bounds(box)).every(Number.isFinite)) throw Error('Unsupported bounds');
      const visible = visibleAt(element, box, style);
      const record = {selector:path, tag, role, inputType, visible, bounds:visible ? bounds(box) : null,
        ...binding(element), buttonFacts:visible ? buttonFacts(element) : null,
        styles:visible ? styles(style, includeVisualCensus ? objectProperties : buttonProperties, true) : {}};
      buttons.push(record);
      measuredButtons.set(element, record);
    } catch { gaps.add('unsupported-control'); }
  }
  let scanned = 0;
  let eligible = 0;
  let objectCount = 0;
  const maxSamples = 500;
  for (const element of document.querySelectorAll(includeVisualCensus ? 'body,body *' : selection)) {
    if (includeVisualCensus && element.matches('script,style,link,meta,noscript,template,source,track,param,title') &&
        getComputedStyle(element).display === 'none') continue;
    scanned += 1;
    const button = measuredButtons.get(element);
    const tag = element.tagName.toLowerCase();
    if (!button) objectCount++;
    let box, style, path, observed, visible, record = button;
    try {
      box = element.getBoundingClientRect();
      style = getComputedStyle(element);
      path = button ? button.selector : selector(element);
      visible = visibleAt(element, box, style);
      // The generic sample remains bounded. The worksheet census is independent.
      if (!button) {
        if (addresses.has(path) || !Object.values(bounds(box)).every(Number.isFinite))
          throw Error('Duplicate structure or unsupported bounds');
        addresses.add(path);
        record = {selector:path, tag, visible, ...binding(element),
          bounds:visible ? bounds(box) : null, styles:visible ? styles(style, objectProperties, true) : {}};
        objects.push(record);
      }
    } catch { gaps.add('unsupported-control'); continue; }
    if (includeVisualCensus) {
      nodes.push(visualNode(element, record, style, box));
    }
    if (!visible) continue;
    try {
      eligible += 1;
      if (components.length >= maxSamples) continue;
      observed = styles(style, properties);
    } catch { gaps.add('unsupported-control'); continue; }
    const listControl = listCandidate(element, tag);
    counters[tag] = (counters[tag] || 0) + 1;
    const allowedRole = ['button', 'dialog', 'alert', 'tab', 'status', 'switch', 'checkbox', 'navigation', 'main', 'banner', 'contentinfo'].includes(element.getAttribute('role')) ? element.getAttribute('role') : null;
    const rawType = tag === 'input' ? (element.getAttribute('type') || 'text').toLowerCase() : undefined;
    const inputType = ['text', 'email', 'password', 'number', 'date', 'checkbox', 'radio', 'search', 'tel', 'url', 'file', 'hidden', 'range', 'color', ...inputButtons].includes(rawType) ? rawType : undefined;
    components.push({
      id: `${tag}-${counters[tag]}`,
      tag,
      ...(listControl ? { listControl } : {}),
      role: allowedRole,
      ...(button ? {buttonFacts:button.buttonFacts} : {}),
      selector: path,
      ...(inputType ? { inputType } : {}),
      styles: observed,
      bounds: bounds(box),
      disabled: 'disabled' in element ? Boolean(element.disabled) : false,
      accessibleNamePresent: Boolean(element.getAttribute('aria-label')?.trim() || element.getAttribute('aria-labelledby')?.trim() || element.labels?.length || (tag === 'img' && element.hasAttribute('alt')) || (tag !== 'input' && tag !== 'select' && tag !== 'textarea' && element.textContent?.trim())),
      ...(tag === 'img' ? { altPresent: element.hasAttribute('alt'), decorativeAlt: element.getAttribute('alt') === '' } : {})
    });
  }
  let visualCensus;
  if (includeVisualCensus) {
    if (targets.size) throw Error('Worksheet targets must belong to the inspected document body.');
    if (!nodes.length) visualGaps.add('empty-document');
    const size = parseFloat(getComputedStyle(document.documentElement).fontSize);
    const rootFontSizePx = Number.isFinite(size) && size > 0 ? size : null;
    if (!rootFontSizePx) visualGaps.add('root-font');
    visualCensus = {schemaVersion:'visual-census/1', rootFontSizePx,
      orientation:window.innerWidth > window.innerHeight ? 'landscape' : 'portrait',
      gaps:[...new Set([...gaps, ...visualGaps])], nodes};
  }
  return {
    schemaVersion: 'dom-sample-1.0',
    ...(includeVisualCensus ? {visualCensus} : {}),
    viewport: { width: window.innerWidth, height: window.innerHeight },
    scroll: { x: window.scrollX, y: window.scrollY },
    pixelRatio: window.devicePixelRatio,
    scanned,
    captured: components.length,
    truncated: eligible > maxSamples,
    componentInventory: {schemaVersion:'component-inventory/1', scanned:objectCount, captured:objects.length,
      truncated:objects.length !== objectCount, gaps:[...gaps], components:objects},
    buttonInventory: {schemaVersion:'button-inventory/1', scanned:buttonCount, captured:buttons.length,
      truncated:buttons.length !== buttonCount, gaps:[...gaps], buttons},
    limitations: ['Current document and visible elements only.', 'No iframe or shadow-root traversal.', 'Text, URLs, HTML, and input values excluded.', 'Boolean name presence is not an accessibility pass.', 'Hover, focus, themes, and other routes require separate inspections.'],
    components
  };
})()
