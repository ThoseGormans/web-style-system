"""Validate the independent button inventory and project reviewed Phase 1 mappings."""
from hashlib import sha256
import re

from worksheet_io import scan_private
from worksheet_rules import COMPONENT_PROPERTIES


REQUIRED=set("""
    color background-color font-family font-size font-weight line-height text-align display width height
    align-items justify-content padding-left padding-right padding-top padding-bottom
""".split())
STYLES=REQUIRED | COMPONENT_PROPERTIES | {'border-color','aspect-ratio'}
INPUTS=('button','submit','reset','image')
SELECTOR=re.compile(r'html(?: > ([a-z][a-z0-9-]{0,63}):nth-of-type\([1-9][0-9]{0,8}\))+')
IDENT=re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}')
FIELDS={'selector','styles','tag','role','inputType','visible'}


def require(condition):
    if not condition:
        raise ValueError('Review the complete button inventory and exact structural mappings. Capture missing states again.')


def safe_style(value):
    return (isinstance(value,str) and 0<len(value)<=1024 and value.strip()
            and re.fullmatch(r"""[\w .,'"#%()+*/-]+""",value)
            and '/' not in re.sub(r' / (?=[0-9.])',' ',value)
            and not re.search(r'(?:url|attr|expression|image-set|var)\s*\(',value,re.I))


def validate(row):
    require(isinstance(row,dict) and FIELDS<=row.keys()<=FIELDS|{'bounds'})
    selector=row['selector']
    require(isinstance(selector,str) and len(selector)<=4096)
    match=SELECTOR.fullmatch(selector)
    require(match and match[1]==row['tag'] and row['role'] in (None,'button')
            and (row['inputType'] is None or row['tag']=='input' and row['inputType'] in INPUTS)
            and (row['tag']=='button' or row['role']=='button' or row['inputType'] in INPUTS))
    style=row['styles']
    require(type(row['visible']) is bool and isinstance(style,dict))
    if row['visible']:
        require(REQUIRED<=style.keys()<=STYLES and all(safe_style(v) for v in style.values()))
        require(style['display']!='none' and style.get('opacity')!='0')
        if 'bounds' in row:
            box=row['bounds']
            require(isinstance(box,dict) and box.keys()=={'x','y','width','height'}
                    and all(type(n) in (int,float) and abs(n)<=1e9 for n in box.values())
                    and box['width']>0 and box['height']>0)
    else:
        require(not style and row.get('bounds') is None)
    scan_private(row)
    return dict(row,styles=dict(style),**({'bounds':dict(row['bounds'])} if row.get('bounds') else {}))


def buttons(sample):
    """The generic sample can stop at 500. It can disprove coverage but cannot establish it."""
    require(isinstance(sample,dict) and sample.get('schemaVersion')=='dom-sample-1.0'
            and isinstance(sample.get('components'),list))
    census=sample.get('buttonInventory')
    require(isinstance(census,dict) and census.get('schemaVersion')=='button-inventory/1'
            and census.get('truncated') is False and census.get('gaps')==[]
            and isinstance(census.get('buttons'),list)
            and all(type(census.get(k)) is int and census[k]==len(census['buttons'])
                    for k in ('scanned','captured')))
    rows=[validate(row) for row in census['buttons']]
    by_selector={row['selector']:row for row in rows}
    require(len(by_selector)==len(rows))
    for item in sample['components']:
        require(isinstance(item,dict))
        if (item.get('tag')=='button' or item.get('role')=='button' or 'buttonFacts' in item
                or item.get('inputType') in INPUTS):
            path=item.get('selector')
            require(isinstance(path,str) and path in by_selector)
            row=by_selector[path]
            require(item.get('tag')==row['tag']
                    and (item.get('role')!='button' or row['role']=='button')
                    and (item.get('inputType') not in INPUTS or item['inputType']==row['inputType']))
    return rows


def objects(sample,bindings):
    """Only an exact reviewed mapping can associate a visible control with approved rules."""
    rows=buttons(sample)
    require(isinstance(bindings,dict) and bindings.keys()<={row['selector'] for row in rows})
    result=[]
    used=set()
    for row in rows:
        selector=row['selector']
        key='unmapped-'+sha256(selector.encode()).hexdigest()[:16]
        rules=[]
        if selector in bindings:
            binding=bindings[selector]
            require(isinstance(binding,dict) and binding.keys()=={'objectId','styleIds'})
            key,rules=binding['objectId'],binding['styleIds']
            require(isinstance(key,str) and IDENT.fullmatch(key) and isinstance(rules,list)
                    and all(isinstance(r,str) and IDENT.fullmatch(r) for r in rules)
                    and len(set(rules))==len(rules))
            scan_private(binding)
        require(key not in used)
        used.add(key)
        result.append(dict(objectId=key,selector=selector,styleIds=list(rules) if row['visible'] else [],
                           styles=row['styles'],button=True))
    return result


if __name__=='__main__':
    import json
    from pathlib import Path
    import sys
    from worksheet_io import read_json

    if len(sys.argv)!=3:
        raise SystemExit('Usage: python -B object_capture.py sample.json bindings.json')
    try:
        source,review=map(lambda value:read_json(Path(value)),sys.argv[1:])
        print(json.dumps(dict(objects=objects(source,review)),allow_nan=False))
    except (OSError,ValueError,RecursionError):
        raise SystemExit('Check the local sample, capture gaps and reviewed button mappings.') from None
