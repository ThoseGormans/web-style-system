#!/usr/bin/env node
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { runInstallCli } from './install-skill.mjs';

export { planInstall, installSkill as installCodex } from './install-skill.mjs';

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  runInstallCli('install-codex.mjs').catch(error => { console.error(`Installation failed: ${error.message}`); process.exitCode = 1; });
}
