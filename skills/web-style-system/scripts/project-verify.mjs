#!/usr/bin/env node
/** Persist the owner's Verify preference in an assistant's project instructions. */
import { createHash, randomUUID } from 'node:crypto';
import { constants } from 'node:fs';
import { link, lstat, open, readFile, realpath, rename, unlink } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const template = new URL('../templates/VERIFY-AFTER-EDITS.md', import.meta.url);
const prefix = 'web-style-system:verify-after-edits:';
const begin = '<!-- ' + prefix + 'begin -->';
const end = '<!-- ' + prefix + 'end -->';
const off = '<!-- ' + prefix + 'off -->';
// The previous packaged instruction block, normalized to LF from begin through end.
const previousBlockSha256 = new Set([
  '36ab2dabc3901be8585e5ab3439219b74142f670119e64bc6c886366b1093a8d',
  '3dc3ef94135a396fde42e684a6a00a4498e31a75b1e6e8bbb25b48ac5ea305f7'
]);
const normalLines = text => text.replace(/\r\n|\r/g, '\n');

export async function instructionPath(project, file) {
  if (!project || !file) throw Error('Supply --project ROOT and --file RELATIVE.md.');
  const parts = file.split(/[/\\]/);
  if (!/\.md$/i.test(file) || parts.some(p => !p || p === '.' || p === '..' || p.toLowerCase() === '.git' ||
      /[:\x00-\x1f]|[. ]$/.test(p) || /^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)/i.test(p))) {
    throw Error('Use a project-relative Markdown instruction file without traversal or special paths.');
  }
  const target = path.resolve(project, ...parts);
  const parent = path.dirname(target);
  // The canonical parent check covers a link or junction anywhere in the supplied project path.
  if (path.relative(parent, await realpath(parent)) !== '' || !(await lstat(parent)).isDirectory()) {
    throw Error('Choose an existing instruction directory without linked ancestors.');
  }
  return target;
}

function sameInstruction(info, expected) {
  return info.isFile() && info.nlink === 1n && info.dev === expected.dev &&
    info.ino === expected.ino && info.mode === expected.mode;
}

async function checkedFile(target, expected, writable = false) {
  // Windows has no O_NOFOLLOW. On every platform check both the opened file and the name.
  const access = writable ? constants.O_RDWR : constants.O_RDONLY;
  const handle = await open(target, access | (constants.O_NOFOLLOW ?? 0) | (constants.O_NONBLOCK ?? 0));
  try {
    const opened = await handle.stat({bigint:true});
    const named = await lstat(target, {bigint:true});
    if (!sameInstruction(opened, expected) || !sameInstruction(named, expected)) {
      throw Error('Project instructions changed during inspection. Inspect the latest file and retry.');
    }
    if (!writable) return await handle.readFile();
  } finally {
    await handle.close();
  }
}

export async function snapshot(target) {
  let info;
  try {
    info = await lstat(target, {bigint:true});
  } catch (err) {
    if (err.code === 'ENOENT') return null;
    throw err;
  }
  if (!info.isFile() || info.nlink !== 1n) {
    throw Error('The instruction path must be an ordinary file without links.');
  }
  return {info, bytes:await checkedFile(target, info)};
}

function managedSetting(body, block) {
  if (!body.includes(prefix)) return null;
  const disabled = body.includes(off);
  const start = body.indexOf(disabled ? off : begin);
  const lastMarker = disabled ? off : end;
  const stop = body.indexOf(lastMarker) + lastMarker.length;
  const expected = disabled ? off : block;
  const saved = normalLines(body.slice(start, stop));
  const legacy = !disabled && saved !== expected &&
    previousBlockSha256.has(createHash('sha256').update(saved).digest('hex'));
  if (start < 0 || (saved !== expected && !legacy) ||
      body.split(prefix).length !== (disabled ? 2 : 3) ||
      (start > 0 && !/[\r\n]/.test(body[start - 1])) ||
      (stop < body.length && !/[\r\n]/.test(body[stop]))) {
    throw Error('The managed block is incomplete, duplicated or locally edited. Review it before updating the file.');
  }
  return {start, stop, status:disabled ? 'disabled' : 'enabled', legacy};
}

export function instructionText(bytes) {
  const original = bytes?.toString('utf8') ?? '';
  if (original.includes('\0') || (bytes && !Buffer.from(original, 'utf8').equals(bytes))) {
    throw Error('Preserve this file manually or supply UTF-8 Markdown.');
  }
  return original;
}

function change(bytes, block, action) {
  const original = instructionText(bytes);
  const bom = original.startsWith('\uFEFF') ? '\uFEFF' : '';
  const body = original.slice(bom.length);
  const current = managedSetting(body, block);
  const result = {status:current?.status ?? 'disabled', configured:current !== null};
  if (action === 'status' || (action === 'activate' && current?.status === 'disabled')) return result;

  const intended = action === 'disable' ? 'disabled' : 'enabled';
  if (intended === current?.status && !current.legacy) return result;
  const eol = body.match(/\r\n|\r|\n/)?.[0] ?? '\n';
  const replacement = intended === 'disabled' ? off : block.replaceAll('\n', eol);
  const next = current
    ? body.slice(0, current.start) + replacement + body.slice(current.stop)
    : body + (body ? eol : '') + replacement + eol;
  return {...result, intended, bytes:Buffer.from(bom + next)};
}

async function verifyTemplate() {
  const block = normalLines(await readFile(template,'utf8')).replace(/\n$/, '');
  if (!block.startsWith(begin + '\n') || !block.endsWith('\n' + end) || block.split(prefix).length !== 3) {
    throw Error('The packaged Verify instruction template is invalid.');
  }
  return block;
}

export async function verifySection(body) {
  return managedSetting(body,await verifyTemplate());
}

export async function configureProjectVerify(action, {project, file, dryRun = false}) {
  if (!['activate', 'enable', 'disable', 'status'].includes(action)) throw Error('Choose activate, enable, status or disable.');
  const target = await instructionPath(project,file);
  const block = await verifyTemplate();
  const original = await snapshot(target);
  const update = change(original?.bytes, block, action);
  const result = {file, status:update.status, configured:update.configured, changed:false};
  if (!update.bytes) return result;
  if (dryRun) return {...result, wouldChange:true, proposedStatus:update.intended, proposedConfigured:true};
  await writeInstructions(project,[{file,original,bytes:update.bytes}]);
  const message = update.intended === 'enabled'
    ? 'The Verify preference is on for Phase 1 visual comparisons. Run verify.py doctor to check automatic triggers. You can turn it off anytime.'
    : 'Verify after page edits is off. You can still ask for a one-time Verify. Say “Turn on Verify after page edits” to restore the preference.';
  return {file, status:update.intended, configured:true, changed:true, message};
}

async function unchanged(project, file, expected) {
  const target = await instructionPath(project,file);
  const current = await snapshot(target);
  if (expected ? (!current || !sameInstruction(current.info, expected.info) ||
      !expected.bytes.equals(current.bytes)) : current) {
    throw Error('Project instructions changed during this update. Inspect the latest file and retry.');
  }
  return target;
}

async function replace(project, file, expected, bytes) {
  const target = await instructionPath(project,file);
  const temporary = path.join(path.dirname(target), '.wss-verify-' + randomUUID() + '.tmp');
  const mode = expected ? Number(expected.info.mode & 0o777n) : 0o666;
  const handle = await open(temporary, 'wx', mode);
  try {
    let info;
    try {
      await handle.writeFile(bytes);
      if (expected) await handle.chmod(mode);
      info = await handle.stat({bigint:true});
    } finally {
      await handle.close();
    }
    await unchanged(project,file,expected);
    if (expected) await rename(temporary,target);
    else await link(temporary,target); // Exclusive create. Never replace a concurrent file.
    return {info,bytes};
  } finally {
    await unlink(temporary).catch(err => { if (err.code !== 'ENOENT') throw err; });
  }
}

// Verify and design protection share locks, safe writes and rollback. Never roll back an independent edit.
export async function writeInstructions(project,changes,confirm) {
  const locks = [], written = [];
  try {
    for (const {file,original} of changes) {
      const target = await unchanged(project,file,original);
      if (original) {
        // A writable parent can permit rename over a protected file. Require access to the file itself.
        if (!(original.info.mode & 0o222n)) throw Error('The project instruction file is read-only.');
        await checkedFile(target, original.info, true);
      }
      const lockPath = target + '.wss-verify.lock';
      const lock = await open(lockPath, 'wx').catch(err => {
        if (err.code === 'EEXIST') throw Error('Another instruction update holds the project Verify lock. Retry when it finishes.');
        throw err;
      });
      locks.push({lock,lockPath});
    }
    for (const {file,original,bytes} of changes) {
      const saved = await replace(project,file,original,bytes);
      written.push({file,original,saved});
    }
    for (const {file,saved} of written) await unchanged(project,file,saved);
    if (confirm) return await confirm();
  } catch (error) {
    let incomplete = false;
    for (const {file,original,saved} of written.reverse()) {
      try {
        if (original) await replace(project,file,saved,original.bytes);
        else await unlink(await unchanged(project,file,saved));
      } catch { incomplete = true; }
    }
    if (incomplete) throw Error('An independent edit or write error prevented full recovery. Review the instruction files.');
    throw error;
  } finally {
    await Promise.all(locks.map(async ({lock,lockPath}) => {
      await lock.close();
      await unlink(lockPath);
    }));
  }
}

async function cli(args) {
  if (args.length === 0 || args.includes('--help')) {
    console.log('Usage: node project-verify.mjs activate|enable|status|disable --project ROOT --file RELATIVE.md [--dry-run]');
    return;
  }
  const [action,...options] = args;
  const config = {};
  for (let i = 0; i < options.length; i++) {
    const key = options[i];
    if (key === '--dry-run' && !config.dryRun) config.dryRun = true;
    else if (['--project','--file'].includes(key) && config[key.slice(2)] === undefined &&
             options[i+1] && !options[i+1].startsWith('--')) config[key.slice(2)] = options[++i];
    else throw Error('Unexpected or repeated argument. See --help.');
  }
  console.log(JSON.stringify(await configureProjectVerify(action,config)));
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  cli(process.argv.slice(2)).catch(err => { console.error(err.message); process.exitCode = 1; });
}
