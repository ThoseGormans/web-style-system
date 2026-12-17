"""Append-only local Style Health observations and dashboard projection."""
from datetime import datetime, timezone
import re
from verify_metrics import INVALID, public_label, safe, valid_number
from verify_state import atomic, digest, load, local, lock, require, save

SCHEMA = 'style-health/11.2'
INDEX = 'style-health.json'
HEAD = 'style-health-head.json'
FIELDS = set("""
stylesheets ownedStylesheets declarations selectors tokens duplicates conflicts candidates provenUnused
unapprovedHardcoded unapprovedInline unnecessaryImportant highSpecificity undefinedTokens orphanedStylesheets
approvedExceptions expiredExceptions unverifiedSources sharedTokens eligibleTokens sharedComponents
eligibleComponents compliant assessed attempts verified rollbacks regressions cssBytes gzipBytes
beforeBytes afterBytes transferBytes affectedPages verifiedPages capturedPages equivalentPages
unexpectedPixels layoutShifts functionalRegressions accessibilityRegressions approvedDifferences approvedPixels
unverifiedPages discoveryMs incrementalMs dependencyMs cleanupMs captureMs verificationMs dashboardMs
memoryBytes costUsd aiCalls tokenCount
""".split())
RATIOS = dict(tokenAdoption=('sharedTokens','eligibleTokens'),
              componentAdoption=('sharedComponents','eligibleComponents'),
              compliance=('compliant','assessed'), repairSuccess=('verified','attempts'),
              coverage=('verifiedPages','affectedPages'), visualEquivalence=('equivalentPages','verifiedPages'))
FINDINGS = dict(highSpecificity='high-specificity',undefinedTokens='undefined-token',
                orphanedStylesheets='orphaned-stylesheet',duplicates='duplicate-declaration')
HASH = re.compile('[a-f0-9]{64}')


def label(value, path=False):
    if (not isinstance(value,str) or len(value)>240 or not public_label(value)
            or not re.fullmatch(r'[A-Za-z0-9_+.-]+(?:/[A-Za-z0-9_+.-]+)*' if path else r'[A-Za-z0-9_.:+-]+',value)
            or any(part in ('','.','..','.git') or part.startswith('.env') for part in value.split('/'))):
        return 'Unverified'
    return value


def project(row):
    """Keep relative file and property identifiers. Never publish declarations or captured text."""
    out={k:label(row[k]) for k in ('id','kind','property','severity','classification','ownership','status') if k in row}
    out['path']=label(row.get('path'),True)
    if type(row.get('line')) is int and valid_number(row['line']):
        out['line']=row['line']
    out['consumers']=[label(v) for v in row.get('consumers',[]) if isinstance(v,str)]
    return out


def counters(report):
    """Normalize each input before overlaying the preservation measurements."""
    raw={}
    for source in (report.get('metrics',{}),report.get('extra',{})):
        raw.update(source)
        for old,new in [('pagesCaptured','capturedPages'),('pagesVerified','verifiedPages')]:
            if old in source:
                same=new not in source or (type(source[new]) is int and source[new]==source[old])
                raw[new]=source[old] if same else None
    m={k:v for k,v in raw.items() if k in FIELDS and valid_number(v)
       and (type(v) is int or k.endswith('Ms') or k=='costUsd')}
    # Missing optional counts are allowed. Conflicting counts invalidate the comparison.
    pages=('affectedPages','capturedPages','verifiedPages','unverifiedPages')
    supplied=[m[k] for k in (*pages[:3],'equivalentPages') if k in m]
    if (any(k in raw and k not in m for k in pages)
            or supplied!=sorted(supplied,reverse=True)
            or (all(k in m for k in ('affectedPages','verifiedPages','unverifiedPages'))
                and m['verifiedPages']+m['unverifiedPages']!=m['affectedPages'])):
        for k in (*pages[1:],'equivalentPages'):
            m.pop(k,None)
    elif 'affectedPages' in m and 'verifiedPages' in m:
        m['unverifiedPages']=m['affectedPages']-m['verifiedPages']
    if 'attempts' in m and m.get('verified',0)+m.get('rollbacks',0)>m['attempts']:
        m.pop('verified',None)
    return m


def measure(report, previous):
    revision=report['revision']
    require(isinstance(revision,str) and HASH.fullmatch(revision),'Missing source revision.')
    require(all(isinstance(report[k],list) for k in ('sources','declarations','findings','gaps')),
            'Missing style inventory.')
    m=counters(report)
    sources=[project(s) for s in report['sources']]
    findings=[project(f) for f in report['findings']]
    actions=[project(a) for a in report.get('corrections',[])]
    gaps=len(report['gaps'])
    m['declarations']=len(report['declarations'])
    m['sourceCount']=len(sources)
    # Project source-specific gaps only. A missing file or an unmapped issue can hide others.
    supplied=any('unverifiedSources' in report.get(key,{}) for key in ('metrics','extra'))
    if sources and all(isinstance(s.get('gaps'),list) for s in report['sources']):
        mapped=set()
        affected=set()
        for raw,source in zip(report['sources'],sources):
            if raw['gaps']:
                source['unverified']=True
                affected.add(raw['path'])
                mapped.update(raw['path']+' '+gap for gap in raw['gaps'])
        if not supplied and all(isinstance(gap,str) for gap in report['gaps']) and set(report['gaps'])==mapped:
            m['unverifiedSources']=len(affected)
    if 'tokens' in report and isinstance(report['tokens'],dict):
        m['tokens']=sum(bool(t.get('definitions')) for t in report['tokens'].values())
    m['unusedCandidates']=sum(f.get('kind','').startswith('unused-') for f in findings)
    for name,kind in FINDINGS.items():
        m.setdefault(name,sum(f.get('kind')==kind for f in findings))
    if previous and not gaps and not previous['gaps']:
        def ids(rows):
            return {f['id'] for f in rows if f.get('id') and f['id']!='Unverified'}
        now,prior=ids(findings),ids(previous['findings'])
        if len(now)==len(findings) and len(prior)==len(previous['findings']):
            m['newDeviations']=len(now-prior)
            for f in findings:
                if f['id'] not in prior:
                    f['new']=True
    if 'beforeBytes' in m and 'afterBytes' in m:
        m['savedBytes']=m['beforeBytes']-m['afterBytes']
    complete=bool(report.get('complete') is True and not gaps and sources and not m.get('unverifiedSources')
                  and (not supplied or 'unverifiedSources' in m)
                  and not any(s.get('unverified') for s in sources)
                  and m.get('affectedPages') and m.get('verifiedPages')==m['affectedPages']
                  and m.get('unverifiedPages')==0)
    for name,(n,d) in RATIOS.items():
        if n not in m or not m.get(d) or m[n]>m[d]:
            continue
        # Do not round partial coverage up to 100 percent.
        if not complete and name=='compliance':
            continue
        m[name]=(m[n]*10000//m[d])/100
    evidence=report.get('evidence')
    return safe(dict(revision=revision,metrics=m,sources=sources,findings=findings,corrections=actions,
                     complete=complete,gaps=gaps,evidence=evidence if isinstance(evidence,str)
                     and HASH.fullmatch(evidence) else None))


def read(home):
    anchor=load(local(home,HEAD,must_exist=True))
    require(isinstance(anchor,str) and HASH.fullmatch(anchor),'Invalid style history checksum.')
    payload=load(local(home,INDEX,must_exist=True),expected_digest=anchor)
    require(payload['schema']==SCHEMA and payload['scope']==digest(str(home)) and payload['history']
            and payload['history'][-1]==summary(payload['current']), 'Style history integrity failure.')
    return payload


def summary(row):
    return {k:row[k] for k in ('at','revision','metrics','complete','gaps','evidence')}


def present(home):
    return any((home/name).exists() or (home/name).is_symlink() for name in (INDEX,HEAD))


def record(home,report):
    """Persist bounded dashboard detail, with all prior measurement summaries retained."""
    with lock(home,'style-health.lock',wait=1):
        data=read(home) if present(home) else dict(schema=SCHEMA,scope=digest(str(home)),history=[])
        current=measure(report,data.get('current'))
        current['at']=datetime.now(timezone.utc).isoformat(timespec='milliseconds')
        data.update(current=current)
        data['history'].append(summary(current))
        index=local(home,INDEX)
        head=local(home,HEAD)
        previous=index.read_bytes() if index.exists() else None
        checksum=digest(data)
        save(index,data)
        try:
            save(head,checksum)
        except (OSError,ValueError):
            # Restore only the index we just published. Never remove a concurrent update.
            load(index,expected_digest=checksum)
            if previous is None:
                index.unlink()
            else:
                atomic(index,previous)
            raise
        return current


def snapshot(home, revision=None):
    if not present(home):
        return None
    try:
        payload=read(home)
        current=payload['current']
        stale=revision is not None and current['revision']!=revision
        if stale:
            return dict(status='Stale')
        history=payload['history']
        return dict(status='Current' if current['complete'] else 'Partial',current=current,
                    history=history[-12:],observations=len(history),baseline=history[0])
    except INVALID:
        return dict(status='Unverified')
