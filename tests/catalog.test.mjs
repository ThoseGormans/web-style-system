import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createCatalog, catalogCoverageTemplate, validateCatalog } from '../skills/web-style-system/scripts/catalog.mjs';
import { validatePack } from '../skills/web-style-system/scripts/pack.mjs';

const fixture = JSON.parse(await readFile(new URL('../examples/demo/inventory.json', import.meta.url), 'utf8'));
const clone = value => structuredClone(value);
const options = { pageIds: new Set(['page-orders-desktop', 'page-orders-mobile']), decisionIds: new Set(['D-001']) };
function catalog() {
  return {
    version: '1.0', scopeNote: 'Synthetic catalog unit test covering one recorded page; other site areas are unknown.', completeness: 'partial',
    coverage: [
      { id: 'buttons', label: 'Button roles', status: 'observed', objectIds: ['primary', 'secondary'] },
      { id: 'charts', label: 'Chart families', status: 'not-inspected', objectIds: [], reason: 'No chart state was inspected.' },
    ],
    objects: ['primary', 'secondary'].map((id, i) => ({
      id, name: i ? 'Secondary action' : 'Primary action', category: 'buttons', semanticRole: i ? 'secondary-action' : 'primary-action',
      usage: { useWhen: i ? 'Cancel an edit using the existing action.' : 'Confirm an existing operation.', avoidWhen: i ? 'Do not confuse secondary with disabled.' : 'Do not present every operation as primary.' },
      variants: [{ id: 'default', label: 'Observed desktop default', pageIds: ['page-orders-desktop'], selector: i ? 'button.cancel' : 'button.submit', state: 'enabled, resting', visibility: 'foreground-verified', styles: { 'font-family': 'system-ui, sans-serif', 'font-size': '16px', 'font-weight': 650, color: i ? '#17212f' : '#ffffff', 'background-color': i ? '#ffffff' : '#3759a8' }, evidence: [{ pageId: 'page-orders-desktop', note: 'Synthetic unit-test observation, not real site evidence.' }] }],
      standard: { status: 'Proposed', styles: { 'font-size': '16px' }, useWhen: 'Use only for its semantic role.', avoidWhen: 'Do not change the operation or action order.', stateStyles: { focus: { 'outline-width': '2px' }, disabled: { opacity: 0.5 } }, decisionId: 'D-001' },
      consistency: { disposition: 'normalize', rationale: 'One formatting rule per semantic role and explicit responsive exceptions.' },
    })),
    findings: [{ id: 'size-difference', objectId: 'primary', property: 'font-size', variantIds: ['default'], expected: 'The role standard defines its size.', classification: 'difference', recommendation: 'Review the proposed role rule before application.', decisionId: 'D-001' }],
  };
}
function approvedPack(withCatalog = true) {
  const pack = clone(fixture);
  pack.meta.source = 'manual';
  pack.project.referenceStatus = 'approved';
  for (const d of pack.decisions) Object.assign(d, { status: 'Approved', approvedBy: 'Unit-test reviewer', approvedAt: '2026-11-30T00:00:00.000Z' });
  for (const token of Object.values(pack.tokens)) token.status = 'Approved';
  for (const check of pack.checks.filter(c => ['baseline-build', 'baseline-tests'].includes(c.name))) Object.assign(check, { status: 'pass', detail: 'Synthetic baseline attestation for validator testing only.' });
  if (withCatalog) {
    pack.catalog = catalog();
    for (const o of pack.catalog.objects) Object.assign(o.standard, { status: 'Approved', approvedBy: 'Unit-test reviewer', approvedAt: '2026-11-30T00:00:00.000Z' });
  }
  return pack;
}

test('catalog remains optional for existing audit and apply inventories', () => {
  assert.deepEqual(validatePack(fixture), []);
  assert.deepEqual(validatePack(approvedPack(false), { forApply: true }), []);
});

test('catalog records role-specific styles and states without mutating the input', () => {
  const value = catalog(), before = clone(value);
  assert.deepEqual(validateCatalog(value, options), []);
  assert.deepEqual(value, before);
  const pack = clone(fixture); pack.catalog = value;
  assert.deepEqual(validatePack(pack), []);
  assert.notEqual(value.objects[0].semanticRole, value.objects[1].semanticRole);
});

test('new catalogs disclose uninspected coverage and have independent arrays', () => {
  const a = createCatalog('Explicit unit-test scope'), b = createCatalog();
  assert.deepEqual(validateCatalog(a), []);
  assert.equal(a.completeness, 'partial');
  assert.ok(a.coverage.length > 15);
  assert.ok(a.coverage.every(row => row.status === 'not-inspected' && row.reason));
  a.coverage[0].status = 'not-applicable';
  assert.equal(b.coverage[0].status, 'not-inspected');
  assert.equal(catalogCoverageTemplate()[0].status, 'not-inspected');
});

test('unknown page, decision, object and per-object variant references are rejected', () => {
  for (const [change, pattern] of [
    [c => c.objects[0].variants[0].pageIds.push('missing'), /unknown page/],
    [c => c.objects[0].standard.decisionId = 'missing', /unknown decision/],
    [c => c.coverage[0].objectIds.push('missing'), /unknown object/],
    [c => c.findings[0].objectId = 'missing', /unknown object/],
    [c => c.findings[0].variantIds.push('missing'), /unknown variant/],
    [c => c.findings[0].decisionId = 'missing', /unknown decision/],
  ]) { const c = catalog(); change(c); assert.ok(validateCatalog(c, options).some(e => pattern.test(e))); }
  const c = catalog(); c.objects[1].variants[0].id = 'other-object-only'; c.findings[0].variantIds = ['other-object-only'];
  assert.ok(validateCatalog(c, options).some(e => /unknown variant/.test(e)));
});

test('duplicate IDs are rejected in their correct scope', () => {
  for (const change of [c => c.objects.push(clone(c.objects[0])), c => c.objects[0].variants.push(clone(c.objects[0].variants[0])), c => c.coverage.push(clone(c.coverage[0])), c => c.findings.push(clone(c.findings[0]))]) {
    const c = catalog(); change(c); assert.ok(validateCatalog(c, options).some(e => e.includes('Duplicate')));
  }
  assert.deepEqual(validateCatalog(catalog(), options), []); // Variant IDs are scoped to each object.
});

test('coverage cannot silently convert unknown or source-only material to an observation', () => {
  const c = catalog(); delete c.coverage[1].reason;
  assert.ok(validateCatalog(c, options).some(e => /needs a reason/.test(e)));
  c.coverage[1].reason = 'Not inspected.'; c.completeness = 'scope-complete';
  assert.ok(validateCatalog(c, options).some(e => /cannot be not-inspected/.test(e)));
  c.coverage[1].status = 'not-observed';
  assert.deepEqual(validateCatalog(c, options), []);
  c.objects[0].variants[0].visibility = 'source-only';
  assert.ok(validateCatalog(c, options).some(e => /needs a recorded observation/.test(e)));
});

test('foreground attestation requires a page and evidence; screenshot paths stay local', () => {
  const c = catalog(); c.objects[0].variants[0].pageIds = []; c.objects[0].variants[0].evidence = [];
  assert.ok(validateCatalog(c, options).some(e => /needs a page/.test(e)));
  assert.ok(validateCatalog(c, options).some(e => /needs evidence/.test(e)));
  for (const screenshot of ['../private.png', 'C:/private.png', 'https://example.invalid/private.png']) {
    const value = catalog(); value.objects[0].variants[0].evidence = [{ screenshot }];
    assert.ok(validateCatalog(value, options).some(e => /local relative path/.test(e)));
  }
});

test('styles reject nested and non-finite values, and malformed records return errors', () => {
  for (const value of [{ arbitrary: 'nested' }, Number.NaN, Infinity]) {
    const c = catalog(); c.objects[0].standard.styles.color = value;
    assert.ok(validateCatalog(c, options).some(e => /strings or finite numbers/.test(e)));
  }
  for (const c of [null, {}, { version: '1.0', scopeNote: 'Malformed test', completeness: 'partial', objects: [null, {}], coverage: [null, {}], findings: [null, {}] }]) {
    assert.doesNotThrow(() => validateCatalog(c, options)); assert.ok(validateCatalog(c, options).length > 0);
  }
});

test('approved standards require provenance and unresolved standards block apply', () => {
  const pack = approvedPack();
  assert.deepEqual(validatePack(pack, { forApply: true }), []);
  pack.catalog.objects[0].standard.status = 'Proposed';
  assert.ok(validatePack(pack, { forApply: true }).some(e => /approved catalog standard/.test(e)));
  pack.catalog.objects[0].standard.status = 'Approved'; delete pack.catalog.objects[0].standard.approvedBy;
  assert.ok(validatePack(pack).some(e => /standard needs approvedBy/.test(e)));
  pack.catalog.objects[0].standard.approvedBy = 'Unit-test reviewer'; pack.catalog.objects[0].standard.approvedAt = 'not-a-date';
  assert.ok(validatePack(pack).some(e => /ISO approvedAt/.test(e)));
  pack.catalog.objects[0].standard.approvedAt = '2026-11-30T00:00:00.000Z'; delete pack.catalog.objects[0].standard.decisionId;
  assert.ok(validatePack(pack, { forApply: true }).some(e => /decision for catalog object/.test(e)));
});

test('existing secret scanning traverses catalog values and structured fields', () => {
  const pack = clone(fixture); pack.catalog = catalog();
  pack.catalog.objects[0].standard.styles.credentials = 'unit-test-placeholder';
  assert.ok(validatePack(pack).some(e => /Sensitive structured field/.test(e)));
  delete pack.catalog.objects[0].standard.styles.credentials;
  pack.catalog.objects[0].usage.useWhen = 'Bearer abcdefghijklmnop';
  assert.ok(validatePack(pack).some(e => /authorization token/.test(e)));
});

test('published JSON schema has no dangling local definition references', async () => {
  const schema = JSON.parse(await readFile(new URL('../skills/web-style-system/references/inventory-schema.json', import.meta.url), 'utf8'));
  function visit(value) {
    if (!value || typeof value !== 'object') return;
    if (value.$ref?.startsWith('#/')) assert.notEqual(value.$ref.slice(2).split('/').reduce((v, key) => v?.[key], schema), undefined);
    for (const entry of Object.values(value)) visit(entry);
  }
  visit(schema);
  assert.equal(schema.properties.catalog.$ref, '#/$defs/catalog');
});
