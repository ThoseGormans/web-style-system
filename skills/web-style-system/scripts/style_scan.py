"""Inert stylesheet inventory. Static signals never certify rendered use or approve a write."""
from bisect import bisect_right
from collections import Counter, defaultdict
from copy import deepcopy
import gzip
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
import posixpath
import re

from verify_state import CODE, SKIP, dependency, digest, local, require
from verify_metrics import safe

VERSION = 'style-scan/1'
SHEETS = {'.css', '.scss', '.sass', '.less', '.pcss', '.styl'}
MARKUP = {'.html', '.htm', '.vue', '.svelte', '.astro', '.hbs', '.jinja', '.mdx', '.svg'}
GENERATED = {'build', 'dist', 'generated', '.next', 'out', 'coverage'}
VENDOR = {'vendor','third-party','third_party','vendors','node_modules'}
IMPORT = re.compile(r"""(?:\b(?:import|export|from|require|include)\s*\(?\s*)['"]([^'"]+)['"]""")
STYLE_IMPORT = re.compile(r"""^@(?:import|use|forward)\s+(?:url\(\s*)?["']?([^\s'")]+)""",re.I)
RUNTIME = re.compile(r'''\b(?:css|styled(?:\.\w+|\([^)]+\))?)\s*`|\b(?:style|css)\s*=\s*\{|\.(?:style\b|classList|setProperty|insertRule|attachShadow|adoptedStyleSheets|className)|\b(?:localStorage|sessionStorage|matchMedia|createTheme)\b|\bimport\s*\(\s*[^'"\s]''')
PROP = re.compile(r'(?:--[\w-]+|-?[a-zA-Z][\w-]*)')
VAR = re.compile(r'(?i:var)\(\s*(--[\w-]+)\s*(,|\))')
PRIV = re.compile(r'(?i)(?:url\s*\(|[\x00-\x08\\]|https?:|[\w.+-]@[\w.-]+\.|\b(?:password|passwd|secret|api[-_]?key|auth[-_]?token|cookie|session[-_]?id|access[-_]?token)\b)')
SIGNALS = {
    'theme': r'prefers-color-scheme|data-theme|color-scheme\s*:',
    'accessibility': r'prefers-reduced|prefers-contrast|forced-colors',
    'print': r'@media\s+print',
    'container': r'@container|container-type\s*:',
    'layer': r'@layer\b',
    'responsive': r'@media\b',
    'motion': r'@keyframes|(?:animation|transition)[\w-]*\s*:',
    'shadow': r'attachShadow|shadowrootmode|:host\b',
    'utility': r'@tailwind|@apply|tailwindcss|\bclassName\s*=',
    'preference': r'localStorage|sessionStorage|matchMedia',
    'framework': r'createTheme|ThemeProvider|styled-components|@emotion/',
}
MAX_SIZE = 4 * 1024 * 1024


def _identity(*parts):
    return digest(parts)[:24]


def _public(text):
    if len(text)>512 or PRIV.search(text):
        return False
    try:
        safe(text)
        return True
    except ValueError:
        return False


def _tokens(text,start,end):
    """Yield top-level delimiters. Skip strings, comments, escaped chars and function arguments."""
    stack=[]
    i=start
    while i<end:
        c=text[i]
        if text.startswith('/*',i):
            i=text.index('*/',i+2,end)+2
            continue
        if c=='\\':
            i+=2
            continue
        if c in "'\"":
            i+=1
            while i<end and text[i]!=c:
                i+=2 if text[i]=='\\' else 1
            if i>=end:
                raise ValueError('Unclosed quote')
        elif c in '([':
            stack.append(c)
        elif c in ')]':
            if not stack or stack.pop()!=('(' if c==')' else '['):
                raise ValueError('Unbalanced expression')
        elif not stack and c in ';{}':
            yield i,c
        i+=1
    if stack:
        raise ValueError('Unclosed expression')


class _File:
    def __init__(self,path,text):
        self.path,self.text=path,text
        self.lines=[m.start() for m in re.finditer('\n',text)]
        self.refs=[]
        self.decls=[]
        self.gaps=set()
        self.tags=set()
        self.signals=set()
        self.seq=Counter()
        self.names=defaultdict(list)
        self.imported=[]

    def link(self,raw):
        path=re.split(r'[?#]',raw,1)[0]
        if not path or not re.fullmatch(r'[A-Za-z0-9./_@+-]+',path) or ':' in path or path.startswith('//') or not _public(path):
            self.gaps.add('external or unresolved import')
        else:
            self.refs.append(path)

    def block(self,start,end,selector='',context='',inline=False):
        stack=[]
        block=start
        has_rules=False
        for offset,marker in _tokens(self.text,start,end):
            segment=self.text[start:offset]
            clean=re.sub(r'/\*.*?\*/',' ',segment,flags=re.S).strip()
            if marker=='{':
                if len(stack)>=64 or not clean:
                    raise ValueError('Bad block depth')
                has_rules=True
                stack.append((selector,context,block))
                block=offset+1
                if clean.startswith('@'):
                    head=clean.split()[0].lower()
                    if head in ('@font-face','@page','@property'):
                        selector=clean
                    else:
                        context=(context+' '+clean).strip()
                        if head.endswith('keyframes'):
                            animation=clean.split()[-1]
                            if _public(animation):
                                self.names['animation'].append(animation)
                        elif head not in ('@media','@supports','@layer','@container','@scope','@starting-style'):
                            self.gaps.add('unknown at-rule')
                else:
                    if selector:
                        self.gaps.add('nested selector needs rendered resolution')
                    selector=(selector+' '+clean).strip()
                if not _public(context) or not _public(selector) or re.search(r"""["']""",selector+context):
                    self.gaps.add('private or complex selector')
                    selector=context='[withheld]'
            else:
                if clean:
                    if clean.startswith('@'):
                        m=STYLE_IMPORT.match(clean)
                        if m:
                            if clean.lower().startswith('@import'):
                                late=bool(stack) or has_rules
                                if late:
                                    self.gaps.add('late stylesheet import')
                                self.imported.append(dict(line=bisect_right(self.lines,start)+1,late=late,
                                                          identity=_identity(m[1])))
                            self.link(m[1])
                        elif not clean.lower().startswith(('@charset','@layer','@namespace')):
                            self.gaps.add('stylesheet directive')
                    elif selector and ':' in clean:
                        self.declaration(start,offset,marker,block,selector,context,inline)
                    else:
                        self.gaps.add('invalid or unsupported CSS')
                if marker=='}':
                    if not stack:
                        raise ValueError('Unbalanced closing brace')
                    selector,context,block=stack.pop()
            start=offset+1
        if stack:
            raise ValueError('Incomplete block')
        if inline and self.text[start:end].strip():
            self.declaration(start,end,'',block,selector,context,True)
        elif re.sub(r'/\*.*?\*/',' ',self.text[start:end],flags=re.S).strip():
            self.gaps.add('trailing CSS')

    def declaration(self,start,end,marker,block,selector,context,inline):
        raw=self.text[start:end]
        # Replace comments with equal-length spaces so offsets refer to original UTF-8 decoded text.
        stripped=re.sub(r'/\*.*?\*/',lambda m:' '*len(m[0]),raw,flags=re.S)
        left,_,right=stripped.partition(':')
        prop=left.strip()
        if not PROP.fullmatch(prop) or not _public(prop):
            self.gaps.add('unsupported property')
            return
        if not prop.startswith('--'):
            prop=prop.lower()
        value=re.sub(r'!\s*important\s*$','',right,flags=re.I)
        important=value!=right
        start_prop=start+len(left)-len(left.lstrip())
        at=start+len(left)+1+len(value)-len(value.lstrip())
        value=value.strip()
        hidden=(not _public(value) or prop=='content' or selector=='[withheld]' or
                bool(re.search(r"""['"]""",value)) and prop!='font-family')
        if hidden:
            value='[withheld]'
            self.gaps.add('value withheld')
        if not value or '/*' in raw or '\\' in raw:
            self.gaps.add('complex or empty declaration')
        key=(context,selector,prop)
        self.seq[key]+=1
        self.decls.append(dict(id=_identity(self.path,key,self.seq[key]),path=self.path,
            line=bisect_right(self.lines,start_prop)+1,selector=selector,property=prop,value=value,
            important=important,context=context,inline=inline,start=start_prop,end=end+(marker==';'),
            valueStart=at,valueEnd=at+len(value),block=block,tokens=list(dict.fromkeys(m[1] for m in VAR.finditer(value)))))
        if prop=='font-family' and selector=='@font-face' and value!='[withheld]':
            self.names['font'].append(value.strip('"\''))

    def script(self,body):
        for m in IMPORT.finditer(body):
            self.link(m[1])
        if RUNTIME.search(body) or re.search(r'\bclassName\s*=',body):
            self.signals.add('runtime')
            self.gaps.add('runtime styles need browser coverage')

    def parse(self,ext):
        kind='script'
        self.signals.update(k for k,pattern in SIGNALS.items() if re.search(pattern,self.text,re.I))
        if ext in SHEETS:
            kind='module' if '.module.' in self.path else ext[1:]
            if kind!='css':
                self.gaps.add('inspect compiled styles and source mapping')
        elif ext in MARKUP:
            kind='markup'
        elif re.search(r'(tailwind|theme|tokens?|postcss|windicss)[.-]',Path(self.path).name,re.I):
            kind='configuration'
            self.gaps.add('inspect resolved framework configuration')
        try:
            if ext in SHEETS:
                self.block(0,len(self.text))
            elif ext in MARKUP:
                parser=_Markup(self)
                parser.feed(self.text)
                parser.close()
                if parser.open_style:
                    self.gaps.add('unterminated style tag')
                if ext not in ('.html','.htm'):
                    self.gaps.add('template or SVG needs rendered coverage')
                    self.script(self.text)
            else:
                self.script(self.text)
        except (ValueError,AssertionError,RecursionError):
            self.gaps.add('malformed or unsupported source')
        if kind=='markup':
            kind=next((k for k in ('embedded','inline','runtime') if k in self.signals),kind)
        elif kind=='script' and 'runtime' in self.signals:
            kind='runtime'
        return dict(kind=kind,signals=sorted(self.signals),links=self.refs,declarations=self.decls,
                    gaps=sorted(self.gaps),tags=sorted(self.tags),names=dict(self.names),imports=self.imported)


class _Markup(HTMLParser):
    def __init__(self,source):
        super().__init__()
        self.source=source
        self.open_style=False
        self.open_script=False

    def position(self):
        line,col=self.getpos()
        return (self.source.lines[line-2]+1 if line>1 else 0)+col

    def handle_starttag(self,tag,attrs):
        item=self.source
        attr=dict(attrs)
        item.tags.add(tag)
        for name in (attr.get('class') or '').split():
            if re.fullmatch(r'[\w-]{1,80}',name) and _public(name):
                item.tags.add('.'+name)
        if tag=='link' and ('stylesheet' in (attr.get('rel') or '').lower().split() or
                            (attr.get('href') or '').split('?')[0].endswith('.css')):
            item.link(attr.get('href') or '')
            if attr.get('media') or 'disabled' in attr:
                item.gaps.add('conditional stylesheet')
        if tag=='script':
            self.open_script=True
            if attr.get('src'):
                item.link(attr['src'])
        if tag=='style':
            self.open_style=True
            item.signals.add('embedded')
            if attr.get('media'):
                item.gaps.add('conditional style')
        if any(k.startswith('on') for k in attr) or tag in ('iframe','template','base'):
            item.gaps.add('dynamic or embedded content')
        if 'style' in attr:
            item.signals.add('inline')
            match=re.search(r"""(?is)\sstyle\s*=\s*(['"])(.*?)\1""",self.get_starttag_text())
            if not match or match[2]!=attr['style']:
                item.gaps.add('encoded or dynamic inline style')
                return
            a,b=match.span(2)
            item.block(self.position()+a,self.position()+b,f'{tag}[inline-{self.position()}]',inline=True)

    def handle_endtag(self,tag):
        if tag=='style':
            self.open_style=False
        if tag=='script':
            self.open_script=False

    def handle_data(self,text):
        if self.open_style:
            self.source.block(self.position(),self.position()+len(text))
        if self.open_script:
            self.source.script(text)


def parse_css(path,text):
    """Return source-relative offsets, withheld-value flags and unsupported syntax gaps."""
    return _File(path,text).parse('.css')


def _walk(root, sources, cache, gaps):
    files={}
    for source in sources:
        directory=local(root,source,must_exist=True)
        require(directory.is_dir() and not set(directory.relative_to(root).parts)&SKIP,
                'Use a maintained source folder.')
        pending=[directory]
        while pending:
            for entry in sorted(pending.pop().iterdir()):
                if entry.name in SKIP or entry.name.startswith('.env'):
                    continue
                path=entry.relative_to(root).as_posix()
                local(root,path,must_exist=True)
                if entry.is_dir():
                    pending.append(entry)
                    continue
                ext=entry.suffix.lower()
                if path in files or ext not in CODE|SHEETS|MARKUP|{'.cjs','.mts','.cts'} and not (
                        ext=='.json' and re.search('token|theme|tailwind',entry.name,re.I)):
                    continue
                if not _public(path) or not entry.is_file() or entry.stat().st_size>MAX_SIZE:
                    gaps.add('inaccessible, sensitive or oversized source')
                    continue
                try:
                    raw=entry.read_bytes()
                    text=raw.decode('utf-8')
                except (OSError,UnicodeError):
                    gaps.add(path+' unreadable')
                    continue
                fingerprint=sha256(raw).hexdigest()
                prior=cache.get(path,{})
                if prior.get('sha256')==fingerprint and prior.get('version')==VERSION:
                    info=deepcopy(prior['parsed'])
                else:
                    info=_File(path,text).parse(ext)
                    info.update(sha256=fingerprint,bytes=len(raw),gzipBytes=len(gzip.compress(raw,mtime=0)))
                    cache[path]=dict(sha256=fingerprint,version=VERSION,parsed=deepcopy(info))
                info.update(path=path,content=text,sheet=ext in SHEETS)
                files[path]=info
    for name in set(cache)-files.keys():
        del cache[name]
    return files


def _order(first, edges, gaps, reason):
    """Stable postorder with cycle checks. No recursion depth dependency."""
    pending=[(x,False) for x in reversed(first)]
    ordered={}
    active=set()
    while pending:
        name,done=pending.pop()
        if done:
            ordered[name]=True
            active.discard(name)
        elif name in active:
            gaps.add(name+' '+reason)
        elif name not in ordered:
            active.add(name)
            pending.append((name,True))
            pending.extend((x,False) for x in reversed(edges.get(name,[])))
    return list(ordered)


def _graph(files,sources,pages,gaps):
    edges={}
    for path,info in files.items():
        edges[path]=[]
        for raw in info['links']:
            ref=dependency(path,raw,files,sources)
            if not ref and info['kind']=='scss':
                parent,name=posixpath.split(raw)
                ref=dependency(path,posixpath.join(parent,'_'+name),files,sources)
            if ref:
                edges[path].append(ref)
            elif Path(raw).suffix.lower() not in {'.png','.jpg','.gif','.webp','.woff','.woff2','.ttf'}:
                gaps.add(path+' unresolved dependency')
        gaps.update(path+' '+issue for issue in info['gaps'])
    _order(files,edges,gaps,'circular imports')
    graph={}
    owners=defaultdict(list)
    for page in pages:
        key=page['id']
        require(isinstance(key,str) and re.fullmatch('[A-Za-z0-9_-]{1,80}',key) and key not in graph,
                'Invalid or duplicate page ID.')
        names=[page['file'],*page.get('dependencies',[])]
        if not all(n in files for n in names):
            gaps.add(key+' missing source')
        graph[key]=_order([n for n in names if n in files],edges,gaps,'circular imports')
        for name in graph[key]:
            owners[name].append(key)
    for path,info in files.items():
        parts={x.lower() for x in PurePosixPath(path).parts}
        if parts&VENDOR:
            ownership='third-party'
        elif parts&GENERATED or '.min.' in path or re.search(r'@generated|do not edit',info['content'][:512],re.I):
            ownership='generated'
        elif info['kind']=='module':
            ownership='component-specific'
        elif len(owners[path])>1:
            ownership='shared'
        else:
            ownership='application-owned'
        info.update(ownership=ownership,consumers=sorted(owners[path]))
        if not owners[path] and Path(path).suffix.lower() in MARKUP:
            gaps.add(path+' unregistered page or component')
        for d in info['declarations']:
            d.update(consumers=info['consumers'],ownership=ownership)
    return edges,graph


def scan(root,sources,pages,cache=None):
    """Scan configured folders. Optional cache is private to one trusted workspace and parser version."""
    require(sources and pages,'Identify sources and pages before scanning.')
    require(all(isinstance(name,str) and all(part not in SKIP for part in name.split('/')) for name in sources),
            'Choose application sources.')
    gaps=set()
    files=_walk(Path(root).resolve(),sources,cache if cache is not None else {},gaps)
    edges,graph=_graph(files,sources,pages,gaps)
    records=[{k:v for k,v in info.items() if k not in ('content','declarations','tags','names','links')}
             for info in files.values()]
    declarations=[d for info in files.values() for d in info['declarations']]
    findings=[]
    edits=[]
    components=defaultdict(set)
    tokens={}
    keys={}
    blocks={}
    families=defaultdict(list)
    usages=defaultdict(set)
    selectors={}
    conditional={}
    unit_examples={}
    owners={}
    visible=set()

    def flag(d,kind,recommendation,related=(),classification='review',severity='medium',**details):
        path=d['path']
        peers=[d.get('id',path),*related]
        item=dict(id=_identity(kind,peers),kind=kind,path=path,line=d.get('line',1),
                  property=d.get('property',''),selector=d.get('selector',''),consumers=d['consumers'],
                  severity=severity,classification=classification,related=peers,
                  recommendation=recommendation,**details)
        findings.append(item)
        return item['id']

    def token(name):
        return tokens.setdefault(name,dict(definitions=[],references=[],consumers=set(),dependencies=[]))

    for path,info in files.items():
        visible.update(info['tags'])
        seen=set()
        for i,record in enumerate(info['imports']):
            line=dict(info,line=record['line'])
            if record['late']:
                flag(line,'late-import','Move stylesheet imports before ordinary CSS rules.',[i])
            if record['identity'] in seen:
                flag(line,'duplicate-import','Check layer and media conditions before consolidating imports.',[i])
            seen.add(record['identity'])
        if info['sheet'] and not info['consumers']:
            flag(info,'orphaned-stylesheet','Check lazy routes and entry points before removal.',classification='unverified')
        for kind,names in info['names'].items():
            for name in sorted(set(names)):
                families[kind].append((name,info))

    for d in declarations:
        path,selector,ctx,prop,value=(d[k] for k in ('path','selector','context','property','value'))
        source=files[path]
        if selector!='@font-face' and prop in ('font','font-family','animation','animation-name'):
            usages[prop.split('-')[0]].update(re.findall(r'[\w-]+',value))
            usages[prop.split('-')[0]].add(value.strip('\"\''))
        components[selector].update(d['consumers'])
        area=(ctx,selector)
        earlier=selectors.get(area)
        if (earlier and (earlier['path'],earlier['block'])!=(path,d['block']) and
                selector not in ('@font-face','[withheld]') and set(d['consumers'])&set(earlier['consumers'])):
            flag(d,'duplicate-selector','Review cascade order before joining blocks.',[earlier['id']])
        selectors[area]=d
        pair=(selector,prop)
        prior_context=conditional.get(pair)
        if (prior_context and ctx!=prior_context['context'] and value!=prior_context['value'] and
                set(d['consumers'])&set(prior_context['consumers'])):
            flag(d,'conditional-override','Compare overlapping layers, media, themes and container states.',
                 [prior_context['id']])
        conditional[pair]=d
        unit=re.fullmatch(r'-?(?:[0-9]+[.])?[0-9]+(px|rem|em|pt|vw|vh|%)',value)
        if unit:
            old=unit_examples.get(pair)
            if old and old[0]!=unit[1]:
                flag(d,'mixed-units','Check scaling intent before converting units.',[old[1]])
            unit_examples[pair]=(unit[1],d['id'])
        if selector in ('*','html','body') and len(d['consumers'])>1 and not prop.startswith('--'):
            flag(d,'global-scope','Check inherited and unrelated consumers before changing this global rule.',
                 severity='low')
        if selector in owners and owners[selector]['ownership']!=d['ownership'] and (
                'third-party' in (owners[selector]['ownership'],d['ownership'])):
            flag(d,'vendor-override','Check framework defaults and application override order.',[owners[selector]['id']])
        owners[selector]=d
        if prop.startswith('--'):
            t=token(prop)
            t['definitions'].append(d['id'])
            for name in d['tokens']:
                if name not in t['dependencies']:
                    t['dependencies'].append(name)
        for name in d['tokens']:
            t=token(name)
            t['references'].append(d['id'])
            t['consumers'].update(d['consumers'])

        key=(ctx,selector,prop)
        block=(path,d['block'],prop)
        prior=blocks.get(block)
        previous=keys.get(key)
        if prior and (prior['value'],prior['important'])==(value,d['important']) and value!='[withheld]':
            allowed=(source['kind']=='css' and source['ownership'] in ('application-owned','shared')
                     and d['consumers'] and not source['gaps'] and not ctx and not selector.startswith('@')
                     and not prop.startswith('--') and not d['important']
                     and re.fullmatch(r'[\w.# :>,+~-]+',selector)
                     and re.fullmatch(r'[\w.#% -]+',value))
            identifier=flag(prior,'duplicate-declaration','Compare both declarations and verify a removal.',
                            [d['id']],classification='candidate' if allowed else 'protected')
            if allowed:
                begin,stop=prior['start'],prior['end']
                edits.append(dict(id=identifier,kind='duplicate-declaration',path=path,start=begin,end=stop,
                                  before=source['content'][begin:stop],after=''))
        elif previous and set(d['consumers']) & set(previous['consumers']):
            if previous['value']==value and previous['important']==d['important']:
                flag(d,'repeated-declaration','Check for an intentional override across blocks.',[previous['id']])
            else:
                winner=None
                if not ctx and previous['path']==path:
                    winner=(previous if previous['important'] and not d['important'] else d)['id']
                flag(d,'competing-values','Inspect the rendered cascade, fallbacks and applicable exceptions.',
                     [previous['id']],candidateWinner=winner,
                     basis='importance or source order within one stylesheet' if winner else 'render required')
        blocks[block]=keys[key]=d
        if d['important']:
            flag(d,'important','Check if an approved override requires importance.')
        if d['inline']:
            flag(d,'inline-style','Review the inline value against the shared component.')
        named=(prop in ('color','background','fill','stroke') or prop.endswith('-color')) and (
            value.lower() not in ('inherit','currentcolor','unset','initial','revert','none','transparent')
            and re.fullmatch('[a-zA-Z]+',value))
        if not prop.startswith('--') and not d['tokens'] and (named or re.search(
                r'#[\da-fA-F]{3,8}\b|\d(?:px|em|rem|pt)\b|(?:rgb|hsl)a?\(',value)):
            flag(d,'hardcoded-value','Check for an existing approved semantic token.',severity='low')
        if prop.startswith(('-moz-','-ms-','-webkit-','-o-')):
            flag(d,'vendor-prefix','Check supported browsers before removing compatibility rules.')
        if selector.count('#')>1 or len(re.findall(r'\.[\w-]+|:[\w-]+|\[',selector))>4:
            flag(d,'high-specificity','Review selector scope and specificity.')
        if len(selector.split())>5:
            flag(d,'deep-selector','Review selector nesting.')
        if re.fullmatch(r'\.[\w-]+',selector) and selector not in visible:
            flag(d,'unused-selector','Check dynamic, conditional and protected states.',classification='unverified')
        if any(x[1]==',' and not value[x.end():].strip().strip(')') for x in VAR.finditer(value)):
            flag(d,'empty-fallback','Verify whether an empty substitution is intentional.')

    # References are independent of textual order. Propagate downstream use to upstream tokens.
    dependencies={name:t['dependencies'] for name,t in tokens.items()}
    order=_order(tokens,dependencies,gaps,'circular token')
    for name in reversed(order):
        for dep in dependencies[name]:
            tokens[dep]['consumers'].update(tokens[name]['consumers'])
    cycles={g.split()[0] for g in gaps if g.endswith(' circular token')}
    for d in declarations:
        key=d['property']
        if key in cycles:
            flag(d,'circular-token','Resolve the cycle in the active theme.',severity='high')
        if key.startswith('--') and not tokens[key]['references']:
            flag(d,'unused-token','Check external and runtime token consumers.',classification='unverified')
        for name in sorted({m[1] for m in VAR.finditer(d['value']) if m[2]==')'}):
            if not tokens[name]['definitions']:
                flag(d,'undefined-token','Check missing definitions and inherited values.',[name],severity='high')
    for t in tokens.values():
        t['consumers']=sorted(t['consumers'])
    for family,items in families.items():
        for name,info in items:
            if name!='[withheld]' and name not in usages[family]:
                flag(info,'unused-'+family,'Verify all states before cleanup.',[_identity(name)],classification='unverified')
    # Incomplete coverage may hide consumers. Never publish an actionable edit in that state.
    if gaps:
        edits.clear()
        for item in findings:
            if item['classification']=='candidate':
                item['classification']='unverified'
    sheets=[s for s in records if s['sheet']]
    metrics=dict(stylesheets=len(sheets),ownedStylesheets=sum(s['ownership'] not in ('generated','third-party') for s in sheets),
                 declarations=len(declarations),selectors=len(components),tokens=sum(bool(t['definitions']) for t in tokens.values()),
                 cssBytes=sum(s['bytes'] for s in sheets),gzipBytes=sum(s['gzipBytes'] for s in sheets),
                 duplicates=sum(f['kind']=='duplicate-declaration' for f in findings),candidates=len(edits))
    return dict(schema=VERSION,sources=records,declarations=declarations,findings=findings,edits=edits,
                gaps=sorted(gaps),edges=edges,pages=graph,tokens=tokens,metrics=metrics,
                components={key:sorted(consumers) for key,consumers in components.items()},
                revision=digest([VERSION,records,pages]))
