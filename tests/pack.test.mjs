import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { createPack, readPack, validatePack, writeNewPack, safeUrl, safeRelativePath, urlInScope } from '../skills/web-style-system/scripts/pack.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
const fixture = await readPack(path.join(root, 'examples/demo/inventory.json'));
const clone = value => structuredClone(value);
const errorsFor = mutate => { const value = clone(fixture); mutate(value); return validatePack(value); };

test('demo records all five distinct known drifts without claiming approval', () => {
  assert.deepEqual(validatePack(fixture), []);
  assert.equal(fixture.components.length, 5);
  assert.equal(new Set(fixture.components.map(item => item.decisionId)).size, 5);
  assert.equal(fixture.acceptance.status, 'pending');
  assert.equal(fixture.project.referenceStatus, 'missing');
  assert.equal(fixture.meta.source, 'fixture');
});

test('initial audit is valid and makes no capture or approval claims', () => {
  const value = createPack('Example', 'https://example.invalid/');
  assert.deepEqual(validatePack(value), []);
  assert.deepEqual(value.pages, []);
  assert.equal(value.project.referenceStatus, 'missing');
  assert.ok(validatePack(value, { forApply: true }).length > 0);
});

test('URLs reject credentials and query data and scope uses path boundaries', () => {
  for (const url of ['file:///private', 'https://name:pass@example.invalid/', 'https://example.invalid/?key=value', 'https://example.invalid/#private']) assert.equal(safeUrl(url), null);
  assert.throws(() => createPack('Example', 'https://example.invalid/?private=1'));
  const scope = { allowedOrigins: ['https://example.invalid'], pathPrefixes: ['/orders'] };
  assert.equal(urlInScope('https://example.invalid/orders/123', scope), true);
  assert.equal(urlInScope('https://example.invalid/orders-elsewhere', scope), false);
  assert.equal(urlInScope('https://another.invalid/orders', scope), false);
  assert.equal(urlInScope('https://example.invalid/orders/../private', scope), false);
});

test('broken cross references and duplicate IDs fail validation', () => {
  assert.ok(errorsFor(pack => pack.components[0].pageIds.push('missing')).some(error => error.includes('unknown page')));
  assert.ok(errorsFor(pack => pack.components[0].decisionId = 'missing').some(error => error.includes('unknown decision')));
  assert.ok(errorsFor(pack => pack.decisions[0].componentIds.push('missing')).some(error => error.includes('unknown component')));
  assert.ok(errorsFor(pack => pack.components.push(clone(pack.components[0]))).some(error => error.includes('Duplicate components id')));
});

test('uncaptured coverage requires a reason and invalid structures return errors', () => {
  assert.ok(errorsFor(pack => delete pack.pages[1].reason).some(error => error.includes('needs a reason')));
  assert.ok(errorsFor(pack => delete pack.components[0].states[1].reason).some(error => error.includes('needs a reason')));
  assert.ok(errorsFor(pack => pack.components[0].states = { forEach: 'invalid' }).some(error => error.includes('states must be an array')));
  assert.ok(errorsFor(pack => pack.components[0].observed.styles.color = { invalid: true }).some(error => error.includes('styles values must be strings')));
  assert.doesNotThrow(() => validatePack({ project: {}, scope: { roles: {} }, pages: [{}], components: [null], decisions: [null], tokens: {}, comparisons: [null], checks: [null] }));
});

test('common credential structures and obvious secret strings are rejected', () => {
  assert.ok(errorsFor(pack => pack.project.password = 'sample-private-value').some(error => error.includes('Sensitive structured field')));
  assert.ok(errorsFor(pack => pack.project.brandBasis = 'Bearer abcdefghijklmnop').some(error => error.includes('authorization token')));
  assert.ok(errorsFor(pack => pack.project.brandBasis = 'https://user:private@example.invalid/').some(error => error.includes('Credential-bearing')));
  assert.ok(errorsFor(pack => pack.project.brandBasis = 'password=example-private').some(error => error.includes('Possible credential')));
});

test('approval provenance and passing baseline records are mandatory for apply', () => {
  const pack = clone(fixture);
  assert.ok(validatePack(pack, { forApply: true }).some(error => error.includes('unresolved decision')));
  pack.project.referenceStatus = 'approved';
  for (const decision of pack.decisions) Object.assign(decision, { status: 'Approved', approvedBy: 'Fixture reviewer', approvedAt: '2026-11-30T00:00:00.000Z' });
  for (const token of Object.values(pack.tokens)) token.status = 'Approved';
  for (const check of pack.checks.filter(item => ['baseline-build', 'baseline-tests'].includes(item.name))) Object.assign(check, { status: 'pass', detail: 'Synthetic baseline record for validator testing only.' });
  assert.ok(validatePack(pack, { forApply: true }).some(error => error.includes('synthetic fixture')));
  pack.meta.source = 'manual';
  assert.deepEqual(validatePack(pack, { forApply: true }), []);
  delete pack.decisions[0].approvedBy;
  assert.ok(validatePack(pack, { forApply: true }).some(error => error.includes('approvedBy')));
  pack.decisions[0].approvedBy = 'Fixture reviewer';
  pack.checks[0].status = 'fail';
  assert.ok(validatePack(pack, { forApply: true }).some(error => error.includes('baseline-build')));
});

test('apply refuses empty catalogs and missing target page evidence', () => {
  const pack = clone(fixture);
  pack.meta.source = 'manual';
  pack.components = [];
  pack.pages = [];
  assert.ok(validatePack(pack, { forApply: true }).some(error => error.includes('non-empty component catalog')));
  assert.ok(validatePack(pack, { forApply: true }).some(error => error.includes('at least one captured page')));
  const noEvidence = clone(fixture);
  noEvidence.meta.source = 'manual';
  noEvidence.pages[0].evidence = [];
  assert.ok(validatePack(noEvidence, { forApply: true }).some(error => error.includes('captured page reference')));
  const noComponentEvidence = clone(fixture);
  noComponentEvidence.components[0].evidence = [];
  assert.ok(validatePack(noComponentEvidence, { forApply: true }).some(error => error.includes('observed evidence for component')));
  assert.doesNotThrow(() => validatePack({ ...pack, decisions: [null], components: [null], pages: [null] }, { forApply: true }));
});

test('comparison images must be local relative paths and acceptance has provenance', () => {
  for (const value of ['../private.png', 'C:\\private.png', '/private.png', 'https://example.invalid/private.png']) assert.equal(safeRelativePath(value), false);
  assert.equal(safeRelativePath('screenshots/desktop.png'), true);
  assert.ok(errorsFor(pack => pack.acceptance.status = 'accepted').some(error => error.includes('person and ISO')));
});

test('initialization refuses to overwrite an existing audit', async () => {
  const directory = await mkdtemp(path.join(tmpdir(), 'web-style-system-pack-'));
  try {
    const pack = createPack('Example', 'https://example.invalid/');
    const file = await writeNewPack(directory, pack);
    const original = await readFile(file, 'utf8');
    await assert.rejects(writeNewPack(directory, pack), { code: 'EEXIST' });
    assert.equal(await readFile(file, 'utf8'), original);
  } finally { await rm(directory, { recursive: true, force: true }); }
});

test('validation CLI returns nonzero on unapproved apply and succeeds for inventory', () => {
  const script = path.join(root, 'skills/web-style-system/scripts/validate-pack.mjs');
  const file = path.join(root, 'examples/demo/inventory.json');
  assert.equal(spawnSync(process.execPath, [script, file], { encoding: 'utf8' }).status, 0);
  const blocked = spawnSync(process.execPath, [script, file, '--for-apply'], { encoding: 'utf8' });
  assert.equal(blocked.status, 1);
  assert.match(blocked.stderr, /Apply requires an approved reference/);
});
