import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readFile, writeFile, rm } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { renderMarkdown, renderHtml, renderPreview, safeImagePath, safeTokenValue, componentPreview, coverageRows } from '../skills/web-style-system/scripts/render-review.mjs';

function fixture() {
  return { schemaVersion: '1.0', project: { name: 'Example', url: 'https://example.invalid/', brandBasis: 'Demonstration only', referenceStatus: 'missing' }, scope: { allowedOrigins: ['https://example.invalid'], pathPrefixes: ['/'], pageLimit: 50, roles: ['standard'], viewports: [{ width: 1440, height: 900 }] }, pages: [{ id: 'page-1', url: 'https://example.invalid/', pageType: 'list', role: 'standard', viewport: { width: 1440, height: 900 }, theme: 'light', state: 'default', status: 'captured', evidence: [] }], components: [{ id: 'button-1', kind: 'button', purpose: 'cancel', selector: '.cancel', pageIds: ['page-1'], observed: { summary: 'One blue button', styles: { color: '#fff' } }, proposed: { summary: 'Use a secondary action', styles: {} }, states: [{ name: 'hover', status: 'not-captured', reason: 'Not inspected' }], evidence: [], decisionId: 'decision-1' }], decisions: [{ id: 'decision-1', componentIds: ['button-1'], status: 'Proposed', summary: 'Use secondary action', rationale: 'Consistent purpose' }], tokens: { '--color-primary': { value: '#2457b5', status: 'Proposed', evidence: [] } }, comparisons: [], checks: [{ name: 'baseline-build', status: 'not-run', detail: 'No code changes' }], acceptance: { status: 'pending' }, meta: { mode: 'propose', source: 'fixture', createdAt: '2026-11-30T00:00:00Z' } };
}

test('report preserves uncertainty, observations, proposals, and acceptance separately', () => {
  const pack = fixture();
  for (const output of [renderMarkdown(pack), renderHtml(pack), renderPreview(pack)]) {
    assert.match(output, /missing/);
    assert.match(output, /pending/);
    assert.match(output, /not a live|not a live site/);
    assert.match(output, /not been established|cannot be claimed/);
  }
  assert.match(renderHtml(pack), /Observed/);
  assert.match(renderHtml(pack), /Proposed/);
  assert.match(renderMarkdown(pack), /not-captured/);
});

test('all text is escaped instead of executing HTML samples', () => {
  const pack = fixture();
  pack.project.name = '<img src=x onerror=alert(1)>';
  pack.components[0].observed.summary = '</p><script>alert(2)</script>';
  pack.components[0].observed.styles = { sample: '<svg onload=alert(3)>' };
  for (const output of [renderHtml(pack), renderPreview(pack)]) {
    assert.doesNotMatch(output, /<script\b|<img src=x|<svg onload/);
    assert.match(output, /&lt;img/);
    assert.match(output, /script-src 'none'/);
    assert.match(output, /connect-src 'none'/);
  }
  assert.doesNotMatch(renderMarkdown(pack), /<script|<img src=x/);
});

test('evidence paths reject network, encoded, absolute, and traversing sources', () => {
  for (const value of ['https://example.com/a.png', '//example.com/a.png', '../a.png', 'a/../../b.png', 'a\\b.png', 'C:/a.png', '/a.png', 'a/%2e%2e/b.png', 'data:image/png;base64,abc', 'x.svg', 'a.png?token=secret']) assert.equal(safeImagePath(value), null, value);
  assert.equal(safeImagePath('screenshots/example image.png'), 'screenshots/example%20image.png');
  const pack = fixture();
  pack.comparisons = [{ id: 'compare-1', reference: { path: 'https://example.com/a.png', label: 'Reference' }, implementation: { path: 'screenshots/local.png', label: 'Implementation' }, viewport: { width: 1440, height: 900 }, state: 'default', scroll: 'top', verdict: 'not-reviewed', notes: '' }];
  assert.match(renderHtml(pack), /Reference: unavailable/);
  assert.match(renderHtml(pack), /src="screenshots\/local.png"/);
  assert.doesNotMatch(renderHtml(pack), /src="https:/);
});

test('Markdown text cannot introduce links, remote images, or code spans', () => {
  const pack = fixture();
  pack.project.name = '![remote](https://attacker.invalid/image.png)';
  pack.components[0].observed.summary = '[link](javascript:alert(1)) `code` **strong**';
  pack.comparisons = [{ id: 'compare-1', reference: { path: 'screenshots/reference.png', label: 'x](https://attacker.invalid/a.png) ![y' }, implementation: { path: 'screenshots/local.png', label: 'Implementation' }, viewport: { width: 1440, height: 900 }, state: 'default', scroll: 'top', verdict: 'not-reviewed', notes: '' }];
  const output = renderMarkdown(pack);
  assert.match(output, /\\!\\\[remote\\\]\\\(/);
  assert.match(output, /\\`code\\`/);
  assert.doesNotMatch(output, /(?<!\\)!\[remote\]|(?<!\\)\[link\]\(javascript:/);
  assert.match(output, /!\[x\\\]/);
  assert.match(output, /\]\(screenshots\/reference.png\)/);
});

test('missing comparison images remain unavailable even if a verdict says accepted', () => {
  const pack = fixture();
  pack.comparisons = [{ id: 'compare-1', reference: { path: '', label: 'Reference' }, implementation: { path: '', label: 'Implementation' }, viewport: { width: 1440, height: 900 }, state: 'default', scroll: 'top', verdict: 'accepted', notes: 'Incomplete record' }];
  const html = renderHtml(pack);
  assert.match(html, /Reference: unavailable/);
  assert.match(html, /Implementation: unavailable/);
  assert.match(html, /cannot be claimed/);
});

test('tokens are typed and cannot inject CSS or remote resources', () => {
  assert.equal(safeTokenValue('--color-primary', '#123456'), '#123456');
  assert.equal(safeTokenValue('--color-primary', 'red;}</style><script>alert(1)</script>'), null);
  assert.equal(safeTokenValue('--color-primary', 'url(https://attacker.invalid/a)'), null);
  assert.equal(safeTokenValue('--font-body', 'system-ui, sans-serif'), 'system-ui, sans-serif');
  assert.equal(safeTokenValue('--font-body', 'url(secret)'), null);
  assert.equal(safeTokenValue('--radius', '8px'), '8px');
  assert.equal(safeTokenValue('--space-2', '0.5rem'), '0.5rem');
  assert.equal(safeTokenValue('--unknown', '#123456'), null);
  const pack = fixture();
  pack.tokens['--color-primary'].value = 'red;}</style><script>alert(1)</script>';
  const output = renderPreview(pack);
  assert.doesNotMatch(output, /<script\b/);
  assert.match(output, /Display only; not applied/);
});

test('rendering is deterministic and does not mutate source data', () => {
  const pack = fixture();
  const before = JSON.stringify(pack);
  for (const renderer of [renderMarkdown, renderHtml, renderPreview]) assert.equal(renderer(pack), renderer(structuredClone(pack)));
  assert.equal(JSON.stringify(pack), before);
});

test('semantic preview samples use recorded proposal values rather than stock alternatives', async () => {
  const pack = JSON.parse(await readFile(new URL('../examples/demo/inventory.json', import.meta.url), 'utf8'));
  const html = renderPreview(pack);
  assert.match(html, /class="secondary recorded-cancel" style="background-color:#ffffff;border-radius:0.375rem;color:#202c3b"/);
  assert.match(html, /class="demo-nav" style="color:#3157a5;font-size:1rem"/);
  assert.match(html, /class="recorded-page-title" style="font-family:system-ui, sans-serif;font-size:2rem">Inventory/);
  assert.match(html, /<th scope="col" style="background-color:#f2f5f8;padding:1rem">/);
  assert.match(html, /class="image-proposal-frame" style="aspect-ratio:4 \/ 3;object-fit:cover"/);
  assert.match(html, /preserveAspectRatio="xMidYMid slice"/);
  assert.match(html, /D-001 · Proposed/);
  assert.match(html, /stock demonstrations, not implementations of a site proposal/);
  assert.equal((html.match(/<h1>/g) ?? []).length, 1);
});

test('component proposal styling rejects unresolved tokens, unsupported CSS, and injection', () => {
  const pack = fixture();
  pack.components[0].proposed.styles = { color: 'var(--missing)', 'background-image': 'url(https://attacker.invalid/a)', 'border-radius': '2px;position:fixed', 'font-size': '1.25rem' };
  const sample = componentPreview(pack, 'cancel');
  assert.equal(sample.css, 'font-size:1.25rem');
  assert.match(sample.label, /Display only, not implemented: background-image, border-radius, color/);
  assert.match(componentPreview(pack, 'breadcrumb').label, /Stock demonstration/);
  assert.doesNotMatch(renderPreview(pack), /style="[^\"]*attacker/);
});

test('requested role and viewport gaps remain visible even without page entries', () => {
  const pack = fixture();
  pack.scope.roles.push('admin');
  pack.scope.viewports.push({ width: 1024, height: 768 });
  const matrix = coverageRows(pack);
  assert.ok(matrix.some(row => row[1] === 'standard' && row[2] === '1024 × 768' && row[3].startsWith('Missing coverage')));
  assert.ok(matrix.some(row => row[1] === 'admin' && row[3].startsWith('Missing coverage')));
  for (const output of [renderMarkdown(pack), renderHtml(pack), renderPreview(pack)]) {
    assert.match(output, /Requested roles/);
    assert.match(output, /admin/);
    assert.match(output, /1024 × 768/);
    assert.match(output, /Missing coverage/);
  }
});

test('HTML specification retains page and token evidence', () => {
  const pack = fixture();
  pack.pages[0].evidence = [{ selector: 'main', note: 'Page evidence retained' }];
  pack.tokens['--color-primary'].evidence = [{ pageId: 'page-1', note: 'Token evidence retained' }];
  for (const output of [renderMarkdown(pack), renderHtml(pack)]) {
    assert.match(output, /Page evidence retained/);
    assert.match(output, /Token evidence retained/);
  }
});

test('CLI refuses existing report and preserves preexisting files', async () => {
  const directory = await mkdtemp(path.join(os.tmpdir(), 'web-style-render-'));
  const inventory = path.join(directory, 'inventory.json');
  const report = path.join(directory, 'UI-VISUAL-SPECIFICATION.html');
  await writeFile(inventory, JSON.stringify(fixture()));
  await writeFile(report, 'keep existing');
  const script = fileURLToPath(new URL('../skills/web-style-system/scripts/render-review.mjs', import.meta.url));
  try {
    const result = spawnSync(process.execPath, [script, inventory, '--out', directory], { encoding: 'utf8' });
    assert.notEqual(result.status, 0);
    assert.equal(await readFile(report, 'utf8'), 'keep existing');
    await assert.rejects(readFile(path.join(directory, 'UI-VISUAL-SPECIFICATION.md')), { code: 'ENOENT' });
  } finally {
    assert.equal(path.dirname(path.resolve(directory)), path.resolve(os.tmpdir()));
    assert.match(path.basename(directory), /^web-style-render-/);
    await rm(directory, { recursive: true, force: true });
  }
});
