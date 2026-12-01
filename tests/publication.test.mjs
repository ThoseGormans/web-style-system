import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {once} from 'node:events';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {createHash} from 'node:crypto';
import {createDemoServer} from '../tools/serve-demo.mjs';

test('local documentation server serves only permitted trees, blocks traversal and refuses mutations',async()=>{
  const server=createDemoServer();server.listen(0,'127.0.0.1');await once(server,'listening');
  try{
    const origin=`http://127.0.0.1:${server.address().port}`;
    const response=await fetch(origin+'/docs/README.md');assert.equal(response.status,200);assert.match(response.headers.get('content-type'),/text\/plain/);
    for(const route of ['/package.json','/.git/config','/docs/%2e%2e%5cpackage.json','/docs/%2e%2e%2fpackage.json','/docs/no-such-file.md'])assert.equal((await fetch(origin+route)).status,404,route);
    assert.equal((await fetch(origin+'/docs/README.md',{method:'POST',body:'not a business action'})).status,405);
    const head=await fetch(origin+'/docs/README.md',{method:'HEAD'});assert.equal(head.status,200);assert.equal(await head.text(),'');
    assert.match(head.headers.get('content-security-policy'),/connect-src 'none'/);
  }finally{await new Promise(resolve=>server.close(resolve));}
});

test('stage guide retains fictional approvals and separates actual release authorization',async()=>{
  const skill=await fs.readFile(new URL('../skills/web-style-system/SKILL.md',import.meta.url),'utf8');
  assert.match(skill,/release/i);assert.match(skill,/PDF/);assert.match(skill,/symmetr/i);
  const release=await fs.readFile(new URL('../docs/examples/cedar-studio/03-CODEX-RELEASE-PROMPT.md',import.meta.url),'utf8');assert.match(release,/simulat/i);assert.match(release,/not|no|never/i);
  const requirements=await fs.readFile(new URL('../REQUIREMENTS.md',import.meta.url),'utf8');assert.match(requirements,/private/i);
});

test('demo generation preserves reviewed evidence and keeps before/after content and icons identical',async()=>{
  const root=new URL('../',import.meta.url),ledger=new URL('../examples/cedar-studio/page-audit.json',import.meta.url),beforeLedger=await fs.readFile(ledger);
  await promisify(execFile)(process.execPath,['tools/build-demo-site.mjs'],{cwd:root});assert.deepEqual(await fs.readFile(ledger),beforeLedger);
  for(const page of ['overview','projects','project','invoices','settings']){
    const before=await fs.readFile(new URL(`../examples/cedar-studio/before/${page}.html`,import.meta.url),'utf8'),after=await fs.readFile(new URL(`../examples/cedar-studio/after/${page}.html`,import.meta.url),'utf8');
    assert.equal(before.replace('<link rel="stylesheet" href="../before.css">','').replace('class="demo before"','class="demo after"'),after,page);
  }
  const standard=JSON.parse(await fs.readFile(new URL('../examples/cedar-studio/style-standard.json',import.meta.url),'utf8')),css=await fs.readFile(new URL('../examples/cedar-studio/styles.css',import.meta.url));assert.equal(createHash('sha256').update(css).digest('hex'),standard.stylesheetSha256);assert.equal(standard.approval.kind,'illustrative-demo-decision');
});

test('license and citation metadata agree with the package and the installable notice',async()=>{
  const root=new URL('../',import.meta.url),license=await fs.readFile(new URL('LICENSE',root),'utf8'),installed=await fs.readFile(new URL('skills/web-style-system/LICENSE',root),'utf8'),pkg=JSON.parse(await fs.readFile(new URL('package.json',root),'utf8')),citation=await fs.readFile(new URL('CITATION.cff',root),'utf8');
  assert.equal(installed,license);assert.match(license,/^MIT License\r?\n/);assert.match(license,/Copyright \(c\) 2026 David Gorman/);assert.equal(pkg.license,'MIT');
  assert.ok(citation.includes(`version: "${pkg.version}"`));assert.match(citation,/^license: MIT$/m);assert.match(citation,/^title: "Web Style System"$/m);assert.match(citation,/repository-code: "https:\/\/github.com\/ThoseGormans\/web-style-system"/);
});
