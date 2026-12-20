import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, readFile, writeFile, stat, rm } from 'node:fs/promises';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import os from 'node:os';
import { installSkill } from '../skills/web-style-system/scripts/install-skill.mjs';
import { installClaude } from '../skills/web-style-system/scripts/install-claude.mjs';
import { installCodex } from '../skills/web-style-system/scripts/install-codex.mjs';

const run = promisify(execFile);
const scriptRoot = new URL('../skills/web-style-system/scripts/', import.meta.url);

for (const [client, entry, directory] of [
  ['Codex', 'install-codex.mjs', '.agents'],
  ['Claude Code', 'install-claude.mjs', '.claude'],
  ['portable', 'install-skill.mjs', 'portable-instructions'],
]) {
  test(`${client} installation preserves project rules and runs copied helpers outside the checkout`, async t => {
    const root = await mkdtemp(path.join(os.tmpdir(), 'wss-assistant-install-'));
    t.after(() => rm(root, { recursive: true, force: true }));
    const project = path.join(root, 'project');
    await mkdir(project);
    await writeFile(path.join(project, 'CLAUDE.md'), 'Existing Claude project instructions.');
    await writeFile(path.join(project, 'AGENTS.md'), 'Existing project instructions.');
    const target = path.join(project, directory, 'skills', 'web-style-system');
    const installer = fileURLToPath(new URL(entry, scriptRoot));
    await run(process.execPath, [installer, '--dest', target, '--dry-run'], { cwd: root });
    await assert.rejects(stat(path.join(project, directory)), { code: 'ENOENT' });
    await run(process.execPath, [installer, '--dest', target], { cwd: root });
    const instructions = await readFile(path.join(target, 'SKILL.md'), 'utf8');
    const intro = instructions.split('For “Set up my design standards”')[0];
    assert.match(intro, /Do not start a review or change a checkpoint/);
    const prompts = intro.match(/^> Use \$web-style-system .+$/gm) ?? [];
    assert.equal(prompts.length, 1);
    assert.match(prompts[0], /entire app from scratch.*approved decisions.*visual recommendations.*Audit only/i);
    assert.match(intro, /new version and checkpoint.*no current coverage credit for past checks/s);
    const requiredResources = [
      'SKILL.md', 'LICENSE', 'references/workflow.md', 'references/assistant-compatibility.md',
      'references/phase-one-source-and-visual.md', 'references/guided.md', 'references/guided-records.md',
      'references/phase2-summary.md', 'scripts/phase2_review.py',
      'references/phase3-summary.md', 'scripts/phase3_review.py',
      'references/release.md', 'scripts/phase4_review.py', 'templates/START-RELEASE.md',
      'references/phase4-protection.md', 'templates/DESIGN-PROTECTION.md', 'references/visual-mismatch.md',
      'scripts/phase4_protection.py', 'scripts/verify_phase4.py', 'scripts/verify_review.py',
      'scripts/project-protection.mjs', 'scripts/verify_dashboard.mjs', 'scripts/verify_dashboard.css',
      'scripts/guided.py', 'scripts/guided_packages.py', 'scripts/stage1.py',
      'scripts/worksheet_evidence.py', 'scripts/worksheet_io.py', 'scripts/worksheet_rules.py',
      'templates/STAGE1-WORKSHEET.json', 'templates/GUIDED-DECISION.md',
      'references/verify.md', 'references/component-standard.md', 'references/tables-and-pagination.md',
      'references/value-formatting.md', 'references/control-quality.md', 'templates/VERIFY-PAGE.md',
      'templates/COMPONENT-DECISIONS.md', 'templates/START-STYLE-REVIEW.md',
    ];
    for (const resource of requiredResources) {
      assert.ok((await stat(path.join(target, resource))).isFile(), resource);
    }
    assert.equal(await readFile(path.join(target, 'LICENSE'), 'utf8'), await readFile(new URL('../LICENSE', import.meta.url), 'utf8'));
    assert.equal(await readFile(path.join(project, 'CLAUDE.md'), 'utf8'), 'Existing Claude project instructions.');
    assert.equal(await readFile(path.join(project, 'AGENTS.md'), 'utf8'), 'Existing project instructions.');

    const audit = path.join(root, 'audit');
    await run(process.execPath, [path.join(target, 'scripts/init-audit.mjs'), '--project', 'Synthetic portability check', '--url', 'https://example.invalid', '--out', audit], { cwd: root });
    await run(process.execPath, [path.join(target, 'scripts/validate-pack.mjs'), path.join(audit, 'inventory.json')], { cwd: root });
    await run(process.execPath, [path.join(target, 'scripts/render-review.mjs'), path.join(audit, 'inventory.json'), '--out', path.join(root, 'review')], { cwd: root });
    const inventory = JSON.parse(await readFile(path.join(audit, 'inventory.json'), 'utf8'));
    assert.equal(inventory.pages.length, 0, 'Initialization must not pretend an audit ran.');
    assert.ok((await stat(path.join(root, 'review/STYLE-PREVIEW.html'))).isFile());
    await assert.rejects(run(process.execPath, [installer, '--dest', target], { cwd: root }), error => error.code === 1 && /already exists/.test(error.stderr));
  });
}

test('shared installer refuses ambiguous arguments before creating a destination', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'wss-install-flags-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const target = path.join(root, 'web-style-system');
  const installer = fileURLToPath(new URL('install-skill.mjs', scriptRoot));
  for (const args of [
    ['--dest', target, '--dest', target],
    ['--dest', target, '--dry-run', '--dry-run'],
    ['--dest', target, '--overwrite'],
  ]) {
    await assert.rejects(run(process.execPath, [installer, ...args], { cwd: root }), error => error.code === 1);
    await assert.rejects(stat(target), { code: 'ENOENT' });
  }
});

test('Codex and Claude aliases keep the shared destination collision protection', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'wss-install-collision-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const target = path.join(root, 'web-style-system');
  const results = await Promise.allSettled([installCodex(target), installClaude(target)]);
  assert.equal(results.filter(result => result.status === 'fulfilled').length, 1);
  assert.equal(results.filter(result => result.status === 'rejected').length, 1);
  const installed = await readFile(path.join(target, 'SKILL.md'), 'utf8');
  await assert.rejects(installSkill(target), /already exists/);
  assert.equal(await readFile(path.join(target, 'SKILL.md'), 'utf8'), installed);
});
