/** Inspect package bytes without executing code from a project or an old installation. */
import fs from 'node:fs/promises';
import {constants} from 'node:fs';
import {createHash} from 'node:crypto';
import path from 'node:path';

export const sha = value => createHash('sha256').update(value).digest('hex');
export function check(condition,message) {
  if (!condition) throw Error(message);
}

export async function info(file) {
  try { return await fs.lstat(file); }
  catch (error) { if (error.code==='ENOENT') return null; throw error; }
}

export function inside(root,file) {
  const relative=path.relative(root,file);
  return relative!=='' && relative!=='..' && !relative.startsWith('..'+path.sep) && !path.isAbsolute(relative);
}

export async function directory(root,file,create=false) {
  check(inside(root,file),'Use a location within the selected project.');
  let current=root;
  for (const part of path.relative(root,file).split(path.sep)) {
    check(!/[:\x00-\x1f]|[. ]$/.test(part),'Review this project path.');
    current=path.join(current,part);
    let entry=await info(current);
    if (!entry && create) {
      try { await fs.mkdir(current,{mode:0o700}); }
      catch (error) { if (error.code!=='EEXIST') throw error; }
      entry=await fs.lstat(current);
    }
    if (!entry) return false;
    check(entry.isDirectory() && !entry.isSymbolicLink(),'Choose a project folder without linked directories.');
  }
  check(path.relative(file,await fs.realpath(file))==='','Review the physical project path first.');
  return true;
}

export async function read(file) {
  const flags=constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0) | (constants.O_NONBLOCK ?? 0);
  const handle=await fs.open(file,flags);
  try {
    const opened=await handle.stat({bigint:true});
    check(opened.isFile() && opened.nlink===1n,'Use regular files without symbolic or hard links.');
    // Windows lacks O_NOFOLLOW. Verify the name against the same handle before and after reading.
    async function verifyName() {
      const named=await fs.lstat(file,{bigint:true});
      check(named.isFile() && named.nlink===1n && named.dev===opened.dev && named.ino===opened.ino &&
        named.size===opened.size && named.mtimeNs===opened.mtimeNs && named.ctimeNs===opened.ctimeNs,
        'The package changed during inspection.');
    }
    await verifyName();
    const bytes=await handle.readFile();
    await verifyName();
    return bytes;
  } finally {
    await handle.close();
  }
}

// Exact copies from known checkouts without an installation record. Ignore only generated Python bytecode.
// Windows checkouts may convert every tracked text file from LF to CRLF.
const baselines=new Map([
  ['1a5facc13be1e3234a947cec8568170aff978ad478b32de0d032593ec3b430b2','6851da5'],
  ['03457789d1570a312b7dc39e7101e5029f28183fa8fb8e4a92bac74ef7c5b303','828bafe'],
  ['02e5d432a3b40fbc3da87226a0b76a4c6c2786834e7da48e66795ef3ff79ee4e','c626795'],
  ['35669afe9e8e8bf6fc80d8ef24252e24b36cd2646548fb8fd998f239402acdee','dd9c2b3']
]);
const required=['LICENSE','SKILL.md','agents/openai.yaml','scripts/verify.py','scripts/guided.py',
  'scripts/styles.py','references/verify.md','references/guided.md','templates/VERIFY-AFTER-EDITS.md'];
const managed=[
  'scripts/owner_workflow.py','scripts/visual_records.py','references/v12-foundation.md',
  'scripts/visual_standards.py','references/visual-standards.md',
  'scripts/audit_capture.py','scripts/audit_discovery.py','scripts/visual_audit.py','scripts/audit_examples.py',
  'references/audit-discovery.md','references/visual-audit.md',
  'scripts/implementation_cycle.py','scripts/implementation_visual.py','scripts/implementation_scope.py',
  'scripts/implementation_examples.py','references/implementation-visual.md',
  'scripts/independent_cycle.py','scripts/independent_measure.py','scripts/independent_review.py',
  'scripts/owner_results.py',
  'scripts/quick_design.py','scripts/guided_quick.py','scripts/verify_quick.py','references/quick-check.md',
  'references/owner-dashboard.md',
  'references/independent-cross-validation.md',
  'scripts/owner_flow.py','references/owner-flow.md','scripts/verify_protection.py','scripts/verify_capture.py',
  'scripts/phase2_review.py','scripts/phase3_review.py','scripts/phase4_review.py','scripts/verify_reports.py',
  'scripts/correction_engine.py','scripts/correction_policy.py','scripts/correction_transaction.py','scripts/correction_metrics.py',
  'scripts/install.mjs','scripts/install-package.mjs','scripts/install-runtime.mjs',
  'scripts/project_discovery.py','scripts/style_scan.py','scripts/worksheet_io.py',
  'scripts/object_inventory.py','scripts/object_capture.py','scripts/object_review.py','scripts/object_audit.py','scripts/object_view.py',
  'scripts/project-protection.mjs','scripts/project-verify.mjs','scripts/phase4_protection.py',
  'scripts/verify_state.py','scripts/verify_hooks.py','scripts/verify_phase4.py','scripts/verify_review.py',
  'scripts/verify_metrics.py','scripts/verify_dashboard.py','scripts/verify_dashboard.mjs','scripts/verify_dashboard.css',
  'scripts/render-style-standard-pdf.py','scripts/render-catalog-pdf.py','scripts/render-page-audit-pdf.py',
  'templates/DESIGN-PROTECTION.md','references/installation.md','references/project-discovery.md'
];

export function declaresPackage(contents) {
  const header=contents?.toString().split(/^---\r?$/m);
  return header?.length>=3 && !header[0].trim() && /^name:\s*["']?web-style-system["']?\s*$/m.test(header[1]);
}

export async function inspect(folder,source=false) {
  check((await fs.lstat(folder)).isDirectory() && !path.relative(folder,await fs.realpath(folder)),
    'Select an installation without linked folders.');
  const files=new Map();
  async function visit(sub='') {
    const start=files.size;
    for (const entry of await fs.readdir(path.join(folder,sub),{withFileTypes:true})) {
      const name=sub+entry.name;
      check(/^[\w.-]+$/.test(entry.name) && !entry.name.startsWith('.') && !entry.isSymbolicLink(),
        'Review unexpected or linked package files. Nothing was replaced.');
      if (entry.isDirectory()) {
        check(sub || ['scripts','references','templates','agents','examples'].includes(entry.name),
          'Review additional folders in this package.');
        await visit(name+'/');
        continue;
      }
      check(entry.isFile(),'Review the installation for unsupported files.');
      if (sub==='scripts/__pycache__/' && entry.name.endsWith('.pyc')) {
        check((await fs.lstat(path.join(folder,name))).nlink===1,'Review linked cache files.');
        continue;
      }
      check(!sub.includes('__pycache__') && (name==='LICENSE' || /\.(?:js|mjs|py|html|md|json|yaml|css)$/.test(name)),
        'Review unexpected files in this package.');
      files.set(name,await read(path.join(folder,name)));
    }
    check(files.size>start || sub==='scripts/__pycache__/','Review unexpected empty package folders.');
  }
  await visit();
  const names=[...files.keys()].sort();
  check((source?[...required,...managed]:required).every(name=>files.get(name)?.length) &&
    declaresPackage(files.get('SKILL.md')),
    'Unrecognized or incomplete installation. Keep it unchanged and review the original package.');
  const fingerprint=normal=>sha(JSON.stringify(names.map(name=>{
    const bytes=files.get(name);
    return [name,sha(normal?bytes.toString().replaceAll('\r\n','\n'):bytes)];
  })));
  const digest=fingerprint(false);
  const legacy=source?undefined:baselines.get(digest) || baselines.get(fingerprint(true));
  return {files,digest,legacy};
}

export async function stage(folder,view) {
  await fs.mkdir(folder,{mode:0o700});
  for (const [name,bytes] of view.files) {
    const dest=path.join(folder,name);
    await fs.mkdir(path.dirname(dest),{recursive:true,mode:0o700});
    await fs.writeFile(dest,bytes,{flag:'wx',mode:0o600});
  }
  check((await inspect(folder)).digest===view.digest,'The staged copy failed verification.');
}
