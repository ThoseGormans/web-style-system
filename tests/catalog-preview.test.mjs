import test from 'node:test';
import assert from 'node:assert/strict';
import { renderCatalogPreview } from '../skills/web-style-system/scripts/catalog-preview.mjs';

function object(id, styles, stateStyles = {}, semanticRole = id) {
  return { id, name: id, category: 'test', semanticRole, usage: { useWhen: 'Existing role.', avoidWhen: 'Changing behavior.' }, variants: [], standard: { status: 'Proposed', styles, stateStyles, useWhen: 'Existing role.', avoidWhen: 'Changing behavior.', decisionId: 'D-test' }, consistency: { disposition: 'review', rationale: 'Test.' } };
}
function pack(objects) {
  return { project: { name: 'Workshop Demo' }, acceptance: { status: 'pending' }, catalog: { completeness: 'partial', scopeNote: 'Supplied synthetic values, not a live audit.', coverage: [], findings: [], objects } };
}
const element = (output, id, state = 'default') => output.match(new RegExp(`<button data-standard-object="${id}"[^>]*data-preview-state="${state}"[^>]*>`))?.[0];

test('binds actual role standards and central recorded family without stock state/color assumptions', () => {
  const value = pack([
    object('page-title', { 'font-family': 'Arial, sans-serif', 'font-size': '24px', 'line-height': '29px', 'font-weight': '700' }),
    object('primary', { background: '#2457b5', color: '#ffffff', 'font-size': '14px', 'border-radius': '6px', border: '1px solid #2457b5' }, { hover: { background: '#123456' }, 'focus-visible': { outline: '3px solid #2457b5' }, disabled: { background: '#eeeeee', color: '#444444', opacity: '1' } }),
    object('secondary', { background: '#ffffff', color: '#2457b5', 'font-family': 'Georgia, serif' }, { disabled: { opacity: '.5' } }),
    object('selection', { color: '#2457b5' }, { selected: { color: 'navy', background: '#eef2ff' } }),
  ]);
  const before = structuredClone(value), output = renderCatalogPreview(value);
  assert.deepEqual(value, before);
  assert.match(output, /body\{font-family:Arial, sans-serif\}/);
  assert.match(element(output, 'primary'), /background:#2457b5;color:#ffffff;font-size:14px;border-radius:6px;border:1px solid #2457b5/);
  assert.match(element(output, 'primary', 'hover'), /background:#123456/);
  assert.match(element(output, 'primary', 'focus-visible'), /outline:3px solid #2457b5/);
  assert.match(element(output, 'primary', 'disabled'), / disabled style="[^"]*background:#eeeeee[^"]*opacity:1/);
  assert.match(element(output, 'secondary'), /font-family:Georgia, serif/);
  assert.doesNotMatch(element(output, 'secondary'), / disabled(?:\s|>)/);
  assert.equal(element(output, 'secondary', 'disabled'), undefined);
  assert.match(element(output, 'selection', 'selected'), /aria-pressed="true"[^>]*color:navy;background:#eef2ff/);
  assert.doesNotMatch(output, /button:disabled\s*\{|opacity:\.55/);
  assert.match(output, /Illustrative and inert/);
  assert.match(output, /No actual application match/);
});

test('does not invent selected or disabled appearance, or treat unknown standards as approved', () => {
  const unknown = object('primary', { color: 'red' }); unknown.standard.status = 'Not-defined';
  const output = renderCatalogPreview(pack([object('selection', {}), unknown]));
  assert.equal(element(output, 'selection', 'selected'), undefined);
  assert.match(output, /Selected appearance is not recorded/);
  assert.equal(element(output, 'primary'), undefined);
  assert.doesNotMatch(output.slice(output.indexOf('id="synthetic-style-showcase"'), output.indexOf('id="object-catalog"')), /color:navy/);
  assert.match(output, /No body\/page-title font family is recorded/);
});

test('strict CSS allowlist prevents active content, unresolved variables and attribute/style injection', () => {
  const attacks = {
    background: 'url(https://invalid.test/image)', color: 'var(--color)',
    'font-family': 'Arial; background:red', 'font-size': 'expression(alert(1))',
    'border-radius': '6px"><script>alert(1)</script>', position: 'fixed',
    '--site-color': '#123456', 'box-shadow': '0 0 0 red;}</style><script>alert(1)</script>',
    padding: '4px/*escape*/', width: 'calc(100% + 1px)',
    'line-height': '24px', opacity: '0.6', 'border-color': '#123456',
  };
  const output = renderCatalogPreview(pack([object('primary', attacks)]));
  const tag = element(output, 'primary');
  assert.match(tag, /style="line-height:24px;opacity:0.6;border-color:#123456"/);
  assert.doesNotMatch(tag, /url|var\(|expression|position|script|--site/);
  assert.doesNotMatch(output, /<script|<\/style><script|src="https:/);
  assert.match(output, /unsupported or unsafe CSS was not applied/);
  assert.match(output, /url\(https:\/\/invalid.test\/image\)/); // retained as escaped text only
  assert.match(output, /&lt;script&gt;/);
  assert.match(output, /script-src 'none'/);
});

test('recognizes semantic roles despite arbitrary IDs; tables and existing bars use recorded values', () => {
  const chart = object('visual-a', { type: 'horizontal bar', 'series-color': '#123abc', background: '#ffffff' }, {}, 'quantitative chart');
  const output = renderCatalogPreview(pack([
    object('text-a', { 'font-family': 'Courier New, monospace', 'font-size': '17px' }, {}, 'body / summary'),
    object('text-b', { 'font-size': '20px' }, {}, 'section title'),
    object('text-c', { 'font-size': '13px' }, {}, 'form label'),
    object('cells-a', { 'font-size': '15px', 'font-weight': '700' }, {}, 'table column heading'),
    object('cells-b', { 'font-size': '14px', 'text-align': 'end' }, {}, 'table data numeric cell'),
    object('graph-text', { 'font-size': '11px', color: '#223344' }, {}, 'chart label'), chart,
    object('mystery-widget', { 'not-a-style': 'Exact unknown value' }, {}, 'unrecognized widget'),
  ]));
  assert.match(output, /body\{font-family:Courier New, monospace\}/);
  assert.match(output, /data-preview-role="section"/);
  assert.match(output, /data-preview-role="label"/);
  assert.match(output, /<th data-standard-object="cells-a" style="font-size:15px;font-weight:700">/);
  assert.match(output, /<td data-standard-object="cells-b" style="font-size:14px;text-align:end">/);
  assert.match(output, /class="wss-bar"[^>]*style="background-color:#123abc"/);
  assert.match(output, /data-standard-object="graph-text" style="font-size:11px;color:#223344"/);
  assert.match(output, /object-mystery-widget/);
  assert.match(output, /Exact unknown value/);
});

test('does not invent a bar chart for an unknown or different recorded graph type', () => {
  const output = renderCatalogPreview(pack([object('chart', { type: 'line' })]));
  assert.doesNotMatch(output, /<h3>Horizontal bar specimen<\/h3>/);
  assert.match(output, /line/);
});

test('escapes names and text while retaining complete unknown-role catalog records', () => {
  const item = object('alien', { color: '#123456' }, {}, 'unknown');
  item.name = '<img src=x onerror=alert(1)>';
  item.usage.useWhen = 'Use <script>alert(1)</script> as literal text.';
  const output = renderCatalogPreview(pack([item]));
  assert.doesNotMatch(output, /<img src=x|<script>/);
  assert.match(output, /&lt;img src=x onerror=alert\(1\)&gt;/);
  assert.match(output, /Use &lt;script&gt;alert\(1\)&lt;\/script&gt; as literal text/);
  assert.match(output, /#123456/);
  assert.match(output, /Human acceptance: pending/);
});

test('recognizes camelCase roles, fractional opacity and variable weights without replacement-string expansion', () => {
  const item = object('pageTitle', { 'font-family': 'Arial, sans-serif', 'font-weight': 650 });
  item.name = 'Literal $& $1 $` $\' page heading';
  const output = renderCatalogPreview(pack([item, object('primaryAction', { opacity: '.5' })]));
  assert.match(output, /data-preview-role="page-title"/);
  assert.match(output, /font-weight:650/);
  assert.match(element(output, 'primaryAction'), /opacity:\.5/);
  assert.match(output, /Literal \$&amp; \$1 \$` \$&#39; page heading/);
  assert.equal((output.match(/id="synthetic-style-showcase"/g) ?? []).length, 1);
});

test('prototype names cannot bypass the CSS property allowlist or invoke inherited functions', () => {
  const styles = JSON.parse('{"__proto__":"red","constructor":"return globalThis","toString":"red","color":"#123456"}');
  const output = renderCatalogPreview(pack([object('primary', styles)]));
  assert.match(element(output, 'primary'), /style="color:#123456"/);
  assert.doesNotMatch(element(output, 'primary'), /constructor|proto|to-string/);
  assert.match(output, /constructor = <code>return globalThis<\/code> — display only/);
});
