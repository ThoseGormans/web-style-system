#!/usr/bin/env node
import { readPack, validatePack } from './pack.mjs';

try {
  const argv = process.argv.slice(2);
  if (argv.includes('--help')) {
    console.log('Usage: node validate-pack.mjs FILE [--for-apply]\nChecks the local inventory contract and references. --for-apply also checks approval records and passing baseline-build/baseline-tests records. These records are attestations, not proof that tests ran. This is not a comprehensive secret scanner or accessibility audit.');
  } else {
    const file = argv.find(arg => !arg.startsWith('--'));
    if (!file || argv.filter(arg => !arg.startsWith('--')).length !== 1 || argv.some(arg => arg.startsWith('--') && arg !== '--for-apply')) throw new Error('Use FILE [--for-apply].');
    const errors = validatePack(await readPack(file), { forApply: argv.includes('--for-apply') });
    if (errors.length) { console.error(errors.map(error => `- ${error}`).join('\n')); process.exitCode = 1; }
    else console.log('Inventory valid. Validation does not grant permission to change, push, or deploy application code.');
  }
} catch (error) { console.error(`validate-pack: ${error.message}`); process.exitCode = 1; }
