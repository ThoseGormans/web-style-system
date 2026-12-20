"""Comparison of authorized, fixed-condition raster tiles. Never writes approvals."""
from io import BytesIO
from hashlib import sha256

from verify_layout import number
from verify_state import atomic, file_hash, local, require


def box(rect):
    return (isinstance(rect,list) and len(rect)==4 and all(number(x) for x in rect)
            and rect[2]>0 and rect[3]>0)


def overlaps(a,b):
    x,y,w,h=a
    l,t,width,height=b
    return x<l+width and l<x+w and y<t+height and t<y+h


def compare_tile(folder,name,expected,actual,policy,masks,protected):
    from PIL import Image,ImageChops
    with Image.open(local(folder,expected['path'])) as ref, Image.open(local(folder,actual['path'])) as now:
        require(ref.size==now.size and ref.format==now.format=='PNG','Different raster conditions.')
        before=ref.convert('RGBA')
        after=now.convert('RGBA')
    bands=ImageChops.difference(before,after).split()
    mask=bands[0]
    for band in bands[1:]:
        mask=ImageChops.lighter(mask,band)
    mask=mask.point(lambda x:255 if x else 0)
    original=mask.histogram()[255]
    for exclusion in masks:
        rect=exclusion['rect']
        reason=exclusion['reason']
        require(box(rect) and all(type(v)==int for v in rect) and isinstance(reason,str) and reason.strip()
                and protected and all(box(p) and not overlaps(p,rect) for p in protected),'Unsafe exclusion.')
        x,y,w,h=rect
        require(x>=0 and y>=0 and x+w<=mask.width and y+h<=mask.height,'Exclusion outside view.')
        mask.paste(0,(x,y,x+w,y+h))
    count=mask.histogram()[255]
    region=mask.getbbox()
    changed=None
    if region:
        l,t,r,b=region
        changed=[l,t,r-l,b-t]
    preview=after.convert('L').convert('RGB')
    preview.paste((204,0,85),mask=mask)
    buf=BytesIO()
    preview.save(buf,'PNG')
    dest=local(folder,name)
    atomic(dest,buf.getvalue())
    return dict(changed=count,ignored=original-count,region=changed,
                diff=dict(path=name,sha256=file_hash(dest)),current=actual,reference=expected,
                exceeds=count>policy['pixels'])


def copy_reference(root,folder,name,image,size):
    from PIL import Image
    source=local(root,image['path'])
    require(not image.get('unavailable') and source.suffix.lower()=='.png'
            and source.stat().st_size<=32*1024*1024,'Expected local PNG.')
    data=source.read_bytes()
    require(sha256(data).hexdigest()==image['sha256'],'Unapproved reference bytes.')
    with Image.open(BytesIO(data)) as raster:
        require(raster.size==size and raster.format=='PNG' and not raster.is_animated,'Invalid scroll frame.')
        raster.verify()
    # A valid chunk checksum does not guarantee decodable pixels.
    with Image.open(BytesIO(data)) as raster:
        raster.load()
    atomic(local(folder,name),data)
    return dict(path=name,sha256=image['sha256'])


def compare(root,folder,stem,page,ref,pair,policy,facts):
    try:
        require(isinstance(policy,dict) and type(policy.get('pixels'))==int and policy['pixels']>=0
                and number(policy.get('geometry')) and policy['geometry']>=0,'Specify approved tolerances.')
        require(ref and pair.get('reference') and ref.get('engineVersion')==page['engineVersion']
                and facts.get('font') and facts['font']==ref.get('font')
                and box(ref.get('bounds')) and box(facts.get('bounds')),'Missing comparison conditions.')
        masks=policy.get('ignore',[])
        require(isinstance(masks,list) and (not masks or (page['context']['scale']==1
                and len(page['images'])==1 and ref.get('protected') and facts.get('protected')
                and all(m.get('selector') and m.get('reason') for m in masks)
                and [m['rect'] for m in masks]==facts.get('dynamic')==ref.get('dynamic'))),
                'Review dynamic content separately.')
        protected=[ref['bounds'],facts['bounds'],*ref.get('protected',[]),*facts.get('protected',[])]
        delta=[a-b for a,b in zip(facts['bounds'],ref['bounds'])]
        tiles=[]
        missing=[]
        extras=ref.get('scrollImages',{})
        shortened=sorted(set(extras)-{str(y) for y in page['offsets'][1:]})
        ctx=page['context']
        size=tuple(round(ctx['viewport'][k]*ctx['scale']) for k in ('width','height'))
        for i,(actual,y) in enumerate(zip(page['images'],page['offsets'])):
            expected=pair['reference']
            if i:
                try:
                    expected=copy_reference(root,folder,f'{stem}-ref-{i}.png',extras[str(y)],size)
                except (OSError,ValueError,KeyError,TypeError):
                    missing.append(y)
                    continue
            tile=compare_tile(folder,f'{stem}-diff-{i}.png',expected,actual,policy,masks,protected)
            tile['offset']=y
            tiles.append(tile)
        exceeds=any(t['exceeds'] for t in tiles) or any(abs(v)>policy['geometry'] for v in delta)
        status='Adjust' if exceeds or shortened else 'Unverified' if missing else 'Match'
        return dict(schema='visual/1',status=status,tiles=tiles,missing=missing,delta=delta,
                    changed=sum(t['changed'] for t in tiles),ignored=sum(t['ignored'] for t in tiles),
                    diff=tiles[0]['diff'],bounds=facts['bounds'],expected=ref['bounds'],font=facts['font'],
                    policy=policy,shortened=shortened,reason='Review reduced scroll coverage.' if shortened else
                    'Review changed pixels and geometry.' if exceeds else
                    'Supply missing scroll references.' if missing else 'Within approved tolerances.')
    except (OSError,ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError):
        return dict(schema='visual/1',status='Unverified',tiles=[],reason='Check approved images, fonts, bounds and exclusions.')


def combine(item):
    visual=item.get('visual')
    access=item.get('access',[])
    results=([visual] if visual else [])+access
    if not results:
        return
    item['baseOutcome']=item['outcome']
    outcomes=[r['status'] for r in results]+[item['outcome']]
    item['outcome']=next(k for k in ('Adjust','Unverified','Match') if k in outcomes)
    notes=[]
    if visual:
        notes.append(visual['reason'])
    for result in access:
        if result['status']!='Match':
            notes.append(result['criterion']+' '+result['status']+' '+result['action'])
    item['reason']=' '.join([*notes,item['reason']])
