#!/usr/bin/env node
import { cp, lstat, mkdir, readdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const source = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

async function rejectLinks(root) {
  for (const entry of await readdir(root, { withFileTypes: true })) {
    const current = path.join(root, entry.name);
    if (entry.isSymbolicLink()) throw new Error('Skill source contains a symbolic link; refusing installation.');
    if (entry.isDirectory()) await rejectLinks(current);
  }
}

export async function planInstall(destination) {
  if (!destination) throw new Error('Choose an explicit --dest ending in web-style-system.');
  const target = path.resolve(destination);
  if (path.basename(target) !== 'web-style-system') throw new Error('Destination must end in web-style-system.');
  const relative = path.relative(source, target);
  if (relative === '' || (!relative.startsWith('..' + path.sep) && relative !== '..' && !path.isAbsolute(relative))) {
    throw new Error('Destination must be outside the packaged skill.');
  }
  try {
    await lstat(target);
    throw new Error('Destination already exists. Review it manually; this installer never overwrites a skill.');
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
  await rejectLinks(source);
  return { source, destination: target };
}

export async function installSkill(destination, { dryRun = false } = {}) {
  const plan = await planInstall(destination);
  if (dryRun) return { ...plan, installed: false };
  await mkdir(path.dirname(plan.destination), { recursive: true });
  // Atomic directory creation prevents a competing installation from being overwritten.
  await mkdir(plan.destination);
  for (const entry of await readdir(plan.source)) {
    await cp(path.join(plan.source, entry), path.join(plan.destination, entry), { recursive: true, force: false, errorOnExist: true });
  }
  return { ...plan, installed: true };
}

export async function runInstallCli(scriptName = 'install-skill.mjs', args = process.argv.slice(2)) {
  if (!args.length || args.includes('--help')) {
    console.log(`Usage: node ${scriptName} --dest PATH [--dry-run]\nPATH must be the new web-style-system skill directory for your assistant. Existing destinations are never overwritten. No installation happens without --dest. This copies the shared skill; it does not configure tools or edit project instructions.`);
    return;
  }
  const index = args.indexOf('--dest');
  if (index < 0 || args.filter(x => x === '--dest').length !== 1 || args.filter(x => x === '--dry-run').length > 1 || !args[index + 1] || args[index + 1].startsWith('--') || args.some((x, i) => i !== index && i !== index + 1 && x !== '--dry-run')) {
    throw new Error('Use --dest PATH and optional --dry-run only.');
  }
  const result = await installSkill(args[index + 1], { dryRun: args.includes('--dry-run') });
  console.log(`${result.installed ? 'Installed' : 'Dry run only'}: ${result.destination}`);
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  runInstallCli().catch(error => { console.error(`Installation failed: ${error.message}`); process.exitCode = 1; });
}
