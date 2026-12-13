/*
 * Read-only browser inspection expression. Evaluate only through a browser tool
 * that permits DOM inspection, on a user-authorized page. Returns structural
 * styles only: no text, HTML, field values, URLs, cookies, or storage.
 * Review the result before saving it. This is a page sample, not an audit verdict.
 */
(() => {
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
