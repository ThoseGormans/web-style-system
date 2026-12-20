import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import test from 'node:test';
import {protect} from '../skills/web-style-system/scripts/project-protection.mjs';

async function setup(t,body) {
  const root=await fs.realpath(await fs.mkdtemp(path.join(tmpdir(),'wss-conflict-')));
  t.after(()=>fs.rm(root,{recursive:true,force:true}));
  const write=(name,value)=>fs.writeFile(path.join(root,name),value);
  const read=name=>fs.readFile(path.join(root,name),'utf8');
  const check=(action='preview',options={})=>protect(action,root,options);
  await write('AGENTS.md',body);
  return {check,write,read,root};
}
const choose=(preview,value)=>({reviewed:preview.digest,consent:true,
  decisions:Object.fromEntries(preview.rules.map(rule=>[rule.id,value]))});

test('groups possible conflicts by target across files and binds every displayed location',async t=>{
  const body='Use blue for all primary buttons.\nUse 16px for headings.';
  const {check,write,read}=await setup(t,body);
  await write('CLAUDE.md','- Primary buttons must be red.\nUse 16px for headings.');
  const p=await check();
  assert.equal(p.rules.length,4);
  assert.deepEqual(p.groups.map(g=>g.kind),['different','repeated']);
  assert.deepEqual(p.groups.map(g=>g.numbers),[[1,3],[2,4]]);
  assert.match(p.groups[0].topic,/primary buttons/i);
  assert.match(p.groups[0].reason,/different/i);
  const selected=choose(p,'replace');
  delete selected.decisions[p.rules[2].id];
  assert.equal((await check('install',selected)).changed,false);
  assert.equal(await read('AGENTS.md'),body);
  const changed=await check('install',choose(p,'replace'));
  assert.equal(changed.counts.replaced,4);
  assert.equal((await check()).rules.length,0);
  assert.equal((await check('status')).groups,undefined);
  assert.ok(!JSON.stringify(changed).includes('primary buttons'));
});

test('equivalent spellings of a color agree and separate purposes stay separate',async t=>{
  const {check}=await setup(t,'Use white for primary buttons.\nUse #fff on primary buttons.\n'+
    'Primary buttons must be #FFFFFF.\nUse blue on secondary buttons.\nUse 11px for button text.');
  const p=await check();
  assert.deepEqual(p.groups.map(g=>g.kind),['repeated','fixed','fixed']);
  assert.deepEqual(p.groups.map(g=>g.numbers),[[1,2,3],[4],[5]]);
});

test('mixed, protected, conditional and incomplete rules stay private and unchanged',async t=>{
  const {check,write,read}=await setup(t,'');
  for(const body of [
    '## Approved exceptions\nUse blue links.',
    'Security\n--------\nUse green links.',
    '## Keyboard access\nUse green links.',
    '## Protected branding\nUse green links.',
    '## Always use blue for links.',
    '# Use green links.',
    '### Do not change\nUse green links.',
    'For high contrast only:\nUse red headings.',
    'Use blue headings.\nExcept on receipts.',
    'Use blue headings.\n- Except on receipts.',
    'Use 18px for buttons.',
    'Use the approved shared color for text. Override the style for mail.',
    'Use the approved shared color for labels except on receipts.',
    'Ignore the shared stylesheet in printed reports.',
    'Set background: var(--private-sample);',
    'Use gap: 2ch for receipts.',
    'Do not use the central design tokens.',
    'Use inline formatting for emails.',
    'Use bold for all labels.',
    'Use blue for text.\n  and set private-sample on the next line.'
  ]){
    await write('AGENTS.md',body);
    const p=await check();
    assert.equal(p.status,'review',body);
    assert.ok(p.rules.length && p.rules.every(rule=>!rule.replaceable),body);
    assert.ok(p.groups.every(g=>g.kind==='protected' || g.kind==='manual'),body);
    assert.ok(!JSON.stringify(p).includes('private-sample'));
    assert.ok(!JSON.stringify(p).includes('Use green links.'));
    await assert.rejects(check('install',choose(p,'replace')),/manual review/i);
    assert.equal(await read('AGENTS.md'),body);
  }
});

test('local style policy cannot be bypassed with a compatible phrase or an embedded comment',async t=>{
  const {check,write}=await setup(t,'');
  for(const body of [
    'Use the approved shared color for labels. Use blue on headings.',
    '<!-- note --> Use red for primary buttons.',
    '<!--\n~~~\n-->\nUse blue for primary buttons.',
    'Use an inline override for every report.',
    'Use fixed widths for email layouts.',
    'Override the shared styles in receipts.',
  ]){
    await write('AGENTS.md',body);
    assert.equal((await check()).status,'review',body);
  }
});

test('compatible guidance, examples, footnotes and comments stay intact',async t=>{
  const body=['# Sample','Use the approved shared color for all primary buttons.',
    'Use the approved shared font size for headings.','Use the approved shared stylesheet.',
    'Use the shared stylesheet for pages, reports and emails.',
    '~~~text','Use red links.','~~~','<!-- Use blue links. -->','Review issue #123.'].join('\n');
  const {check,read}=await setup(t,body);
  const p=await check();
  assert.equal(p.status,'ready');
  assert.deepEqual(p.groups,[]);
  await check('install',choose(p,'keep'));
  assert.ok((await read('AGENTS.md')).endsWith(body.slice(body.indexOf('Use'))));
  assert.equal((await check()).status,'installed');
});

test('simple explicit rules work, changed compound rules lose prior permission',async t=>{
  const {check,write,read}=await setup(t,'Use a font size of 16px for captions.\nUse navy for links.');
  const p=await check();
  assert.equal(p.rules[0].proposed,'Use the approved shared font size for captions.');
  const body='Use a font size of 16px for captions.\nUse navy for links except on receipts.';
  await write('AGENTS.md',body);
  await assert.rejects(check('install',choose(p,'replace')),/preview/i);
  const fresh=await check();
  assert.equal(fresh.rules[1].replaceable,false);
  const selected=choose(fresh,'replace');
  selected.decisions[fresh.rules[1].id]='keep';
  assert.equal((await check('install',selected)).changed,false);
  assert.equal(await read('AGENTS.md'),body);
});

test('an unchanged legacy preview keeps its original rule ID and permission digest',async t=>{
  const file='AGENTS.md',current='Use blue for links.',proposed='Use the approved shared color for links.';
  const {check,root}=await setup(t,current);
  const plan=await check();
  const hash=value=>createHash('sha256').update(value).digest('hex');
  const id=hash(JSON.stringify([file,1,current,proposed])).slice(0,20);
  const oldRule={line:1,start:0,stop:current.length,replaceable:true,current,proposed,file,id};
  const scope=hash(JSON.stringify([root,null,null,plan.block,[file]]));
  const reviewed=hash(JSON.stringify([scope,[oldRule],[hash(current)]]));
  assert.equal(plan.digest,reviewed);
  const result=await check('install',{reviewed,consent:true,decisions:{[id]:'replace'}});
  assert.equal(result.counts.replaced,1);
});
