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
CLASS_HINTS = (
    ('07',{'validation','invalid','error'}),
    ('09',{'backdrop','modal','sheet'}),
    ('10',{'upload','attachment'}),
    ('08',{'empty','skeleton','sync','loading'}),
    ('06',{'pagination','range','filter','sort'}),
    ('04',{'drawer','accordion','expander'}),
    ('13',{'print','email','export'}),
    ('12',{'touch','contrast','theme'}),
    ('11',{'duration','distance','currency','measurement'}),
    ('03',{'truncate','ellipsis','overflow'}),
    ('01',{'icon','swatch','typeface','typography'}),
)


def _action_family(text):
    if text in ('read more','show more','show less') or text.startswith('view ') and text.endswith(' details'):
        return '04'

    if text in ('reduce motion','reduced motion','high contrast','dark mode','light mode','increase text size','decrease text size'):
        return '12'
    elif text.startswith(('print ', 'email receipt', 'email invoice', 'export ', 'download pdf')):
        return '13'
    elif text.startswith(('back to ', 'return to ')):
        return '02'
    elif text in ('close dialog','dismiss dialog','close modal'):
        return '09'
    return '05'


def _purpose(tag, fields, family):
    """Structural hints only. Do not authorize actions from markup or store page text."""
    if family in ('09','14') or fields.get('role') in ('alert','status','grid','treegrid') or '-' in tag:
        return family
    role=(fields.get('role') or '').casefold()
    classes=set((fields.get('class') or '').casefold().split())
    label=(fields.get('aria-label') or '').casefold()
    style=(fields.get('style') or '').casefold()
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
        words={word for name in classes for word in re.split('[-_]+',name)}
        if not family and words & {'simulator','widget','visualizer'}:
            return '14'
        for key,hints in CLASS_HINTS:
            if key=='01' and family:
                continue
            if hints & words:
                return key
    if tag in ('span','i','div','strong') and style:
        declarations={item.partition(':')[0].strip() for item in style.split(';')}
        if 'font-size' in declarations and '%' in style:
            return '12'
        if declarations & {'color','padding','border-radius','font-family','letter-spacing'}:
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


class _Inventory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items=[]
        self.action=None

    def handle_endtag(self,tag):
        if tag not in ('span','strong','em','b','i'):
            self.action=None

    def handle_data(self,data):
        if self.action is None:
            return
        text=' '.join(data[:160].casefold().split())
        if not text:
            return
        self.action['family']=_action_family(text)
        self.action=None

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
        if tag not in ('span','strong','em','b','i'):
            self.action=None
        family=_purpose(tag,fields,family)
        if family:
            self.items.append(dict(family=family,tag=tag))
            if family=='05' and tag in ('a','button') and not fields.get('aria-label'):
                self.action=self.items[-1]


def inventory(html):
    parser=_Inventory()
    parser.feed(html)
    parser.close()
    counts=Counter()
    for item in parser.items:
        counts[item['family']]+=1
        item['occurrence']=counts[item['family']]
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
        items=inventory(source.read_text(encoding='utf8'))
        for item in items:
            if item['family']=='14':
                unknowns.add('Unmapped control '+state.digest(item['tag'])[:12])
        candidates.extend(items)
    return dict(candidates=candidates,unknowns=sorted(unknowns),
                contexts=[state.context(plan,p) for p in plan['pages']])
