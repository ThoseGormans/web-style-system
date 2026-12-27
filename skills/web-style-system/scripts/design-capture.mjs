// Offline, synthetic snapshots only. Never serve the source tree or run application code.
import { createHash } from 'node:crypto';
import { constants } from 'node:fs';
import { lstat, mkdir, open, readFile, realpath, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const origin = 'https://snapshot.invalid/';
const devices = { Desktop: [1440, 900], Tablet: [1024, 768], Mobile: [390, 844] };
const types = { '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml', '.webp': 'image/webp', '.woff': 'font/woff', '.woff2': 'font/woff2' };
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const identifier = v => typeof v === 'string' && /^[a-z0-9][a-z0-9_.-]{0,79}$/i.test(v);
const label = v => typeof v === 'string' && v.trim() && v.length <= 160 && !/[<>@?#:\\\x00-\x1f]/.test(v);
const selector = v => typeof v === 'string' && /^[\w*.#\-:\[\]=~|^$() +>,'"/]{1,320}$/.test(v) && !v.includes('/*');
// Keep object_capture.STYLES as the contract for measured object properties.
const objectProperties = new Set(`
  color background-color font-family font-size font-weight font-style font-variant-numeric letter-spacing line-height
  text-align vertical-align text-transform text-decoration text-overflow white-space overflow-wrap word-break
  width min-width max-width height min-height max-height display gap column-gap row-gap aspect-ratio
  position top right bottom left inset inset-inline inset-block inset-block-start inset-block-end
  inset-inline-start inset-inline-end z-index overflow overflow-x overflow-y
  justify-content justify-items justify-self align-items align-content align-self
  flex-direction flex-wrap flex-basis grid-template-columns grid-template-rows
  border border-top border-right border-bottom border-left border-width border-style border-color
  border-radius border-collapse border-spacing border-inline-start border-inline-end
  opacity outline outline-offset outline-color outline-style outline-width
  table-layout box-sizing object-fit object-position fill stroke stroke-width box-shadow
`.trim().split(/\s+/));
for (const side of ['', '-top', '-right', '-bottom', '-left', '-block', '-inline',
                    '-block-start', '-block-end', '-inline-start', '-inline-end']) {
  objectProperties.add('margin'+side);
  objectProperties.add('padding'+side);
}
const secret = /\b(?:password|passwd|access[_-]?token|refresh[_-]?token|id[_-]?token|secret|api[_-]?key|cookie|authorization|storageState)["']?\s*[:=]|\bBearer\s+\S{8,}|https?:\/\/[^\s/]+:[^\s/@]+@|\bauth0\||-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:gh[pousr]|github_pat)_[a-z0-9_]{20,}/i;
const decode = bytes => new TextDecoder('utf-8', { fatal: true }).decode(bytes);
class CaptureError extends Error {}
function check(ok, message) {
  if (!ok) throw new CaptureError(message);
}

async function snapshotBytes(file, root, relative) {
  const flags = constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0) | (constants.O_NONBLOCK ?? 0);
  const handle = await open(file, flags);
  try {
    const item = await handle.stat({bigint:true});
    check(item.isFile() && item.nlink === 1n && item.size <= 16n * 1024n ** 2n, 'Expected a bounded regular file.');
    // Windows lacks O_NOFOLLOW. Check the name against the open file on every platform.
    async function verifyName() {
      const named = await lstat(file, {bigint:true});
      check(named.isFile() && named.nlink === 1n && named.dev === item.dev && named.ino === item.ino &&
        named.size === item.size && named.ctimeNs === item.ctimeNs && named.mtimeNs === item.mtimeNs &&
        path.relative(root, await realpath(file)) === relative, 'Missing, linked or changed local input.');
    }
    await verifyName();
    const bytes = Buffer.alloc(Number(item.size));
    for (let offset = 0; offset < bytes.length;) {
      const {bytesRead} = await handle.read(bytes, offset, bytes.length - offset);
      check(bytesRead > 0, 'Incomplete local input.');
      offset += bytesRead;
    }
    await verifyName();
    return bytes;
  } finally {
    await handle.close();
  }
}

async function local(root, name) {
  check(typeof name === 'string' && name.split('/').every(identifier), 'Expected a safe relative snapshot path.');
  const file = path.join(root, name);
  const relative = name.split('/').join(path.sep);
  let bytes;
  try {
    check(path.relative(root, await realpath(file)) === relative, 'Missing or linked local input.');
    bytes = await snapshotBytes(file, root, relative);
  } catch (error) {
    if (error instanceof CaptureError) throw error;
    throw new CaptureError('Missing or linked local input.');
  }
  if (/\.(?:html|css|json|svg)$/i.test(name)) check(!secret.test(decode(bytes)), 'Remove credential material from inputs.');
  return bytes;
}

function validateObjects(objects) {
  check(Array.isArray(objects), 'Supply a list of objects.');
  const ids = new Set(), selectors = new Set();
  for (const item of objects) {
    check(typeof item?.objectId === 'string' && /^[a-z0-9][a-z0-9_.:-]{0,127}$/i.test(item.objectId) &&
      Object.keys(item).every(key => ['objectId','selector','properties','devices'].includes(key)) &&
      selector(item.selector) && item.selector.trim() && Array.isArray(item.properties) &&
      item.properties.every(k => objectProperties.has(k)) && new Set(item.properties).size === item.properties.length,
    'Specify each object ID, selector and safe CSS properties. Use an empty list for geometry alone.');
    const widths = item.devices === undefined ? Object.keys(devices) : item.devices;
    check(Array.isArray(widths) && widths.length && widths.every(d => typeof d === 'string' && Object.hasOwn(devices,d)),
      'Use supported device names.');
    for (const device of widths) {
      const id = device + '/' + item.objectId.toLowerCase(), query = device + '/' + item.selector.trim();
      check(!ids.has(id) && !selectors.has(query), 'Use unique object IDs and selectors per device.');
      ids.add(id);
      selectors.add(query);
    }
  }
}

async function inputs(planPath) {
  check(typeof planPath === 'string' && planPath.endsWith('.json') && !/^(?:[\\/]{2}|\w+:\/\/)/.test(planPath),
    'Supply a local JSON plan.');
  const root = await realpath(path.dirname(planPath));
  const plan = JSON.parse(decode(await local(root, path.basename(planPath))));
  check(!secret.test(JSON.stringify(plan)), 'Remove credential material from the plan.');
  check(plan?.synthetic === true && Array.isArray(plan.pages) && plan.pages.length, 'Provide reviewed synthetic snapshots.');
  const css = await local(root, 'proposed.css');
  const assets = new Map();
  for (const name of plan.assets ?? []) {
    const contentType = types[path.extname(name).toLowerCase()];
    check(contentType, 'Only copied local CSS, images and fonts are supported.');
    assets.set(new URL(name, origin).href, { contentType, body: await local(root, name) });
  }
  const ids = new Set();
  for (const entry of plan.pages) {
    const { id, title, context, file, specimens } = entry;
    check(identifier(id) && !ids.has(id.toLowerCase()) && file?.endsWith('.html'), 'Use unique page IDs and local HTML.');
    ids.add(id.toLowerCase());
    check(entry.viewId === undefined || identifier(entry.viewId), 'Specify a safe view ID.');
    if (entry.objects !== undefined) validateObjects(entry.objects);
    check([title, ...['system','page','role','state','theme','fixture'].map(k => context?.[k])].every(label) &&
      ['public','authentication','signed-in'].includes(context.system) &&
      ['light','dark'].includes(context.theme) && /^\/(?!\/)/.test(context.page), 'Supply plain synthetic page context.');
    check(entry.notes === undefined || (Array.isArray(entry.notes) && entry.notes.every(label)), 'Use short, plain preview notes.');
    check(Array.isArray(specimens) && specimens.length && specimens.every(s => identifier(s.ruleId) &&
      selector(s.selector) && selector(s.ruleSelector ?? s.selector) && Array.isArray(s.properties) &&
      s.properties.length && s.properties.every(k => typeof k === 'string' && /^[a-z][a-z-]*$/.test(k) &&
        !/^(?:content|cursor|src)$|image$/.test(k))),
    'Each specimen needs a rule, selector and safe CSS properties.');
    for (const g of entry.align ?? []) check(selector(g.selector) &&
      ['left','right','top','bottom','centerX','centerY'].includes(g.edge), 'Specify a group selector and alignment edge.');
    for (const s of [...specimens, ...(entry.align ?? [])]) {
      check(!s.devices || (Array.isArray(s.devices) && s.devices.length && s.devices.every(d => Object.hasOwn(devices, d))),
        'Use supported device names.');
    }
    for (const s of entry.preserveColors ?? []) check(selector(s), 'Specify semantic color selectors.');
    entry.html = await local(root, file);
  }
  return { root, css, assets, pages: plan.pages };
}

// Runs inside the isolated document. Only measurements, fingerprints and counts leave it.
async function inspect({ specimens, objects, align, preserveColors, proposed }) {
  const issue = message => { throw new Error('capture/' + message + '/end'); };
  const all = query => [...document.querySelectorAll(query)];
  const visible = n => n.checkVisibility({ opacityProperty:true, visibilityProperty:true }) &&
    n.getClientRects().length > 0 && n.getBoundingClientRect().width > 0 && n.getBoundingClientRect().height > 0;
  const single = query => {
    const nodes = all(query);
    if (nodes.length !== 1 || !visible(nodes[0])) issue('missing, hidden or ambiguous specimen');
    return nodes[0];
  };
  if (document.querySelector('base,iframe,embed,object,video,canvas,meta[http-equiv="refresh" i],input[type=password]')) {
    issue('unsupported active or sensitive snapshot');
  }
  if (all('link[rel~=stylesheet]').some(n => !n.sheet) || [...document.images].some(n => !n.complete || !n.naturalWidth) ||
      [...document.fonts].some(f => f.status === 'error')) issue('missing local asset');
  if (document.getAnimations().some(a => a.playState === 'running')) issue('unsettled animation');
  const height = Math.max(innerHeight, document.documentElement.scrollHeight);
  if (height > 16000 || scrollX || scrollY || devicePixelRatio !== 1) issue('unsupported viewport or scroll position');
  const special = ['[role=status]','[role=alert]','[role=tab]','[aria-selected]','[aria-current]','[aria-pressed]',
    '[aria-disabled]','[aria-checked]','[aria-expanded]','[aria-busy]','[aria-invalid]',':disabled',':checked',
    '[data-state]','[data-status]','.badge','.success','.danger','.warning','.error',
    '.selected','.active','.is-active', ...preserveColors].join(',');
  for (const q of preserveColors) if (!all(q).some(visible)) issue('missing semantic color target');
  const signature = [document.body.outerHTML];
  const wraps = [], scrollAreas = [], controls = new Map();
  const positions = new Map();
  let overflow = document.documentElement.scrollWidth > innerWidth, semantic = 0, icons = 0;
  for (const [i,n] of all('body,body *').entries()) {
    if (!visible(n)) continue;
    if (objects.length) positions.set(n,i);
    const s = getComputedStyle(n), b = n.getBoundingClientRect();
    const icon = n.matches('svg,svg *,img,[role="img"]');
    const protectedColor = Boolean(n.closest(special));
    if (icon) icons++;
    if (protectedColor) semantic++;
    signature.push([i, n.currentSrc, s.opacity, s.filter, s.clipPath, s.maskImage, s.pointerEvents, s.backgroundImage,
      s.textTransform, s.order, b.bottom <= 0 || b.right <= 0 || b.left >= innerWidth || b.top >= height,
      getComputedStyle(n,'::before').content, getComputedStyle(n,'::after').content,
      icon && [s.fill,s.stroke,s.strokeWidth,s.d,s.objectFit,s.transform],
      protectedColor && [s.color,s.backgroundColor,s.borderColor,s.boxShadow]]);
    if (n.clientWidth && n.scrollWidth > n.clientWidth + 1) {
      if (['auto','scroll'].includes(s.overflowX)) scrollAreas.push(i);
      else overflow = true;
    }
    if (n.clientHeight && n.scrollHeight > n.clientHeight + 1 && ['hidden','clip'].includes(s.overflowY)) overflow = true;
    const rows = new Set();
    for (const child of n.childNodes) {
      if (child.nodeType !== Node.TEXT_NODE || !child.data.trim()) continue;
      const range = document.createRange();
      range.selectNodeContents(child);
      for (const rect of range.getClientRects()) if (rect.width && rect.height) rows.add(Math.round(rect.top));
    }
    signature.push([i, Boolean(rows.size), rows.size > 0 && (s.color === 'rgba(0, 0, 0, 0)' || s.webkitTextFillColor === 'rgba(0, 0, 0, 0)')]);
    wraps[i] = rows.size;
    if (proposed && n.matches('button,[role=button],input:is([type=button],[type=submit],[type=reset],[type=image])')) {
      controls.set(n, globalThis[Symbol.for('wss.buttonFacts')](n));
    }
  }
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(JSON.stringify(signature)));
  const preservation = { fingerprint: [...new Uint8Array(digest)].map(v => v.toString(16).padStart(2,'0')).join(''),
    icons, semantic, links:all('a[href]').length, tabs:all('[role=tab]').length };
  const groups = align.map(({selector,edge}) => {
    const boxes = all(selector).filter(visible).map(n => n.getBoundingClientRect());
    if (boxes.length < 2) issue('missing alignment group members');
    const values = boxes.map(b => edge === 'centerX' ? b.x + b.width/2 : edge === 'centerY' ? b.y + b.height/2 : b[edge]);
    return { selector, edge, deviation:Math.max(...values) - Math.min(...values) };
  });
  const result = { wraps, scrollAreas, overflow, preservation, groups, height };
  function checkBounds(n, b, object=false) {
    if (b.x < 0 || b.y < 0 || b.right > innerWidth || b.bottom > height) issue('specimen outside the capture');
    for (let p=object ? n : n.parentElement; p; p=p.parentElement) {
      const s=getComputedStyle(p);
      if (object && (p.hidden || s.contentVisibility === 'hidden' || s.clip !== 'auto' ||
          s.clipPath !== 'none' || s.maskImage !== 'none' || s.filter.includes('opacity(0)')))
        issue('hidden or clipped object');
      if (p === n) continue;
      const rect=p.getBoundingClientRect();
      const left=rect.left+p.clientLeft, top=rect.top+p.clientTop;
      if (s.overflowX !== 'visible' && (b.left < left-.5 || b.right > left+p.clientWidth+.5) ||
          s.overflowY !== 'visible' && (b.top < top-.5 || b.bottom > top+p.clientHeight+.5)) issue('clipped specimen');
    }
  }
  // Before the temporary declaration probes, measure the same nodes on both sides.
  const rootFontSizePx = parseFloat(getComputedStyle(document.documentElement).fontSize);
  if (objects.length && !(rootFontSizePx > 0 && Number.isFinite(rootFontSizePx))) issue('invalid root font size');
  result.objects = objects.map(({selector, properties}) => {
    const n = single(selector);
    const position = positions.get(n);
    if (!positions.delete(n)) issue('duplicate or unsupported object');
    const rect = n.getBoundingClientRect();
    checkBounds(n,rect,true);
    const style = getComputedStyle(n);
    const styles = Object.fromEntries(properties.map(k => {
      const value = style.getPropertyValue(k);
      if (!value.trim() || value.length > 1024 || !/^[\p{L}\p{N}\p{M} _.,'"#%()+*\/-]+$/u.test(value) ||
          value.replace(/ \/ (?=[0-9.])/g,' ').includes('/') || /(?:url|attr|expression|image-set|var)\s*\(/i.test(value))
        issue('unsupported computed object style');
      return [k,value];
    }));
    const {x,y,width,height} = rect;
    return {position, measured:{box:{x,y,width,height},styles,rootFontSizePx}};
  });
  if (!proposed) return result;
  const active = rules => [...rules].flatMap(r => r instanceof CSSMediaRule ?
    (matchMedia(r.conditionText).matches ? active(r.cssRules) : []) : [r]);
  const rules = active(globalThis[Symbol.for('wss.proposal')].cssRules);
  result.buttons = [...controls.values()];
  result.specimens = specimens.map(({ruleId,selector,ruleSelector=selector,properties}) => {
    const n = single(selector), b = n.getBoundingClientRect();
    if (!n.matches(ruleSelector)) issue('specimen does not match rule');
    const canonical = new CSSStyleSheet();
    canonical.replaceSync(ruleSelector + '{}');
    const matching = rules.filter(r => r.selectorText === canonical.cssRules[0]?.selectorText);
    checkBounds(n,b);
    const x = Math.floor(b.x), y = Math.floor(b.y);
    const box = {x,y,width:Math.ceil(b.right)-x,height:Math.ceil(b.bottom)-y};
    const styles = Object.fromEntries(properties.map(k => [k,getComputedStyle(n).getPropertyValue(k)]));
    // Resolve variables, units and shorthands in the same box, then restore the exact static snapshot.
    const previous = n.getAttribute('style');
    for (const k of properties) {
      const value = matching.map(r => r.style.getPropertyValue(k)).filter(Boolean).at(-1);
      if (!styles[k] || !value || /url\(/i.test(styles[k])) issue('missing active CSS declaration');
      n.style.setProperty(k,value,'important');
    }
    const expected = Object.fromEntries(properties.map(k => [k,getComputedStyle(n).getPropertyValue(k)]));
    if (properties.some(k => expected[k] !== styles[k])) issue('overridden CSS declaration');
    if (previous === null) n.removeAttribute('style');
    else n.setAttribute('style',previous);
    const rootFontSizePx = parseFloat(getComputedStyle(document.documentElement).fontSize);
    return {ruleId,selector,ruleSelector,box,styles,expected,rootFontSizePx,...(controls.has(n) ? {buttonFacts:controls.get(n)} : {})};
  });
  return result;
}

// Default policy in verify_buttons.py. Nonstandard geometry requires scoped review.
function aligned(f) {
  if (!f || f.height < 44 || f.overflow || f.clipped || f.avoidable) return false;
  if (f.gap !== null && (Math.abs(f.gap - 8) > .5 || Math.abs(f.iconOffset) > .5)) return false;
  return [0,2].every(i => {
    const min = i ? 10 : 16;
    return f.padding[i] === f.padding[i+1] && f.padding[i] >= min && f.padding[i] <= 2*min &&
      Math.min(f.clear[i],f.clear[i+1]) >= min-.5 && Math.abs(f.clear[i]-f.clear[i+1]) <= 1;
  });
}

const policy = "default-src 'none'; script-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; " +
  "font-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'";

async function render(browser, entry, viewport, scope, inputs, proposed) {
  const context = await browser.newContext({ viewport, colorScheme:entry.context.theme, forcedColors:'none', reducedMotion:'reduce',
    deviceScaleFactor:1, offline:true, javaScriptEnabled:false, serviceWorkers:'block', acceptDownloads:false });
  try {
    const url = new URL(entry.file,origin).href;
    let loaded = false, blocked = false;
    await context.route('**/*', route => {
      const req = route.request();
      if (!loaded && req.url() === url && req.isNavigationRequest()) {
        loaded = true;
        return route.fulfill({ contentType:'text/html; charset=utf-8', body:entry.html, headers:{
          'Content-Security-Policy':policy, 'X-DNS-Prefetch-Control':'off', 'X-Content-Type-Options':'nosniff' } });
      }
      const asset = inputs.assets.get(req.url());
      if (asset && !req.isNavigationRequest() && ['stylesheet','image','font'].includes(req.resourceType())) return route.fulfill(asset);
      blocked = true;
      return route.abort();
    });
    const page = await context.newPage();
    page.setDefaultTimeout(10000);
    page.on('console', msg => { if (msg.type() === 'error') blocked = true; });
    await page.goto(url);
    if (proposed) await page.evaluate(css => {
      const el = document.createElement('style');
      el.textContent = css;
      document.head.append(el);
      globalThis[Symbol.for('wss.proposal')] = el.sheet;
    }, decode(inputs.css));
    await page.evaluate(async () => {
      document.body.getBoundingClientRect();
      await Promise.all([document.fonts.ready, ...[...document.images].map(img => img.decode())]);
    });
    // Only the installed collector and this module supply executable code. Pass all plan data separately.
    await page.evaluate(inputs.measure);
    const data = await page.evaluate(inspect, {...scope,proposed});
    check(!secret.test(JSON.stringify(data.objects)), 'Remove credential material from object measurements.');
    const png = await page.screenshot({ type:'png', fullPage:true, scale:'css', animations:'disabled' });
    check(!blocked && loaded && page.url() === url, 'Blocked resource, navigation or browser error.');
    check(png.readUInt32BE(16) === viewport.width && png.readUInt32BE(20) === data.height,
      'Full-page screenshot dimensions disagree with measured content.');
    return { ...data,png };
  } catch (error) {
    if (error instanceof CaptureError) throw error;
    const detail = /^(?:page.evaluate: )?Error: capture\/([a-zA-Z ,]+)\/end/.exec(error.message)?.[1];
    throw new CaptureError(detail ?? 'Could not render static HTML. Check copied assets, CSS, selectors and fonts.');
  } finally { await context.close(); }
}

async function pair(browser, entry, device, input, output) {
  const [width,height] = devices[device], viewport = { width,height };
  const { title,context:{system,page,role,state,theme,fixture} } = entry;
  const id = entry.id + '-' + device.toLowerCase();
  const enabled = s => !s.devices || s.devices.includes(device);
  const scope = { specimens:entry.specimens.filter(enabled), align:(entry.align ?? []).filter(enabled),
    objects:(entry.objects ?? []).filter(enabled), preserveColors:entry.preserveColors ?? [] };
  check(scope.specimens.length, 'Missing device specimens.');
  const current = await render(browser,entry,viewport,scope,input,false);
  const proposed = await render(browser,entry,viewport,scope,input,true);
  const objects = scope.objects.map(({objectId,selector},i) => {
    const before = current.objects[i], after = proposed.objects[i];
    check(before.position === after.position, 'Object selector changed targets between captures.');
    return {objectId,selector,current:before.measured,proposed:after.measured};
  });
  const wraps = proposed.wraps.flatMap((n,i) => n > Math.max(1,current.wraps[i] ?? 0) ? [i] : []);
  const checks = {
    overflow: !proposed.overflow && proposed.scrollAreas.every(i => current.scrollAreas.includes(i)),
    wrapping: !wraps.length && !proposed.buttons.some(f => f?.avoidable),
    alignment: proposed.groups.every(g => g.deviation <= .5) && proposed.buttons.every(aligned),
    preservation: current.preservation.fingerprint === proposed.preservation.fingerprint
  };
  const failures = Object.keys(checks).filter(k => !checks[k]);
  check(!failures.length, 'Hold preview for ' + failures.join(', ') + (wraps.length ? ' at DOM indexes '+wraps.join(', ') : ''));
  const save = async (key,bytes) => {
    const file = id + '-' + key + '.png';
    await writeFile(path.join(output,file),bytes,{ flag:'wx', mode:0o600 });
    return {path:file,sha256:sha(bytes)};
  };
  const notes = entry.notes?.length ? [...entry.notes] : ['Static synthetic data. Interactions require separate testing.'];
  if (proposed.scrollAreas.length) notes.push('Existing horizontal scroll areas show their starting position.');
  return { id,title,device,context:{system,page,role,state,theme,fixture,viewport,scroll:{x:0,y:0},
    engine:'Chromium ' + browser.version(),renderer:'Offline static HTML',...(entry.viewId ? {viewId:entry.viewId} : {})},
    current:await save('current',current.png), proposed:await save('proposed',proposed.png),
    ...(entry.objects ? {objects} : {}),
    specimens:proposed.specimens, checks, notes,
    receipt:{current:current.preservation,proposed:proposed.preservation,alignment:proposed.groups,
      buttons:proposed.buttons.length, wrapRegressions:wraps.length, currentOverflow:current.overflow,
      proposedOverflow:proposed.overflow, snapshotSha256:sha(entry.html)} };
}

export async function capture(planPath, { out = 'captured', channel } = {}) {
  check(identifier(out) && !out.endsWith('.'), 'Choose a new private output folder beside the plan.');
  check(!channel || ['chrome','msedge','chromium'].includes(channel), 'Select a supported browser channel.');
  const input = await inputs(planPath);
  const output = path.join(input.root,out);
  const collector = await readFile(new URL('./collect-dom.js',import.meta.url),'utf8');
  const measurement = collector.slice(collector.indexOf('  function buttonFacts('),collector.indexOf('  // END button geometry'));
  input.measure = 'globalThis[Symbol.for("wss.buttonFacts")] = ' + measurement;
  let chromium;
  try { ({ chromium } = createRequire(import.meta.url)('playwright')); }
  catch { throw new CaptureError('Playwright unavailable. Use an authorized local browser adapter or record a gap.'); }
  const browser = await chromium.launch({ channel, headless:true,
    args:['--host-resolver-rules=MAP * ~NOTFOUND','--disable-background-networking','--disable-blink-features=ForcedColors'] })
    .catch(() => { throw new CaptureError('Browser unavailable. Use an existing approved Chromium channel or record a gap.'); });
  try {
    await mkdir(output,{mode:0o700}).catch(() => { throw new CaptureError('Choose a new writable output directory.'); });
    const pages = [];
    for (const entry of input.pages) {
      for (const device of Object.keys(devices)) {
        try { pages.push(await pair(browser,entry,device,input,output)); }
        catch (e) {
          if (e instanceof CaptureError) throw new CaptureError(entry.id + ' ' + device + ' — ' + e.message);
          throw e;
        }
      }
    }
    const preview = { schema:'design-previews/1', synthetic:true, cssSha256:sha(input.css), pages };
    await writeFile(path.join(output,'preview.json'), JSON.stringify(preview,null,2) + '\n', {flag:'wx',mode:0o600});
    return preview;
  } finally { await browser.close(); }
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  try {
    const [, , plan, ...args] = process.argv, options = {};
    const usage = 'Use design-capture.mjs plan.json [--out captured] [--channel chrome].';
    check(plan && !(args.length % 2),usage);
    for (let i=0; i<args.length; i+=2) {
      check(['--out','--channel'].includes(args[i]) && !Object.hasOwn(options,args[i].slice(2)),usage);
      options[args[i].slice(2)] = args[i+1];
    }
    const preview = await capture(plan,options);
    console.log(preview.pages.length + ' measured comparisons saved. Review the images before use.');
  } catch (error) {
    console.error(error instanceof CaptureError ? error.message : 'Unavailable. Review the private plan, files and browser.');
    process.exitCode = 1;
  }
}
