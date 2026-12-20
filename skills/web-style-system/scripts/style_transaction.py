"""Reviewed V11.2 CSS batches. Only callers with fresh baseline and policy evidence may authorize.

The caller resolves applications, approved definitions, exceptions and impact before preparing
a batch. This layer binds exact CSS edits and grants to one project, branch and revision.
Use a fresh verification callback for the entire batch. Unresolved edits retain private originals.
"""
from datetime import datetime, timezone
from hashlib import sha256
import re
import stat
from time import sleep

import correction_policy as policy
import correction_transaction as legacy
import verify_state as vs
from verify_state import digest, local, require
from worksheet_io import scan_private


# Other permissions, including removal of unused CSS and component refactoring,
# require separate evidence. This writer cannot grant or execute them.
SCOPES = {'duplicate-declaration':'consolidate', 'shared-token':'shared',
          'reuse-token':'consolidate', 'local-token':'local', 'define-token':'shared'}
FIELDS = {'id','path','kind','start','end','before','after'}
PREFIX = 'style-batch-'
ACTIVE = {'prepared','applying','verifying','restoring'}
FINAL = {'verified','rolledBack','conflict'}


def _path(root, name):
    # Reuse the existing CSS source policy. Also allow a root-level entry point.
    require(type(name) is str and name, 'Specify a CSS source.')
    if '/' in name:
        return policy.source(root,name)
    policy.filename('site/'+name)
    path = local(root,name,must_exist=True)
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink==1 and info.st_mode & stat.S_IWUSR,
            'Choose one regular writable CSS source.')
    return path


def _validate(edit):
    require(type(edit) is dict and set(edit)==FIELDS
            and all(type(edit[k]) is str for k in FIELDS-{'start','end'})
            and type(edit['start']) is int and type(edit['end']) is int
            and 0 <= edit['start'] <= edit['end']
            and len(edit['before']) == edit['end']-edit['start']
            and edit['before'] != edit['after'] and edit['kind'] in SCOPES
            and re.fullmatch(r'[^\s\x00-\x1f]{1,256}',edit['id']), 'Invalid CSS edit.')
    scan_private(edit)
    after = edit['after']
    if edit['kind']=='define-token':
        require(not edit['before'] and re.fullmatch(
            r'\r?\n:root\{--[a-zA-Z_][a-zA-Z0-9_-]{0,79}:(?:#[a-fA-F0-9]{3,4}|#[a-fA-F0-9]{6}|#[a-fA-F0-9]{8}|[0-9]{1,7}(?:[.][0-9]{1,6})?(?:px|rem|em|%)?);\}\r?\n',
            after),'Append one simple root token.')
    elif edit['kind']=='duplicate-declaration':
        require(not after and edit['before'].strip(), 'Removal grants cannot add declarations.')
    else:
        require(not re.search(r'@import|url\s*\(|expression\s*\(|[\\\x00]|!\s*important|</',after,re.I),
                'Review unsupported CSS separately.')
        require(after.strip() and not re.search('[{};@]',after), 'Change one CSS value only.')


def _check_offsets(name, data, edits, output):
    """Reject false duplicates and edits outside token value boundaries."""
    from style_scan import parse_css
    parsed = parse_css(name,data)
    final = parse_css(name,output)
    require(not parsed['gaps'] and not final['gaps'], 'Do not change unparsed or protected CSS.')
    values,duplicates,following = {},set(),{}
    for row in reversed(parsed['declarations']):
        prop = row['property']
        values[row['valueStart'],row['valueEnd']] = prop
        key = (row['block'],prop)
        if (following.get(key)==(row['value'],False) and not row['important']
                and not row['context'] and not prop.startswith('--')
                and re.fullmatch(r'[\w.# :>,+~-]+',row['selector'])
                and re.fullmatch(r'[\w.#% -]+',row['value'])):
            duplicates.add((row['start'],row['end']))
        following[key] = row['value'],row['important']
    definitions={ (d['valueStart'],d['valueEnd']):d for d in parsed['declarations'] }
    for e in edits:
        pair = e['start'],e['end']
        if e['kind']=='define-token':
            require(pair==(len(data),len(data)),'Append a token at the end of the maintained entry.')
        elif e['kind']=='duplicate-declaration':
            require(pair in duplicates,'Remove only a proven duplicate within one block.')
        elif e['kind'] in ('reuse-token','local-token'):
            d=definitions.get(pair)
            require(d and not d['property'].startswith('--') and not d['important']
                    and not d['context'] and not d['selector'].startswith('@') and not d['tokens']
                    and re.fullmatch(r'var\(--[a-zA-Z_][a-zA-Z0-9_-]*\)',e['after']),
                    'Link one ordinary literal to a reviewed token.')
        else:
            prop = values.get(pair)
            require(prop and prop.startswith('--'),
                    'Require the exact approved value and matching permission type.')


def _pinned(root, home):
    """Never modify the configured standard or approve using unreadable governance."""
    config = local(home,'config.json')
    if not config.exists():
        return None, None
    settings = vs.load(config)
    plan = vs.read_plan(root,settings['plan'])
    require(digest(plan)==settings['planHash'],'The verification plan changed.')
    model = vs.standard(root,plan)
    return local(root,model['style']['path'],must_exist=True),digest([settings,model])


def _check_links(root,home,edits):
    links=[e for e in edits if e['kind'] in ('local-token','reuse-token')]
    definitions=[e for e in edits if e['kind']=='define-token']
    if not links and not definitions:
        return
    require(links and len(definitions)<=1 and len(links)+len(definitions)==len(edits),
            'Do not combine a token migration with another operation.')
    from style_authority import FILE
    config=vs.load(local(home,'config.json',must_exist=True))
    plan=vs.read_plan(root,config['plan'])
    approved=vs.load(local(home,FILE,must_exist=True))
    require(approved['plan']==digest(plan) and approved['branch']==vs.branch(root) and
            approved['root']==digest(str(root)) and approved['entry']==plan['styleAuthority']['entry'],
            'Token links require the reviewed application authority.')
    known={d['id']:d for d in approved['definitions']}
    values={d['property']:d['value'] for d in known.values() if d['property'].startswith('--')
            and d['selector']==':root' and not d['important'] and not d['context']
            and d['path'] in approved['modules']}
    if definitions:
        e=definitions[0]
        name,value=e['after'].strip()[6:-2].split(':')
        require(e['path']==approved['entry'] and name not in values and value not in values.values() and
                all(link['after']=='var('+name+')' for link in links),'Review this new token and all consumers.')
        values[name]=value
    for e in links:
        row=known.get(e['id'])
        require(row and row['path']==e['path'] and row['valueStart']==e['start'] and row['valueEnd']==e['end']
                and row['value']==e['before']==values.get(e['after'][4:-1]),'Require an exact approved literal.')
        if e['kind']=='local-token':
            require(e['path'] not in approved['modules'] and row['ownership']=='application-owned'
                    and len(row['consumers'])==1,'A local permission cannot change a shared source.')
        else:
            require(e['path'] in approved['modules'],'Only consolidate maintained styles.')


def _build(root,home,edits,revision):
    policy.private(root,home)
    require(type(edits) is list and edits and type(revision) is str and revision.strip()
            and len(revision)<=256, 'Provide edits and a source revision.')
    scan_private(revision)
    for e in edits:
        _validate(e)
    require(len({e['id'] for e in edits})==len(edits),'Repeated edit identity.')
    _check_links(root,home,edits)
    ordered = sorted((dict(e) for e in edits),key=lambda e:(e['path'],e['start'],e['end']))
    files, payloads, seen = [], {}, set()
    pinned, binding = _pinned(root,home)
    grouped = {}
    for e in ordered:
        grouped.setdefault(e['path'],[]).append(e)
    for name,items in grouped.items():
        path = _path(root,name)
        require(not pinned or not path.samefile(pinned),'Never modify an approved reference.')
        raw = path.read_bytes()
        data = raw.decode('utf-8')
        scan_private(data)
        before = sha256(raw).hexdigest()
        identity = legacy.identity(path,before)
        key = tuple(identity[:2])
        require(key not in seen, 'Two paths refer to the same file.')
        seen.add(key)
        chunks = []
        pos, last = 0,-1
        for edit in items:
            start,end = edit['start'],edit['end']
            require(start>=pos and start!=last and end<=len(data) and data[start:end]==edit['before'],
                    'Overlapping or stale declaration offsets.')
            chunks.extend([data[pos:start],edit['after']])
            pos,last = end,start
        chunks.append(data[pos:])
        output = ''.join(chunks)
        scan_private(output)
        _check_offsets(name,data,items,output)
        updated = output.encode('utf-8')
        require(updated!=raw,'No net CSS change.')
        files.append(dict(path=name,before=before,after=sha256(updated).hexdigest(),sourceIdentity=identity))
        payloads[name] = updated
    branch = vs.branch(root)
    require(branch!='unknown','Resolve the current branch before proceeding.')
    permissions={SCOPES[e['kind']] for e in ordered}
    if any(e['kind']=='reuse-token' for e in ordered):
        permissions.add('shared')
    preview = dict(schema='style-preview/11.2',project=digest(str(root)),branch=branch,revision=revision,
                   binding=binding,edits=ordered,files=files,
                   requiredScopes=sorted(permissions))
    preview['reviewed'] = digest(preview)
    return preview,payloads


def prepare(root,home,edits,revision):
    """Build a read-only preview using Python character offsets, retaining CRLF."""
    return _build(root,home,edits,revision)[0]


def _recheck(root,home,preview):
    require(type(preview) is dict,'Expected the reviewed preview.')
    actual,payloads = _build(root,home,preview.get('edits'),preview.get('revision'))
    require(digest(actual)==digest(preview),'The reviewed files, source or approval changed.')
    return actual,payloads


def _file(home,key,suffix):
    require(isinstance(key,str) and re.fullmatch('[0-9a-f]{64}',key),'Invalid batch identity.')
    return local(home,PREFIX+key+'.'+suffix)


def _read(home,key):
    doc = vs.load(_file(home,key,'journal'))
    require(doc['id']==key and doc['status'] in ACTIVE|FINAL and doc['project']==digest(str(home.parents[2])),
            'Invalid batch journal.')
    return doc


def _records(home):
    # A removed journal must not silently grant another write.
    keys = set()
    for entry in home.glob(PREFIX+'*'):
        match = re.fullmatch(PREFIX+r'([a-f0-9]{64})\.(grant|journal|[0-9]+\.(stage|original|reverted))',entry.name)
        require(match and not entry.is_symlink(),'Unexpected batch artifact.')
        if match[2]!='grant':
            keys.add(match[1])
    return [_read(home,key) for key in sorted(keys)]


def require_settled(home):
    require(not any(row['status'] in ACTIVE for row in _records(home)),
            'Recover the interrupted CSS batch before verifying or changing styles.')


def _available(home,key):
    for row in _records(home):
        require(row['status'] not in ACTIVE,'Recover the interrupted CSS batch first.')
        require(row['id']!=key,'This batch has already been attempted.')


def _now():
    return datetime.now(timezone.utc).isoformat()


def _manifest(files):
    return digest([{k:info[k] for k in ('path','before','after','sourceIdentity')} for info in files])


def authorize(root,home,preview,reviewed,scopes,actor):
    """Bind explicit approval to all reviewed edits. A style approval alone cannot grant writes."""
    policy.private(root,home)
    with vs.lock(home,legacy.LOCK):
        current,_ = _recheck(root,home,preview)
        require(type(reviewed) is str and reviewed==current['reviewed']
                and isinstance(scopes,(list,tuple)) and all(type(s) is str for s in scopes)
                and sorted(scopes)==current['requiredScopes'] and type(actor) is str and actor.strip()
                and len(actor)<=128 and actor.isprintable(), 'Review the exact batch and required permissions.')
        _available(home,reviewed)
        grant = dict(schema='style-permission/11.2',id=vs.new_id(),reviewed=reviewed,at=_now(),
                     actorDigest=digest(actor),scopes=sorted(scopes),project=current['project'],
                     branch=current['branch'],revision=current['revision'],manifest=_manifest(current['files']))
        vs.save(_file(home,reviewed,'grant'),grant)
        return grant


def _valid_grant(root,home,doc):
    require(doc['branch']==vs.branch(root) and doc['project']==digest(str(root)),
            'Wrong project or branch.')
    grant = vs.load(_file(home,doc['id'],'grant'))
    require(type(grant) is dict and set(grant)=={'schema','id','reviewed','at','actorDigest','scopes',
                                                'project','branch','revision','manifest'}
            and grant['schema']=='style-permission/11.2'
            and type(grant['id']) is str and re.fullmatch('[a-f0-9]{32}',grant['id'])
            and type(grant['actorDigest']) is str and re.fullmatch('[a-f0-9]{64}',grant['actorDigest'])
            and type(grant['at']) is str and datetime.fromisoformat(grant['at']).tzinfo is not None
            and grant['manifest']==_manifest(doc['files'])
            and digest(grant)==doc['grant'] and grant['reviewed']==doc['id']
            and grant['branch']==doc['branch'] and grant['project']==doc['project'],
            'CSS permission is absent or changed.')


class _UnsettledJournal(ValueError):
    """Leave conflicting evidence intact for explicit recovery."""


def _unchanged(home,row):
    try:
        if _read(home,row['id'])==row:
            return
    except (OSError,ValueError,KeyError,TypeError):
        pass
    raise _UnsettledJournal('CSS journal changed. Inspect the evidence before recovery.')


def _write(home,row,status,**extra):
    updated = dict(row,status=status,updatedAt=_now(),**extra)
    path = _file(home,row['id'],'journal')
    try:
        vs.save(path,updated)
    except PermissionError as error:
        # A Windows observer can briefly hold the journal open after the CSS swap.
        # Retry publication only. Never repeat source edits or browser checks.
        if (status not in ('verifying','verified') or getattr(error,'winerror',None) not in (5,32)
                or error.filename2!=str(path)):
            raise
        sleep(0.01)
        _unchanged(home,row)
        _check_sources(home.parents[2],home,row,len(row['files']))
        _unchanged(home,row)
        try:
            vs.save(path,updated)
        except OSError:
            _unchanged(home,row)
            raise
    row.update(updated)


def _result(row,verification=None):
    return dict(id=row['id'],status=row['status'],passed=row['status']=='verified',
                restorationVerified=row.get('restorationVerified',False),verification=verification)


def _matches(path,info,after):
    name,field = ('after','patchIdentity') if after else ('before','sourceIdentity')
    require(legacy.identity(path,info[name])==info[field],'Concurrent change detected.')


def _check_sources(root,home,row,count):
    _valid_grant(root,home,row)
    require(_pinned(root,home)[1]==row['binding'],'Configuration or approved standard changed.')
    for index,info in enumerate(row['files']):
        _matches(_path(root,info['path']),info,index<count)
        if index<count:
            _matches(_file(home,row['id'],f'{index}.original'),info,False)


def _passed(result):
    return (type(result) is dict and result.get('passed') is True
            and result.get('status','Match')=='Match' and not result.get('findings'))


def _restore(root,home,row,restore_verify=None,verification=None):
    """Restore only this writer's exact bytes, keeping concurrent editor changes intact."""
    _write(home,row,'restoring')
    conflict = False
    for i,info in reversed(list(enumerate(row['files']))):
        try:
            _valid_grant(root,home,row)
            name = info['path']
            path = local(root,name)
            original = _file(home,row['id'],f'{i}.original')
            if original.exists():
                _matches(original,info,False)
                if path.exists():
                    _matches(_path(root,name),info,True)
                    legacy.swap(path,_file(home,row['id'],f'{i}.reverted'),original,
                                info['after'],info['before'],info['patchIdentity'])
                else:
                    # Restart between the two no-replace moves, never reconstruct a deleted source.
                    require(_file(home,row['id'],f'{i}.stage').exists() or
                            _file(home,row['id'],f'{i}.reverted').exists(),'Source deleted by another writer.')
                    legacy.move_new(original,path)
            _matches(_path(root,name),info,False)
        except (ValueError,OSError,KeyError):
            conflict = True
    restored = False
    if not conflict and restore_verify:
        try:
            restored = _passed(restore_verify())
        except Exception:
            restored = False
    try:
        _check_sources(root,home,row,0)
    except (ValueError,OSError,KeyError):
        conflict = True
    _write(home,row,'conflict' if conflict else 'rolledBack',restorationVerified=restored and not conflict)
    return _result(row,verification)


def recover(root,home,restore_verify=None):
    """Invoke before new migrations. Interrupted publication never earns verification credit."""
    policy.private(root,home)
    with vs.lock(home,legacy.LOCK):
        return [_restore(root,home,row,restore_verify) for row in _records(home) if row['status'] in ACTIVE]


def apply(root,home,preview,approval,verify,*,guard=None,restore_verify=None):
    """Publish under the existing correction lock. Recovery rolls back incomplete batches."""
    policy.private(root,home)
    require(callable(verify),'A fresh browser verification callback is required.')
    with vs.lock(home,legacy.LOCK):
        current,payloads = _recheck(root,home,preview)
        key = current['reviewed']
        _available(home,key)
        require(type(approval) is dict and approval.get('scopes')==current['requiredScopes']
                and approval.get('revision')==current['revision'],'Review the required grant.')
        row = dict(id=key,project=current['project'],branch=current['branch'],binding=current['binding'],
                   files=current['files'],grant=digest(approval),startedAt=_now())
        _valid_grant(root,home,row)
        require(guard is None or guard() is True,'Verification conditions changed before write.')
        _check_sources(root,home,row,0)
        _write(home,row,'prepared')
        verification = None
        try:
            for i,info in enumerate(row['files']):
                staged = _file(home,key,f'{i}.stage')
                vs.atomic(staged,payloads[info['path']])
                staged.chmod(info['sourceIdentity'][-1])
                info['patchIdentity'] = legacy.identity(staged,info['after'])
            _write(home,row,'applying')
            for i,info in enumerate(row['files']):
                _check_sources(root,home,row,i)
                legacy.swap(_path(root,info['path']),_file(home,key,f'{i}.original'),
                            _file(home,key,f'{i}.stage'),info['before'],info['after'],info['sourceIdentity'])
            _check_sources(root,home,row,len(row['files']))
            _write(home,row,'verifying')
            verification = verify()
            require(_passed(verification),'Incomplete or failed recheck.')
            _check_sources(root,home,row,len(row['files']))
            _write(home,row,'verified',proof=digest(verification))
            return _result(row,verification)
        except _UnsettledJournal:
            raise
        except Exception:
            return _restore(root,home,row,restore_verify,verification)
