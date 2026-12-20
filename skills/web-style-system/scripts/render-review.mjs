#!/usr/bin/env node
import { mkdir, open, rm } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { readPack, validatePack } from './pack.mjs';
import { renderCatalogMarkdown, renderCatalogBody, renderCatalogDocument, catalogCss } from './catalog-report.mjs';
import { renderCatalogPreview } from './catalog-preview.mjs';

const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const cell = value => String(value ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/[\\`*_[\]()!#~]/g, '\\$&').replace(/\|/g, '&#124;').replace(/[\r\n]+/g, ' ');
const sorted = values => [...(values ?? [])].sort((a, b) => String(a.id ?? a.name ?? '').localeCompare(String(b.id ?? b.name ?? ''), 'en'));
const json = value => JSON.stringify(value ?? {}, null, 2);
const evidenceText = items => (items ?? []).map(item => typeof item === 'string' ? item : [item.pageId, item.selector, item.note, item.screenshot].filter(Boolean).join(' · ')).join('; ');

/** Evidence remains local. Reject remote, absolute, encoded, or traversing paths. */
export function safeImagePath(value) {
  if (typeof value !== 'string' || !value || /[\\:%?#\u0000-\u001f]/.test(value) || value.startsWith('/')) return null;
  const parts = value.split('/');
  if (parts.some(part => !part || part === '.' || part === '..' || !/^[a-zA-Z0-9_ .-]+$/.test(part))) return null;
  if (!/\.(png|jpe?g|webp|gif|avif)$/i.test(value)) return null;
  return parts.map(encodeURIComponent).join('/');
}

function safeLink(value) {
  try {
    const url = new URL(value);
    return ['http:', 'https:'].includes(url.protocol) && !url.username && !url.password ? url.href : null;
  } catch { return null; }
}

function evidenceHtml(items) {
  if (!items?.length) return '<p class="muted">No evidence recorded.</p>';
  return `<ul>${items.map(item => `<li>${escapeHtml(typeof item === 'string' ? item : [item.pageId, item.selector, item.note].filter(Boolean).join(' · '))}${typeof item === 'object' && item.screenshot ? imageHtml(item.screenshot, 'Component evidence') : ''}</li>`).join('')}</ul>`;
}

function imageHtml(imagePath, label) {
  const safe = safeImagePath(imagePath);
  return safe ? `<figure><img src="${safe}" alt="${escapeHtml(label)}" loading="lazy"><figcaption>${escapeHtml(label)}</figcaption></figure>` : `<p class="unavailable">${escapeHtml(label)}: unavailable. Supply a safe local raster image relative to this report.</p>`;
}

function imageMarkdown(imagePath, label) {
  const safe = safeImagePath(imagePath);
  return safe ? `![${cell(label)}](${safe})` : `${cell(label)}: unavailable.`;
}

function comparisonsHtml(pack) {
  if (!pack.comparisons?.length) return '<p class="unavailable">No reference/implementation comparison recorded. A visual match has not been established.</p>';
  return sorted(pack.comparisons).map(item => `<article class="comparison"><h3>${escapeHtml(item.id)}</h3><p>${escapeHtml(item.viewport?.width)} × ${escapeHtml(item.viewport?.height)} · ${escapeHtml(item.state)} · Scroll: ${escapeHtml(item.scroll)} · Verdict: ${escapeHtml(item.verdict)}</p><div class="comparison-grid"><section><h4>Supplied or approved reference</h4>${imageHtml(item.reference?.path, item.reference?.label || 'Reference')}</section><section><h4>Rendered implementation</h4>${imageHtml(item.implementation?.path, item.implementation?.label || 'Implementation')}</section></div><p>${escapeHtml(item.notes)}</p></article>`).join('');
}

function statusNotice(pack) {
  const captured = pack.pages.filter(page => page.status === 'captured').length;
  return `<div class="notice"><strong>Reference: ${escapeHtml(pack.project.referenceStatus)}. Human acceptance: ${escapeHtml(pack.acceptance.status)}.</strong><p>${captured} of ${pack.pages.length} recorded page/view/state entries captured. Unvisited pages and untested states remain unknown. ${pack.project.referenceStatus === 'missing' ? 'An approved visual match cannot be claimed while the reference is missing.' : 'Reference status alone does not establish a rendered match.'}</p>${pack.meta?.source === 'fixture' ? '<p><strong>Demonstration fixture: these examples are not a live site audit or approved site branding.</strong></p>' : ''}</div>`;
}

/** Requested role/viewport coverage is separate from the rows that happened to be recorded. */
export function coverageRows(pack) {
  const types = [...new Set(pack.pages.map(page => page.pageType))].sort();
  const rows = [];
  for (const pageType of types.length ? types : ['No page types recorded']) {
    for (const role of [...pack.scope.roles].sort()) {
      for (const viewport of [...pack.scope.viewports].sort((a, b) => a.width - b.width || a.height - b.height)) {
        const entries = pack.pages.filter(page => page.pageType === pageType && page.role === role && page.viewport.width === viewport.width && page.viewport.height === viewport.height);
        const captured = entries.filter(page => page.status === 'captured').length;
        rows.push([pageType, role, `${viewport.width} × ${viewport.height}`, entries.length ? `${captured} captured; ${entries.length - captured} not captured` : 'Missing coverage: no entries recorded']);
      }
    }
  }
  return rows;
}

function scopeHtml(pack) {
  return `<p>Requested roles: ${escapeHtml(pack.scope.roles.join(', '))}. Requested viewports: ${escapeHtml(pack.scope.viewports.map(viewport => `${viewport.width} × ${viewport.height}`).join(', '))}.</p>${table(['Known page type', 'Requested role', 'Requested viewport', 'Recorded coverage'], coverageRows(pack).map(row => row.map(escapeHtml)))}<p class="muted">This matrix summarizes recorded page types by requested role and viewport. A captured entry covers only its recorded URL, theme, and state. Other routes, themes, and interaction states remain unknown; no entries means missing coverage.</p>`;
}

export function renderMarkdown(pack) {
  const captured = pack.pages.filter(page => page.status === 'captured').length;
  const lines = [`# UI Visual Specification — ${cell(pack.project.name)}`, '', `Source: ${cell(pack.meta?.source)}. Mode: ${cell(pack.meta?.mode)}. Recorded: ${cell(pack.meta?.createdAt)}.`, '', `**Reference: ${cell(pack.project.referenceStatus)}. Human acceptance: ${cell(pack.acceptance.status)}.**`, '', `Brand basis: ${cell(pack.project.brandBasis)}`, '', `${captured} of ${pack.pages.length} recorded page/view/state entries captured. Unvisited pages and untested states remain unknown.`, '', ...(pack.project.referenceStatus === 'missing' ? ['Reference unavailable. A visual match has not been established.', ''] : []), ...(pack.meta?.source === 'fixture' ? ['Demonstration fixture only. This is not a live audit or approved site branding.', ''] : []), '## Scope and coverage', '', `Origins: ${pack.scope.allowedOrigins.map(cell).join(', ')}. Paths: ${pack.scope.pathPrefixes.map(cell).join(', ')}. Page limit: ${cell(pack.scope.pageLimit)}.`, '', '| Page | Type / role | Viewport / state | Status | Evidence / reason |', '| --- | --- | --- | --- | --- |'];
  for (const page of sorted(pack.pages)) lines.push(`| ${cell(page.id)}: ${cell(page.url)} | ${cell(page.pageType)} / ${cell(page.role)} | ${cell(page.viewport?.width)} × ${cell(page.viewport?.height)} / ${cell(page.theme)} / ${cell(page.state)} | ${cell(page.status)} | ${cell(page.reason || (page.evidence ?? []).map(item => typeof item === 'string' ? item : [item.selector, item.note].filter(Boolean).join(': ')).join('; '))} |`);
  lines.push('', `Requested roles: ${pack.scope.roles.map(cell).join(', ')}. Requested viewports: ${pack.scope.viewports.map(viewport => `${viewport.width} × ${viewport.height}`).join(', ')}.`, '', '| Known page type | Requested role | Requested viewport | Recorded coverage |', '| --- | --- | --- | --- |');
  for (const row of coverageRows(pack)) lines.push(`| ${row.map(cell).join(' | ')} |`);
  lines.push('', 'This matrix summarizes recorded page types by requested role and viewport. A captured entry covers only its recorded URL, theme, and state. Other routes, themes, and interaction states remain unknown; no entries means missing coverage.', '', '## Component usage', '');
  for (const component of sorted(pack.components)) {
    lines.push(`### ${cell(component.id)} — ${cell(component.kind)} / ${cell(component.purpose)}`, '', `Selector: ${cell(component.selector)}. Pages: ${component.pageIds.map(cell).join(', ')}. Decision: ${cell(component.decisionId || 'none')}.`, '', `**Observed:** ${cell(component.observed?.summary)}`, '', `Observed styles: ${cell(JSON.stringify(component.observed?.styles ?? {}))}`, '', `**Proposed:** ${cell(component.proposed?.summary)}`, '', `Proposed styles: ${cell(JSON.stringify(component.proposed?.styles ?? {}))}`, '', '**Approved:** Only the explicitly approved decision applies; proposals remain proposals.', '');
    for (const state of component.states ?? []) lines.push(`- ${cell(state.name)}: ${cell(state.status)}${state.reason ? ` — ${cell(state.reason)}` : ''}`);
    for (const evidence of component.evidence ?? []) lines.push(`- Evidence: ${cell(typeof evidence === 'string' ? evidence : [evidence.pageId, evidence.selector, evidence.note].filter(Boolean).join(' · '))}`);
    lines.push('');
  }
  lines.push('## Design tokens', '', '| Token | Value | Status | Evidence |', '| --- | --- | --- | --- |');
  for (const [name, token] of Object.entries(pack.tokens).sort(([a], [b]) => a.localeCompare(b, 'en'))) lines.push(`| ${cell(name)} | ${cell(token.value)} | ${cell(token.status)} | ${cell(evidenceText(token.evidence) || 'No evidence recorded')} |`);
  lines.push('', '## Decisions', '', '| ID | Components | Status | Summary and rationale | Approval |', '| --- | --- | --- | --- | --- |');
  for (const decision of sorted(pack.decisions)) lines.push(`| ${cell(decision.id)} | ${decision.componentIds.map(cell).join(', ')} | ${cell(decision.status)} | ${cell(decision.summary)} — ${cell(decision.rationale)} | ${cell([decision.approvedBy, decision.approvedAt].filter(Boolean).join(' · ') || 'Not approved')} |`);
  lines.push('', '## Reference and rendered implementation', '');
  if (!pack.comparisons.length) lines.push('No comparison recorded. A visual match has not been established.', '');
  for (const comparison of sorted(pack.comparisons)) lines.push(`### ${cell(comparison.id)}`, '', `${cell(comparison.viewport?.width)} × ${cell(comparison.viewport?.height)}. State: ${cell(comparison.state)}. Scroll: ${cell(comparison.scroll)}. Verdict: ${cell(comparison.verdict)}.`, '', '**Supplied or approved reference**', '', imageMarkdown(comparison.reference?.path, comparison.reference?.label || 'Reference'), '', '**Rendered implementation**', '', imageMarkdown(comparison.implementation?.path, comparison.implementation?.label || 'Implementation'), '', cell(comparison.notes), '');
  lines.push('## Checks and acceptance', '', '| Check | Result | Detail |', '| --- | --- | --- | --- |');
  for (const check of sorted(pack.checks)) lines.push(`| ${cell(check.name)} | ${cell(check.status)} | ${cell(check.detail)} |`);
  lines.push('', `Human acceptance: **${cell(pack.acceptance.status)}**${pack.acceptance.by ? ` by ${cell(pack.acceptance.by)}` : ''}${pack.acceptance.at ? ` at ${cell(pack.acceptance.at)}` : ''}.`, '', 'Automated checks cover only their stated scope. David or the designated project owner retains final visual and usability acceptance.', '', 'Use browser Print → Save as PDF for a PDF copy of the HTML specification.', '');
  return lines.join('\n') + (pack.catalog ? '\n\n' + renderCatalogMarkdown(pack) : '');
}

const CSS = `:root{color-scheme:light;--color-primary:#2457b5;--color-text:#17212f;--color-muted:#536174;--color-surface:#fff;--color-background:#f3f5f8;--color-border:#ccd4df;--color-danger:#a42030;--font-body:system-ui,sans-serif;--font-heading:system-ui,sans-serif;--font-size-base:16px;--radius:10px;--space-unit:8px}*{box-sizing:border-box}body{margin:0;background:var(--color-background);color:var(--color-text);font-family:var(--font-body);font-size:var(--font-size-base);line-height:1.55}main{max-width:1180px;margin:auto;padding:40px 28px 72px}h1,h2,h3,h4{font-family:var(--font-heading);line-height:1.2}h1{font-size:clamp(1.8rem,4vw,2.8rem);max-width:24ch;margin:10px 0 20px}h2{font-size:1.65rem;margin-top:0}h3{font-size:1.15rem}h4{font-size:1rem}p{max-width:80ch}a{color:var(--color-primary);text-underline-offset:.18em}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible,summary:focus-visible{outline:3px solid var(--color-primary);outline-offset:3px}.eyebrow{text-transform:uppercase;letter-spacing:.12em;font-size:.75rem;font-weight:750;color:var(--color-muted)}.lead{font-size:1.15rem;color:var(--color-muted)}.notice{background:#fff6df;border:1px solid #b99a46;border-left:5px solid #947019;padding:18px 22px;border-radius:var(--radius);margin:24px 0}.notice p{margin:8px 0 0}.section,.component,.comparison,.page-demo{padding:28px;margin:24px 0;background:var(--color-surface);border:1px solid var(--color-border);border-radius:var(--radius)}.muted{color:var(--color-muted)}.unavailable{padding:18px;background:var(--color-background);border:1px dashed var(--color-border)}.comparison-grid,.split,.preview-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}.comparison-grid section{min-width:0}.comparison-grid h4{margin-top:0}figure{margin:12px 0}img{display:block;max-width:100%;height:auto;border:1px solid var(--color-border)}figcaption{font-size:.875rem;color:var(--color-muted);margin-top:8px}.table-scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:.9rem}th,td{text-align:left;vertical-align:top;padding:12px 14px;border-bottom:1px solid var(--color-border);overflow-wrap:anywhere}th{background:var(--color-background);font-weight:700}code,pre{font-family:ui-monospace,monospace;font-size:.85rem}code{overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--color-background);padding:16px;border-radius:6px}.component{break-inside:avoid}.component h3{margin-top:0}.badge{display:inline-block;border:1px solid var(--color-border);padding:3px 9px;border-radius:999px;font-size:.75rem;font-weight:650}.swatches{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}.swatch{border:1px solid var(--color-border);border-radius:var(--radius);overflow:hidden}.swatch-sample{height:64px;border-bottom:1px solid var(--color-border)}.swatch-text{padding:12px}.swatch-text code{display:block}.row{display:flex;gap:12px;flex-wrap:wrap;align-items:center}.row.between{justify-content:space-between}button,.button{display:inline-grid;grid-auto-flow:column;align-items:center;justify-content:center;text-align:center;box-sizing:border-box;gap:8px;min-height:44px;padding:10px 16px;font:inherit;font-weight:650;line-height:1.35;border-radius:calc(var(--radius)*.6);border:1px solid var(--color-primary);background:var(--color-primary);color:white;cursor:pointer}.secondary{background:var(--color-surface);color:var(--color-primary)}.danger{background:var(--color-danger);border-color:var(--color-danger)}button:disabled{opacity:.55;cursor:not-allowed}.focus-example{outline:3px solid var(--color-primary);outline-offset:3px}label{display:block;font-weight:650;margin-bottom:6px}input,select,textarea{font:inherit;width:100%;border:1px solid var(--color-border);border-radius:calc(var(--radius)*.6);padding:10px 12px;background:var(--color-surface);color:var(--color-text)}input[aria-invalid=true]{border:2px solid var(--color-danger)}.field{margin:18px 0}.help,.error{font-size:.875rem;margin:6px 0}.error{color:var(--color-danger)}.image-placeholder{min-height:150px;display:grid;place-content:center;background:var(--color-background);border:1px dashed var(--color-border);text-align:center;padding:24px}.page-demo header{padding-bottom:22px;border-bottom:1px solid var(--color-border)}.page-demo h3{font-size:1.8rem;margin:12px 0}.page-demo .page-actions{margin:20px 0}.demo-nav{font-size:.875rem;color:var(--color-muted)}.callout{border-left:4px solid var(--color-primary);background:var(--color-background);padding:14px 18px}.empty{padding:30px;text-align:center;border:1px dashed var(--color-border)}footer{margin-top:32px;color:var(--color-muted);font-size:.875rem}@media(max-width:700px){main{padding:24px 16px 48px}.section,.component,.comparison,.page-demo{padding:18px}.comparison-grid,.split,.preview-grid{grid-template-columns:1fr}th,td{padding:10px}.page-demo .row.between{align-items:flex-start}}@media print{body{background:white;color:#111;font-size:10pt}main{max-width:none;padding:0}.section,.component,.comparison,.page-demo{break-inside:avoid;padding:14px;margin:14px 0}.comparison-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.table-scroll{overflow:visible}a{color:inherit}button{print-color-adjust:exact}.notice,.swatch-sample,th{print-color-adjust:exact}h1{font-size:25pt}h2{font-size:18pt}h3{font-size:13pt}img{max-height:700px;object-fit:contain}}`;

const TOKEN_TYPES = new Map([
  ...['--color-primary', '--color-text', '--color-muted', '--color-surface', '--color-surface-muted', '--color-background', '--color-border', '--color-danger'].map(name => [name, 'color']),
  ...['--font-body', '--font-heading'].map(name => [name, 'font']),
  ...['--font-size-base', '--font-size-body', '--font-size-heading', '--radius', '--radius-control', '--space-unit', '--space-2', '--space-4'].map(name => [name, 'length']),
]);

export function safeTokenValue(name, value) {
  if (typeof value !== 'string' || /[;{}<>\\\r\n]/.test(value)) return null;
  const type = TOKEN_TYPES.get(name);
  if (type === 'color' && /^(#[0-9a-f]{3,4}|#[0-9a-f]{6}|#[0-9a-f]{8}|(?:rgb|rgba|hsl|hsla)\([0-9.,% +/\-]+\))$/i.test(value)) return value;
  if (type === 'font' && /^[a-zA-Z0-9 ,"'-]+$/.test(value) && value.length <= 150) return value;
  if (type === 'length' && /^(?:0|(?:\d{1,3}(?:\.\d{1,3})?)(?:px|rem|em))$/.test(value)) return value;
  return null;
}

function safeTokens(pack) {
  const declarations = Object.entries(pack.tokens).sort(([a], [b]) => a.localeCompare(b, 'en')).map(([name, token]) => {
    const value = safeTokenValue(name, token.value);
    return value ? `${name}:${value}` : '';
  }).filter(Boolean);
  for (const [source, target] of [['--font-size-body', '--font-size-base'], ['--radius-control', '--radius'], ['--space-2', '--space-unit'], ['--color-surface-muted', '--color-background']]) {
    const value = safeTokenValue(source, pack.tokens[source]?.value);
    if (value && !safeTokenValue(target, pack.tokens[target]?.value)) declarations.push(`${target}:${value}`);
  }
  return declarations.join(';');
}

const LENGTH = /^(?:0|\d{1,3}(?:\.\d{1,3})?(?:px|rem|em|%))$/;
function safePropertyValue(property, raw, pack) {
  if (typeof raw !== 'string') return null;
  const reference = /^var\((--[a-z][a-z0-9-]*)\)$/.exec(raw.trim());
  const value = reference ? pack.tokens[reference[1]]?.value : raw.trim();
  if (typeof value !== 'string' || /[;{}<>\\\r\n]/.test(value)) return null;
  if (['color', 'background-color', 'border-color'].includes(property)) return safeTokenValue('--color-text', value) || (/^(transparent|currentColor)$/.test(value) ? value : null);
  if (property === 'font-family') return safeTokenValue('--font-body', value);
  if (['font-size', 'letter-spacing'].includes(property)) return LENGTH.test(value) ? value : null;
  if (['padding', 'margin', 'border-radius'].includes(property)) return value.split(/\s+/).length <= 4 && value.split(/\s+/).every(item => LENGTH.test(item)) ? value : null;
  if (property === 'font-weight') return /^(?:[1-9]00|normal|bold|bolder|lighter)$/.test(value) ? value : null;
  if (property === 'line-height') return LENGTH.test(value) || /^(?:[0-3](?:\.\d{1,3})?|normal)$/.test(value) ? value : null;
  if (property === 'object-fit') return /^(?:contain|cover|fill|none|scale-down)$/.test(value) ? value : null;
  if (property === 'aspect-ratio') {
    const ratio = /^(\d{1,3}(?:\.\d{1,3})?)\s*\/\s*(\d{1,3}(?:\.\d{1,3})?)$/.exec(value);
    return ratio && Number(ratio[1]) > 0 && Number(ratio[2]) > 0 ? value : null;
  }
  return null;
}

/** Resolve only supported visual properties, never arbitrary CSS from collected markup. */
export function componentPreview(pack, purpose) {
  const component = sorted(pack.components).find(item => item.purpose === purpose);
  if (!component) return { css: '', applied: {}, label: `Stock demonstration — no recorded ${purpose} component; this example does not implement a site proposal.` };
  const applied = {};
  const omitted = [];
  for (const [property, raw] of Object.entries(component.proposed?.styles ?? {}).sort(([a], [b]) => a.localeCompare(b, 'en'))) {
    const value = safePropertyValue(property, raw, pack);
    if (value !== null) applied[property] = value;
    else omitted.push(property);
  }
  const decision = pack.decisions.find(item => item.id === component.decisionId);
  const hasStyles = Object.keys(applied).length > 0;
  return {
    css: Object.entries(applied).map(([property, value]) => `${property}:${value}`).join(';'),
    applied,
    label: `${hasStyles ? 'Recorded proposal' : 'Stock demonstration; no supported proposal styles'}: ${component.id} · ${component.decisionId || 'no decision'} · ${decision?.status || 'Unapproved'}.${omitted.length ? ` Display only, not implemented: ${omitted.join(', ')}.` : ''} This demonstrates supported visual declarations; real component anatomy and behavior still require project implementation and review.`,
  };
}

const previewStyle = example => example.css ? ` style="${escapeHtml(example.css)}"` : '';
const previewLabel = example => `<p class="help">${escapeHtml(example.label)}</p>`;

function documentHtml(title, body, extraCss = '') {
  return `<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; script-src 'none'; connect-src 'none'; form-action 'none'; base-uri 'none'"><title>${escapeHtml(title)}</title><style>${CSS}body{overflow-wrap:anywhere}main,section,article{min-width:0}${extraCss}</style></head><body><main>${body}</main></body></html>\n`;
}

const table = (headers, rows) => `<div class="table-scroll"><table><thead><tr>${headers.map(header => `<th scope="col">${escapeHtml(header)}</th>`).join('')}</tr></thead><tbody>${rows.map(row => `<tr>${row.map(item => `<td>${item}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;

export function renderHtml(pack) {
  const body = `<header><div class="eyebrow">Web Style System · UI Visual Specification</div><h1>${escapeHtml(pack.project.name)}</h1><p class="lead">Observed usage, proposed visual rules, and explicit approval evidence.</p><p>Source: ${escapeHtml(pack.meta?.source)} · Mode: ${escapeHtml(pack.meta?.mode)} · Recorded: ${escapeHtml(pack.meta?.createdAt)}</p><p>Brand basis: ${escapeHtml(pack.project.brandBasis)}</p></header>${statusNotice(pack)}
  <section class="section"><h2>Scope and coverage</h2><p>Origins: ${escapeHtml(pack.scope.allowedOrigins.join(', '))}. Paths: ${escapeHtml(pack.scope.pathPrefixes.join(', '))}. Page limit: ${escapeHtml(pack.scope.pageLimit)}.</p>${scopeHtml(pack)}${table(['Page', 'Type / role', 'Viewport / state', 'Status / reason', 'Page evidence'], sorted(pack.pages).map(page => { const link = safeLink(page.url); return [`<strong>${escapeHtml(page.id)}</strong><br>${link ? `<a href="${escapeHtml(link)}" rel="noreferrer">${escapeHtml(page.url)}</a>` : escapeHtml(page.url)}`, `${escapeHtml(page.pageType)} / ${escapeHtml(page.role)}`, `${escapeHtml(page.viewport?.width)} × ${escapeHtml(page.viewport?.height)}<br>${escapeHtml(page.theme)} / ${escapeHtml(page.state)}`, `${escapeHtml(page.status)}<br>${escapeHtml(page.reason)}`, evidenceHtml(page.evidence)]; }))}</section>
  <section class="section"><h2>Component usage</h2><p>Observed styles describe the site. Proposed styles require a decision. Approved decisions define the implementation standard.</p>${sorted(pack.components).map(component => `<article class="component"><h3>${escapeHtml(component.id)} · ${escapeHtml(component.kind)} / ${escapeHtml(component.purpose)}</h3><p><code>${escapeHtml(component.selector)}</code> · Pages: ${escapeHtml(component.pageIds.join(', '))} · Decision: ${escapeHtml(component.decisionId || 'none')}</p><div class="split"><section><h4>Observed</h4><p>${escapeHtml(component.observed?.summary)}</p><pre>${escapeHtml(json(component.observed?.styles))}</pre></section><section><h4>Proposed</h4><p>${escapeHtml(component.proposed?.summary)}</p><pre>${escapeHtml(json(component.proposed?.styles))}</pre></section></div><p><strong>Approved:</strong> Follow the linked decision only when its status is Approved.</p><ul>${(component.states ?? []).map(state => `<li>${escapeHtml(state.name)}: ${escapeHtml(state.status)}${state.reason ? ` — ${escapeHtml(state.reason)}` : ''}</li>`).join('')}</ul>${evidenceHtml(component.evidence)}</article>`).join('') || '<p>No components recorded.</p>'}</section>
  <section class="section"><h2>Design tokens</h2>${table(['Token', 'Value', 'Status', 'Evidence'], Object.entries(pack.tokens).sort(([a], [b]) => a.localeCompare(b, 'en')).map(([name, token]) => [`<code>${escapeHtml(name)}</code>`, `<code>${escapeHtml(token.value)}</code>`, escapeHtml(token.status), evidenceHtml(token.evidence)]))}</section>
  <section class="section"><h2>Decisions</h2>${table(['ID / components', 'Status', 'Summary and rationale', 'Approval'], sorted(pack.decisions).map(decision => [`${escapeHtml(decision.id)}<br>${escapeHtml(decision.componentIds.join(', '))}`, escapeHtml(decision.status), `${escapeHtml(decision.summary)}<br>${escapeHtml(decision.rationale)}`, escapeHtml([decision.approvedBy, decision.approvedAt].filter(Boolean).join(' · ') || 'Not approved')]))}</section>
  <section class="section"><h2>Reference and rendered implementation</h2>${comparisonsHtml(pack)}</section>
  <section class="section"><h2>Checks and acceptance</h2>${table(['Check', 'Result', 'Detail'], sorted(pack.checks).map(check => [escapeHtml(check.name), escapeHtml(check.status), escapeHtml(check.detail)]))}<p><strong>Human acceptance: ${escapeHtml(pack.acceptance.status)}</strong>${pack.acceptance.by ? ` by ${escapeHtml(pack.acceptance.by)}` : ''}${pack.acceptance.at ? ` at ${escapeHtml(pack.acceptance.at)}` : ''}.</p><p>Automated checks cover only their stated scope. David or the designated project owner retains final visual and usability acceptance.</p></section><footer>Print → Save as PDF produces a PDF copy. Evidence images must be copied beside the report at their recorded relative paths.</footer>`;
  return documentHtml(`UI Visual Specification — ${pack.project.name}`, body + (pack.catalog ? renderCatalogBody(pack) : ''), catalogCss);
}

export function renderPreview(pack) {
  if (pack.catalog) return renderCatalogPreview(pack);
  const tokens = safeTokens(pack);
  const cancel = componentPreview(pack, 'cancel');
  const breadcrumb = componentPreview(pack, 'breadcrumb');
  const heading = componentPreview(pack, 'page-title');
  const tableHeader = componentPreview(pack, 'column-header');
  const image = componentPreview(pack, 'item-thumbnail');
  const swatches = Object.entries(pack.tokens).sort(([a], [b]) => a.localeCompare(b, 'en')).map(([name, token]) => {
    const safe = safeTokenValue(name, token.value);
    return `<div class="swatch">${TOKEN_TYPES.get(name) === 'color' && safe ? `<div class="swatch-sample" style="background:${escapeHtml(safe)}"></div>` : '<div class="swatch-sample image-placeholder">Value sample</div>'}<div class="swatch-text"><code>${escapeHtml(name)}</code><code>${escapeHtml(token.value)}</code><span class="badge">${escapeHtml(token.status)}</span>${safe ? '' : '<p class="muted">Display only; not applied to preview.</p>'}</div></div>`;
  }).join('');
  const demoTable = table(['Item', 'Location', 'Status', 'Value'], [['Camera', 'Study', '<span class="badge">Recorded</span>', '$240.00'], ['Desk lamp', 'Study', '<span class="badge">Recorded</span>', '$45.00']]).replaceAll('<th scope="col">', `<th scope="col"${previewStyle(tableHeader)}>`);
  const imageRatio = image.applied['aspect-ratio'] || '16 / 9';
  const imageFit = image.applied['object-fit'] || 'contain';
  const svgFit = imageFit === 'cover' ? 'xMidYMid slice' : imageFit === 'fill' ? 'none' : 'xMidYMid meet';
  const cropDiagram = `<div class="image-proposal-frame" style="aspect-ratio:${escapeHtml(imageRatio)};object-fit:${escapeHtml(imageFit)}"><svg viewBox="0 0 640 360" preserveAspectRatio="${svgFit}" role="img" aria-label="Synthetic crop diagram; not site imagery"><rect width="640" height="360" fill="#e3eaf2"/><rect x="0" y="0" width="100" height="360" fill="#9db5d0"/><rect x="540" y="0" width="100" height="360" fill="#9db5d0"/><circle cx="320" cy="165" r="85" fill="#3157a5"/><path d="M270 165h100M320 115v100" stroke="#ffffff" stroke-width="8"/></svg></div><p class="help">Synthetic crop diagram: ${escapeHtml(imageRatio)} frame; object-fit rule ${escapeHtml(imageFit)}. The diagram illustrates the frame and crop direction. Verify cropping and alternative text with the actual image in its project component.</p>`;
  const body = `<header><div class="eyebrow">Web Style System · Component and page demonstration</div><h1>${escapeHtml(pack.project.name)} style preview</h1><p class="lead">A rendered visual proposal for review.</p></header>${statusNotice(pack)}<div class="notice"><strong>Demonstration markup with explicit proposal bindings.</strong><p>Examples labeled Recorded proposal use the supported visual declarations from that component's proposed styles, with token references resolved safely. All other examples are stock demonstrations, not implementations of a site proposal. This does not reproduce a project workflow, establish approved branding, or replace real framework components. Controls are inert.</p></div>
  <section class="section"><h2>Requested coverage</h2>${scopeHtml(pack)}</section>
  <section class="section"><h2>Supplied token values</h2><div class="swatches">${swatches || '<p>No tokens supplied. All preview values are demonstration defaults.</p>'}</div><p class="muted">Supported preview tokens: ${escapeHtml([...TOKEN_TYPES.keys()].join(', '))}. Other tokens remain documented in the specification.</p></section>
  <section class="section"><h2>Typography and navigation</h2>${previewLabel(breadcrumb)}<nav aria-label="Demonstration breadcrumb"><p class="demo-nav"${previewStyle(breadcrumb)}>Home / Inventory / Example item</p></nav>${previewLabel(heading)}<h3 class="recorded-page-title"${previewStyle(heading)}>Page title example</h3><p>Body text should use the approved font, readable line height, and consistent spacing.</p><p><a href="#component-examples">Example text link</a> · Caption and help text use a secondary text role.</p><p class="muted">Heading levels in the real application follow page structure. This catalog has one document h1; its page-title h3 demonstrates the recorded h1 visual declarations.</p></section>
  <section class="section" id="component-examples"><h2>Component examples</h2><div class="preview-grid"><section><h3>Actions and states</h3>${previewLabel(cancel)}<div class="row"><button type="button">Stock primary</button><button type="button" class="secondary recorded-cancel"${previewStyle(cancel)}>Cancel</button><button type="button" class="danger">Stock destructive</button><button type="button" disabled>Stock disabled</button><button type="button" class="secondary focus-example">Stock focus example</button></div><p class="help">Only Cancel is bound to its recorded proposal when available. Other actions and states are stock demonstrations. Test actual focus, hover, and disabled states in the application.</p><h3>Feedback — stock demonstrations</h3><p class="callout" role="status">Example informational message.</p><p class="error">Example error: supply the required information.</p><details><summary>Expandable help example</summary><p>Keep guidance concise and relevant to the task.</p></details></section><section><h3>Form controls — stock demonstrations</h3><div class="field"><label for="demo-name">Item name</label><input id="demo-name" value="Desk lamp" readonly aria-describedby="demo-name-help"><p class="help" id="demo-name-help">Example help text. Demonstration field is read-only.</p></div><div class="field"><label for="demo-location">Location</label><select id="demo-location" disabled><option>Study</option></select></div><div class="field"><label for="demo-required">Required example</label><input id="demo-required" readonly aria-invalid="true" aria-describedby="demo-required-error"><p class="error" id="demo-required-error">Enter an item name.</p></div></section></div><h3>Table</h3>${previewLabel(tableHeader)}${demoTable}<h3>Empty state — stock demonstration</h3><div class="empty"><strong>No example items</strong><p>Explain the current state and the next permitted action.</p></div><h3>Imagery</h3>${previewLabel(image)}${cropDiagram}<p class="help">Decorative images use empty alternative text. Actual image usage must be reviewed in context.</p></section>
  <section class="section"><h2>Representative page</h2><p class="muted">Generic inventory composition with synthetic content. Its breadcrumb, page title, and table headers use the same labeled proposal bindings above. Other anatomy and controls are stock demonstrations, not a any real application page or proposed workflow change.</p><article class="page-demo"><header><nav aria-label="Representative page breadcrumb"><div class="demo-nav"${previewStyle(breadcrumb)}>Home / Inventory</div></nav><div class="row between"><div><h3 class="recorded-page-title"${previewStyle(heading)}>Inventory</h3><p class="muted">Review the items recorded in this example.</p></div><button type="button">Stock add item</button></div></header><div class="row between page-actions"><strong>2 example items</strong><span class="badge">Synthetic data</span></div>${demoTable}<footer>Existing page content, navigation, action order, and behavior govern any real implementation.</footer></article></section><section class="section"><h2>Reference and rendered implementation</h2>${comparisonsHtml(pack)}</section><footer>Human acceptance: ${escapeHtml(pack.acceptance.status)}. Inspect desktop, tablet, and mobile views before accepting a visual proposal.</footer>`;
  return documentHtml(`${pack.project.name} — Style Preview`, body + (pack.catalog ? renderCatalogBody(pack) : ''), `${catalogCss}${tokens ? `:root{${tokens}}` : ''}th,td{padding:var(--space-4,12px)}.row{gap:calc(var(--space-unit)*1.5)}.field{margin:calc(var(--space-unit)*2.25) 0}.page-demo .page-actions{margin:calc(var(--space-unit)*2.5) 0}.image-proposal-frame{max-width:420px;width:100%;overflow:hidden;border:1px solid var(--color-border)}.image-proposal-frame svg{display:block;width:100%;height:100%}`);
}

async function main(args) {
  if (args.includes('--help')) {
    process.stdout.write('Usage: node render-review.mjs INVENTORY.json --out DIRECTORY\nWrites the specification Markdown/HTML and STYLE-PREVIEW.html. With catalog: also OBJECT-CATALOG.md and OBJECT-CATALOG.html. Refuses existing output files.\nEvidence images are local raster paths relative to the output directory; copy sanitized images there separately.\n');
    return;
  }
  if (args.length !== 3 || args[1] !== '--out') throw new Error('Usage: node render-review.mjs INVENTORY.json --out DIRECTORY');
  const pack = await readPack(args[0]);
  const errors = validatePack(pack);
  if (errors.length) throw new Error(`Invalid inventory:\n${errors.join('\n')}`);
  const outDir = path.resolve(args[2]);
  await mkdir(outDir, { recursive: true });
  const files = [['UI-VISUAL-SPECIFICATION.md', renderMarkdown(pack)], ['UI-VISUAL-SPECIFICATION.html', renderHtml(pack)], ['STYLE-PREVIEW.html', renderPreview(pack)]];
  if (pack.catalog) files.push(['OBJECT-CATALOG.md', renderCatalogMarkdown(pack)], ['OBJECT-CATALOG.html', renderCatalogDocument(pack)]);
  const handles = [];
  try {
    // Reserve all destinations before writing so an existing report is never replaced.
    for (const [name] of files) handles.push({ name, handle: await open(path.join(outDir, name), 'wx') });
    for (let i = 0; i < files.length; i++) await handles[i].handle.writeFile(files[i][1], 'utf8');
  } catch (error) {
    await Promise.all(handles.map(({ handle }) => handle.close()));
    await Promise.all(handles.map(({ name }) => rm(path.join(outDir, name), { force: true })));
    throw error;
  }
  await Promise.all(handles.map(({ handle }) => handle.close()));
  process.stdout.write(`Created ${files.length} review files in ${outDir}\n`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main(process.argv.slice(2)).catch(error => { process.stderr.write(`Review not rendered: ${error.message}\n`); process.exitCode = 1; });
}
