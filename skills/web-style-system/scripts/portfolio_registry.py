"""Local associations only. No project discovery, code execution or permission grants."""
from contextlib import contextmanager
from pathlib import Path
import re

import verify_state as state
from verify_state import require
from worksheet_io import scan_private

REGISTRY = 'registry.v9.json'
INVALID = 'Invalid private registry. Recover the last known-good snapshot.'
CHANGED = 'Checkout changed or unavailable. Reconcile explicitly before continuing.'
OID = r'(?:[0-9a-f]{40}|[0-9a-f]{64})'
KEYS = {'id','name','platforms','root','checkout','branch','revision','archived','physical','origin','history'}


@contextmanager
def _safe():
    try:
        yield
    except (OSError, RuntimeError, UnicodeError):
        raise ValueError(CHANGED) from None


def _path(value):
    require(not str(value).startswith(('//','\\\\')), CHANGED)
    p = Path(value).absolute()
    require('..' not in p.parts and p != Path(p.anchor) and p.resolve() == p
            and not p.is_symlink() and not str(p).startswith(('//', '\\\\')), CHANGED)
    return p


def _separate(a, b):
    require(not (a.is_relative_to(b) or b.is_relative_to(a)), 'Use separate application and registry directories.')


def _metadata(name, platforms):
    require(isinstance(name, str) and re.fullmatch(r'[\w][\w .()-]{0,79}',name)
            and name == name.strip(), 'Use a short public application label.')
    scan_private(name)
    require(isinstance(platforms,list) and platforms and
            all(p in ('web','ios','android') for p in platforms)
            and len(set(platforms)) == len(platforms), 'Declare unique application platforms.')


def _text(path):
    require(path.resolve() == path and not path.is_symlink(), CHANGED)
    if not path.exists():
        return ''
    require(path.is_file() and path.stat().st_size <= 4*1024*1024, CHANGED)
    return path.read_text(encoding='utf8').strip()


def _branch(value):
    scan_private(value)
    return len(value)<=128 and re.fullmatch(r'[\w./-]+',value) and all(x not in ('','.','..') for x in value.split('/'))


def _binding(root):
    root = _path(root)
    require(root.is_dir(), CHANGED)
    stat = root.stat()
    require(stat.st_ino, CHANGED)
    physical = state.digest([stat.st_dev, stat.st_ino, getattr(stat,'st_birthtime_ns',None)])
    config = state.local(root,state.PRIVATE+'/config.json')
    if config.exists():
        installation = state.load(config)
        require(isinstance(installation,dict) and installation.get('root')==state.digest(str(root)),
                'Installation belongs to another path. Reconcile the standalone setup first.')
    git = root / '.git'
    require(not git.is_symlink() and git.resolve() == git, CHANGED)
    if not git.exists():
        return dict(root=str(root), physical=physical, branch='folder', revision='unknown', origin='')
    # Never follow a gitfile into an unselected worktree or run Git with project configuration.
    require(git.is_dir(), 'Linked worktrees need independent reconciliation.')
    head = _text(git / 'HEAD')
    if head.startswith('ref: refs/heads/'):
        ref = head[5:]
        branch = ref[len('refs/heads/'):]
        require(_branch(branch), CHANGED)
        revision = _text(git / ref)
        if not revision:
            packed = _text(git / 'packed-refs')
            revision = next((line.split(' ')[0] for line in packed.splitlines()
                             if line.endswith(' '+ref)), 'unborn')
    else:
        branch, revision = 'detached', head
    require(re.fullmatch(OID, revision) or (revision == 'unborn' and branch != 'detached'), CHANGED)
    config = _text(git / 'config')
    # Compare potential shared origins without storing URLs or credentials.
    urls = re.findall(r'(?im)^\s*url\s*=\s*(.+)$',config)
    origin = state.digest(sorted(urls)) if urls else ''
    return dict(root=str(root), physical=physical, branch=branch, revision=revision, origin=origin)


def _history(root):
    # Same primary receipt in two installations is a copy signal, never proof of identity.
    path = state.local(root, state.PRIVATE+'/state.json')
    if not path.exists():
        return ''
    saved = state.load(path)
    require(isinstance(saved,dict),CHANGED)
    return state.digest(saved['last']) if saved.get('last') else ''


def entries(store):
    """Read registered associations even if a checkout has since disappeared."""
    with _safe():
        store = _path(store)
        path = state.local(store, REGISTRY)
        if not path.exists():
            return []
        record = state.load(path)
        require(isinstance(record,dict) and set(record)=={'version','applications'}
                and record['version']=='portfolio/1' and isinstance(record['applications'],list),INVALID)
        rows = record['applications']
        for row in rows:
            require(isinstance(row,dict) and set(row)==KEYS and type(row['archived']) is bool
                    and all(isinstance(row[k],str) for k in KEYS-{'platforms','archived'})
                    and all(re.fullmatch('[0-9a-f]{32}',row[k]) for k in ('id','checkout'))
                    and re.fullmatch('[0-9a-f]{64}',row['physical'])
                    and _branch(row['branch']) and (row['revision'] in ('unknown','unborn') or re.fullmatch(OID,row['revision']))
                    and all(not row[k] or re.fullmatch('[0-9a-f]{64}',row[k]) for k in ('origin','history'))
                    and not row['root'].startswith(('//','\\\\')) and Path(row['root']).is_absolute() and '..' not in Path(row['root']).parts,INVALID)
            _metadata(row['name'],row['platforms'])
            _separate(store,Path(row['root']))
        for key in ('id','checkout','physical','root'):
            require(len({row[key] for row in rows})==len(rows),INVALID)
        paths = set(Path(row['root']) for row in rows)
        require(len(paths)==len(rows) and not any(p in paths for path in paths for p in path.parents),INVALID)
        return rows


def _find(rows, app_id):
    row = next((r for r in rows if r['id']==app_id),None)
    require(row is not None, 'Unknown application.')
    return row


def resolve(store, app_id):
    with _safe():
        row = _find(entries(store),app_id)
        require(not row['archived'], 'Application archived.')
        binding = _binding(row['root'])
        require(all(row[k]==v for k,v in binding.items()), CHANGED)
        return row


def recheck(store, entry):
    require(resolve(store, entry['id'])==entry, CHANGED)
    return entry


@contextmanager
def bound(store, app_id):
    """Hold registry binding through publication. Also use the project's own writer lock."""
    expected = resolve(store,app_id)
    with state.lock(_path(store),'registry.lock'):
        recheck(store,expected)
        yield expected


@contextmanager
def _change(store):
    with _safe():
        store = _path(store)
        store.mkdir(mode=0o700,parents=True,exist_ok=True)
        with state.lock(store,'registry.lock'):
            rows = entries(store)
            before = state.digest(rows)
            yield rows
            if before != state.digest(rows):
                require(state.digest(entries(store))==before,CHANGED)
                state.save(state.local(store,REGISTRY),dict(version='portfolio/1',applications=rows))


def register(store, root, name, platforms, *, independent=False):
    _metadata(name,platforms)
    with _safe():
        root = _path(root)
        _separate(_path(store),root)
        binding = _binding(root)
        with _change(store) as rows:
            for row in rows:
                if Path(row['root'])==root:
                    require(row['name']==name and row['platforms']==platforms, CHANGED)
                    return resolve(store,row['id'])
                _separate(root,Path(row['root']))
                require(row['physical']!=binding['physical'], CHANGED)
            history = _history(root)
            for row in rows:
                prior = row['history']
                if history and prior!=history:
                    try:
                        other = _binding(row['root'])
                        if other['physical']==row['physical']:
                            prior = _history(Path(row['root']))
                    except (ValueError, OSError, RuntimeError):
                        # Unavailable applications retain their last known fingerprint.
                        pass
                if history and prior==history:
                    raise ValueError('Copied evidence cannot establish a new application.')
                if (binding['origin'] and row['origin']==binding['origin'] or
                        binding['revision'] not in ('unborn','unknown') and row['revision']==binding['revision']):
                    require(independent is True, 'Possible copy or fork. Confirm an independent application.')
            require(_binding(root)==binding, CHANGED)
            entry = dict(binding,id=state.new_id(),checkout=state.new_id(),name=name,
                         platforms=list(platforms),archived=False,history=history)
            rows.append(entry)
            return entry


def relink(store, app_id, root):
    """Explicitly acknowledge a move or revision change on the same physical checkout."""
    with _change(store) as rows:
        row = _find(rows,app_id)
        new = _binding(root)
        require(new['physical']==row['physical'],CHANGED)
        _separate(_path(store),Path(new['root']))
        for other in rows:
            if other is not row:
                _separate(Path(other['root']),Path(new['root']))
        row.update(new)
        return row


def rename(store, app_id, name):
    with _change(store) as rows:
        row = _find(rows,app_id)
        _metadata(name,row['platforms'])
        row['name'] = name
        return row


def archive(store, app_id):
    with _change(store) as rows:
        row = _find(rows,app_id)
        row['archived'] = True
        return row


def restore(store, app_id):
    with _change(store) as rows:
        row = _find(rows,app_id)
        require(all(row[k]==v for k,v in _binding(row['root']).items()), CHANGED)
        row['archived'] = False
        return row


def unregister(store, app_id):
    with _change(store) as rows:
        row = _find(rows,app_id)
        rows.remove(row)
        return row
