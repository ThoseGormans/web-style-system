"""One measured cause, one CSS file, one attempt per edit.

The caller owns writer.lock, maps the declaration and supplies evidence checks.
A separate correction lock excludes recursive repairs, including during rechecks.
"""
from datetime import datetime, timezone
from difflib import unified_diff
from hashlib import sha256
import os
import re
import stat
from time import perf_counter, sleep

import correction_policy as policy
import verify_state as vs
from verify_state import digest, local, require
from worksheet_io import scan_private

FILE = 'corrections.v6.json'
HEAD = 'corrections-head.v6.json'
STAGE = 'corrections-next.v6.json'
SCHEMA = 'corrections/6'
LOCK = 'correction.v6.lock'
ACTIVE = ('prepared', 'applied', 'restoring')
CONFLICT = ('Preserve the current edit. Compare the private patch and original with the current CSS, '
            'reconcile manually, then verify and explicitly reauthorize corrections.')
RUN = re.compile('[a-f0-9]{32}')
VALUE = re.compile(r'[A-Za-z0-9."#%_,() -]{1,192}')


def validate_changes(changes):
    require(isinstance(changes, (tuple, list)) and all(
        isinstance(c, dict) and set(c) == {'property', 'from', 'to'}
        and all(isinstance(v, str) for v in c.values())
        and re.fullmatch('[a-z][a-z-]{0,63}', c['property'])
        and VALUE.fullmatch(c['from']) and VALUE.fullmatch(c['to'])
        for c in changes), 'Only publish plain declaration values.')
    scan_private(list(changes))


def elapsed(start):
    return round((perf_counter() - start) * 1000, 3)


def checkpoint(home):
    """The head commits one exact state, including transitions within an attempt."""
    path = local(home, FILE)
    head = local(home, HEAD)
    if not head.exists():
        require(not path.exists(), 'Missing correction journal head. Recover the matching checkpoint.')
        return None, None
    expected = vs.load(head)
    # A crash after the head write can leave the committed journal at STAGE.
    # Reading history, including local lookup, must not finish the rename.
    for candidate in (path, local(home, STAGE)):
        if candidate.exists():
            doc = vs.load(candidate)
            if digest(doc) == expected:
                return candidate, doc
    raise ValueError('Stale correction journal. Recover the matching checkpoint.')


def history(home):
    path, doc = checkpoint(home)
    archives = {m[1] for entry in home.iterdir()
                if (m := re.fullmatch(r'correction-([a-f0-9]{32})\.(?:original|reverted)', entry.name))}
    if path is None:
        require(not archives, 'Missing correction journal. Recover it before enabling writes.')
        return []
    require(isinstance(doc, dict) and doc.get('schema') == SCHEMA
            and doc.get('project') == digest(str(home.parents[2])) and isinstance(doc.get('events'), list),
            'Wrong correction journal.')
    seen = set()
    for row in doc['events']:
        require(isinstance(row, dict) and row.get('id') == digest([row.get('edit'), row.get('cause')])[:32]
                and row['id'] not in seen and row.get('status') in (*ACTIVE, 'verified', 'skipped',
                    'preview', 'rejected', 'conflict', 'rolledBack', 'interrupted')
                and RUN.fullmatch(row['edit']) and RUN.fullmatch(row['original']),
                'Invalid correction history.')
        seen.add(row['id'])
        validate_changes(row.get('changes'))
        if row['attempted']:
            policy.filename(row['file'])
            require(row['mode'] == 'automatic' and row['permission'], 'Missing correction permission.')
    require(archives <= seen, 'Incomplete correction journal. Check all original files.')
    return doc['events']


def publish(home, staged, path, expected):
    """Retry journal publication only, never the source edit or the review."""
    head = path.name == HEAD
    previous = vs.load(path) if head and path.exists() else None

    def write():
        if head:
            vs.save(path, expected)
        else:
            staged.replace(path)
    try:
        write()
    except PermissionError as error:
        # Windows can deny replacement while an observer reads the old journal.
        if getattr(error, 'winerror', None) not in (5, 32) or (
                head and error.filename2 != str(path)):
            raise
        sleep(0.01)
        pointer = local(home, HEAD)
        require((pointer if head else local(home, FILE)) == path and local(home, STAGE) == staged
                and (vs.load(pointer) if pointer.exists() else None) == (previous if head else expected)
                and digest(vs.load(staged)) == expected,
                'Correction checkpoint changed during publication.')
        write()


def save(home, rows, row, **updates):
    path = local(home, FILE)
    staged = local(home, STAGE)
    if staged.exists():
        committed, previous = checkpoint(home)
        if committed == staged:
            publish(home, staged, path, digest(previous))
    row.update(updates)
    doc = dict(schema=SCHEMA, project=digest(str(home.parents[2])), events=rows)
    vs.save(staged, doc)
    expected = digest(doc)
    publish(home, staged, local(home, HEAD), expected)
    publish(home, staged, path, expected)
    return row


def event(home, edit, cause, rule, original, affected):
    root = home.parents[2]
    policy.private(root, home)
    require(isinstance(edit, str) and RUN.fullmatch(edit) and isinstance(original, str) and RUN.fullmatch(original)
            and isinstance(cause, str) and cause and isinstance(rule, str) and rule
            and isinstance(affected, (list,tuple)) and affected and all(isinstance(p, str) and p for p in affected)
            and len(affected) == len(set(affected)), 'Identify the measured edit, cause, rule and affected pages.')
    scan_private([cause, rule, *affected])
    key = digest([edit, cause])[:32]
    rows = history(home)
    for existing in rows:
        if existing['id'] == key:
            return rows, existing
    permission = policy.current(root, home)
    row = dict(id=key, edit=edit, cause=cause, rule=rule, original=original, affected=list(affected),
               at=datetime.now(timezone.utc).isoformat(), mode=permission['mode'], branch=permission['branch'],
               permission=permission.get('permission'), status=None, reason='', attempted=False, eligible=False,
               interrupted=False, file=None, patch=None, before=None, after=None, changes=[],
               corrected=None, restored=None, restorationVerified=None, patchMs=None, recheckMs=None)
    rows.append(row)
    return rows, row


def skip(home, *, edit, cause, rule, original, affected, reason):
    with vs.lock(home, LOCK):
        rows, row = event(home, edit, cause, rule, original, affected)
        if row['status']:
            return row
        scan_private(reason)
        return save(home, rows, row, status='skipped', reason=reason)


def patch_text(name, before, after):
    require(type(before) is bytes and type(after) is bytes and before != after,
            'Require a byte-specific correction.')
    lines = unified_diff(before.decode().splitlines(True), after.decode().splitlines(True),
                         'a/'+name, 'b/'+name, n=0)
    patch = ''.join(line if line.endswith('\n') else line+'\n\\ No newline at end of file\n' for line in lines)
    scan_private(patch)
    return patch


def identity(path, expected):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and vs.file_hash(path) == expected,
            'Correction source changed.')
    return [info.st_dev, info.st_ino, info.st_mtime_ns, stat.S_IMODE(info.st_mode)]


def move_new(src, dst):
    # No replace: if an editor creates the destination, their file must win.
    require(src.resolve(strict=True) == src and dst.resolve() == dst, 'Recheck linked paths.')
    if os.name == 'nt':
        src.rename(dst)
    else:
        os.link(src, dst, follow_symlinks=False)
        src.unlink()


def swap(path, old, staged, before, after, expected_identity):
    require(identity(path, before) == expected_identity, 'Source changed before publication.')
    staged_identity = identity(staged, after)
    move_new(path, old)
    try:
        require(identity(old, before) == expected_identity and identity(staged, after) == staged_identity,
                'Correction conflicted with another writer.')
        move_new(staged, path)
    except BaseException:
        if not path.exists():
            move_new(old, path)
        raise


def artifact(home, row, suffix):
    return local(home, 'correction-'+row['id']+'.'+suffix)


def check(row, verify, stage):
    start = perf_counter()
    try:
        result = verify(stage)
        run = result['run']
        require(isinstance(run, str) and RUN.fullmatch(run) and run not in (row['original'], row['corrected']),
                'Require a fresh verification run.')
        row[stage] = run
        return result.get('passed') is True
    except Exception:
        # The caller may fail during build, browser capture or receipt validation.
        return False
    finally:
        row['recheckMs'] = (row['recheckMs'] or 0) + elapsed(start)


def restore(root, home, rows, row, verify):
    try:
        require(vs.branch(root) == row['branch'], 'Branch changed.')
        name = row['file']
        if row['interrupted']:
            grant = policy.current(root, home)
            require(grant['mode'] == 'automatic' and grant['permission'] == row['permission']
                    and name in grant['files'] and row['rule'] in grant['rules']
                    and digest(vs.load(local(home,'config.json'))) == row['configuration'],
                    'Permission changed before recovery.')
        original = artifact(home, row, 'original')
        path = local(root, name)
        if row['status'] == 'restoring' and not original.exists():
            require(identity(policy.source(root, name), row['before']) == row['sourceIdentity'],
                    'Missing original.')
        elif row['status'] == 'prepared' and not original.exists():
            require(identity(policy.source(root, name), row['before']) == row['sourceIdentity'],
                    'Source changed before the write.')
            return save(home, rows, row, status='interrupted' if row['interrupted'] else 'rejected',
                        reason='Source was not changed. Verify again.')
        else:
            require(identity(original, row['before']) == row['sourceIdentity'], 'Original changed.')
            if not path.exists() and (row['status'] == 'restoring' or
                                      row['status'] == 'prepared' and artifact(home,row,'stage').exists()):
                # Restart between the two no-clobber moves.
                move_new(original, path)
            else:
                path = policy.source(root, name)
                save(home, rows, row, status='restoring')
                swap(path, artifact(home,row,'reverted'), original, row['after'], row['before'], row['patchIdentity'])
        require(identity(policy.source(root, name), row['before']) == row['sourceIdentity'],
                'Restored bytes changed.')
        verified = check(row, verify, 'restored')
        require(identity(policy.source(root, name), row['before']) == row['sourceIdentity'],
                'Source changed during reverification.')
    except (OSError, ValueError):
        return save(home, rows, row, status='conflict', reason=CONFLICT)
    return save(home, rows, row, status='rolledBack', restorationVerified=verified,
                reason='Original restored. Review the fresh findings.' if verified else
                       'Original restored. Reverification failed or was unavailable. Verify again.')


def recover(root, home, verify):
    policy.private(root, home)
    with vs.lock(home, LOCK):
        rows = history(home)
        recovered = []
        for row in rows:
            if row['status'] in ACTIVE:
                row['interrupted'] = True
                recovered.append(restore(root, home, rows, row, verify))
        return recovered


def execute(root, home, *, edit, cause, rule, file, before, after, original, affected, guard, verify, changes=()):
    policy.private(root, home)
    with vs.lock(home, LOCK):
        rows, row = event(home, edit, cause, rule, original, affected)
        if row['status']:
            return row
        row['eligible'] = True
        start = perf_counter()
        try:
            grant = policy.current(root, home)
            require(row['permission'] and grant['permission'] == row['permission']
                    and rule in grant['rules'] and file in grant['files'], 'Outside approved scope.')
            require(not any(r['status'] in ACTIVE or r['status'] == 'conflict'
                            and r['permission'] == row['permission'] for r in rows), 'Recovery required.')
            policy.validate(root, home, grant)
            patch = patch_text(file, before, after)
            validate_changes(changes)
            row.update(file=file, patch=patch, before=sha256(before).hexdigest(), after=sha256(after).hexdigest(),
                       changes=list(changes))
            path = policy.source(root, file)
            row['sourceIdentity'] = identity(path, row['before'])
            require(guard() is True, 'Evidence or authorization changed.')
            policy.validate(root, home, grant)
            require(identity(policy.source(root,file), row['before']) == row['sourceIdentity'],
                    'Editor changed the source.')
            if grant['mode'] == 'preview':
                return save(home, rows, row, status='preview', patchMs=elapsed(start),
                            reason='Preview only. Review the proposed change and affected views. No CSS was changed.')
            staged = artifact(home,row,'stage')
            vs.atomic(staged, after)
            staged.chmod(row['sourceIdentity'][-1])
            row['patchIdentity'] = identity(staged, row['after'])
            with vs.lock(home, policy.LOCK):
                require(policy.current(root, home) == grant, 'Permission revoked.')
                save(home, rows, row, status='prepared', attempted=True,
                     configuration=digest(vs.load(local(home,'config.json'))))
                swap(policy.source(root,file), artifact(home,row,'original'), staged,
                     row['before'], row['after'], row['sourceIdentity'])
            save(home, rows, row, status='applied', patchMs=elapsed(start))
        except (OSError, ValueError):
            row['patchMs'] = elapsed(start)
            if row['status'] in ACTIVE:
                return restore(root, home, rows, row, verify)
            return save(home, rows, row, status='rejected',
                        reason='Review the authorized scope, source, decision, evidence and recovery history.')
        if check(row, verify, 'corrected'):
            try:
                policy.validate(root, home, grant)
                require(identity(policy.source(root,file), row['after']) == row['patchIdentity'],
                        'Editor changed the result.')
                require(identity(artifact(home,row,'original'), row['before']) == row['sourceIdentity'],
                        'Original changed.')
                return save(home, rows, row, status='verified', reason='Fresh verification confirmed the correction.')
            except (OSError, ValueError):
                pass
        return restore(root, home, rows, row, verify)
