import { renderCatalogDocument } from './catalog-report.mjs';

const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const color = value => /^(?:#[\da-f]{3,4}|#[\da-f]{6}|#[\da-f]{8}|transparent|currentcolor|black|white|red|green|blue|navy|teal|purple|gray|grey|silver|maroon|olive|lime|aqua|fuchsia|yellow|orange|rebeccapurple)$/i.test(value)
  || /^(?:rgb|rgba|hsl|hsla)\(\s*[\d.%+\-\s,/]+\)$/i.test(value);
const length = value => /^(?:0|\d*\.?\d+(?:px|rem|em|ch|%|vh|vw|vmin|vmax))$/.test(value);
const lengths = value => value.split(/\s+/).length <= 4 && value.split(/\s+/).every(length);
const line = value => value === 'normal' || length(value) || /^\d*\.?\d+$/.test(value);
const family = value => value.split(',').every(part => /^(?:[a-z][a-z\d -]*|"[a-z\d -]+"|'[a-z\d -]+')$/i.test(part.trim()));
const border = value => value === 'none' || (() => {
  const m = value.match(/^(0|\d*\.?\d+(?:px|rem|em))\s+(solid|dashed|dotted|double)\s+(.+)$/);
  return Boolean(m && color(m[3]));
})();
const keywords = words => value => words.split(' ').includes(value);
const allowed = {
  'font-family': family, 'font-size': length, 'font-weight': value => ['normal', 'bold'].includes(value) || (/^\d+$/.test(value) && Number(value) >= 1 && Number(value) <= 1000),
  'font-style': keywords('normal italic oblique'), 'line-height': line,
  'font-variant-numeric': keywords('normal tabular-nums proportional-nums lining-nums oldstyle-nums'),
  'letter-spacing': value => value === 'normal' || /^-?\d*\.?\d+(?:px|rem|em)$/.test(value),
  color, 'background': color, 'background-color': color,
  'border-color': color, 'border-width': lengths, 'border-style': keywords('none solid dashed dotted double'),
  border, 'border-top': border, 'border-right': border, 'border-bottom': border, 'border-left': border,
  'border-radius': lengths, padding: lengths, 'padding-inline': lengths, 'padding-block': lengths,
  gap: lengths, 'row-gap': length, 'column-gap': length,
  width: value => length(value) || ['auto', 'fit-content', 'max-content', 'min-content'].includes(value),
  height: value => length(value) || value === 'auto',
  'min-width': length, 'max-width': length, 'min-height': length, 'max-height': length,
  'text-align': keywords('start end left right center'), 'vertical-align': keywords('top middle bottom baseline'),
  'text-transform': keywords('none uppercase lowercase capitalize'),
  'text-decoration': keywords('none underline line-through'),
  'white-space': keywords('normal nowrap pre-wrap'),
  'box-shadow': value => value === 'none',
  outline: border, 'outline-color': color, 'outline-width': length,
  'outline-style': keywords('none solid dashed dotted double'), 'outline-offset': length,
  opacity: value => /^(?:\d+(?:\.\d+)?|\.\d+)$/.test(value) && Number(value) >= 0 && Number(value) <= 1,
};

// Every declaration is validated independently. Unknown properties remain text in
// the catalog; no raw stylesheet, custom property or unresolved variable is used.
function safeStyles(values = {}) {
  const declarations = [], rejected = [];
  for (const [rawKey, rawValue] of Object.entries(values)) {
    const key = rawKey.replace(/[A-Z]/g, c => '-' + c.toLowerCase());
    const value = String(rawValue).trim();
    const unsafe = /[<>;{}@\\\u0000-\u001f\u007f]/.test(value) || /(?:url|expression|var|env|attr)\s*\(|javascript\s*:|data\s*:|\/\*/i.test(value);
    if (!unsafe && Object.hasOwn(allowed, key) && allowed[key](value)) declarations.push(`${key}:${value}`);
    else rejected.push([rawKey, String(rawValue)]);
  }
  return { css: declarations.join(';'), rejected };
}

function role(item) {
  const value = [item.id, item.name, item.semanticRole].join(' ').replace(/([a-z])([A-Z])/g, '$1 $2').toLowerCase().replace(/[_/-]+/g, ' ');
  if (/\bdisabled\b|\bunavailable (?:action|control|state)\b/.test(value)) return 'disabled';
  if (/\bsecondary\b|\bcancel\b/.test(value)) return 'secondary';
  if (/\bprimary\b/.test(value)) return 'primary';
  if (/\bselection\b|\bselected\b|\btab(?:s)?\b|\bfilter(?:s)?\b/.test(value)) return 'selection';
  if (/\btable\b.*\b(?:header|heading|column)\b|\bcolumn heading\b/.test(value) && !/\brow heading\b/.test(value)) return 'table-header';
  if (/\btable\b.*\b(?:body|data|cell|numeric)\b|\bdata (?:cell|numeric)\b/.test(value)) return 'table-body';
  if (/\b(?:chart|graph)\b.*\blabel\b/.test(value)) return 'chart-label';
  if (/\b(?:chart|graph|horizontal bar)\b/.test(value)) return 'chart';
  if (/\bpage (?:title|heading)\b|\bdocument title\b|\bh1\b/.test(value)) return 'page-title';
  if (/\bsection (?:title|heading)\b|\bh2\b/.test(value)) return 'section';
  if (/\bbody\b|\bparagraph\b|\bsummary\b/.test(value)) return 'body';
  if (/\blabel\b/.test(value)) return 'label';
  return 'unknown';
}

const styleAttribute = values => ` style="${esc(safeStyles(values).css)}"`;
const knownStandard = item => ['Proposed', 'Approved'].includes(item.standard?.status);
const recordedStates = item => item.standard?.stateStyles ?? {};

/** Render a sanitized, offline, inert showcase plus the complete catalog.
 * Appearance comes only from Proposed/Approved object standards. Structural
 * specimen CSS is report chrome, never evidence of a site value or workflow.
 */
export function renderCatalogPreview(pack) {
  const objects = pack.catalog?.objects ?? [];
  const available = objects.filter(knownStandard);
  const find = kind => available.find(item => role(item) === kind);
  const central = find('body') ?? find('page-title');
  const centralFamily = central?.standard.styles?.['font-family'] ?? central?.standard.styles?.fontFamily;
  const fontCss = centralFamily === undefined ? '' : safeStyles({ 'font-family': centralFamily }).css;
  const notes = [];
  for (const item of available) {
    for (const [state, values] of [['default', item.standard.styles], ...Object.entries(recordedStates(item))]) {
      for (const [key, value] of safeStyles(values).rejected) {
        if (role(item) === 'chart' && ['type', 'chart-type'].includes(key)) continue; // metadata is retained in the full catalog
        if (role(item) === 'chart' && ['series-color', 'bar-color', 'fill'].includes(key) && safeStyles({ 'background-color': value }).css) continue; // validated semantic bar-fill mapping below
        notes.push(`<li><b>${esc(item.id)} / ${esc(state)}:</b> ${esc(key)} = <code>${esc(value)}</code> — display only; unsupported or unsafe CSS was not applied.</li>`);
      }
    }
  }
  function example(item, kind) {
    const values = item.standard.styles ?? {};
    const title = `<h3>${esc(item.name)} <small>${esc(item.standard.status)}</small></h3>`;
    const attribution = `<p class="wss-meta">Recorded standard: ${esc(item.id)}. ${esc(item.standard.decisionId ?? 'No decision ID recorded.')}</p>`;
    const styled = (tag, text, styles = values, attrs = '') => `<${tag} data-standard-object="${esc(item.id)}"${attrs}${styleAttribute(styles)}>${esc(text)}</${tag}>`;
    let specimen = '';
    if (['primary', 'secondary', 'selection', 'disabled'].includes(kind)) {
      const label = { primary: 'Primary action', secondary: 'Secondary action', selection: 'Selection control', disabled: 'Unavailable action' }[kind];
      specimen = styled('button', label, values, ` type="button" data-preview-state="default"${kind === 'disabled' ? ' disabled' : ''}`);
      for (const [state, stateValues] of Object.entries(recordedStates(item))) {
        if (!['hover', 'focus', 'focus-visible', 'pressed', 'selected', 'disabled', 'loading'].includes(state)) continue;
        // A Cancel specimen stays enabled. Unavailable appearance is shown as its
        // own role, rather than conflating secondary priority with disability.
        if (kind === 'secondary' && state === 'disabled') continue;
        specimen += styled('button', `${label}: ${state}`, { ...values, ...stateValues }, ` type="button" data-preview-state="${state}"${state === 'disabled' || kind === 'disabled' ? ' disabled' : ''}${kind === 'selection' && state === 'selected' ? ' aria-pressed="true"' : ''}`);
      }
      if (kind === 'secondary') specimen += '<p>Cancel, when present in the application, remains an enabled secondary action.</p>';
      if (kind === 'selection' && !recordedStates(item).selected) specimen += '<p>Selected appearance is not recorded; no selected example is inferred.</p>';
    } else if (kind === 'page-title') specimen = styled('div', 'Example page title');
    else if (kind === 'section') specimen = styled('div', 'Example section title');
    else if (kind === 'body') specimen = styled('p', 'Synthetic body or summary text demonstrates the recorded text role.');
    else if (kind === 'label') specimen = styled('span', 'Example field label');
    else return '';
    return `<article class="wss-sample" data-preview-role="${kind}">${title}${attribution}<div class="wss-specimen" inert>${specimen}</div></article>`;
  }
  const samples = available.map(item => example(item, role(item))).join('');
  const header = find('table-header'), body = find('table-body');
  const table = header || body ? `<article class="wss-sample"><h3>Table role specimen</h3><p>Synthetic rows; columns, values, order and workflow are illustrative.</p><div class="wss-overflow" inert><table class="wss-table"><thead><tr><th${header ? ` data-standard-object="${esc(header.id)}"${styleAttribute(header.standard.styles)}` : ''}>Example item</th></tr></thead><tbody><tr><td${body ? ` data-standard-object="${esc(body.id)}"${styleAttribute(body.standard.styles)}` : ''}>Synthetic value</td></tr></tbody></table></div></article>` : '';
  const chart = available.find(item => role(item) === 'chart' && [item.standard?.styles?.type, item.standard?.styles?.['chart-type'], ...item.variants.map(v => v.styles?.type)].some(value => /^(?:horizontal[ -]bar|bar(?: chart)?)$/i.test(String(value ?? ''))));
  const chartLabel = find('chart-label');
  let graph = '';
  if (chart) {
    const s = chart.standard.styles;
    const series = s['series-color'] ?? s['bar-color'] ?? s.fill;
    const barStyle = series === undefined ? '' : styleAttribute({ 'background-color': series });
    graph = `<article class="wss-sample"><h3>Horizontal bar specimen</h3><p>Synthetic values and geometry, not application data. Existing scales, units, series and behavior remain unchanged.</p><div class="wss-bars" data-standard-object="${esc(chart.id)}"${styleAttribute(s)} inert>${['Example A', 'Example B'].map((label, i) => `<div class="wss-bar-row"><span${chartLabel ? ` data-standard-object="${esc(chartLabel.id)}"${styleAttribute(chartLabel.standard.styles)}` : ''}>${label}</span><span class="wss-bar" data-synthetic-value="${i ? '40' : '65'}"${barStyle}><span>${i ? '40' : '65'}</span></span></div>`).join('')}</div></article>`;
  }
  const disabled = !find('disabled') && find('primary')?.standard.stateStyles?.disabled;
  const disabledSample = disabled ? `<article class="wss-sample"><h3>Unavailable state</h3><p>Only the existing application determines availability.</p><div inert><button type="button" disabled data-preview-state="disabled"${styleAttribute({ ...find('primary').standard.styles, ...disabled })}>Unavailable action</button></div></article>` : '';
  const showcase = `<section id="synthetic-style-showcase" class="wss-showcase"><h2>Recorded standards: synthetic usage specimens</h2><p><strong>Illustrative and inert. No actual application match is established.</strong> Human acceptance: ${esc(pack.acceptance?.status ?? 'pending')}. Proposed and Approved records retain their individual status.</p><p>Only declared safe style properties are applied. Unrecorded appearance uses browser/report defaults, not a claimed site standard. These specimens establish no page layout, action order, data or runtime behavior.</p>${centralFamily === undefined ? '<p>No body/page-title font family is recorded; a site font is not inferred.</p>' : `<p>Central specimen font source: ${esc(central.id)}; ${esc(centralFamily)}. Each object’s own standard overrides it where declared.</p>`}${samples}${disabledSample}${table}${graph}${!available.length ? '<p>No Proposed or Approved object standards are available to demonstrate.</p>' : ''}${notes.length ? `<details class="wss-style-notes" open><summary>Display-only style values</summary><ul>${notes.join('')}</ul></details>` : ''}</section>`;
  const css = `<style>/* Report structure only; role appearance is bound in sanitized inline declarations. */
.wss-showcase button{display:inline-grid;grid-auto-flow:column;align-items:center;justify-content:center;text-align:center;box-sizing:border-box;gap:8px;min-height:44px;padding:10px 16px;font:inherit}.wss-showcase{margin:24px 0}.wss-sample{margin:20px 0;padding:16px;border:1px solid currentColor}.wss-sample h3{margin-top:0}.wss-meta,.wss-sample small{font-size:.85em}.wss-specimen{display:flex;gap:12px;flex-wrap:wrap;align-items:start}.wss-specimen p{flex-basis:100%}.wss-overflow{overflow:auto}.wss-table{border-collapse:collapse;width:100%}.wss-table th,.wss-table td{vertical-align:top}.wss-bars{padding:12px}.wss-bar-row{display:grid;grid-template-columns:minmax(70px,1fr) 3fr;gap:12px;margin:12px 0}.wss-bar{display:block;min-height:24px}.wss-bar[data-synthetic-value="65"]{width:65%}.wss-bar[data-synthetic-value="40"]{width:40%}.wss-bar span{padding:0 4px}.wss-style-notes code{overflow-wrap:anywhere}.wss-showcase .wss-specimen,.wss-showcase .wss-table,.wss-showcase .wss-bars{${fontCss}}${fontCss ? `body{${fontCss}}` : ''}</style>`;
  return renderCatalogDocument(pack).replace('</head>', () => `${css}</head>`).replace(/(<main[^>]*>)/, match => `${match}${showcase}`);
}
