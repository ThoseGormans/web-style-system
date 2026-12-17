"""V11.2 exact comparison of authorized, local, full-page PNG captures.

The coordinator must supply the expected digest from its protected review record.
Only use sanitized fixtures. Never use a page-supplied approval or execute page code.
"""
from hashlib import sha256
from io import BytesIO
import json
from math import ceil, floor
from pathlib import Path

import verify_buttons
from verify_layout import number
from verify_state import atomic, digest, load, local, new_id, require, save, scan_private, state_bytes


STYLE_KEYS = """display visibility opacity color background-color font-family font-size
font-weight font-style line-height letter-spacing text-align text-overflow white-space
text-transform word-break overflow-wrap direction writing-mode width height box-sizing
min-width min-height max-width max-height padding-left padding-right padding-top padding-bottom
margin-left margin-right margin-top margin-bottom gap align-items justify-content flex-direction
flex-wrap grid-template-columns grid-template-rows border-top border-bottom border-left
border-right border-radius box-shadow text-shadow outline outline-offset position z-index
overflow-x overflow-y transform pointer-events object-fit transition-duration animation-duration""".split()

# No visible strings, attributes containing text, URL values, class names, form values or IDs.
MEASURE = '(() => {\n' + verify_buttons.measurement() + '\nconst keys=' + json.dumps(STYLE_KEYS) + r""";
const root=document.documentElement;
const nodes=[document.body,...document.body.querySelectorAll('*')];
const indices=new Map(nodes.map((n,i)=>[n,'e'+i]));
const items=nodes.map(n=>{
  const b=n.getBoundingClientRect(), s=getComputedStyle(n);
  const ys=new Set();
  for(const t of n.childNodes){
    if(t.nodeType!==3||!t.data.trim())continue;
    const range=document.createRange();
    range.selectNodeContents(t);
    for(const r of range.getClientRects())if(r.width>0&&r.height>0)ys.add(r.top);
  }
  const styles=Object.fromEntries(keys.map(k=>[k,s.getPropertyValue(k)]));
  const item={id:indices.get(n),tag:n.localName,parent:indices.get(n.parentElement)||null,
    box:[b.x+scrollX,b.y+scrollY,b.width,b.height],styles,lines:ys.size,
    overflow:[Math.max(0,n.scrollWidth-n.clientWidth),Math.max(0,n.scrollHeight-n.clientHeight)],
    focus:document.activeElement===n,tab:n.tabIndex,
    disabled:n.matches(':disabled,[aria-disabled="true"]'),hidden:n.matches('[hidden],[aria-hidden="true"]'),
    expanded:n.matches('[aria-expanded="true"]'),selected:n.matches(':checked,[aria-selected="true"]')};
  if(n.matches('button,[role="button"]')&&b.width&&b.height&&s.visibility==='visible'&&Number(s.opacity))
    item.button=buttonFacts(n);
  return item;
});
// A vertical scrollbar reduces the root client width, not the required screenshot width.
return {width:innerWidth,height:root.scrollHeight,viewport:[innerWidth,innerHeight],
  locale:root.lang && root.lang.length<=63 && /^[a-z]{2,8}(-[a-z0-9]{1,8})*$/i.test(root.lang)?root.lang:null,
  direction:getComputedStyle(root).direction,
  scale:devicePixelRatio,fonts:document.fonts.status,items,
  ready:document.readyState==='complete'&&scrollX===0&&scrollY===0&&root.scrollWidth<=root.clientWidth&&
    [...document.images].every(n=>n.complete&&n.naturalWidth>0)&&
    !nodes.some(n=>n.shadowRoot||n.localName==='iframe')};
})()"""


def _folder(path):
    path = Path(path).absolute()
    require(path.resolve()==path and not path.is_symlink(), 'Unsafe comparison folder.')
    return path


def _png(path, size, expected=None):
    from PIL import Image
    require(path.suffix.lower()=='.png' and path.resolve(strict=True)==path and
            path.stat().st_nlink==1 and path.stat().st_size<=32*1024*1024, 'Use an unlinked local PNG.')
    raw = state_bytes(path)
    require(expected is None or sha256(raw).hexdigest()==expected, 'Changed PNG evidence.')
    with Image.open(BytesIO(raw)) as raster:
        require(raster.format=='PNG' and raster.size==size and not raster.is_animated and
                raster.width*raster.height<=24_000_000, 'Invalid full-page capture.')
        raster.verify()
    with Image.open(BytesIO(raw)) as raster:
        return raw, raster.convert('RGBA')


def _name(x):
    return isinstance(x,str) and bool(x.strip()) and len(x)<=256


def _cases(bundle):
    require(isinstance(bundle,dict) and _name(bundle['revision']) and _name(bundle['approval']),
            'Missing revision or approval.')
    scope=bundle['required']
    require(isinstance(scope,list) and scope and all(_name(x) for x in scope) and
            len(scope)==len(set(scope)) and isinstance(bundle['captures'],list),
            'Missing or ambiguous scope.')
    cases={}
    for case in bundle['captures']:
        key=case['id']
        require(key in scope and key not in cases, 'Duplicate or unexpected comparison case.')
        if 'preview' in case:
            require(_name(case['preview']) and case['preview']==bundle.get('preview'),
                    'Do not use preview captures as applied evidence.')
        cases[key]=case
    return cases


CONDITIONS=('id','page','state','theme','engine','viewport','scale','fixture')


def _check(case):
    for key in ('id','page','state','theme','engine','fixture'):
        require(_name(case[key]), 'Incomplete capture context.')
    if 'role' in case:
        require(_name(case['role']), 'Invalid role.')
    for key in ('flows','access'):
        tests=case[key]
        require(isinstance(tests,dict) and tests and all(_name(k) and type(v) is bool for k,v in tests.items()),
                'Supply explicit interaction and accessibility results.')
    dom=case['dom']
    viewport=case['viewport']
    require(isinstance(viewport,list) and len(viewport)==2 and
            all(type(x) is int and x>0 for x in viewport) and number(case['scale']) and case['scale']>0 and
            dom['viewport']==viewport and dom['scale']==case['scale'] and dom['ready'] is True and
            dom['fonts']=='loaded', 'Capture not settled or wrong viewport.')
    require(all(type(dom[k]) is int and dom[k]>=viewport[i] for i,k in enumerate(('width','height'))),
            'Missing document extent.')
    require(isinstance(dom['items'],list) and dom['items'], 'No component measurements.')
    ancestors=set()
    for i,item in enumerate(dom['items']):
        require(item['id']=='e'+str(i) and _name(item['tag']) and
                (item['parent'] is None if i==0 else item['parent'] in ancestors) and
                isinstance(item['box'],list) and len(item['box'])==4 and all(number(x) for x in item['box']) and
                min(item['box'][2:])>=0 and type(item['lines']) is int and item['lines']>=0 and
                isinstance(item['overflow'],list) and len(item['overflow'])==2 and
                all(number(x) and x>=0 for x in item['overflow']) and
                set(item['styles'])==set(STYLE_KEYS) and all(isinstance(v,str) for v in item['styles'].values()) and
                all(type(item[k]) is bool for k in ('focus','disabled','hidden','expanded','selected')) and
                type(item['tab']) is int, 'Incomplete element measurement.')
        ancestors.add(item['id'])
        if (item['tag']=='button' and min(item['box'][2:])>0 and
                item['styles']['visibility']=='visible' and float(item['styles']['opacity'])>0):
            require('button' in item,'Missing visible button facts.')
        if 'button' in item:
            require(verify_buttons.grade(item['button'],{})['status']!='Unverified','Missing button geometry.')
    return tuple(round(dom[k]*case['scale']) for k in ('width','height'))


def _write(image,path):
    stream=BytesIO()
    image.save(stream,format='PNG')
    raw=stream.getvalue()
    atomic(path,raw)
    return sha256(raw).hexdigest()


def _bounds(item,scale):
    x,y,w,h=item['box']
    return (floor(x*scale),floor(y*scale),ceil((x+w)*scale),ceil((y+h)*scale))


def _components(image,case):
    # Store rendered component crops as pixel digests and exact source rectangles.
    # Each crop is reproducible from the retained lossless full-page image.
    for item in case['dom']['items']:
        l,t,r,b=_bounds(item,case['scale'])
        rect=(max(0,l),max(0,t),min(image.width,r),min(image.height,b))
        if rect[2]>rect[0] and rect[3]>rect[1]:
            yield dict(id=item['id'],rect=list(rect),pixels=sha256(image.crop(rect).tobytes()).hexdigest())


def _record(folder,index,case,raw,image):
    name=f'page-{index}.png'
    atomic(local(folder,name),raw)
    return {**{k:case[k] for k in (*CONDITIONS,'dom','access','flows')},
            **({'role':case['role']} if 'role' in case else {}),
            'image':name,'sha256':sha256(raw).hexdigest(),'components':list(_components(image,case))}


def freeze(folder,bundle):
    """Create one immutable baseline. An existing folder, even incomplete, is never reused."""
    folder=_folder(folder)
    cases=_cases(bundle)
    require('preview' not in bundle,'A proposed preview cannot become an original baseline.')
    require(set(cases)==set(bundle['required']), 'Missing baseline cases.')
    folder.mkdir(mode=0o700,parents=True,exist_ok=False)
    baseline=dict(schema='style-baseline/1',revision=bundle['revision'],approval=bundle['approval'],
                  required=bundle['required'],captures=[])
    for index,key in enumerate(bundle['required']):
        case=cases[key]
        size=_check(case)
        require(all(case['flows'].values()) and all(case['access'].values()),
                'Resolve baseline workflow or accessibility failures first.')
        raw,image=_png(Path(case['image']),size,case.get('imageSha256'))
        baseline['captures'].append(_record(folder,index,case,raw,image))
    scan_private(baseline)
    save(local(folder,'baseline.json'),baseline)
    return digest(baseline)


def _visual(before,after,path,approved):
    from PIL import Image,ImageChops,ImageDraw
    size=max(before.width,after.width),max(before.height,after.height)
    require(size[0]*size[1]<=24_000_000,'Comparison too large.')
    images=[]
    for source in (before,after):
        full=Image.new('RGBA',size)
        full.paste(source)
        images.append(full)
    bands=ImageChops.difference(*images).split()
    mask=bands[0]
    for band in bands[1:]:
        mask=ImageChops.lighter(mask,band)
    mask=mask.point(lambda x:255 if x else 0)
    count=mask.histogram()[255]
    diff=images[1].convert('L').convert('RGB')
    diff.paste((206,0,88),mask=mask)
    for rect in approved:
        mask.paste(0,rect)
    unexpected=mask.histogram()[255]
    w,h=size
    preview=Image.new('RGB',(w*3,h+26),'white')
    draw=ImageDraw.Draw(preview)
    for i,(label,picture) in enumerate(zip(('Original','Updated','Differences'),[*images,diff])):
        draw.text((i*w+3,4),label,fill='black')
        preview.paste(picture,(i*w,26))
    return count,unexpected,_write(preview,path)


def _padding_only(before,after,rule):
    """Permit a scoped symmetric inset change within an unchanged button footprint."""
    old,new=before.get('button'),after.get('button')
    if not old or not new or verify_buttons.grade(new,{})['status']!='Match':
        return False
    if any(old[k]!=new[k] for k in old if k!='padding'):
        return False
    for i,pair in enumerate((('padding-left','padding-right'),('padding-top','padding-bottom'))):
        segment=slice(2*i,2*i+2)
        if old['padding'][segment]!=new['padding'][segment]:
            for key in pair:
                value=rule.get(key)
                if (not isinstance(value,str) or not value.endswith('px') or
                        value!=after['styles'][key] or float(value[:-2])!=new['padding'][2*i]):
                    return False
    return True


def _changes(old,new,target,counters,add):
    """Allow only explicitly authorized property transitions against a known target."""
    specs=target.get('items',{})
    if target:
        require(_name(target['approval']) and isinstance(specs,dict) and specs,
                'Bind an approved target to individual properties.')
    original=old['dom']['items']
    current=new['dom']['items']
    require(set(specs)<={c['id'] for c in original},'Unknown target element.')
    if len(original)!=len(current):
        add('structure')
    regions=[]
    for before,after in zip(original,current):
        key=before['id']
        rule=specs.get(key,{})
        require(isinstance(rule,dict) and (rule or key not in specs) and set(rule)<=set(STYLE_KEYS),
                'Missing or unknown target properties.')
        if any(before.get(k)!=after.get(k) for k in ('parent','tag','id')):
            add('structure',element=key)
        if before['box']!=after['box']:
            counters['layoutShifts']+=1
            add('geometry',element=key)
        if before.get('button')!=after.get('button') and not _padding_only(before,after,rule):
            add('button',element=key)
        for attr in ('lines','overflow'):
            if before.get(attr)!=after.get(attr):
                add(attr,element=key)
        if any(before[k]!=after[k] for k in ('focus','tab','disabled','hidden','expanded','selected')):
            add('control-state',element=key)
            counters['accessibilityRegressions']+=1
        for prop,value in before['styles'].items():
            actual=after['styles'][prop]
            if prop in rule:
                if actual!=rule[prop] or actual==value:
                    add('missed-target',element=key,property=prop)
                else:
                    regions.append(_bounds(before,old['scale']))
            elif actual!=value:
                add('computed-style',element=key,property=prop)
    return regions


def _unknown():
    return dict(passed=False,status='Unverified',metrics={},
                findings=[dict(kind='unverified-baseline')],artifacts=[])


def compare(folder,digest,bundle,allowed=None):
    """Always preserve the original. Use a separate directory for every attempt.

    allowed maps case ID to {approval, imageSha256, items: {element: {property: value}}}.
    The caller must check authority and bind expected hashes to the reviewed scope.
    Without explicit pixel approval, zero changed pixels are permitted.
    Even with authority, changed content, layout and workflow states fail this gate.
    """
    try:
        root=_folder(folder)
        require(_name(digest),'Missing baseline digest.')
        baseline=load(local(root,'baseline.json',must_exist=True),expected_digest=digest)
        require(baseline['schema']=='style-baseline/1','Unknown baseline schema.')
        originals=_cases(baseline)
        require(set(originals)==set(baseline['required']),'Missing baseline cases.')
        targets={} if allowed is None else allowed
        require(isinstance(targets,dict) and set(targets)<=set(originals),'Invalid comparison scope.')
        current=_cases(bundle)
        require(set(bundle['required'])==set(originals) and baseline['approval']==bundle['approval'],
                'Changed scope or approval.')
        destination=root.with_name(root.name+'-review-'+new_id())
        destination.mkdir(mode=0o700)
    except (KeyError,ValueError,OSError,TypeError,OverflowError):
        return _unknown()

    metrics=dict(affectedPages=len(originals),pagesCaptured=0,pagesVerified=0,equivalentPages=0,
                 unexpectedPixels=0,layoutShifts=0,functionalRegressions=0,accessibilityRegressions=0,
                 approvedDifferences=0,approvedPixels=0)
    findings=[]
    artifacts=[]
    for index,(key,old) in enumerate(originals.items()):
        def add(kind,**details):
            findings.append(dict(id=key,kind=kind,**details))

        try:
            before=_png(local(root,old['image']),_check(old),old['sha256'])[1]
            new=current[key]
            require(all(old[k]==new[k] for k in CONDITIONS) and old.get('role')==new.get('role'),
                    'Different capture conditions.')
            size=_check(new)
            require(all(old['dom'].get(k)==new['dom'].get(k) for k in ('locale','direction')),
                    'Different document language or text direction.')
            require(all(set(old[k])==set(new[k]) for k in ('flows','access')),'Missing workflow checks.')
            raw,after=_png(Path(new['image']),size,new.get('imageSha256'))
            metrics['pagesCaptured']+=1
            prior=len(findings)
            record=_record(destination,index,new,raw,after)
            scan_private(record)
            for field,counter in [('flows','functionalRegressions'),('access','accessibilityRegressions')]:
                failed=sum(not value for value in new[field].values())
                if failed:
                    metrics[counter]+=failed
                    add(field,count=failed)
            if size!=before.size:
                add('page-size')
            target=targets.get(key,{})
            require(isinstance(target,dict),'Invalid target scope.')
            regions=_changes(old,new,target,metrics,add)
            if not regions or target.get('imageSha256')!=record['sha256']:
                if target:
                    add('approved-image-mismatch')
                regions=[]
            # An expected screenshot cannot approve unrelated changes in its target rectangle.
            if len(findings)!=prior:
                regions=[]
            preview=f'compare-{index}.png'
            count,unexpected,proof=_visual(before,after,local(destination,preview),regions)
            if unexpected:
                add('pixels',count=unexpected)
            metrics['pagesVerified']+=1
            metrics['unexpectedPixels']+=unexpected
            metrics['approvedPixels']+=count-unexpected
            if not unexpected:
                metrics['approvedDifferences']+=len(regions)
            if not count and old['dom']==new['dom']:
                metrics['equivalentPages']+=1
            artifacts.append(dict(case=key,preview=preview,sha256=proof,changed=count,
                                  baseline=old['sha256'],capture=record))
        except (OSError,TypeError,AttributeError,KeyError,ValueError,OverflowError,ImportError,SyntaxError):
            add('unverified')
    metrics['unverifiedPages']=len(originals)-metrics['pagesVerified']
    unknown=metrics['unverifiedPages']>0
    metrics['visualEquivalence']=None if unknown else round(metrics['equivalentPages']*100/len(originals),2)
    if metrics['pagesVerified']==0:
        for name in ('unexpectedPixels','layoutShifts','functionalRegressions','accessibilityRegressions',
                     'approvedDifferences','approvedPixels'):
            metrics[name]=None
    result=dict(passed=not findings,status='Unverified' if unknown else ('Adjust' if findings else 'Match'),
                metrics=metrics,findings=findings,artifacts=artifacts,
                path=destination.name,baseline=digest,revision=bundle['revision'])
    if 'preview' in bundle:
        result['preview']=bundle['preview']
        result['status']='Preview' if result['passed'] else result['status']
    scan_private(result)
    save(local(destination,'report.json'),result)
    return result
