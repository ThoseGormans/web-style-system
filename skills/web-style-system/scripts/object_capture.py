"""Validate the independent object inventories and project reviewed Phase 1 mappings."""
from copy import deepcopy
from hashlib import sha256
import re

import verify_buttons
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
        raise ValueError('Review the complete object inventory and exact structural mappings. Capture missing states again.')


def safe_style(value):
    return (isinstance(value,str) and 0<len(value)<=1024 and value.strip()
            and re.fullmatch(r"""[\w .,'"#%()+*/-]+""",value)
            and '/' not in re.sub(r' / (?=[0-9.])',' ',value)
            and not re.search(r'(?:url|attr|expression|image-set|var)\s*\(',value,re.I))


def _measurements(row, *, button):
    anchor=row.get('anchor')
    require('anchor' not in row or isinstance(anchor,str) and IDENT.fullmatch(anchor))
    facts=row.get('buttonFacts')
    if facts is not None:
        require(button and row['visible'] and verify_buttons.grade(facts,{})['status']!='Unverified')
    style=row['styles']
    require(type(row['visible']) is bool and isinstance(style,dict))
    if row['visible']:
        require(style and style.keys()<=STYLES and all(safe_style(v) for v in style.values()))
        require((not button or REQUIRED<=style.keys()) and style.get('display')!='none' and style.get('opacity')!='0')
        if 'bounds' in row:
            box=row['bounds']
            require(isinstance(box,dict) and box.keys()=={'x','y','width','height'}
                    and all(type(n) in (int,float) and abs(n)<=1e9 for n in box.values())
                    and box['width']>0 and box['height']>0)
    else:
        require(not style and row.get('bounds') is None)
    scan_private(row)
    return deepcopy(row)


def validate(row):
    require(isinstance(row,dict) and FIELDS<=row.keys()<=FIELDS|{'bounds','buttonFacts','anchor'})
    selector=row['selector']
    require(isinstance(selector,str) and len(selector)<=4096)
    match=SELECTOR.fullmatch(selector)
    require(match and match[1]==row['tag'] and row['role'] in (None,'button')
            and (row['inputType'] is None or row['tag']=='input' and row['inputType'] in INPUTS)
            and (row['tag']=='button' or row['role']=='button' or row['inputType'] in INPUTS))
    return _measurements(row, button=True)


def _census(sample, name):
    plural=name+'s'
    census=sample.get(name+'Inventory')
    require(isinstance(census,dict) and census.get('schemaVersion')==name+'-inventory/1'
            and census.get('truncated') is False and census.get('gaps')==[]
            and isinstance(census.get(plural),list)
            and all(type(census.get(k)) is int and census[k]==len(census[plural])
                    for k in ('scanned','captured')))
    return census[plural]


def _is_button(item):
    return (item.get('tag')=='button' or item.get('role')=='button' or 'buttonFacts' in item
            or item.get('inputType') in INPUTS)


def buttons(sample):
    """The generic sample can stop at 500. It can disprove coverage but cannot establish it."""
    require(isinstance(sample,dict) and sample.get('schemaVersion')=='dom-sample-1.0'
            and isinstance(sample.get('components'),list))
    rows=[validate(row) for row in _census(sample,'button')]
    by_selector={row['selector']:row for row in rows}
    require(len(by_selector)==len(rows))
    for item in sample['components']:
        require(isinstance(item,dict))
        if _is_button(item):
            path=item.get('selector')
            require(isinstance(path,str) and path in by_selector)
            row=by_selector[path]
            require(item.get('tag')==row['tag']
                    and (item.get('role')!='button' or row['role']=='button')
                    and (item.get('inputType') not in INPUTS or item['inputType']==row['inputType']))
    return rows


def components(sample):
    """Require a complete separate census when the ordinary component sample is partial."""
    require(isinstance(sample,dict) and sample.get('schemaVersion')=='dom-sample-1.0'
            and isinstance(sample.get('components'),list))
    generic=sample['components']
    if 'captured' in sample or 'scanned' in sample or 'componentInventory' in sample:
        require(type(sample.get('captured')) is int and sample['captured']==len(generic)
                and type(sample.get('scanned')) is int and sample['scanned']>=len(generic)
                and type(sample.get('truncated')) is bool)
    full='componentInventory' in sample
    require(full or sample.get('truncated',False) is False and sample.get('scanned',len(generic))==len(generic))
    records=_census(sample,'component') if full else generic
    by_selector={}
    for item in records:
        require(isinstance(item,dict))
        if not full and _is_button(item):
            continue
        selector=item.get('selector')
        require(isinstance(selector,str) and len(selector)<=4096 and selector not in by_selector)
        match=SELECTOR.fullmatch(selector)
        require(match and match[1]==item.get('tag') and not _is_button(item))
        fields={'selector','tag','styles','visible','bounds','anchor'}
        if full:
            require({'selector','tag','styles','visible'}<=item.keys()<=fields)
        record={k:item[k] for k in fields if k in item}
        record.setdefault('visible',True)
        require('styles' in record)
        by_selector[selector]=_measurements(record,button=False)
    if full:
        for item in generic:
            require(isinstance(item,dict))
            if _is_button(item):
                continue
            path=item.get('selector')
            require(isinstance(path,str) and path in by_selector)
            row=by_selector[path]
            require(row['visible'] and row['tag']==item.get('tag') and isinstance(item.get('styles'),dict)
                    and all(not v or row['styles'].get(k)==v for k,v in item['styles'].items()))
    return list(by_selector.values())


def inventory(sample):
    """Bind generic observations to the same physical elements as the independent records."""
    controls=buttons(sample)
    other=components(sample)
    by_selector={row['selector']:row for row in controls+other}
    if 'componentInventory' in sample:
        require(sample['scanned']==len(controls)+len(other))
        visible=sum(row['visible'] for row in by_selector.values())
        require(visible>sample['captured'] if sample['truncated'] else visible==sample['captured'])
    anchors=[row['anchor'] for row in by_selector.values() if 'anchor' in row]
    require(len(by_selector)==len(controls)+len(other) and len(set(anchors))==len(anchors))
    seen=set()
    for item in sample['components']:
        path=item['selector']
        require(path not in seen and path in by_selector)
        seen.add(path)
        if not _is_button(item):
            continue
        row=by_selector[path]
        require(row['visible'] and isinstance(item.get('styles'),dict)
                and all(not v or row['styles'].get(k)==v for k,v in item['styles'].items()))
        if 'buttonFacts' in item:
            require('buttonFacts' not in row or row['buttonFacts']==item['buttonFacts'])
            row['buttonFacts']=deepcopy(item['buttonFacts'])
    previews={item['selector']:item for item in sample['components']}
    for row in controls:
        if 'buttonFacts' in row:
            row['buttonFacts']=verify_buttons.consistent_facts(
                row['buttonFacts'],row,previews.get(row['selector'],{}))
    return controls,other


def objects(sample,bindings):
    """Only an exact reviewed mapping can associate a visible control with approved rules."""
    # Archived button-only imports can still extract controls from a partial sample.
    # Their generic sample never proves full review coverage.
    if (isinstance(sample,dict) and sample.get('truncated') is True
            and 'componentInventory' not in sample and 'captured' not in sample):
        controls,other=buttons(sample),[]
    else:
        controls,other=inventory(sample)
    rows=controls+other
    require(isinstance(bindings,dict) and bindings.keys()<={row['selector'] for row in rows})
    result=[]
    used=set()
    for index,row in enumerate(rows):
        selector=row['selector']
        key='unmapped-'+sha256(selector.encode()).hexdigest()[:16]
        rules=[]
        metadata={}
        if selector in bindings:
            binding=bindings[selector]
            optional={'objectType','componentId','componentSource','sharedStyles'}
            require(isinstance(binding,dict) and binding.keys()-optional=={'objectId','styleIds'})
            metadata={k:binding[k] for k in optional if k in binding}
            key,rules=binding['objectId'],binding['styleIds']
            require(isinstance(key,str) and IDENT.fullmatch(key) and isinstance(rules,list)
                    and all(isinstance(r,str) and IDENT.fullmatch(r) for r in rules)
                    and len(set(rules))==len(rules))
            scan_private(binding)
        if 'anchor' in row:
            require(selector not in bindings or key==row['anchor'])
            key=row['anchor']
        require(key not in used)
        used.add(key)
        details={k:row[k] for k in ('anchor','buttonFacts') if k in row}
        if details.get('buttonFacts') is not None:
            require(verify_buttons.grade(details['buttonFacts'],{})['status']!='Unverified')
        result.append(dict(objectId=key,selector=selector,styleIds=list(rules) if row['visible'] else [],
                           styles=row['styles'],button=index<len(controls),**details,**metadata))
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
        raise SystemExit('Check the local sample, capture gaps and reviewed object mappings.') from None
