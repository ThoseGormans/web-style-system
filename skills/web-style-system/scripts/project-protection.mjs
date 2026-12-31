#!/usr/bin/env node
/** Project-scoped design protection. No hooks, application edits or release operations. */
import {execFile} from 'node:child_process';
import {createHash} from 'node:crypto';
import {lstat, readFile, readdir, realpath} from 'node:fs/promises';
import path from 'node:path';
import {promisify} from 'node:util';
import {fileURLToPath} from 'node:url';
import {instructionPath, instructionText, snapshot, verifySection, writeInstructions} from './project-verify.mjs';

const template = new URL('../templates/DESIGN-PROTECTION.md',import.meta.url);
const mark = 'web-style-system:design-protection:';
const begin = '<!-- '+mark+'begin -->', end = '<!-- '+mark+'end -->';
const hash = value => createHash('sha256').update(value).digest('hex');
const normal = value => value.replace(/\r\n|\r/g,'\n');
const record = value => value && typeof value === 'object' && !Array.isArray(value);
const names = new Set(['AGENTS.md','AGENTS.override.md','CLAUDE.md']);
const skip = new Set(['generated','vendor','node_modules','dist','build','coverage','out','tmp','__pycache__','venv','target']);
const skipDir = part => (part.startsWith('.') && part!=='.claude') || skip.has(part);
function requireThat(ok, message) { if (!ok) throw Error(message); }

function checkFile(file) {
  requireThat(typeof file==='string' && !file.includes('\\') && names.has(path.posix.basename(file)) &&
    !file.split('/').slice(0,-1).some(part=>skipDir(part) || !part || part==='..'),
    'Select an applicable project-relative AGENTS.md, AGENTS.override.md or CLAUDE.md.');
}

async function exists(file) {
  try { await lstat(file); return true; }
  catch (error) { if (error.code==='ENOENT') return false; throw error; }
}

async function discover(project) {
  const files = [];
  if (await exists(path.join(project,'.git'))) {
    // Respect repository ignores and submodule boundaries. Do not invoke a project filesystem monitor.
    const {stdout} = await promisify(execFile)('git',['-c','core.fsmonitor=false','ls-files','-z','--cached',
      '--others','--exclude-standard','--',...[...names].map(name=>':(glob)**/'+name)],{cwd:project});
    for (const name of new Set(stdout.split('\0').filter(Boolean))) {
      if (!name.split('/').some(skipDir) && await exists(path.join(project,name))) files.push(name);
    }
  } else {
    async function visit(prefix) {
      for (const entry of await readdir(path.join(project,prefix),{withFileTypes:true})) {
        const file = prefix+entry.name;
        if (names.has(entry.name)) files.push(file);
        else if (entry.isDirectory() && !skipDir(entry.name) && !await exists(path.join(project,file,'.git'))) {
          await visit(file+'/');
        }
      }
    }
    await visit('');
  }
  if (!files.some(file=>names.has(file) || file==='.claude/CLAUDE.md')) {
    requireThat(!await exists(path.join(project,'AGENTS.md')) && !await exists(path.join(project,'CLAUDE.md')),
      'Review ignored root instructions before selecting files.');
    files.push('AGENTS.md');
  }
  return files;
}

async function binding(project, file, suffix) {
  if (file===undefined) return null;
  requireThat(typeof file==='string' && suffix.test(file) && file.length<=512 &&
    file.split('/').every(part=>/^[\p{L}\p{N}_. -]+$/u.test(part) && !/[. ]$/.test(part) &&
      !['.git','.','..'].includes(part) && !part.startsWith('.env')),
    'Use safe project-relative approved references.');
  const target = path.resolve(project,file);
  requireThat(await realpath(target)===target,'Use an approved reference without links.');
  const saved = await snapshot(target);
  requireThat(saved?.bytes.length,'Use the actual approved reference.');
  return {file,digest:hash(saved.bytes)};
}

function top(body) {
  let offset=0;
  if (/^---[ \t]*(?:\r\n?|\n)/.test(body)) {
    const meta=/^---[ \t]*(?:\r\n?|\n)[\s\S]*?^(?:---|\.\.\.)[ \t]*(?:\r\n?|\n|$)/m.exec(body);
    requireThat(meta,'Close the instruction front matter before setup.');
    offset=meta[0].length;
  }
  // Consume each line-break character once, even across many empty Windows lines.
  const heading=/^(?:[ \t]*[\r\n])*# [^\r\n]*(?:\r\n?|\n|$)/.exec(body.slice(offset));
  return offset+(heading?.[0].length||0);
}

function managed(body,templateText) {
  if (!body.includes(mark)) return null;
  const start=body.indexOf(begin), stop=body.indexOf(end)+end.length;
  const block=normal(body.slice(start,stop));
  const withoutPaths=block.replace(/^Approved (?:standard|stylesheet) · \x60[\p{L}\p{N}_./ -]+\x60\.\n\n/gmu,'');
  requireThat(start>=0 && body.slice(0,start).trim()===body.slice(0,top(body)).trim() &&
    body.split(mark).length===3 && withoutPaths===templateText &&
    (start===0 || /[\r\n]/.test(body[start-1])) && (stop===body.length || /[\r\n]/.test(body[stop])),
    'Review the managed design protection block. It is incomplete, duplicated or locally edited.');
  return {start,stop,block};
}

// Only isolated, affirmative sentences with a fixed subject and value are safe for automatic replacement.
// Other potential style instructions require human review. Never substitute arbitrary owner-supplied text.
const styleWords=/\b(?:styles?|styling|style[- ]?sheets?|css|colou?rs?|typography|fonts?|padding|spacing|margins?|themes?|branding|borders?|alignment|layouts?|buttons?|line[- ]height|text size|[0-9]+(?:px|rem|em|pt)|contrast|radius|design (?:system|tokens?|rules?|standards?))\b/i;
const visualTerms=/\b(?:backgrounds?|bold|italics?|align(?:ment)?|line[- ]?spacing|typeface|underlin(?:e|ed)|shadows?|inline (?:formatting|overrides?)|(?:fixed|min|max)[- ](?:width|height)s?|h[1-6])\b|\b(?:gap|display|width|height|opacity|outline|flex|grid|text-decoration)\s*:|!important\b|\b(?:var\(--|(?:rgb|hsl)a?\()/i;
const guarded=/\b(?:security|accessibility|permissions?|authorization|privacy|access|releases?|deploy\w*|wcag|contrast|exceptions?|opt[- ]?outs?|restricted|secrets?|a11y|screen[- ]readers?|keyboard|focus|safety|waivers?|legal|consent|reduced[- ]motion|protected|locked|(?:do not|never|don['’]t) (?:change|edit|replace|modify))\b/i;
const subject='((?:all |the )?(?:(?:primary|secondary|tertiary|action|body|heading|form|navigation|table|button|header) )?(?:buttons?|links?|headings?|labels?|text|captions?|headers?|footers?|titles?))';
const namesToHex={red:'ff0000',blue:'0000ff',green:'008000',yellow:'ffff00',orange:'ffa500',purple:'800080',
  pink:'ffc0cb',black:'000000',white:'ffffff',gray:'808080',grey:'808080',navy:'000080',teal:'008080',brown:'a52a2a'};
const colour='(#[a-f0-9]{3}|#[a-f0-9]{6}|'+Object.keys(namesToHex).join('|')+')';
const colourFirst=new RegExp('^Use '+colour+' (?:for |on )?'+subject+'\\.?$','i');
const subjectFirst=new RegExp('^'+subject+' (?:must be|must use|are) '+colour+'\\.?$','i');
const subjectHint=new RegExp('\\b'+subject+'\\b','i');
const colourHint=new RegExp('(?:^|[^a-z0-9_])'+colour+'\\b','i');
const sizeFirst=new RegExp('^Use (a font size of )?([1-9][0-9]{0,2}px) (?:for |on )?'+subject+'\\.?$','i');
const shared=new RegExp('^(?:Use the approved shared (?:color|font size) for '+subject+'|'+subject+
  ' must use the approved shared color)\\.$','i');
const sharedSheet=/^Use the (?:approved )?shared stylesheet(?: for (?:pages, reports and emails|pages, reports, PDFs and emails))?\.?$/i;
function control(target,property,value,proposed) {
  const words=target.toLowerCase().replace(/^(?:all|the) /,'');
  const topic=words+(/(?:text|s)$/.test(words)?'':'s')+' · '+property;
  value=value.toLowerCase();
  if (property==='color') {
    value=namesToHex[value]??value.slice(1);
    if (value.length===3) value=value.replace(/./g,'$&$&');
  }
  return {topic,value,proposed};
}

function replacement(line) {
  const [,prefix,body]=/^((?:[-*+] |\d+[.)] )?)(.*)$/.exec(line);
  const color=colourFirst.exec(body);
  if (color) return control(color[2],'color',color[1],prefix+'Use the approved shared color for '+color[2]+'.');
  const rule=subjectFirst.exec(body);
  if (rule) return control(rule[1],'color',rule[2],prefix+rule[1]+' must use the approved shared color.');
  const size=sizeFirst.exec(body);
  // A bare pixel count for a button might describe its height, padding or icon size.
  if (size && (size[1] || /\b(?:text|headings?|labels?|captions?|titles?)$/i.test(size[3]))) {
    return control(size[3],'font size',size[2],prefix+'Use the approved shared font size for '+size[3]+'.');
  }
  return null;
}

function groups(rules) {
  const rows=new Map();
  const reasons={
    reference:'The saved instructions point to an earlier approved file. Check the new reference.',
    protected:'A condition or protected requirement may apply here. Keep this text unchanged.',
    manual:'The meaning is unclear. Check the original wording before considering a change.',
    fixed:'A fixed value may stop following the shared style when the design changes.',
    repeated:'These rules repeat the same value. They may fall behind when the shared style changes.',
    different:'These rules set different values. Check whether they apply to different pages or approved exceptions.'
  };
  for (const [i,rule] of rules.entries()) {
    const {kind,topic,value}=rule.review??{kind:'reference',topic:'Approved files'};
    if (!rows.has(topic)) rows.set(topic,{topic,kind,numbers:[],values:new Set()});
    const row=rows.get(topic);
    row.numbers.push(i+1);
    if (value) row.values.add(value);
  }
  return [...rows.values()].map(({topic,kind,numbers,values})=>{
    if (kind==='fixed' && numbers.length>1) kind=values.size>1?'different':'repeated';
    return {topic,kind,numbers,reason:reasons[kind]};
  });
}

function inspectLines(info,block) {
  const {file,body,section,verify}=info;
  const rules=[], imports=[];
  const lines=body.match(/[^\r\n]*(?:\r\n?|\n|$)/g);
  const front=top(body);
  const commentEnd=/--!?>/g;
  let offset=0, fence=null, comment=false, conditional=false;
  const headings=[];
  for (const [i,raw] of lines.entries()) {
    const start=offset;
    offset+=raw.length;
    const text=raw.replace(/[\r\n]+$/,'');
    if (section && start===section.start && section.block!==block) {
      rules.push({line:i+1,start,stop:section.stop,current:section.block,proposed:block,replaceable:true});
    }
    if ([section,verify].some(range=>range && start>=range.start && start<range.stop)) continue;
    if (start<front && !text.startsWith('# ')) continue;
    const marker=!comment && /^ {0,3}(\x60{3,}|~{3,})/.exec(text);
    if (marker) {
      if (!fence) fence=marker[1];
      else if (marker[1].startsWith(fence)) fence=null;
      continue;
    }
    if (fence) continue;
    // Scan comments across lines. Keep surrounding words separate and never rewrite a mixed line.
    let visible='', cursor=0;
    while (cursor<text.length) {
      if (comment) {
        commentEnd.lastIndex=cursor;
        if (!commentEnd.test(text)) break;
        cursor=commentEnd.lastIndex;
        comment=false;
      }
      const open=text.indexOf('<!--',cursor);
      if (open<0) {
        visible+=text.slice(cursor);
        break;
      }
      visible+=text.slice(cursor,open)+' ';
      cursor=open+4;
      // HTML also closes an empty comment immediately on > or ->.
      if (text.startsWith('>',cursor)) cursor++;
      else if (text.startsWith('->',cursor)) cursor+=2;
      else comment=true;
    }
    if (!visible.trim()) continue;
    const heading=/^ {0,3}(#{1,6})\s+(.+)$/.exec(visible);
    const underline=guarded.test(visible) && /^ {0,3}(=+|-+)\s*$/.exec(lines[i+1]||'');
    if (heading || underline) {
      headings.length=heading?heading[1].length:underline[1][0]==='='?1:2;
      headings[headings.length-1]=heading?heading[2]:visible;
      conditional=false;
      // Headings can contain a requirement themselves. Never rewrite the heading.
      if (!heading || !/\b(?:always|never|only|must|use|set|override|ignore|avoid)\b/i.test(heading[2])) continue;
    }
    if (/[:,]\s*$/.test(visible)) conditional=guarded.test(visible) || /^\s*(?:for|if|only|except|unless|when|while|where)\b/i.test(visible);
    const reference=/^\s*@([^\s]+\.md)\s*$/.exec(text);
    if (reference && names.has(path.posix.basename(reference[1]))) {
      const source=path.posix.join(path.posix.dirname(file),reference[1]);
      checkFile(source);
      imports.push(source);
      continue;
    }
    const candidate=replacement(visible.trim());
    if (!candidate && !styleWords.test(visible) && !visualTerms.test(visible) &&
       !(subjectHint.test(visible) && colourHint.test(visible))) continue;
    const sentence=text.replace(/^(?:[-*+] |\d+[.)] )?/,'');
    if (shared.test(sentence) || sharedSheet.test(sentence)) continue;
    const continuation=/^(?:[ \t]+\S|(?:[-*+] |\d+[.)] )?(?:exceptions?|except|and|unless|but|where|when|only|if|while|with)\b)/i.test(lines[i+1]||'');
    const protectedRule=heading || continuation || conditional || guarded.test(visible) || headings.some(h=>guarded.test(h));
    const safe=candidate && !protectedRule && text===visible.trim();
    const review=safe?{kind:'fixed',topic:candidate.topic,value:candidate.value}:
      protectedRule?{kind:'protected',topic:'Protected or conditional rules'}:{kind:'manual',topic:'Review in the file'};
    rules.push({line:i+1,start,stop:start+text.length,replaceable:!!safe,
      current:safe?text:'Inspect this instruction in its file. It needs a manual review.',
      proposed:safe?candidate.proposed:null,review});
  }
  return {imports,rules:rules.map(rule=>({...rule,file,id:hash(JSON.stringify([file,rule.line,rule.current,rule.proposed])).slice(0,20)}))};
}

async function plan(project,input) {
  const files=input.files??await discover(project);
  requireThat(Array.isArray(files) && files.length>0 && files.length<=500 &&
    new Set(files.map(f=>String(f).toLowerCase())).size===files.length,'Choose distinct instruction files.');
  const standard=await binding(project,input.standard,/\.(?:pdf|md|json|html)$/i);
  const stylesheet=await binding(project,input.stylesheet,/\.(?:css|scss|sass|less)$/i);
  const templateText=normal(await readFile(template,'utf8')).trimEnd();
  requireThat(templateText.startsWith(begin+'\n') && templateText.endsWith('\n'+end) &&
    templateText.split(mark).length===3,'Invalid design protection template.');
  const paths=[standard && 'Approved standard · \x60'+standard.file+'\x60.',
    stylesheet && 'Approved stylesheet · \x60'+stylesheet.file+'\x60.'].filter(Boolean);
  const block=paths.length?templateText.replace('\n\n','\n\n'+paths.join('\n\n')+'\n\n'):templateText;
  const entries=new Map(), rules=[];
  for (const file of [...files].sort()) {
    checkFile(file);
    const original=await snapshot(await instructionPath(project,file));
    const text=instructionText(original?.bytes);
    const bom=text.startsWith('\uFEFF')?'\uFEFF':'';
    const body=text.slice(bom.length);
    const section=managed(body,templateText), verify=await verifySection(body);
    const entry={file,original,bom,body,section,verify,eol:body.match(/\r\n?|\n/)?.[0]??'\n'};
    Object.assign(entry,inspectLines(entry,block));
    rules.push(...entry.rules);
    entries.set(file,entry);
  }
  for (const entry of entries.values()) {
    const seen=new Set();
    let source=entry;
    while (source.imports.length) {
      requireThat(!seen.has(source.file) && source.imports.length===1 && !source.section,
        'Review circular, multiple or duplicate shared instruction blocks first.');
      seen.add(source.file);
      source=entries.get(source.imports[0]);
      requireThat(source?.original,'Include the actual shared instructions in this review.');
    }
    entry.source=source;
  }
  const scope=hash(JSON.stringify([project,standard,stylesheet,block,[...entries.keys()]]));
  // Keep existing receipts valid for unchanged proposals. Explanations grant no permission.
  const digest=hash(JSON.stringify([scope,rules.map(({review,...fields})=>fields),[...entries.values()].map(e=>
    e.original?hash(e.original.bytes):null)]));
  return {entries,rules,digest,block,scope};
}

function describe(plan,preview) {
  const {entries,digest,block,rules}=plan;
  const files=[...entries.values()].map(({file,source,verify})=>({
    file,installed:source.section?.block===block,changed:false,verifyOff:verify?.status==='disabled' || source.verify?.status==='disabled'
  }));
  const installed=files.filter(f=>f.installed).length;
  return {digest,status:rules.length?'review':installed===files.length?'installed':'ready',changed:false,files,
    rules:rules.map(({id,file,line,current,proposed,replaceable})=>
      ({id,file,line,replaceable,...(preview?{current,proposed}:{})})),...(preview?{block,groups:groups(rules)}:{}),
    counts:{files:files.length,installed,pending:rules.length,replaced:0,kept:0,deferred:0}};
}

function updated(entry,block) {
  const {bom,eol,section,source,rules}=entry;
  let body=entry.body;
  for (const {start,stop,proposed} of [...rules].reverse()) {
    body=body.slice(0,start)+proposed.replaceAll('\n',eol)+body.slice(stop);
  }
  if (!section && source===entry) {
    const index=top(body);
    const before=body.slice(0,index);
    const gap=before?(/[\r\n]$/.test(before)?eol:eol+eol):'';
    body=before+gap+block.replaceAll('\n',eol)+eol+(body.slice(index)?eol:'')+body.slice(index);
  }
  return Buffer.from(bom+body);
}

export async function protect(action,root,input={}) {
  requireThat(['preview','status','install'].includes(action) && record(input),'Use preview, status or install with a JSON object.');
  const install=action==='install';
  const allowed=['files','standard','stylesheet',...(install?['reviewed','consent','decisions']:[])];
  requireThat(Object.keys(input).every(key=>allowed.includes(key)) && input.files!==null,'Unexpected instruction options.');
  const project=path.resolve(root);
  requireThat(await realpath(project)===project && (await lstat(project)).isDirectory(),'Use the actual project folder.');
  const before=await plan(project,input);
  const result=describe(before,action==='preview');
  if (!install) return result;
  requireThat(input.consent===true,'Explicit project instruction approval is required.');
  requireThat(input.reviewed===before.digest,'Review the current preview before changing any instruction.');
  const decisions=input.decisions===undefined?{}:input.decisions;
  const {entries,rules,block}=before;
  requireThat(record(decisions) && Object.entries(decisions).every(([id,value])=>
    rules.some(r=>r.id===id) && ['replace','keep','defer'].includes(value)),'Use a specific decision for each displayed instruction.');
  const choices=rules.map(r=>decisions[r.id]);
  requireThat(!rules.some(r=>decisions[r.id]==='replace' && !r.replaceable),'A mixed or protected instruction needs manual review.');
  const kept=choices.filter(v=>v==='keep').length, deferred=choices.filter(v=>v==='defer').length;
  const pending=choices.filter(v=>!v).length;
  if (pending) {
    result.status='held';
    Object.assign(result.counts,{kept,deferred,pending:rules.length-kept-deferred});
    return result;
  }
  const holds=new Set([...entries.values()].filter(e=>e.rules.some(r=>decisions[r.id]!=='replace')).map(e=>e.source));
  const changes=[];
  let replaced=0;
  for (const entry of entries.values()) {
    if (holds.has(entry.source)) continue;
    const bytes=updated(entry,block);
    if (entry.original?.bytes.equals(bytes)) continue;
    changes.push({file:entry.file,original:entry.original,bytes});
    replaced+=entry.rules.length;
  }
  const after=await writeInstructions(project,changes,async()=>{
    const checked=await plan(project,input);
    requireThat(before.scope===checked.scope,'Approved references or scope changed during this update.');
    for (const {file,original} of entries.values()) {
      const intended=changes.find(c=>c.file===file)?.bytes??original?.bytes;
      const observed=checked.entries.get(file).original?.bytes;
      requireThat(intended?intended.equals(observed):!observed,'Instructions changed during this update.');
    }
    return describe(checked,false);
  });
  after.reviewed=before.digest;
  if (holds.size) after.status='held';
  after.changed=changes.length>0;
  for (const item of after.files) item.changed=changes.some(c=>c.file===item.file);
  Object.assign(after.counts,{kept,deferred,replaced,pending:rules.length-kept-deferred-replaced});
  return after;
}

async function main(args) {
  if (args.includes('--help')) {
    console.log('node project-protection.mjs preview|status|install --project ROOT < request.json');
    return;
  }
  requireThat(args.length===3 && args[1]==='--project' && args[2],'Use --help for instruction setup.');
  let data='';
  process.stdin.setEncoding('utf8');
  for await (const chunk of process.stdin) {
    data+=chunk;
    requireThat(data.length<=1024*1024,'Instruction request too large.');
  }
  let input;
  try { input=data.trim()?JSON.parse(data):{}; }
  catch { throw Error('Supply a JSON instruction request.'); }
  console.log(JSON.stringify(await protect(args[0],args[2],input)));
}
if (process.argv[1] && path.resolve(process.argv[1])===fileURLToPath(import.meta.url)) {
  main(process.argv.slice(2)).catch(error=>{
    console.error(error.code?'Check instruction paths, permissions and local tools.':error.message);
    process.exitCode=1;
  });
}
