"""Bounded, inert HTML inventory. Structure suggests candidates, never behavior or consent."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re

import verify_state as state


FAMILIES = {
    '01':'h1 h2 h3 h4 h5 h6',
    '02':'nav header footer main aside',
    '03':'article figure section',
    '04':'details summary',
    '05':'button a',
    '06':'table ul ol',
    '07':'input textarea select label form fieldset',
    '08':'output progress meter',
    '09':'dialog',
    '10':'img video audio picture',
    '11':'time data',
}
TAGS={tag:key for key,words in FAMILIES.items() for tag in words.split()}


# Candidate hints only. Higher-priority semantics are resolved before class words.
CUSTOM_HINTS = {'simulator','widget','visualizer'}
CLASS_HINTS = (
    ('10',{'upload','attachment'}),
    ('07',{'validation','invalid','error'}),
    ('09',{'backdrop','modal','sheet'}),
    ('08',{'empty','skeleton','sync','loading','offline','success','retry','toast'}),
    ('06',{'pager','pagination','range','filter','sort'}),
    ('04',{'drawer','accordion','expander'}),
    ('13',{'print','email','export','pdf'}),
    ('12',{'touch','contrast','theme'}),
    ('11',{'duration','distance','currency','measurement','weight','price','amount','date','unit','number'}),
    ('03',{'truncate','ellipsis','overflow','card','gallery','summary','grid'}),
    ('01',{'icon','swatch','typeface','typography','shadow','radius','spacing'}),
)


def _action_family(text):
    if re.search(r'^(filter|sort|select all|clear filters|next page|previous page)\b|\b(only|per page)$',text):
        return '06'
    if re.search(r'^(upload|preview|remove|replace|choose|download) (an? |the )?(attached |selected |uploaded )?(file|photo|picture|attachment|image|video|audio|recording)\b',text):
        return '10'
    if re.search(r'^(retry|try again|sync now)\b',text):
        return '08'
    if re.search(r'^(show|hide|toggle|open|view) (more|less|details|menu|help|drawer)\b',text):
        return '04'
    if re.search(r'^(toggle|enable|disable|switch to) (dark|light|contrast|reduced motion|large text)\b',text):
        return '12'
    if text in ('export','download pdf','email') or text.startswith(('save as pdf','download as pdf','send by email')):
        return '13'
    if text.startswith(('save changes','cancel changes','submit form')):
        return '07'
    if text in ('go back','back','skip to content','scroll to top'):
        return '02'

    if text in ('read more','show more','show less') or text.startswith('view ') and text.endswith(' details'):
        return '04'

    if text in ('reduce motion','reduced motion','high contrast','high contrast mode','dark mode','light mode','increase text size','decrease text size'):
        return '12'
    elif text.startswith(('print ', 'email receipt', 'email invoice', 'export ', 'download pdf')):
        return '13'
    elif text.startswith(('back to ', 'return to ')):
        return '02'
    elif text in ('close dialog','dismiss dialog','close modal'):
        return '09'
    return '05'


def _context(tag, fields, family, parent):
    """Prefer explicit purpose over generic element type. Never use fixture identities."""
    role=fields.get('role')
    kind=fields.get('type')
    label=' '.join((fields.get('aria-label') or fields.get('placeholder') or '').casefold().split())
    if tag=='dialog' or role in ('alert','status','dialog','alertdialog') or 'popover' in fields or '-' in tag:
        return family
    if tag=='li' and fields.get('role') in ('menuitem','option'):
        return '04' if fields['role']=='menuitem' else '06'
    if tag=='input' and kind=='file':
        return '10'
    style='' if role else (fields.get('style') or '').casefold()
    if 'touch-action:' in style:
        return '12'
    if tag=='select' and 'required' not in fields:
        name=(fields.get('name') or '').casefold().replace('-','').replace('_','')
        if name in ('sort','orderby','filter','pagesize','perpage','limit'):
            return '06'
    if role=='option' and 'aria-selected' in fields:
        return '06'
    if tag in ('object','embed','iframe') and re.search(
            r'\b(file|attachment|photo|image|document) preview\b',
            (fields.get('title') or label).casefold()):
        return '10'
    if any((fields.get(k) or '').casefold() in ('pdf','csv','email','print','export')
           for k in ('data-output','data-export-format','data-view')):
        return '13'
    if tag=='meta' and (fields.get('name') or '').casefold() in ('viewport','color-scheme'):
        return '12'
    if tag in ('div','section','aside','main') and re.search(r'position\s*:\s*(sticky|fixed)',style):
        return '02'
    if tag in ('p','span','div') and re.search(r'(overflow-wrap|word-break)\s*:',style):
        return '03'
    if tag in ('section','div','main','aside') and re.search(r'overflow(?:-[xy])?\s*:\s*(auto|scroll)',style):
        return '02'
    if not family and re.search(r'display\s*:\s*(inline-)?grid\b',style):
        return '03'
    if tag=='link' and 'print' in (fields.get('media') or '').casefold().split():
        return '13'
    if tag=='iframe' and re.search(r'\b(print|email|pdf|export)\b',(fields.get('title') or '').casefold()):
        return '13'
    if tag=='a' and fields.get('type')=='application/pdf':
        return '13'
    if (tag=='main' and 'inert' in fields) or fields.get('data-dismiss')=='dialog':
        return '09'
    if 'popovertarget' in fields:
        return '04'
    if tag=='form' and fields.get('method')=='dialog':
        return '09'
    if tag in ('dl','dt','dd'):
        return '11' if tag=='dd' and label else '03'
    if tag=='i' and fields.get('aria-hidden')=='true' and fields.get('class'):
        return '01'
    if tag=='canvas':
        return '14'
    if role=='button' and 'aria-disabled' in fields and 'aria-expanded' not in fields:
        return '05'
    if role=='checkbox' and 'aria-checked' in fields:
        return '06'
    if role=='button' and label and 'aria-expanded' not in fields:
        return _action_family(label)
    if role in ('search','searchbox') or tag=='search' or 'aria-sort' in fields:
        return '06'
    if role in ('grid','treegrid') or tag in ('ul','ol','table'):
        if 'aria-multiselectable' in fields or parent=='search':
            return '06'
        words=set(re.split(r'[\s_-]+',(fields.get('class') or '').casefold()))
        if (tag=='table' and label) or words & {'grid','layout','gallery','cards'} or parent=='figure':
            return '03'
    if role in ('table','article','figure'):
        return '03'
    if role=='heading' or tag=='hr':
        return '01'
    if role in ('banner','main','contentinfo','complementary','tablist'):
        return '02'
    if role=='tab' and (parent=='tablist' or 'aria-controls' in fields or 'aria-selected' in fields):
        return '02'
    if role in ('menuitem','tooltip') or tag=='abbr' and 'title' in fields:
        return '04'
    if role in ('progressbar','log') or tag=='progress':
        return '10' if parent=='upload' or re.search(r'\b(upload|uploading|attachment|file)\b',label) else '08'
    if tag=='img' and re.search(r'\b(preview|fallback|unavailable)\b',(fields.get('alt') or '').casefold()):
        return '10'
    if tag=='img' and fields.get('src') and fields.get('alt') and not fields.get('onerror'):
        return '03' if parent in ('article','figure') or 'gallery' in fields['alt'].casefold().split() else family
    if tag=='input' and kind=='search' and 'required' not in fields:
        if parent=='search' or 'aria-controls' in fields or label.startswith(('search ','filter ')) or (fields.get('placeholder') or '').casefold().startswith('find '):
            return '06'
    if tag=='input' and kind in ('range','checkbox') and re.search(r'\b(zoom|contrast|motion|font size|text size|theme)\b',label):
        return '12'
    if tag=='button' and parent!='search' and kind in ('submit','reset'):
        return '07'
    if tag=='button' and parent=='dialog' and label in ('close','dismiss'):
        return '09'
    if tag in ('th','td','dd','span') and re.search(r'\b(missing|unknown|unavailable|not recorded)\b',label):
        return '11'
    if tag in ('span','div','p','output') and ('dir' in fields or any(
            k in fields for k in ('data-currency','data-unit','data-value','data-locale'))):
        return '11'
    if tag in ('embed','object','iframe') and ('pdf' in label or fields.get('type')=='application/pdf'):
        return '13'
    resolved=_purpose(tag,fields,family)
    if parent=='search' and 'required' not in fields and (
            tag in ('input','select') and resolved=='07' or
            tag=='button' and kind=='submit' and resolved=='05'):
        return '06'
    if not resolved and tag in ('span','div') and fields.get('class') and any(
            key.startswith('data-') for key in fields):
        return '14'
    return resolved


def _purpose(tag, fields, family):
    """Structural hints only. Do not authorize actions from markup or store page text."""
    if family in ('09','14') or fields.get('role') in ('alert','status','grid','treegrid') or '-' in tag:
        return family
    role=(fields.get('role') or '').casefold()
    classes=set((fields.get('class') or '').casefold().split())
    label=(fields.get('aria-label') or '').casefold()
    style='' if role else (fields.get('style') or '').casefold()
    if role in ('tablist','navigation') or tag=='ol' and label.startswith('breadcrumb'):
        return '02'
    if tag=='nav' and label.startswith('pagination'):
        return '06'
    if role in ('menu','menubar') or tag=='menu':
        return '04'
    if tag=='input' and fields.get('type') in ('submit','reset','button','image'):
        return '05'
    if 'aria-keyshortcuts' in fields or 'data-theme' in fields:
        return '12'
    if 'aria-busy' in fields:
        return '08'
    if tag=='a' and (fields.get('href') or '').lower().startswith('mailto:'):
        return '13'
    if tag in ('td','th','span') and ('data-missing' in fields or 'lang' in fields):
        return '11'
    if role=='tab':
        return '02'
    if tag in ('button','a','input','select','progress'):
        if (classes & {'skip-link','skip-nav'} or
                re.search(r'\b(reduce motion|text size|font size|color theme|colour theme|high contrast)\b',label)):
            return '12'
        if 'download' in fields or 'window.print(' in (fields.get('onclick') or ''):
            return '13'
        if fields.get('type')=='file' or classes & {'remove-file','file-upload'} or 'upload progress' in label:
            return '10'
        if ('aria-expanded' in fields and fields.get('aria-controls') or
                fields.get('aria-haspopup') in ('true','menu') or 'read-more' in classes):
            return '04'
        if 'modal-close' in classes or label in ('close dialog','dismiss dialog'):
            return '09'
        if ('required' not in fields and
                (fields.get('rel') in ('next','prev') or
                 re.search(r'^(filter|sort|select all)\b|\bper page\b',label))):
            return '06'
    if role=='tooltip':
        return '04'
    if classes:
        if classes & {'missing-value','missing-data'}:
            return '11'
        if classes & {'no-results','no-data','no-matches'}:
            return '08'
        words={word for name in classes for word in re.split('[-_]+',name)}
        if words & {'file','image','media','photo','video'} and words & {'preview','missing','unavailable','fallback','remove','upload','error'}:
            return '10'
        if not family and words & CUSTOM_HINTS:
            return '14'
        for key,hints in CLASS_HINTS:
            if key=='01' and family:
                continue
            if hints & words:
                return key
    if tag in ('span','i','div','strong','p') and style:
        declarations={item.partition(':')[0].strip() for item in style.split(';')}
        if 'font-size' in declarations and '%' in style:
            return '12'
        if declarations & {'color','padding','border-radius','font-family','letter-spacing','font','box-shadow','font-size','font-weight'}:
            return '01'
    if tag=='kbd':
        return '12'
    if tag=='bdi':
        return '11'
    if tag in ('p','span') and 'text-overflow' in style:
        return '03'
    if tag in ('small','strong') or tag in ('i','span') and (role=='img' or 'background-color' in style):
        return '01'
    return _action_family(label.strip()) if family=='05' else family


# Classify one style block as one source opportunity, not a computed-style result.
# Mask strings and comments so page text and URLs are never treated as rules.
_CSS_NOISE = re.compile(r"""/\*.*?(?:\*/|\Z)|"(?:\\.|[^"\\])*(?:"|\Z)|'(?:\\.|[^'\\])*(?:'|\Z)""", re.S)


def _style_family(source):
    css=source.casefold()
    if '{' not in css:
        return None
    if re.search(r'@media\s+print\b|@page\b',css):
        return '13'
    if '::backdrop' in css:
        return '09'
    if re.search(r'text-size-adjust|prefers-|forced-colors|:focus-visible\b|[(]\s*(?:any-)?(?:pointer|hover)\s*:|\btouch-action\s*:',css):
        return '12'
    if re.search(r'\b(?:text-overflow|overflow-wrap|word-break|line-clamp|grid-template-columns)\s*:',css):
        return '03'
    if re.search(r'\b(?:position\s*:\s*(?:fixed|sticky)|scroll-snap-type\s*:)',css):
        return '02'
    if re.search(r'@keyframes\b|\b(?:font|line-height|letter-spacing|color|background|padding|margin|border|gap|animation|transition|box-shadow|opacity)(?:-[a-z]+)*\s*:',css):
        return '01'
    return None


def _text_family(text):
    """Recognize bounded, standalone states. Never retain or execute the text."""
    if re.fullmatch(r'[+-]?(?:[$€£¥]\s*[\d., ]+|\d+(?:[.,]\d+)?\s*(?:mm|cm|m|km|g|kg|lb|oz|km/h|mph|°[cf]|%))', text):
        return '11'
    if re.match(r'^(offline\b|connection lost\b|no (?:results|matching|matches)\b|pending sync\b)', text):
        return '08'
    if re.match(r'^(attachment|image|file|preview) (unavailable|missing|not found)\b', text):
        return '10'
    if re.match(r'^(showing )?\d+\s*[-–]\s*\d+ of \d+', text):
        return '06'
    return None


class _Inventory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items=[]
        self.unmapped=set()
        self.ids={}
        self.links=[]
        self.frames=[]
        self.text_target=None
        self.styles={}
        self.open_tags=Counter()
        self.action=None

    def handle_endtag(self,tag):
        self.text_target=None
        if self.open_tags.get(tag):
            for index in range(len(self.frames)-1,-1,-1):
                if self.frames[index]['tag']==tag:
                    for removed in self.frames[index:]:
                        self.open_tags[removed['tag']]-=1
                    del self.frames[index:]
                    break
        if tag not in ('span','strong','em','b','i'):
            self.action=None

    def handle_data(self,data):
        if self.cdata_elem in ('style','script'):
            if self.cdata_elem=='style':
                css=_CSS_NOISE.sub(' ',data[:65536])
                family=_style_family(css)
                if family:
                    row=dict(family=family,tag='style')
                    self.items.append(row)
                    # Associate only single, simple selectors. Leave complex CSS as
                    # a standalone hint rather than guessing computed cascade results.
                    selectors=re.findall(r'(?:^|[{}])\s*([.#]?[a-zA-Z][\w-]*)\s*(?=\{)',css)
                    if len(selectors)==1 and css.count('{')==1+css.count('@media'):
                        selector=selectors[0]
                        if selector[0] not in '.#':
                            selector=selector.casefold()
                        self.styles[selector]=row
            return
        if self.frames and self.frames[-1]['text'] is None and data.strip():
            self.frames[-1]['text']=' '.join(data[:160].casefold().split())
        if self.text_target and data.strip():
            tag,row,localized=self.text_target
            self.text_target=None
            family=_text_family(' '.join(data[:160].casefold().split()))
            if not family and localized and re.fullmatch(r'[+-]?[0-9][0-9.,\s]*',data[:160].strip()):
                family='11'
            if family and row:
                row['family']=family
            elif family:
                self.items.append(dict(family=family,tag=tag))
        if self.action is None:
            return
        text=' '.join(data[:160].casefold().split())
        if not text:
            return
        suggestion=_action_family(text)
        if self.action['family']=='05' or suggestion=='02' or suggestion=='12' and self.action['family']=='14':
            self.action['family']=suggestion
        self.action=None

    containers={'article','figure','form','search','dialog','fieldset','div','section',
                'label','select','nav','li','ul','ol','svg','dl','span','table'}

    def _related(self, tag, family, fields):
        if not self.frames:
            return family
        parent=self.frames[-1]
        group=parent['tag']
        text=parent['text'] or ''
        row=parent['row']
        if family in ('09','14') or group=='label' and row['family']!='07':
            return family
        if group=='label' and family=='07' and 'required' in fields:
            return family
        if group=='label' and tag in ('select','input','progress'):
            if family=='10' or re.search(r'\b(uploading|upload|attachment|file)\b',text):
                row['family']='10'
            elif re.search(r'\b(theme|contrast|zoom|text size|motion)\b',text):
                row['family']='12'
            elif re.search(r'\b(filter|sort|per page|page size|search)\b',text):
                row['family']='06'
            if row['family'] in ('06','10','12') and family in ('07','08'):
                return row['family']
        if group=='select' and tag=='option' and row['family'] in ('06','12'):
            return row['family']
        if group=='form' and row['family']=='09' and tag=='button':
            return '09'
        if group=='nav' and tag=='a' and family=='05' and not (fields.get('href') or '').startswith('#'):
            return row['family']
        if group=='section' and row['family']=='03' and tag=='button' and re.search(r'\b(unable|failed|offline|error)\b',text):
            row['family']='08'
        if group=='figure' and tag=='figcaption' and parent.get('image'):
            return parent['image']['family']
        if group=='dl' and tag=='dd' and family=='11' and parent.get('term'):
            parent['term']['family']='11'
        if group=='table' and tag=='caption':
            parent['caption']=True
        if group=='table' and parent.get('caption') and tag in ('tr','th','td') and not family:
            if row['family']=='06':
                row['family']='03'
            return '03'
        if group=='svg' and tag=='use' and row:
            return row['family']
        if group in ('ol','ul') and tag=='li' and row['family']=='03':
            return '03'
        if group=='article' and tag=='p' and not family:
            return '03'
        return family

    def close(self):
        super().close()
        for row, relation, key in self.links:
            target=self.ids.get(key)
            if not target:
                continue
            if relation=='for':
                if target['tag']=='select' and target['family']=='07' and not target.get('required'):
                    purpose=row.get('text') or ''
                    if re.search(r'\b(filter|sort|per page|page size)\b',purpose):
                        target['family']='06'
            elif relation=='aria-describedby':
                if row['family']=='07' and target['family'] in ('01','07') and target['tag'] in ('small','span','p'):
                    target['family']='07'
                elif row['family']=='05' and target['family']=='04':
                    row['family']='04'
            elif row['family']=='04' and (target['family'] in (None,'03','06') or relation=='popovertarget' and target['tag']=='div'):
                target['family']='04'
        self.items=[item for item in self.items if item['family'] and not item.get('linked')]
        for item in self.items:
            item.pop('required',None)


    def handle_starttag(self,tag,attrs):
        fields=dict(attrs)
        for key in ('role','type','rel','aria-haspopup'):
            if key in fields:
                fields[key]=(fields[key] or '').casefold()
        family=TAGS.get(tag)
        if tag=='html' and (fields.get('lang') or fields.get('dir')):
            family='12'
        elif tag=='iframe' and (fields.get('title') or '').lower().split()[:1]==['print']:
            family='13'
        elif '-' in tag:
            family='14'
        elif fields.get('role') in ('grid','treegrid'):
            family='06'
        elif fields.get('role') in ('alert','status'):
            family='08'
        elif fields.get('role') in ('dialog','alertdialog') or 'popover' in fields:
            family='09'
        elif not family and ('aria-expanded' in fields or fields.get('role') in ('button','tab','treeitem','switch','slider','combobox','menuitem')):
            family='14'
        # A likely purpose cannot prove that an unfamiliar control is safe.
        if family=='14' or (not family and CUSTOM_HINTS.intersection(
                re.split(r'[\s_-]+',(fields.get('class') or '').casefold()))):
            self.unmapped.add(tag)
        if tag not in ('span','strong','em','b','i'):
            self.action=None
        parent=self.frames[-1]['scope'] if self.frames else None
        family=self._related(tag,_context(tag,fields,family,parent),fields)
        self.text_target=None
        if self.styles and tag not in ('style','script','link','meta') and family in (None,'01','02','03'):
            selectors=[tag, '#'+(fields.get('id') or '')]
            selectors.extend('.'+name for name in (fields.get('class') or '').split())
            matches=[self.styles[key] for key in selectors if key in self.styles]
            if len(matches)==1 and not fields.get('role') and (tag not in ('nav','header','footer','main','aside') or family==matches[0]['family']):
                family=matches[0]['family']
                matches[0]['linked']=True
        row=dict(family=family,tag=tag) if family else None
        if (not family and tag in ('span','div','p','li') or tag=='strong' and family=='01') and not fields.get('role'):
            self.text_target=(tag,row,'lang' in fields)
        key=fields.get('id')
        if key and tag=='div' and 'hidden' in fields and row is None:
            row=dict(family=None,tag=tag)
            self.text_target=None
        if key and tag=='select' and 'required' in fields:
            row['required']=True
        if key:
            self.ids[key]=None if key in self.ids else row
        if row:
            self.items.append(row)
            if self.frames and tag in ('img','dt'):
                self.frames[-1]['image' if tag=='img' else 'term']=row
            for relation in ('aria-controls','aria-describedby','popovertarget'):
                if fields.get(relation):
                    self.links.append((row,relation,fields[relation]))
        if tag in self.containers:
            scope=tag if tag in ('article','figure','search','form','dialog') else parent
            if fields.get('role') in ('search','dialog','tablist'):
                scope=fields['role']
            elif 'upload' in (fields.get('class') or '').casefold().split():
                scope='upload'
            self.frames.append(dict(tag=tag,row=row,text=None,scope=scope))
            self.open_tags[tag]+=1
            if tag=='label' and fields.get('for'):
                self.links.append((self.frames[-1],'for',fields['for']))
        if row and not fields.get('aria-label') and (
                fields.get('role')=='switch' or
                family=='05' and tag in ('a','button') or
                family=='06' and tag=='a' and fields.get('rel')=='prev'):
            self.action=row


def inventory(html, *, unknowns=None):
    parser=_Inventory()
    parser.feed(html)
    parser.close()
    counts=Counter()
    for item in parser.items:
        counts[item['family']]+=1
        item['occurrence']=counts[item['family']]
        if item['family']=='14':
            parser.unmapped.add(item['tag'])
    if unknowns is not None:
        unknowns.update('Unmapped control '+state.digest(tag)[:12] for tag in parser.unmapped)
    return parser.items


def discover(root,plan):
    """Read only files already inside the approved source boundary. Never follow links."""
    snapshot=state.snapshot(root,plan)
    mapped={page['file'] for page in plan['pages']}
    candidates=[]
    unknowns=set()
    for path in snapshot['files']:
        ext=Path(path).suffix.lower()
        if ext in ('.jsx','.tsx','.svelte','.vue','.astro','.hbs','.mdx'):
            unknowns.add('Dynamic template needs mapping')
        if ext not in ('.html','.htm'):
            continue
        if path not in mapped:
            unknowns.add('New page needs scope review')
        source=state.local(root,path,must_exist=True)
        if source.stat().st_size>2_000_000:
            unknowns.add('Large source needs review')
            continue
        items=inventory(source.read_text(encoding='utf8'),unknowns=unknowns)
        candidates.extend(items)
    return dict(candidates=candidates,unknowns=sorted(unknowns),
                contexts=[state.context(plan,p) for p in plan['pages']])
