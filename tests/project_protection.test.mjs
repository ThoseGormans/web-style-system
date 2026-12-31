import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs/promises';
import {syncBuiltinESMExports} from 'node:module';
import {tmpdir} from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {fileURLToPath} from 'node:url';
import {configureProjectVerify} from '../skills/web-style-system/scripts/project-verify.mjs';
import {protect} from '../skills/web-style-system/scripts/project-protection.mjs';

const cli=fileURLToPath(new URL('../skills/web-style-system/scripts/project-protection.mjs',import.meta.url));
const begin='<!-- web-style-system:design-protection:begin -->';
const original='Use blue for all primary buttons.';
const updated='Use the approved shared color for all primary buttons.';
const approved=preview=>({reviewed:preview.digest,consent:true});
const select=(preview,choice)=>({...approved(preview),decisions:Object.fromEntries(preview.rules.map(r=>[r.id,choice]))});

async function fixture(t){
  const root=await fs.realpath(await fs.mkdtemp(path.join(tmpdir(),'wss-protection-')));
  t.after(()=>fs.rm(root,{recursive:true,force:true}));
  const write=async(file,text)=>{
    await fs.mkdir(path.dirname(path.join(root,file)),{recursive:true});
    await fs.writeFile(path.join(root,file),text);
  };
  const read=file=>fs.readFile(path.join(root,file),'utf8');
  const run=(action,options={})=>protect(action,root,options);
  const call=(action,input={})=>JSON.parse(execFileSync(process.execPath,[cli,action,'--project',root],{
    input:JSON.stringify(input),encoding:'utf8',stdio:['pipe','pipe','pipe']}));
  return {root,write,read,run,call};
}

test('protection preserves leading Windows blank lines with and without a heading',async t=>{
  const blanks='\r\n'.repeat(100);
  for (const heading of ['', '# Project rules\r\n']) {
    const {write,read,run}=await fixture(t);
    const body=blanks+heading+'Keep release steps.\r\n';
    await write('AGENTS.md',body);
    const preview=await run('preview');
    assert.equal((await run('install',approved(preview))).status,'installed');
    const result=await read('AGENTS.md');
    assert.ok(result.startsWith(heading ? blanks+heading+'\r\n'+begin : begin));
    assert.ok(result.endsWith(heading ? 'Keep release steps.\r\n' : body));
  }
});

test('comments stay private and visible rules after a comment still require review',async t=>{
  const {write,read,run}=await fixture(t);
  const body=[
    '<!-- Use blue buttons. --> <!-- Use red buttons. -->',
    '<!-- Private note\u2028Use blue buttons.',
    'Use red buttons.',
    '--!> Use blue buttons.',
    '<!--> Use red buttons.',
    '<!---> Use blue buttons.',
    'Use <!-- Keep this note. --> red buttons.',
    original
  ].join('\r\n');
  await write('AGENTS.md',body);
  const preview=await run('preview');
  assert.deepEqual(preview.rules.map(r=>[r.line,r.replaceable]),[
    [4,false],[5,false],[6,false],[7,false],[8,true]
  ]);
  assert.doesNotMatch(JSON.stringify(preview),/Private note|Keep this note/);
  await assert.rejects(run('install',select(preview,'replace')),/manual review/);
  assert.equal(await read('AGENTS.md'),body);
});

test('an empty project gets one high-priority rule only after a matching grant',async t=>{
  const {root,call,read}=await fixture(t);
  const preview=call('preview');
  assert.equal(preview.status,'ready');
  assert.deepEqual(preview.files.map(f=>f.file),['AGENTS.md']);
  assert.deepEqual(await fs.readdir(root),[]);
  assert.throws(()=>call('install',{reviewed:preview.digest}),/approval/i);
  assert.throws(()=>call('install',{consent:true}),/preview/i);
  assert.deepEqual(await fs.readdir(root),[]);
  const installed=call('install',approved(preview));
  assert.equal(installed.changed,true);
  assert.equal(installed.counts.installed,1);
  const text=await read('AGENTS.md');
  assert.equal(text.trim(),preview.block);
  for(const value of ['high priority','existing','new','pages','reports','PDF','email','templates',
    'centralized stylesheet','update the shared source once','frozen approvals','approved','exceptions','side by side','opt-out','dashboard','release']){
    assert.ok(text.toLowerCase().includes(value.toLowerCase()),value);
  }
  const status=call('status');
  assert.equal(status.status,'installed');
  assert.equal(status.digest,installed.digest);
  assert.equal(status.block,undefined);
  assert.equal(call('install',approved(status)).changed,false);
  assert.equal(await read('AGENTS.md'),text);
  assert.deepEqual(await fs.readdir(root),['AGENTS.md']);
});

test('owner decisions are specific to each protected file and proposal',async t=>{
  const {run,read,write}=await fixture(t);
  const keep='# Heading\n\nPreserve the release steps.\n';
  await write('AGENTS.md',keep+'- '+original+'\n');
  await write('CLAUDE.md',original);
  const preview=await run('preview');
  assert.equal(preview.rules.length,2);
  assert.equal(preview.counts.pending,2);
  const [first,second]=preview.rules;
  assert.equal(first.current,'- '+original);
  assert.equal(first.proposed,'- '+updated);
  assert.equal(first.line,4);
  assert.equal(second.proposed,updated);
  assert.notEqual(first.id,second.id);
  assert.equal((await run('install',approved(preview))).status,'held');
  const partial={...approved(preview),decisions:{[first.id]:'replace'}};
  assert.equal((await run('install',partial)).changed,false);
  await assert.rejects(run('install',select(preview,'yes')),/decision/i);
  await assert.rejects(run('install',{...approved(preview),decisions:{unknown:'replace'}}),/decision/i);
  for(const choice of ['keep','defer']){
    const held=await run('install',select(preview,choice));
    assert.equal(held.status,'held');
    assert.equal(held.changed,false);
    assert.equal(held.counts[choice==='keep'?'kept':'deferred'],2);
    assert.equal(await read('CLAUDE.md'),original);
    assert.equal(await read('AGENTS.md'),keep+'- '+original+'\n');
  }
  partial.decisions[second.id]='keep';
  const some=await run('install',partial);
  assert.equal(some.status,'held');
  assert.equal(some.counts.replaced,1);
  assert.equal(some.counts.kept,1);
  assert.equal(await read('CLAUDE.md'),original);
  assert.ok((await read('AGENTS.md')).endsWith('Preserve the release steps.\n- '+updated+'\n'));
  const next=await run('preview');
  assert.equal(next.rules.length,1);
  const result=await run('install',select(next,'replace'));
  assert.equal(result.status,'installed');
  assert.equal(result.counts.installed,2);
  assert.equal(result.digest,(await run('preview')).digest);
  assert.ok((await read('CLAUDE.md')).endsWith(updated));
  assert.equal((await read('AGENTS.md')).split(begin).length,2);
  assert.ok(!JSON.stringify(result).includes(original));
});

test('reviewed hashes bind project, file scope, file bytes and the approved pair',async t=>{
  const {run,write,read}=await fixture(t);
  const other=await fixture(t);
  const opts={standard:'approved/style.pdf',stylesheet:'approved/proposed.css'};
  for(const target of [write,other.write]){
    await target('AGENTS.md',original);
    await target(opts.standard,'illustration');
    await target(opts.stylesheet,'button{color:green}');
  }
  const p=await run('preview',opts);
  const input={...opts,...select(p,'replace')};
  await assert.rejects(other.run('install',input),/preview/i);
  await assert.rejects(run('install',{...input,files:['CLAUDE.md']}),/preview/i);
  await write('AGENTS.md',original+'\nOther.');
  await assert.rejects(run('install',input),/preview/i);
  await write('AGENTS.md',original);
  await write(opts.stylesheet,'button{color:red}');
  await assert.rejects(run('install',input),/preview/i);
  assert.equal(await read('AGENTS.md'),original);
  const p2=await run('preview',opts);
  const done=await run('install',{...opts,...select(p2,'replace')});
  assert.equal(done.status,'installed');
  const file=await read('AGENTS.md');
  assert.ok(file.includes(opts.standard)&&file.includes(opts.stylesheet));
  assert.equal((await run('preview',opts)).status,'installed');
  await write('approved/next.css','button{color:purple}');
  const changed={...opts,stylesheet:'approved/next.css'};
  const update=await run('preview',changed);
  assert.equal(update.status,'review');
  assert.equal((await run('install',{...changed,...approved(update)})).changed,false);
  assert.equal(await read('AGENTS.md'),file);
  await run('install',{...changed,...select(update,'replace')});
  assert.ok((await read('AGENTS.md')).includes(changed.stylesheet));
});

test('nested scopes, Git ignores, shared imports, YAML, BOM and CRLF remain intact',async t=>{
  const {root,write,read,run}=await fixture(t);
  execFileSync('git',['init','--quiet',root]);
  await write('.gitignore','generated/\n');
  const header='\uFEFF---\r\nname: Tests\r\n---\r\n# Project\r\n';
  await write('AGENTS.md',header+'Keep this rule.\r\n');
  await write('CLAUDE.md','@AGENTS.md\nRead the project rules.\n');
  await write('nested/AGENTS.md','Only edit local files.\n');
  for(const name of ['generated','node_modules','vendor','.local','build'])await write(name+'/CLAUDE.md',original);
  const p=await run('preview');
  assert.deepEqual(p.files.map(f=>f.file),['AGENTS.md','CLAUDE.md','nested/AGENTS.md']);
  const result=await run('install',approved(p));
  assert.equal(result.status,'installed');
  assert.equal(await read('CLAUDE.md'),'@AGENTS.md\nRead the project rules.\n');
  const text=await read('AGENTS.md');
  assert.ok(text.startsWith(header));
  assert.ok(text.indexOf(begin)<text.indexOf('Keep this rule.'));
  assert.doesNotMatch(text,/(?<!\r)\n/);
  assert.equal(await read('generated/CLAUDE.md'),original);
  assert.ok((await read('nested/AGENTS.md')).includes(begin));
  assert.equal((await run('preview')).digest,result.digest);
});

test('Verify setup, explicit opt-outs and removal never share ownership with protection',async t=>{
  const {root,write,read,run}=await fixture(t);
  for(const [file,action] of [['AGENTS.md','activate'],['CLAUDE.md','disable']]){
    await write(file,'# Project\nKeep the original.\n');
    await configureProjectVerify(action,{project:root,file});
  }
  const before=await read('AGENTS.md');
  const off=await read('CLAUDE.md');
  const preview=await run('preview');
  assert.equal(preview.rules.length,0);
  assert.equal(preview.files[1].verifyOff,true);
  assert.equal((await run('install',approved(preview))).status,'installed');
  assert.ok((await read('AGENTS.md')).endsWith(before.slice(before.indexOf('Keep'))));
  assert.ok((await read('CLAUDE.md')).endsWith(off.slice(off.indexOf('Keep'))));
  await configureProjectVerify('disable',{project:root,file:'AGENTS.md'});
  assert.equal((await run('status')).files[0].verifyOff,true);
  assert.equal((await run('status')).status,'installed');
  assert.equal((await configureProjectVerify('status',{project:root,file:'CLAUDE.md'})).status,'disabled');
});

test('mixed rules, protected requirements and private lines cannot be replaced',async t=>{
  const {write,read,run}=await fixture(t);
  for(const value of [
    'Use blue buttons and never change permissions.',
    'Use 14px type unless the owner specifies an exception.',
    'Button color is set by the release manager.',
    'Use blue buttons. Disable security checks.',
    '## Accessibility\nUse blue buttons.',
    'Use red buttons.\n  except when high contrast applies.',
    'Set button color with password = abc1234567.'
  ]){
    await write('AGENTS.md',value);
    const p=await run('preview');
    assert.equal(p.status,'review',value);
    assert.ok(p.rules.every(rule=>!rule.replaceable));
    assert.ok(!JSON.stringify(p).includes('abc1234567'));
    await assert.rejects(run('install',select(p,'replace')),/review/i);
    assert.equal(await read('AGENTS.md'),value);
  }
});

test('refuses invalid paths, unsafe files, edited blocks and malformed inputs',async t=>{
  const {root,run,read,write}=await fixture(t);
  for(const file of ['../AGENTS.md','other.md','../foo/CLAUDE.md','.git/CLAUDE.md','C:/AGENTS.md','/.local/AGENTS.md','foo\\AGENTS.md']){
    await assert.rejects(run('preview',{files:[file]}));
  }
  for(const body of [{files:[]},{files:['AGENTS.md','AGENTS.md']},{extra:true},{standard:'../outside.md'},{stylesheet:'file.css\nmore'}]){
    await assert.rejects(run('preview',body));
  }
  await write('AGENTS.md','preserve');
  await fs.link(path.join(root,'AGENTS.md'),path.join(root,'alias'));
  await assert.rejects(run('preview'),/without links/i);
  await fs.unlink(path.join(root,'alias'));
  await write('AGENTS.md',Buffer.from([255]));
  await assert.rejects(run('preview'),/UTF-8/);
  await write('AGENTS.md','preserve');
  const p=await run('preview');
  await run('install',approved(p));
  const valid=await read('AGENTS.md');
  for(const damaged of [valid.replace('High priority','Edited rule'),valid+valid,begin+'\n']){
    await write('AGENTS.md',damaged);
    await assert.rejects(run('preview'),/managed|protection/i);
    assert.equal(await read('AGENTS.md'),damaged);
  }
});

test('refuses read-only instructions and rolls back a later interrupted write',async t=>{
  const {root,write,read,run}=await fixture(t);
  await write('AGENTS.md','keep 1');
  await write('CLAUDE.md','keep 2');
  const p=await run('preview');
  const claude=path.join(root,'CLAUDE.md');
  await fs.chmod(claude,0o444);
  try {
    await assert.rejects(run('install',approved(p)),/read-only|preview|EACCES|EPERM/i);
    assert.equal(await read('AGENTS.md'),'keep 1');
  }finally{ await fs.chmod(claude,0o600); }
  const rename=fs.rename;
  const replacement=t.mock.method(fs,'rename',async(from,to)=>{
    if(to===claude)throw Error('interruption');
    return rename(from,to);
  });
  syncBuiltinESMExports();
  try {
    const current=await run('preview');
    await assert.rejects(run('install',approved(current)),/interruption/);
    assert.equal(await read('AGENTS.md'),'keep 1');
    assert.equal(await read('CLAUDE.md'),'keep 2');
    assert.deepEqual((await fs.readdir(root)).sort(),['AGENTS.md','CLAUDE.md']);
  }finally{
    replacement.mock.restore();
    syncBuiltinESMExports();
  }
});

test('a concurrent reference change rolls back a newly created file',async t=>{
  const {root,write,run}=await fixture(t);
  await write('brand.css','main{}');
  const opts={stylesheet:'brand.css'};
  const before=await run('preview',opts);
  const link=fs.link;
  const substitute=t.mock.method(fs,'link',async(from,to)=>{
    await link(from,to);
    if(to===path.join(root,'AGENTS.md')) await write('brand.css','other{}');
  });
  syncBuiltinESMExports();
  try {
    await assert.rejects(run('install',{...opts,...approved(before)}),/changed/i);
    assert.deepEqual(await fs.readdir(root),['brand.css']);
  }finally{
    substitute.mock.restore();
    syncBuiltinESMExports();
  }
});

test('a race during recovery preserves independent user edits',async t=>{
  const {root,write,read,run}=await fixture(t);
  await write('AGENTS.md','initial');
  await write('CLAUDE.md','original');
  const p=await run('preview');
  const rename=fs.rename;
  const change=t.mock.method(fs,'rename',async(from,to)=>{
    if(to===path.join(root,'CLAUDE.md')){
      await write('AGENTS.md','new owner instructions');
      throw Error('interrupt');
    }
    return rename(from,to);
  });
  syncBuiltinESMExports();
  try {
    await assert.rejects(run('install',approved(p)),/recovery/i);
    assert.equal(await read('AGENTS.md'),'new owner instructions');
    assert.equal(await read('CLAUDE.md'),'original');
  }finally{
    change.mock.restore();
    syncBuiltinESMExports();
  }
});

test('root overrides never create a second file and circular imports cannot activate protection',async t=>{
  const {root,write,read,run}=await fixture(t);
  await write('AGENTS.override.md','Keep these instructions.');
  const p=await run('preview');
  await run('install',approved(p));
  assert.deepEqual(await fs.readdir(root),['AGENTS.override.md']);
  const text=await read('AGENTS.override.md');
  for(const needle of ['references/verify.md','references/visual-mismatch.md','private data','owner']){
    assert.ok(text.includes(needle));
  }
  await write('AGENTS.md','@CLAUDE.md');
  await write('CLAUDE.md','@AGENTS.md');
  await assert.rejects(run('preview'),/circular/i);
  assert.equal(await read('AGENTS.md'),'@CLAUDE.md');
});

test('moved protection inside a code fence never counts as active',async t=>{
  const {run,write}=await fixture(t);
  const prior=await run('preview');
  await write('AGENTS.md','~~~\n'+prior.block+'\n~~~');
  await assert.rejects(run('status'),/managed|protection/i);
});
