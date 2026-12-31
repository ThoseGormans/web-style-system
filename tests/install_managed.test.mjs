import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {read} from '../skills/web-style-system/scripts/install-package.mjs';

const run=promisify(execFile);
const source=fileURLToPath(new URL('../skills/web-style-system/',import.meta.url));
const cli='scripts/install.mjs';
const name='web-style-system';
const version1='---\nname: web-style-system\n---\nOriginal standard\n';
const version2=version1.replace('Original','Updated');

async function project(t) {
  const root=await fs.realpath(await fs.mkdtemp(path.join(os.tmpdir(),'wss-lifecycle-')));
  t.after(()=>fs.rm(root,{recursive:true,force:true}));
  const app=path.join(root,'application'), bundle=path.join(root,'checkout','skills',name);
  const target=path.join(app,'.agents','skills',name);
  const report=path.join(app,'.local','web-style-system');
  const write=async(file,body)=>{
    await fs.mkdir(path.dirname(file),{recursive:true});
    await fs.writeFile(file,body);
  };
  const protectedFiles=['AGENTS.md','CLAUDE.md','.local/web-style-system/v2/config.json','.local/approvals.json',
    '.local/web-style-system/v2/phase4.json','.local/web-style-system/v2/dashboard.html',
    '.codex/hooks.json','.claude/settings.local.json','site/style.css'];
  for(const file of protectedFiles){
    const body=file.endsWith('.md')?'Existing rules\n<!-- web-style-system:verify-after-edits:off -->\n':'untouched '+file;
    await write(path.join(app,file),body);
  }
  const original=async()=>Promise.all(protectedFiles.map(file=>fs.readFile(path.join(app,file),'utf8')));
  const before=await original();
  const preserved=async()=>assert.deepEqual(await original(),before);
  await fs.cp(source,bundle,{recursive:true,filter:p=>path.basename(p)!=='__pycache__'});
  await write(path.join(bundle,'SKILL.md'),version1);
  const env={...process.env,HOME:root,USERPROFILE:root};
  for(const field of ['CODEX_THREAD_ID','CLAUDECODE','CODEX_HOME','CLAUDE_CONFIG_DIR'])delete env[field];
  const invoke=async(...args)=>{
    const {stdout}=await run(process.execPath,[path.join(bundle,cli),'--json',...args],{cwd:app,env});
    return JSON.parse(stdout);
  };
  const codex=(...args)=>invoke('--host','codex',...args);
  const update=async()=>write(path.join(bundle,'SKILL.md'),version2);
  const installed=()=>fs.readFile(path.join(target,'SKILL.md'),'utf8');
  return {app,bundle,root,target,report,write,env,invoke,codex,update,installed,preserved};
}

async function failUpgrade(f,fault) {
  const loader=path.join(f.root,'simulate-interruption.mjs');
  await f.write(loader,`import fs from 'node:fs/promises';
    import path from 'node:path';
    const {rename,open}=fs;
    fs.rename=async (from,to)=>{
      await rename(from,to);
      ${fault}
    };`);
  return run(process.execPath,['--import',pathToFileURL(loader).href,path.join(f.bundle,cli),'--host','codex','--upgrade'],
    {cwd:f.app,env:f.env});
}

test('package reads reject a name replaced while its handle is open',async t=>{
  const root=await fs.mkdtemp(path.join(os.tmpdir(),'wss-package-'));
  t.after(()=>fs.rm(root,{recursive:true,force:true}));
  const file=path.join(root,'SKILL.md'), alias=path.join(root,'other.md');
  await fs.writeFile(file,version1);
  assert.equal((await read(file)).toString(),version1);
  const open=fs.open;
  t.mock.method(fs,'open',async (...args)=>{
    const handle=await open(...args);
    const readFile=handle.readFile.bind(handle);
    t.mock.method(handle,'readFile',async ()=>{
      const bytes=await readFile();
      await fs.rename(file,alias);
      await fs.writeFile(file,version2);
      return bytes;
    });
    return handle;
  });
  await assert.rejects(read(file),/changed during inspection/);
  assert.equal(await fs.readFile(file,'utf8'),version2);
  assert.equal(await fs.readFile(alias,'utf8'),version1);
});

test('dry run and clean one-command startup leave approvals, opt-outs and hooks alone',async t=>{
  const f=await project(t);
  delete f.env.CLAUDECODE;
  f.env.CODEX_THREAD_ID='local';
  const dry=await f.invoke('--dry-run');
  assert.equal(dry.dryRun,true);
  await assert.rejects(fs.stat(path.join(f.app,'.agents')),{code:'ENOENT'});
  await assert.rejects(fs.stat(path.join(f.report,'installations')),{code:'ENOENT'});
  const first=await f.invoke();
  assert.equal(first.action,'installed');
  assert.equal(first.host,'codex');
  assert.equal(first.verified,true);
  assert.equal(first.automaticChecks,'unconfirmed');
  assert.equal(await f.installed(),version1);
  assert.equal(first.runtime.node,process.versions.node);
  if (first.runtime.pythonReady) {
    assert.match(first.discovery.join(' '),/project_discovery\.py --project/);
    assert.match(first.runtime.python,/^3\.\d+\.\d+$/);
    assert.deepEqual([...first.runtime.reportHelpers,...first.runtime.missingReportHelpers].sort(),
      ['Pillow','pypdf','pypdfium2','reportlab']);
  } else assert.equal(first.discovery,null);
  const inode=(await fs.stat(f.target)).ino;
  const again=await f.invoke();
  assert.equal(again.action,'current');
  assert.equal(again.digest,first.digest);
  assert.equal((await fs.stat(f.target)).ino,inode);
  await f.preserved();
});

test('ambiguous hosts and conflicting installed versions require an explicit selection',async t=>{
  const f=await project(t);
  await assert.rejects(f.invoke(),/--host/);
  const claude=await f.invoke('--host','claude');
  assert.equal(claude.host,'claude');
  assert.equal(await fs.readFile(path.join(f.app,'.claude','skills',name,'SKILL.md'),'utf8'),version1);
  await f.codex();
  await assert.rejects(f.invoke(),/--host/);
  assert.equal((await f.codex()).action,'current');
  await f.preserved();
});

test('a portable destination stays inside this project and avoids untrusted path aliases',async t=>{
  const f=await project(t);
  const portable=(dest)=>f.invoke('--host','portable','--dest',dest);
  await assert.rejects(portable('../other/skills/'+name),/project/);
  await assert.rejects(portable('site/other'),/web-style-system/);
  await assert.rejects(portable('.git/skills/'+name),/project/);
  await assert.rejects(portable('.local/skills/'+name),/project/);
  const ready=await portable('assistant/skills/'+name);
  assert.equal(ready.host,'portable');
  assert.equal(await fs.readFile(path.join(f.app,ready.destination,'SKILL.md'),'utf8'),version1);
  await f.preserved();
});

test('upgrade is explicit, repeatable and reversible while previous decisions stay identical',async t=>{
  const f=await project(t);
  const first=await f.codex();
  await f.update();
  await assert.rejects(f.codex(),/--upgrade/);
  const preview=await f.codex('--upgrade','--dry-run');
  assert.equal(preview.dryRun,true);
  assert.equal(await f.installed(),version1);
  const second=await f.codex('--upgrade');
  assert.equal(second.action,'upgraded');
  assert.notEqual(second.digest,first.digest);
  assert.equal(await f.installed(),version2);
  assert.ok(second.backup.startsWith('.local/web-style-system/installations/'));
  assert.equal((await f.codex('--upgrade')).action,'current');
  assert.equal(await fs.readFile(path.join(f.app,second.backup,'SKILL.md'),'utf8'),version1);
  const restored=await f.codex('--rollback');
  assert.equal(restored.action,'rolled back');
  assert.equal(restored.digest,first.digest);
  assert.equal(await f.installed(),version1);
  await f.preserved();
});

test('unknown, added and locally changed files block updates and rollback',async t=>{
  const f=await project(t);
  await f.write(path.join(f.target,'SKILL.md'),'unrecognized');
  await assert.rejects(f.codex('--upgrade'));
  assert.equal(await f.installed(),'unrecognized');
  await fs.rm(f.target,{recursive:true});
  await f.codex();
  await f.update();
  const local=path.join(f.target,'references','local.md');
  await f.write(local,'custom');
  await assert.rejects(f.codex('--upgrade'));
  assert.equal(await fs.readFile(local,'utf8'),'custom');
  await fs.unlink(local);
  await f.write(path.join(f.target,'SKILL.md'),'local');
  await assert.rejects(f.codex('--upgrade'));
  assert.equal(await f.installed(),'local');
  await f.write(path.join(f.target,'SKILL.md'),version1);
  const second=await f.codex('--upgrade');
  await f.write(path.join(f.app,second.backup,'SKILL.md'),'altered backup');
  await assert.rejects(f.codex('--rollback'));
  assert.equal(await f.installed(),version2);
  await f.preserved();
});

test('reject malformed options and linked paths before installation',async t=>{
  const f=await project(t);
  for(const args of [['--upgrade','--rollback'],['--host','unknown'],['--host','codex','--host','claude'],
    ['--dest','--dry-run'],['--force'],['--rollback'],['--upgrade']])await assert.rejects(f.invoke(...args));
  await assert.rejects(fs.stat(f.target),{code:'ENOENT'});
  const outside=path.join(f.root,'outside');
  await fs.mkdir(outside);
  await fs.symlink(outside,path.join(f.app,'.agents'),process.platform==='win32'?'junction':'dir');
  await assert.rejects(f.codex());
  assert.deepEqual(await fs.readdir(outside),[]);
  await fs.unlink(path.join(f.app,'.agents'));
  await fs.link(path.join(f.bundle,'SKILL.md'),path.join(f.bundle,'references','duplicate.md'));
  await assert.rejects(f.codex());
  await assert.rejects(fs.stat(f.target),{code:'ENOENT'});
  await f.preserved();
});

test('a failed post-install identity check restores the previous verified installation',async t=>{
  const f=await project(t);
  await f.codex();
  await f.update();
  await assert.rejects(failUpgrade(f,`
    if (path.basename(from).startsWith('stage-')) {
      fs.open=async (...args)=>{
        if(path.basename(args[0])==='SKILL.md'){
          fs.open=open;
          throw Error('Synthetic verification fault');
        }
        return open(...args);
      };
    }`),/Synthetic verification fault/);
  assert.equal(await f.installed(),version1);
  assert.equal((await f.codex('--upgrade')).action,'upgraded');
  await f.preserved();
});

test('recovery after an interrupted swap verifies the backup before restoring it',async t=>{
  const f=await project(t);
  const first=await f.codex();
  await f.update();
  await assert.rejects(failUpgrade(f,`
    if (path.basename(to).startsWith('backup-')) process.exit(77);`),{code:77});
  await assert.rejects(fs.stat(f.target),{code:'ENOENT'});
  await assert.rejects(f.codex('--upgrade'),/--recover/);
  assert.equal((await f.codex('--recover','--dry-run')).action,'recover');
  await assert.rejects(fs.stat(f.target),{code:'ENOENT'});
  const recovered=await f.codex('--recover');
  assert.equal(recovered.action,'recovered');
  assert.equal(recovered.digest,first.digest);
  assert.equal(await f.installed(),version1);
  assert.equal((await f.codex('--upgrade')).action,'upgraded');
  await f.preserved();
});

test('a second active copy in one host stops setup before it can hide the old version', async t=>{
  const f=await project(t);
  await f.write(path.join(f.target+'-older','SKILL.md'),version1);
  await assert.rejects(f.codex(),/multiple/i);
  await assert.rejects(fs.stat(f.target),{code:'ENOENT'});
  await f.preserved();
});

test('a byte-identical copy from the earlier installer can receive a future update',async t=>{
  const f=await project(t);
  await fs.cp(f.bundle,f.target,{recursive:true});
  const inode=(await fs.stat(f.target)).ino;
  assert.equal((await f.codex()).action,'current');
  assert.equal((await fs.stat(f.target)).ino,inode);
  await f.update();
  assert.equal((await f.codex('--upgrade')).action,'upgraded');
  assert.equal(await f.installed(),version2);
  await f.preserved();
});

test('Node-only installation reports missing tools and never invokes a project Python program',async t=>{
  const f=await project(t);
  const sentinel=path.join(f.app,'unexpected');
  for(const command of ['python','python3']){
    const exe=path.join(f.app,command);
    await f.write(exe,'#!/bin/sh\n: > "'+sentinel+'"\n');
    await fs.chmod(exe,0o700);
  }
  f.env.PATH=f.app;
  const installed=await f.codex();
  assert.equal(installed.action,'installed');
  assert.equal(installed.runtime.pythonReady,false);
  assert.deepEqual(installed.runtime.missingReportHelpers.sort(),['Pillow','pypdf','pypdfium2','reportlab']);
  assert.match(installed.runtime.gaps.join(' '),/Python 3.11/);
  assert.equal(installed.discovery,null);
  await assert.rejects(fs.stat(sentinel),{code:'ENOENT'});
  await f.preserved();
});

test('runtime discovery skips project startup code and project-local report helpers',async t=>{
  const f=await project(t);
  const clean=await f.codex('--dry-run');
  const sentinel=path.join(f.app,'unexpected');
  for (const file of ['sitecustomize.py','reportlab.py','PIL.py','pypdf.py','pypdfium2.py'])
    await f.write(path.join(f.app,file),'open('+JSON.stringify(sentinel)+',"w").close()\n');
  f.env.PYTHONPATH=f.app;
  f.env.PYTHONSTARTUP=path.join(f.app,'sitecustomize.py');
  const check=await f.codex('--dry-run');
  assert.deepEqual(check.runtime,clean.runtime);
  await assert.rejects(fs.stat(sentinel),{code:'ENOENT'});
  await assert.rejects(fs.stat(f.target),{code:'ENOENT'});
});

test('a missing verifier dependency cannot displace a working copy',async t=>{
  const f=await project(t);
  await f.codex();
  await f.update();
  await fs.unlink(path.join(f.bundle,'scripts','verify_state.py'));
  await assert.rejects(f.codex('--upgrade'),/incomplete/);
  assert.equal(await f.installed(),version1);
  await f.preserved();
});

test('concurrent setup cannot replace an active installation or a damaged local record',async t=>{
  const f=await project(t);
  const answers=await Promise.allSettled([f.codex(),f.codex()]);
  assert.equal(answers.filter(a=>a.value?.action==='installed').length,1);
  assert.equal((await f.codex()).action,'current');
  const storage=path.join(f.report,'installations');
  const homes=(await fs.readdir(storage)).filter(dir=>dir!=='.gitignore');
  assert.equal(homes.length,1);
  const receipt=path.join(storage,homes[0],'current.json');
  const broken='{"body":"private local data"}';
  await f.write(receipt,broken);
  await f.update();
  await assert.rejects(f.codex('--upgrade'),error=>/record changed/.test(error.stderr) && !error.stderr.includes('private local data'));
  assert.equal(await fs.readFile(receipt,'utf8'),broken);
  assert.equal(await f.installed(),version1);
  await f.preserved();
});

test('a partial V11.3 checkout cannot replace working owner or protection tools',async t=>{
  const f=await project(t);
  await f.codex();
  await f.update();
  for(const part of ['owner_flow.py','verify_protection.py','correction_engine.py','verify_capture.py',
                     'object_inventory.py','object_capture.py','object_review.py','object_audit.py','object_view.py']){
    const file=path.join(f.bundle,'scripts',part), original=await fs.readFile(file);
    await fs.unlink(file);
    await assert.rejects(f.codex('--upgrade'),/incomplete/);
    assert.equal(await f.installed(),version1);
    await fs.writeFile(file,original);
  }
  await f.preserved();
});

test('one unrecorded changed file cannot qualify a copied package for upgrade',async t=>{
  const f=await project(t);
  await fs.cp(f.bundle,f.target,{recursive:true});
  const file=path.join(f.target,'scripts','object_review.py');
  await fs.appendFile(file,'\n# Local adjustment\n');
  const before=await fs.readFile(file,'utf8');
  await f.update();
  await assert.rejects(f.codex('--upgrade'),/Unrecognized or locally edited/);
  assert.equal(await fs.readFile(file,'utf8'),before);
  await f.preserved();
});
