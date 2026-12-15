"""Bounded, inert HTML inventory. Structure suggests candidates, never behavior or consent."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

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


class _Inventory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.count=Counter()
        self.items=[]

    def handle_starttag(self,tag,attrs):
        fields=dict(attrs)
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
        if family:
            self.count[family]+=1
            self.items.append(dict(family=family,tag=tag,occurrence=self.count[family]))


def inventory(html):
    parser=_Inventory()
    parser.feed(html)
    parser.close()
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
