#!/usr/bin/env node
/** Project-scoped installation from a reviewed local checkout. No network calls or application edits. */
import fs from 'node:fs/promises';
import {existsSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseArgs} from 'node:util';
import {check,declaresPackage,directory,info,inside,inspect,read,sha,stage} from './install-package.mjs';
import {capabilities} from './install-runtime.mjs';

const name='web-style-system';
const source=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const hosts={codex:'.agents',claude:'.claude'};
const relative=(root,file)=>path.relative(root,file).split(path.sep).join('/');
const hash=value=>typeof value==='string' && /^[a-f0-9]{64}$/.test(value);
const transaction=value=>typeof value==='string' && /^[a-f0-9-]{36}$/.test(value);
const help='Run node <checkout>/skills/web-style-system/scripts/install.mjs from the application folder.\n'+
  'Options: [--project ROOT] [--host codex|claude|portable] [--dest PATH] [--dry-run] [--json]\n'+
  'Use --upgrade for a reviewed update, --rollback to restore the previous copy, or --recover after interruption.\n'+
  'This command leaves project instructions, saved approvals and automatic checks unchanged.';

function options(args) {
  const fields={};
  for (const key of ['project','dest','host','dry-run','upgrade','rollback','recover','json','help'])
    fields[key]={type:['project','dest','host'].includes(key)?'string':'boolean'};
  const {values,tokens}=parseArgs({args,options:fields,tokens:true});
  check(new Set(tokens.map(t=>t.name)).size===tokens.length,'Specify each option once.');
  check(['upgrade','rollback','recover'].filter(k=>values[k]).length<=1,'Choose one installation operation.');
  for (const k of ['host','project','dest'])
    if (k in values) check(values[k].trim() && !values[k].startsWith('--'),'Supply a valid option value.');
  if (values.host) check(['codex','claude','portable'].includes(values.host),'Choose --host codex, claude or portable.');
  return values;
}

async function uniqueCopy(root,dest) {
  const parent=path.dirname(dest);
  if (!await directory(root,parent)) return;
  for (const entry of await fs.readdir(parent,{withFileTypes:true})) {
    const sibling=path.join(parent,entry.name);
    if (!path.relative(sibling,dest)) continue;
    if (entry.isSymbolicLink() && entry.name.toLowerCase().startsWith(name))
      throw Error('Review the linked installation in this assistant folder.');
    if (!entry.isDirectory()) continue;
    const header=path.join(sibling,'SKILL.md');
    const file=await info(header);
    if (!file?.isFile() || file.nlink!==1 || file.size>1024*1024) continue;
    check(!declaresPackage(await read(header)),
      'Multiple copies in this assistant folder. Review them before installing.');
  }
}

async function location(opts) {
  const selected=path.resolve(opts.project || '.');
  check((await fs.lstat(selected)).isDirectory(),'Select the actual project root without links.');
  const root=await fs.realpath(selected);
  const targets=Object.fromEntries(Object.entries(hosts).map(([host,base])=>[host,path.join(root,base,'skills',name)]));
  let host=opts.host;
  if (!host) {
    const present=[];
    for (const [h,target] of Object.entries(targets))
      if (await directory(root,target)) present.push(h);
    check(present.length<=1,'Multiple project copies found. Select --host codex or --host claude.');
    const active=[process.env.CODEX_THREAD_ID && 'codex',process.env.CLAUDECODE==='1' && 'claude'].filter(Boolean);
    const markers=[(await info(path.join(root,'AGENTS.md')) || await info(path.join(root,'.codex')) ||
                    await info(path.join(root,'.agents'))) && 'codex',
                   (await info(path.join(root,'CLAUDE.md')) || await info(path.join(root,'.claude'))) && 'claude'].filter(Boolean);
    const choices=active.length?active:present.length?present:markers;
    check(choices.length===1 && (!present.length || choices[0]===present[0]),
      'Choose your assistant once with --host codex or --host claude. Portable installs also require --dest.');
    host=choices[0];
  }
  const dest=opts.dest?path.resolve(root,opts.dest):targets[host];
  check(dest && inside(root,dest) && path.basename(dest)===name && path.basename(path.dirname(dest))==='skills' &&
    relative(root,dest).split('/').every(part=>!['.git','.local','node_modules'].includes(part.toLowerCase())),
    'Choose a project destination ending in skills/web-style-system.');
  check(host==='portable'?!Object.values(targets).some(target=>!path.relative(target,dest)):dest===targets[host],
    'The assistant and project destination must agree.');
  check(dest!==source && !inside(source,dest) && !inside(dest,source),'Install from a separate reviewed checkout.');
  const destination=relative(root,dest);
  const key=sha(JSON.stringify([host,destination]));
  const storage=path.join(root,'.local',name,'installations');
  const home=path.join(storage,key);
  await directory(root,dest);
  await uniqueCopy(root,dest);
  await directory(root,home);
  return {root,host,dest,destination,key,storage,home,current:path.join(home,'current.json'),
    pending:path.join(home,'pending.json'),guard:path.join(storage,'.gitignore')};
}

function encoded(ctx,payload) {
  const body=JSON.stringify({schema:1,key:ctx.key,payload});
  return JSON.stringify({body,sha256:sha(body)})+'\n';
}

async function receipt(ctx,file) {
  if (!await info(file)) return null;
  const value=JSON.parse(await read(file));
  check(typeof value.body==='string' && value.sha256===sha(value.body),'The installation record changed. Check the backup.');
  const body=JSON.parse(value.body);
  check(body.key===ctx.key && body.schema===1 && body.payload,'Incorrect project installation record.');
  return body.payload;
}

function validate(record) {
  if (record!==null) check(hash(record.digest) && (record.previous===null ||
    (hash(record.previous?.digest) && transaction(record.previous.id))),'Invalid installation record.');
  return record;
}

const backup=(ctx,id)=>path.join(ctx.home,'backup-'+id);
const current=async ctx=>validate(await receipt(ctx,ctx.current));
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const installed=async ctx=>await directory(ctx.root,ctx.dest)?await inspect(ctx.dest):null;
const diskHash=async ctx=>(await installed(ctx))?.digest ?? null;
const write=(file,text)=>fs.writeFile(file,text,{flag:'wx',mode:0o600});

async function protectStorage(ctx) {
  await directory(ctx.root,ctx.home,true);
  try { await write(ctx.guard,'*\n'); }
  catch (error) { if (error.code!=='EEXIST') throw error; }
  check((await read(ctx.guard)).toString().trim()==='*','Protect the private installation directory first.');
}

function result(ctx,action,record,dryRun=false) {
  const script=ctx.destination+'/scripts/project_discovery.py';
  return {action,host:ctx.host,destination:ctx.destination,dryRun,verified:!dryRun && !!record,
    digest:record?.digest ?? null,backup:record?.previous?relative(ctx.root,backup(ctx,record.previous.id)):null,
    automaticChecks:'unconfirmed',runtime:ctx.runtime,
    discovery:!dryRun && record && ctx.runtime.pythonReady && existsSync(path.join(ctx.root,script))?
      [ctx.runtime.launcher,'-B',script,'--project','.']:null,
    nextAction:dryRun?'Preview only. No files changed.':
      !record?'No active copy. Run setup again from a reviewed checkout.':
      'Reopen the selected assistant in this project. Say “Start Web Style System”. Confirm automatic checks with a fresh authorized edit.'};
}

function running(pid) {
  check(Number.isInteger(pid) && pid>0,'Invalid installer lock.');
  try { process.kill(pid,0); return true; }
  catch (error) { if (error.code==='ESRCH') return false; throw error; }
}

// The pending record doubles as an exclusive writer lock. Never replace an unexpected active tree.
async function restore(ctx,job) {
  await directory(ctx.root,ctx.home);
  const record=await current(ctx);
  const live=await diskHash(ctx);
  if (equal(record,job.after) && live===record.digest) {
    await fs.unlink(ctx.pending);
    return result(ctx,'current',record);
  }
  check(equal(record,job.before),'The saved installation changed. Preserve both copies for review.');
  const archived=backup(ctx,job.id);
  const haveBackup=await directory(ctx.root,archived);
  if (haveBackup) {
    check(job.original && (await inspect(archived)).digest===job.original,'The backup needs review.');
  }
  if (live!==job.original || haveBackup) {
    check(haveBackup===!!job.original && (!live || live===job.after.digest),
      'The application copy changed during installation. Preserve both copies for review.');
    if (live) await fs.rename(ctx.dest,path.join(ctx.home,'unpublished-'+job.id));
    if (haveBackup) await fs.rename(archived,ctx.dest);
  }
  check(await diskHash(ctx)===job.original,'Recovery needs a manual review.');
  await fs.unlink(ctx.pending);
  return result(ctx,'recovered',job.original?job.before || {digest:job.original}:null);
}

async function recover(ctx,dryRun) {
  const job=await receipt(ctx,ctx.pending);
  check(transaction(job?.id) && !running(job.pid),'No interrupted setup found. Do not interrupt a running installation.');
  validate(job.before);
  const after=validate(job.after);
  check(after && (job.original===null || hash(job.original)) &&
        (!job.before || job.original===job.before.digest) &&
        (!job.original || after.previous?.id===job.id && after.previous.digest===job.original ||
          !job.before && !after.previous && after.digest===job.original),
        'Invalid recovery plan. Preserve the original files.');
  if (dryRun) return result(ctx,'recover',job.before,true);
  const lock=path.join(ctx.home,'recovering');
  await write(lock,String(process.pid));
  try {
    check(equal(await receipt(ctx,ctx.pending),job),'Recovery status changed. Check the current installation.');
    return await restore(ctx,job);
  } finally { await fs.unlink(lock); }
}

async function publish(ctx,job,candidate,action) {
  await protectStorage(ctx);
  await write(ctx.pending,encoded(ctx,job));
  try {
    const folder=path.join(ctx.home,'stage-'+job.id);
    const retired=backup(ctx,job.id);
    const next=path.join(ctx.home,'next-'+job.id);
    if (action!=='current') await stage(folder,candidate);
    await write(next,encoded(ctx,job.after));
    await directory(ctx.root,path.dirname(ctx.dest),true);
    await uniqueCopy(ctx.root,ctx.dest);
    await directory(ctx.root,ctx.home);
    check(equal(await current(ctx),job.before) && await diskHash(ctx)===job.original,
      'The original installation changed while staging.');
    if (action!=='current') {
      if (job.original) {
        await fs.rename(ctx.dest,retired);
        check((await inspect(retired)).digest===job.original,'The backup failed its identity check.');
      }
      check(!await info(ctx.dest),'Another installation appeared. Preserve both copies.');
      await fs.rename(folder,ctx.dest);
    }
    check(await diskHash(ctx)===job.after.digest,'The active installation failed its identity check.');
    check(equal(await current(ctx),job.before) && equal(await receipt(ctx,next),job.after),
      'Installation records changed during verification.');
    await fs.rename(next,ctx.current);
    await fs.unlink(ctx.pending);
    return result(ctx,action,job.after);
  } catch (error) {
    try { await restore(ctx,job); }
    catch { throw Error('Installation interrupted. Keep the backup and run --recover before continuing.'); }
    throw error;
  }
}

export async function manageInstallation(args) {
  const opts=options(args);
  check(Number(process.versions.node.split('.')[0])>=22,'Use Node.js 22 or later.');
  const ctx=await location(opts);
  ctx.runtime=await capabilities(ctx.root);
  const dryRun=Boolean(opts['dry-run']);
  if (opts.recover) return recover(ctx,dryRun);
  check(!await info(ctx.pending),'An installation is active or interrupted. Use --recover only after it stops.');
  const record=await current(ctx);
  const original=await installed(ctx);
  const digest=original?.digest ?? null;
  check(!record || record.digest===digest,'Local edits or missing installed files need a separate review.');
  check(!(opts.upgrade || opts.rollback) || original,'No project copy found. Run setup first.');
  let candidate;
  if (opts.rollback) {
    const previous=record?.previous;
    check(previous,'No verified backup exists for this project.');
    const folder=backup(ctx,previous.id);
    await directory(ctx.root,folder);
    candidate=await inspect(folder);
    check(candidate.digest===previous.digest,'The previous backup changed. Leave the active copy in place.');
  } else {
    candidate=await inspect(source,true);
  }
  const same=candidate.digest===digest;
  if (same && record) return result(ctx,'current',record,dryRun);
  if (original && !same) {
    check(record || original.legacy,'Unrecognized or locally edited package. Use a separate folder for review.');
    check(opts.upgrade || opts.rollback,'A different version is installed. Choose --upgrade to back up and update.');
  }
  const id=randomUUID();
  const action=same?'current':opts.rollback?'rolled back':original?'upgraded':'installed';
  const after={digest:candidate.digest,previous:original && !same?{id,digest}:null};
  if (dryRun) return result(ctx,action,after,true);
  return publish(ctx,{id,pid:process.pid,before:record,original:digest,after},candidate,action);
}

if (process.argv[1] && path.resolve(process.argv[1])===fileURLToPath(import.meta.url)) {
  const args=process.argv.slice(2);
  if (args.includes('--help')) console.log(help);
  else try {
    const result=await manageInstallation(args);
    if (args.includes('--json')) console.log(JSON.stringify(result));
    else {
      console.log(result.dryRun?'Preview only. No files changed.':('Web Style System '+result.action+'.'));
      console.log(result.destination);
      for (const gap of result.runtime.gaps) console.log(gap);
      if (result.backup && !result.dryRun) console.log('Previous copy saved in '+result.backup);
      if (!result.dryRun) console.log(result.nextAction);
    }
  } catch (error) {
    console.error(error instanceof SyntaxError?'Review the unreadable installation record.':
      error.code?'Check the project paths, permissions and installation state.':error.message);
    process.exitCode=1;
  }
}
