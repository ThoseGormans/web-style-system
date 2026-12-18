/** Advisory checks only. Do not execute project tools, import report libraries or install dependencies. */
import fs from 'node:fs/promises';
import path from 'node:path';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {info,inside} from './install-package.mjs';

const run=promisify(execFile);
const helpers={reportlab:'reportlab',PIL:'Pillow',pypdf:'pypdf',pypdfium2:'pypdfium2'};
const probe=`
import importlib.machinery, json, site, sys
locations = site.getsitepackages()
found = [name for name in ${JSON.stringify(Object.keys(helpers))}
         if importlib.machinery.PathFinder.find_spec(name, locations) is not None]
print(json.dumps([list(sys.version_info[:3]), found]))
`;

function trustedFolder(file) {
  const folder=path.dirname(file);
  const node=path.dirname(process.execPath);
  if (path.relative(node,folder)==='') return true;
  if (path.basename(path.dirname(node))==='node' && path.relative(path.resolve(node,'../../python/bin'),folder)==='') return true;
  if (process.platform==='win32')
    return /^[a-z]:\/(?:Program Files\/|Users\/[^/]+\/AppData\/Local\/Programs\/Python\/)?Python3\d+$/i.test(folder.replaceAll('\\','/'));
  return ['/bin','/usr/bin','/usr/local/bin','/opt/homebrew/bin'].includes(folder) ||
    /^\/(?:Library|System\/Library)\/Frameworks\/Python\.framework\/Versions\/3\.\d+\/bin$/.test(folder) ||
    /^\/(?:opt\/homebrew|usr\/local)\/Cellar\/python@3\.\d+\/[\w.]+\/.*bin$/.test(folder);
}

async function externalPython(root,command) {
  const name=process.platform==='win32'?command+'.exe':command;
  if (process.platform==='win32') {
    for (const ext of ['.exe','.com','.bat','.cmd']) {
      if (await info(path.join(root,command+ext))) return null;
    }
  }
  for (const entry of (process.env.PATH || '').split(path.delimiter)) {
    if (process.platform==='win32' && /^[\\/]{2}/.test(entry)) return null;
    const file=path.resolve(entry,name);
    if (!await info(file)) continue;
    // Never skip a shadowing executable and then suggest running its command name.
    if (!path.isAbsolute(entry) || inside(root,file) || !trustedFolder(file)) return null;
    const target=await fs.realpath(file);
    if (inside(root,target) || !trustedFolder(target) || !/^python(?:3(?:\.\d+)?)?(?:\.exe)?$/i.test(path.basename(target)) ||
        !(await fs.stat(target)).isFile()) return null;
    return target;
  }
  return null;
}

export async function capabilities(root) {
  let python=null, launcher=null, found=[];
  for (const command of ['python','python3']) {
    try {
      const file=await externalPython(root,command);
      if (!file) continue;
      const {stdout}=await run(file,['-I','-S','-B','-c',probe],{
        cwd:path.dirname(file),env:process.platform==='win32'?{SystemRoot:process.env.SystemRoot}:{},
        timeout:2500,maxBuffer:4096,windowsHide:true
      });
      const [version,modules]=JSON.parse(stdout);
      if (!Array.isArray(version) || version.length!==3 || !version.every(Number.isInteger) || !Array.isArray(modules)) continue;
      python=version.join('.');
      if (version[0]===3 && version[1]>=11) {
        launcher=command;
        found=modules;
        break;
      }
    } catch { /* An unavailable helper must not block a Node-only installation. */ }
  }
  const selected=present=>Object.keys(helpers).filter(k=>found.includes(k)===present).map(k=>helpers[k]);
  const reportHelpers=selected(true), missingReportHelpers=selected(false);
  const gaps=[];
  if (!launcher) gaps.push('Check for a trusted Python 3.11 or later installation before project discovery and PDF reports.');
  else if (missingReportHelpers.length) gaps.push('For PDF reports, check '+missingReportHelpers.join(', ')+'.');
  return {node:process.versions.node,python,pythonReady:!!launcher,launcher,reportHelpers,missingReportHelpers,gaps};
}
