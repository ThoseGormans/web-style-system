import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, readFile, stat } from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import { installCodex } from '../skills/web-style-system/scripts/install-codex.mjs';

test('dry run writes nothing and installation copies a self-contained skill without overwriting', async () => {
  const parent = await mkdtemp(path.join(os.tmpdir(), 'wss-install-test-'));
  const target = path.join(parent, 'web-style-system');
  const dry = await installCodex(target, { dryRun: true });
  assert.equal(dry.installed, false);
  await assert.rejects(stat(target), { code: 'ENOENT' });
  await installCodex(target);
  assert.match(await readFile(path.join(target, 'SKILL.md'), 'utf8'), /name: web-style-system/);
  assert.ok((await stat(path.join(target, 'scripts', 'render-review.mjs'))).isFile());
  assert.equal(await readFile(path.join(target, 'LICENSE'), 'utf8'), await readFile(new URL('../LICENSE', import.meta.url), 'utf8'), 'Installed skills retain the complete project license notice.');
  await assert.rejects(installCodex(target), /already exists/);
});

test('installer rejects missing, misnamed and self-containing destinations', async () => {
  await assert.rejects(installCodex(), /explicit/);
  await assert.rejects(installCodex('arbitrary-folder'), /end in/);
  const self = path.resolve('skills/web-style-system/nested/web-style-system');
  await assert.rejects(installCodex(self), /outside/);
});
