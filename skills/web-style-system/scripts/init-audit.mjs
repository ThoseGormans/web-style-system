#!/usr/bin/env node
import { createPack, parseArgs, writeNewPack } from './pack.mjs';
import { createCatalog } from './catalog.mjs';

try {
  const args = parseArgs(process.argv.slice(2), ['--project', '--url', '--out', '--help']);
  if (args.help) {
    console.log('Usage: node init-audit.mjs --project NAME --url URL --out DIR\nCreates a local inventory.json without making any network requests. Refuses to overwrite an existing file.');
  } else {
    if (!args.project || !args.url || !args.out) throw new Error('Required: --project NAME --url URL --out DIR. Use --help for usage.');
    const pack = createPack(args.project, args.url);
    pack.catalog = createCatalog();
    const file = await writeNewPack(args.out, pack);
    console.log(`Created ${file}. No pages have been inspected; approval and acceptance are pending.`);
  }
} catch (error) {
  console.error(`init-audit: ${error.code === 'EEXIST' ? 'inventory.json already exists; choose a new directory or review the existing audit.' : error.message}`);
  process.exitCode = 1;
}
