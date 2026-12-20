import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import fs from 'node:fs/promises';
import { syncBuiltinESMExports } from 'node:module';
import { chmod, mkdir, mkdtemp, readFile, readdir, realpath, rm, symlink, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

import { configureProjectVerify } from '../skills/web-style-system/scripts/project-verify.mjs';

const cli = fileURLToPath(new URL('../skills/web-style-system/scripts/project-verify.mjs', import.meta.url));
const run = promisify(execFile);
const begin = '<!-- web-style-system:verify-after-edits:begin -->';
const off = '<!-- web-style-system:verify-after-edits:off -->';
const setupRequest = 'Use $web-style-system to turn on Verify after every page edit for this project.';
const originalBlock = `<!-- web-style-system:verify-after-edits:begin -->
## Verify after page edits

For every edit or rework that affects a rendered page in this project, use the Web Style System skill's Verify mode before reporting the iteration complete. Include new pages, visible changes to existing pages and pages affected through shared styles, components, assets or layouts. Use the project's current, owner-approved Phase 1 version and its recorded scope. If approval is missing, stale or ambiguous, identify the gap and leave conformance unverified. Check only approved rules and named exceptions.

When possible, capture the current page before editing. After the last change, inspect each affected page locally using comparable viewport, state, data and scroll position. Show the owner the labeled **Approved reference** beside the **Updated page**, plus **Before this edit** when available. Present the actual images in the response with direct links and the scoped Verify report. If a view is unavailable, show the available evidence and say which comparison is missing. Recheck after further edits.

Verify is read-only. Follow existing limits on edits, access and release, and honor stop or quit immediately. If this assistant cannot load the skill or inspect the actual page, report the limitation.
<!-- web-style-system:verify-after-edits:end -->`;

async function fixture(t) {
  const project = await realpath(await mkdtemp(path.join(os.tmpdir(), 'fictional-verify-')));
  t.after(() => rm(project, {recursive:true, force:true}));
  return {project, file:'AGENTS.md'};
}

test('first activation announces automatic Verify, and later sessions honor the owner’s choice', async t => {
  const {project,file} = await fixture(t);
  const dest = path.join(project,file);
  const original = Buffer.from('\uFEFF# Fictional rules\r\n\r\nKeep my résumé text exactly.');
  await writeFile(dest, original);
  const invoke = async (action,...extra) => {
    const {stdout} = await run(process.execPath,[cli,action,'--project',project,'--file',file,...extra]);
    return JSON.parse(stdout);
  };
  const initial = await invoke('status');
  assert.equal(initial.status, 'disabled');
  assert.equal(initial.configured, false);
  assert.equal(initial.message, undefined);
  const dry = await invoke('activate','--dry-run');
  assert.equal(dry.status, 'disabled');
  assert.equal(dry.configured, false);
  assert.equal(dry.changed, false);
  assert.equal(dry.proposedStatus, 'enabled');
  assert.equal(dry.message, undefined);
  assert.deepEqual(await readFile(dest), original);
  const activation = await invoke('activate');
  assert.equal(activation.status,'enabled');
  assert.equal(activation.changed,true);
  assert.equal(activation.configured,true);
  assert.match(activation.message,/verify/i);
  assert.match(activation.message,/phase 1/i);
  assert.match(activation.message,/visual|comparison|side by side/i);
  assert.match(activation.message,/off|disable/i);
  const enabled = await readFile(dest);
  assert.ok(enabled.subarray(0,original.length).equals(original));
  assert.doesNotMatch(enabled.toString('utf8'),/(?<!\r)\n/);
  assert.equal(enabled.toString('utf8').split(begin).length,2);
  assert.equal(enabled.toString('utf8').split(setupRequest).length,2);
  assert.equal((await invoke('status')).status,'enabled');
  for (const action of ['activate','enable']) {
    const result = await invoke(action);
    assert.equal(result.changed,false);
    assert.equal(result.message,undefined);
  }
  assert.deepEqual(await readFile(dest),enabled);
  assert.equal((await invoke('disable','--dry-run')).proposedStatus,'disabled');
  assert.deepEqual(await readFile(dest),enabled);
  const disabled = await invoke('disable');
  assert.equal(disabled.changed,true);
  assert.equal(disabled.status,'disabled');
  assert.equal(disabled.configured,true);
  assert.match(disabled.message,/off|disable/i);
  assert.match(disabled.message,/one-time|manual|on demand/i);
  const optedOut = await readFile(dest);
  assert.ok(optedOut.subarray(0,original.length).equals(original));
  assert.match(optedOut.toString('utf8'), /<!-- web-style-system:verify-after-edits:off -->/);
  assert.ok(!optedOut.includes(begin));
  assert.ok(!optedOut.includes(setupRequest));
  assert.doesNotMatch(optedOut.toString('utf8'),/(?<!\r)\n/);
  for (const action of ['activate','disable','status']) {
    const result = await invoke(action);
    assert.equal(result.changed,false);
    assert.equal(result.status,'disabled');
    assert.equal(result.configured,true);
    assert.equal(result.message,undefined);
    assert.deepEqual(await readFile(dest),optedOut);
  }
  const restored = await invoke('enable');
  assert.equal(restored.status,'enabled');
  assert.equal(restored.changed,true);
  assert.match(restored.message,/verify/i);
  assert.deepEqual(await readFile(dest),enabled);
  assert.deepEqual(await readdir(project),[file]);
});

test('existing enabled instructions upgrade once on activation or enable and can be disabled directly',async t => {
  const options = await fixture(t);
  const dest = path.join(options.project,options.file);
  const before = '\uFEFF# Existing rules\r\n\r\n';
  const after = '\r\n\r\n## Other rules\r\n';
  const previous = before + originalBlock.replaceAll('\n','\r\n') + after;
  for (const action of ['activate','enable','disable']) {
    await writeFile(dest,previous);
    const status = await configureProjectVerify('status',options);
    assert.equal(status.status,'enabled');
    assert.equal(status.changed,false);
    assert.equal((await configureProjectVerify(action,{...options,dryRun:true})).wouldChange,true);
    assert.equal(await readFile(dest,'utf8'),previous);
    const result = await configureProjectVerify(action,options);
    assert.equal(result.changed,true);
    const updated = await readFile(dest,'utf8');
    assert.ok(updated.startsWith(before) && updated.endsWith(after));
    assert.doesNotMatch(updated,/(?<!\r)\n/);
    if (action === 'disable') {
      assert.equal(updated,before + off + after);
    } else {
      assert.equal(updated.split(begin).length,2);
      assert.equal(updated.split(setupRequest).length,2);
    }
    assert.equal((await configureProjectVerify('activate',options)).changed,false);
    assert.equal(await readFile(dest,'utf8'),updated);
  }
});

test('a preemptive opt-out persists for the chosen instruction scope across automatic activation',async t => {
  const {project} = await fixture(t);
  const options = {project,file:'CLAUDE.md'};
  assert.equal((await configureProjectVerify('status',options)).status,'disabled');
  for (const action of ['activate','enable','disable']) {
    const result = await configureProjectVerify(action,{...options,dryRun:true});
    assert.equal(result.changed,false);
    assert.equal(result.wouldChange,true);
    assert.equal(result.message,undefined);
  }
  assert.deepEqual(await readdir(project),[]);
  await configureProjectVerify('disable',options);
  assert.equal((await readFile(path.join(project,options.file),'utf8')).trim(),off);
  const activation = await configureProjectVerify('activate',options);
  assert.equal(activation.status,'disabled');
  assert.equal(activation.configured,true);
  assert.equal(activation.changed,false);
  await mkdir(path.join(project,'.github'));
  const other = {project,file:'.github/copilot-instructions.md'};
  await configureProjectVerify('activate',other);
  assert.equal((await configureProjectVerify('status',other)).status,'enabled');
  assert.equal((await configureProjectVerify('status',options)).status,'disabled');
});

test('removing the block retains unrelated instructions added since activation',async t => {
  const options = await fixture(t);
  const dest = path.join(options.project, options.file);
  const initial = '# Existing instruction\n';
  await writeFile(dest,initial);
  await configureProjectVerify('enable',options);
  const enabled = await readFile(dest,'utf8');
  const extra = '\n## Extra instruction\nPreserve this too.\n';
  await writeFile(dest,enabled+extra);
  await configureProjectVerify('disable',options);
  const optedOut = await readFile(dest,'utf8');
  assert.ok(optedOut.startsWith(initial));
  assert.ok(optedOut.endsWith(extra));
  assert.equal(optedOut.slice(initial.length,-extra.length).trim(),off);
  await configureProjectVerify('enable',options);
  assert.equal(await readFile(dest,'utf8'),enabled+extra);
});

test('locally changed, incomplete and duplicate blocks require review, even on disable',async t => {
  const options = await fixture(t);
  const dest = path.join(options.project,options.file);
  await configureProjectVerify('enable',options);
  const saved = await readFile(dest,'utf8');
  for (const damaged of [saved.replace(begin,begin+'\nSomeone changed this.'),
                         originalBlock.replace('Check only approved rules','Check all proposed rules'), begin+'\n',
                         saved+saved, saved+off, off+'\n'+off, 'Inline '+off, off+' suffix']) {
    await writeFile(dest,damaged);
    for (const action of ['status','activate','enable','disable']) {
      await assert.rejects(configureProjectVerify(action,options),/managed/i);
      assert.equal(await readFile(dest,'utf8'),damaged);
    }
  }
});

test('rejects unsafe paths and binary text without touching files',async t => {
  const options = await fixture(t);
  for (const file of ['../AGENTS.md','/AGENTS.md','C:\\example\\AGENTS.md','.git/custom.md',
                      'page.html','dir//CLAUDE.md','sub/../../other.md','stream:custom.md']) {
    await assert.rejects(configureProjectVerify('enable',{...options,file}),/project-relative/);
  }
  const dest = path.join(options.project,options.file);
  const original = Buffer.from([0xff,0xfe,0x41,0]);
  await writeFile(dest,original);
  await assert.rejects(configureProjectVerify('enable', options),/UTF-8/);
  assert.deepEqual(await readFile(dest),original);
});

test('read-only project instructions support status and preserve their contents during setup', async t => {
  const options = await fixture(t);
  const dest = path.join(options.project,options.file);
  const original = '# Existing rules\n';
  await writeFile(dest,original);
  await chmod(dest,0o444);
  try {
    const result = await configureProjectVerify('status',options);
    assert.equal(result.configured,false);
    assert.equal(result.changed,false);
    await assert.rejects(configureProjectVerify('activate',options),/read-only|EACCES|EPERM/);
    assert.equal(await readFile(dest,'utf8'),original);
    assert.deepEqual(await readdir(options.project),[options.file]);
  } finally {
    await chmod(dest,0o600);
  }
});

test('status refuses a different instruction file substituted after inspection', async t => {
  const options = await fixture(t);
  const target = path.join(options.project, options.file);
  const saved = target + '.saved';
  await writeFile(target, off);
  const inspect = fs.lstat;
  let replaced = false;
  const lookup = t.mock.method(fs, 'lstat', async (name, ...args) => {
    const info = await inspect(name, ...args);
    if (name === target && !replaced) {
      replaced = true;
      await fs.rename(target, saved);
      await writeFile(target, 'Different instructions');
    }
    return info;
  });
  syncBuiltinESMExports();
  try {
    await assert.rejects(configureProjectVerify('status', options), /changed/i);
  } finally {
    lookup.mock.restore();
    syncBuiltinESMExports();
  }
  assert.equal(replaced, true);
  assert.equal(await readFile(saved, 'utf8'), off);
  assert.equal(await readFile(target, 'utf8'), 'Different instructions');
});

test('status and activation refuse hard-linked instructions', async t => {
  const options = await fixture(t);
  const target = path.join(options.project, options.file);
  await writeFile(target, off);
  await fs.link(target, target + '.copy');
  for (const action of ['status', 'activate']) {
    await assert.rejects(configureProjectVerify(action, options), /without links/);
  }
  assert.equal(await readFile(target, 'utf8'), off);
});

test('an active writer prevents a competing instruction update',async t => {
  const options = await fixture(t);
  const dest = path.join(options.project, options.file);
  await writeFile(dest,'User content');
  await writeFile(dest+'.wss-verify.lock','another operation');
  await assert.rejects(configureProjectVerify('enable',options),/Another instruction update/);
  assert.equal(await readFile(dest,'utf8'),'User content');
  assert.equal(await readFile(dest+'.wss-verify.lock','utf8'),'another operation');
});

test('rejects linked ancestor directories for all supported Markdown targets',async t => {
  const options = await fixture(t);
  const other = await fixture(t);
  await writeFile(path.join(other.project, 'CLAUDE.md'),'Keep external instructions.');
  const aliased = path.join(options.project,'alias');
  try {
    await symlink(other.project, aliased,process.platform === 'win32' ? 'junction' : 'dir');
  } catch (err) {
    if (err.code === 'EPERM' || err.code === 'ENOTSUP') return t.skip('Creating directory links is unavailable.');
    throw err;
  }
  await assert.rejects(configureProjectVerify('enable',{...options,file:'alias/CLAUDE.md'}),/linked ancestors/);
  await assert.rejects(configureProjectVerify('enable',{project:aliased,file:'CLAUDE.md'}),/linked ancestors/);
  assert.equal(await readFile(path.join(other.project,'CLAUDE.md'),'utf8'),'Keep external instructions.');
});
