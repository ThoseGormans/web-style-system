"""Read-only observations for explicitly mapped, rendered elements. No input values."""

PASSIVE = r"""function usabilityMetrics(node, kind) {
  const visible = n => n && n.getClientRects().length && n.checkVisibility({
    checkOpacity:true, checkVisibilityCSS:true
  });
  if (!visible(node)) return null;
  const select = selector => [ ...(node.matches(selector) ? [node] : []),
    ...node.querySelectorAll(selector) ].filter(visible);
  const role = key => select('[data-role="'+key+'"]');
  const one = key => role(key).length === 1 ? role(key)[0] : null;
  const rect = n => n.getBoundingClientRect();
  const text = n => n.innerText.trim().replace(/\s+/g,' ');
  const center = n => {
    const b = rect(n);
    return n.contains(document.elementFromPoint(b.left+b.width/2, b.top+b.height/2));
  };
  const enabled = n => !n.matches(':disabled') && !n.closest('[inert],[aria-disabled=true]');
  const style = n => getComputedStyle(n);
  const num = parseFloat;
  const positive = n => Number.isFinite(n) && n > 0;
  const values = role('value'), v = one('value'), a = one('action'), pair = one('pair');
  const primary = role('primary');
  switch (kind) {
    case 'title':
      return {titles:select('h1,[role=heading][aria-level="1"]').filter(n=>text(n)).length};
    case 'primary':
      return {visible:primary.length, reachable:primary.filter(n=>enabled(n) && center(n)).length};
    case 'prominence': {
      const p = one('primary'), s = one('secondary');
      if (!p || !s || !enabled(p) || !enabled(s)) return null;
      return {sameFill:style(p).backgroundColor===style(s).backgroundColor,
              sameWeight:style(p).fontWeight===style(s).fontWeight};
    }
    case 'entry': {
      const entries = role('entry').filter(enabled);
      if (!entries.length || entries.some(n=>!n.dataset.field || n.matches('[type=password]'))) return null;
      const fields = entries.filter(n=>!n.closest('[data-protected=true]')).map(n=>n.dataset.field);
      return {entries:entries.length, repeated:fields.length-new Set(fields).size};
    }
    case 'heading':
    case 'repeat': {
      const nodes = kind==='heading' ? role('heading') : values;
      if (!nodes.length) return null;
      const protectedNode = n => n.id || n.closest(
        'label,legend,button,a,[role=alert],[aria-live],[data-protected=true]');
      const redundant = nodes.filter(n=>{
        const prev = n.previousElementSibling;
        if (!nodes.includes(prev) || protectedNode(n) || protectedNode(prev)) return false;
        for (let x=prev.nextSibling; x && x!==n; x=x.nextSibling)
          if (x.nodeType===3 && x.textContent.trim()) return false;
        return text(n) && text(n)===text(prev);
      });
      return {items:nodes.length, adjacent:redundant.length};
    }
    case 'fit':
    case 'stack': {
      if (!pair || pair.children.length!==2 || ![...pair.children].every(visible)) return null;
      const [x,y] = pair.children, p = style(pair), b = rect(pair);
      if (p.writingMode!=='horizontal-tb' || !p.columnGap.endsWith('px') ||
          [pair,x,y].some(n=>style(n).transform!=='none')) return null;
      const measure = n => {
        const range = document.createRange();
        range.selectNodeContents(n);
        const ink = range.getBoundingClientRect(), box = rect(n), s = style(n);
        const rows = new Set([...range.getClientRects()].filter(r=>r.width).map(r=>r.top));
        const ring = s.outlineStyle==='none' ? 0 : num(s.outlineWidth)+num(s.outlineOffset);
        return {box, ink, ring, size:num(s.fontSize),
          full: !!text(n) && rows.size===1 && n.scrollWidth<=n.clientWidth &&
                n.scrollHeight<=n.clientHeight && ink.left>=box.left && ink.right<=box.right &&
                ink.top>=box.top && ink.bottom<=box.bottom};
      };
      const l = measure(x), r = measure(y);
      const rtl = p.direction==='rtl', paddingStart=num(p.paddingInlineStart), paddingEnd=num(p.paddingInlineEnd);
      const available=b.width-paddingStart-paddingEnd-num(p.borderLeftWidth)-num(p.borderRightWidth);
      const gap=num(p.columnGap), stacked=r.box.top>=l.box.bottom || l.box.top>=r.box.bottom;
      const ordered=stacked ? l.box.top<r.box.top : rtl ? l.box.left>=r.box.right : r.box.left>=l.box.right;
      const clear=l.full && r.full && l.ring<=paddingStart && r.ring<=paddingEnd &&
        l.ring+r.ring<=gap && pair.scrollWidth<=pair.clientWidth &&
        (kind!=='stack' || [x,y].every(n=>enabled(n) && center(n) &&
          rect(n).width>=44 && rect(n).height>=44 && Math.min(paddingStart,paddingEnd)>=4));
      return {first:l.box.width, second:r.box.width, firstText:l.ink.width, secondText:r.ink.width,
        fontA:l.size, fontB:r.size, available, gap, paddingStart, paddingEnd,
        lines:stacked ? 2 : 1, rtl, ordered, clear};
    }
    case 'spacing': {
      if (!pair || pair.children.length!==2 || ![...pair.children].every(visible)) return null;
      const limit=Number(pair.dataset.maxGap ?? node.dataset.maxGap);
      const [x,y]=pair.children;
      return positive(limit) ? {limit, gap:rect(y).top-rect(x).bottom} : null;
    }
    case 'clip':
      return v ? {width:v.clientWidth, height:v.clientHeight, fullWidth:v.scrollWidth,
                  fullHeight:v.scrollHeight, clipsX:['clip','hidden'].includes(style(v).overflowX),
                  clipsY:['clip','hidden'].includes(style(v).overflowY)} : null;
    case 'type': {
      const sizes=values.map(n=>num(style(n).fontSize)), expected=Number(node.dataset.size);
      return sizes.length && positive(expected) ?
        {smallest:Math.min(...sizes), largest:Math.max(...sizes), expected, items:sizes.length} : null;
    }
    case 'align': {
      const edge=style(node).direction==='rtl'?'right':'left';
      const edges=values.map(n=>rect(n)[edge]);
      return edges.length>=2 ? {spread:Math.max(...edges)-Math.min(...edges), items:edges.length} : null;
    }
    case 'required': {
      const fields=select('input,select,textarea').filter(n=>enabled(n) &&
        !n.matches('[type=button],[type=reset],[type=submit],[type=image]'));
      if (!fields.length) return null;
      const needed=n=>n.matches('[required],[aria-required=true]');
      const marker=n=>[...n.labels,n.closest('fieldset')?.querySelector(':scope>legend')]
        .some(label=>visible(label) && /(^|\s)\(required\)$/.test(text(label)));
      const required=fields.filter(needed);
      return {fields:fields.length, required:required.length, marked:required.filter(marker).length,
              optionalMarked:fields.filter(n=>!needed(n) && marker(n)).length};
    }
    case 'recovery': {
      const invalid=select('input[aria-invalid=true],textarea[aria-invalid=true],select[aria-invalid=true]');
      return invalid.length ? {invalid:invalid.length, errors:role('error').filter(n=>text(n)).length,
        firstFocused:document.activeElement===invalid[0]} : null;
    }
    case 'name': {
      if (!a) return null;
      const ids=(a.getAttribute('aria-labelledby')||'').trim().split(/\s+/).filter(Boolean);
      const label = n => n.nodeType===3 ? n.textContent : n.matches?.('[aria-hidden=true]') ? '' : [...n.childNodes].map(label).join('');
      const named=!!(label(a).trim() || a.getAttribute('aria-label')?.trim() || a.title?.trim() ||
        ids.some(id=>document.getElementById(id)?.textContent.trim()) ||
        [...a.querySelectorAll('img[alt],svg title'),...a.labels||[]].some(n=>n.alt?.trim() || label(n).trim()));
      return {named};
    }
    case 'contrast': {
      if (!v || !text(v)) return null;
      const s=style(v);
      if (s.backgroundImage!=='none' || s.textShadow!=='none') return null;
      for (let n=v;n;n=n.parentElement)
        if (style(n).opacity!=='1' || style(n).filter!=='none' || style(n).mixBlendMode!=='normal') return null;
      const luminance = rgb => {
        const triplet = /^rgb\((\d+), (\d+), (\d+)\)$/.exec(rgb);
        if (!triplet) return NaN;
        const [r,g,b] = triplet.slice(1).map(x=>x/255).map(c=>c<=.04045 ? c/12.92 : ((c+.055)/1.055)**2.4);
        return .2126*r+.7152*g+.0722*b;
      };
      const fg=luminance(s.color), bg=luminance(s.backgroundColor);
      return {ratio:(Math.max(fg,bg)+.05)/(Math.min(fg,bg)+.05),
        large:num(s.fontSize)>=24 || (num(s.fontWeight)>=700 && num(s.fontSize)>=56/3)};
    }
    case 'focus':
      if (!a || document.activeElement!==a) return null;
      return {ring:style(a).outlineStyle!=='none' && style(a).outlineColor!=='rgba(0, 0, 0, 0)' &&
        num(style(a).outlineWidth)>0, shadow:style(a).boxShadow!=='none', tabStop:a.tabIndex>=0};
    case 'target':
      return a ? {width:rect(a).width, height:rect(a).height} : null;
    case 'obstruction':
      if (!a) return null;
      return {center:center(a), enabled:enabled(a)};
    default:
      return null;
  }
}"""
