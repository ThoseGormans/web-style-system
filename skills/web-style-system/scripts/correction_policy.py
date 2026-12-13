"""Project-scoped correction permission. A design approval alone grants no writes."""
import re
import stat
import uuid

import verify_state as vs
from verify_state import digest, local, require

FILE = 'policy.v6.json'
HEAD = 'policy-head.v6.json'
LOCK = 'policy.v6.lock'
SCHEMA = 'correction-policy/6'
BLOCKED = vs.SKIP | {'test', 'tests', '__tests__', 'dist', 'build', 'generated', 'vendor',
                     'dependencies', 'coverage', 'reports', 'baselines', 'approvals', 'references'}


def private(root, home):
    require(home == local(root, vs.PRIVATE, must_exist=True)
            and local(home, '.gitignore', must_exist=True).read_text().strip() == '*',
            'Protect this project’s private verification folder first.')


def filename(name):
    require(isinstance(name, str) and re.fullmatch(r'(?:[A-Za-z0-9_-][\w.-]*/)+[\w-][\w.-]*\.css', name)
            and not name.lower().endswith(('.min.css', '.generated.css', '.test.css'))
            and all(part.lower() not in BLOCKED and not part.endswith('.') for part in name.split('/')),
            'Choose explicit source CSS files outside generated, test and private directories.')


def source(root, name):
    filename(name)
    path = local(root, name, must_exist=True)
    item = root
    for component in name.split('/'):
        item = item/component
        info = item.lstat()
        require(not stat.S_ISLNK(info.st_mode) and
                not getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                'Do not correct a linked source path.')
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_mode & stat.S_IWUSR,
            'Choose a writable, single-link regular CSS file.')
    return path


def scope(rules, files):
    for entries in (rules, files):
        require(isinstance(entries, (tuple, list)) and entries and all(isinstance(x, str) for x in entries)
                and len(set(entries)) == len(entries), 'Specify distinct rules and files.')
    require(all(re.fullmatch(r'[A-Za-z0-9_.:-]{1,128}', key) for key in rules), 'Specify exact rule IDs.')
    for name in files:
        filename(name)


def binding(root, home, record):
    import verify
    config = vs.load(local(home, 'config.json'))
    require(config.get('governance') is True and config.get('setupAt'), 'Enable governance first.')
    _, snapshot, model, problem = verify.snapshot(root, config)
    require(not problem and model and snapshot['version'] == config.get('installation')
            and not snapshot['gaps'] and snapshot['branch'] != 'unknown',
            'Review setup, approvals, decisions and coverage before enabling corrections.')
    require(set(record['rules']) <= {r['id'] for r in model['style']['rules']}, 'Unknown rule.')
    standard = local(root, model['style']['path'], must_exist=True)
    for name in record['files']:
        require(not source(root, name).samefile(standard)
                and any(name in graph for graph in snapshot['pages'].values()),
                'Choose mapped application styles only.')
    # Ordinary source bytes may change. The consumer graph and approved evidence may not.
    grant = {k:v for k,v in record.items() if k != 'binding'}
    return digest([grant, config, sorted(snapshot['files']), snapshot['pages'], snapshot['branch'],
                   snapshot['standard'], snapshot['governance']])


def current(root, home):
    path = local(home, FILE)
    default = dict(schema=SCHEMA, project=digest(str(root)), mode='verify', files=[], rules=[], branch=None)
    if not path.exists():
        return default
    private(root, home)
    record = vs.load(path)
    require(isinstance(record, dict) and record.get('schema') == SCHEMA
            and record.get('project') == default['project'], 'Wrong correction project.')
    if record.get('mode') == 'verify':
        return default
    require(vs.load(local(home,HEAD,must_exist=True)) == digest(record),
            'The correction permission changed. Review the current grant.')
    require(record.get('mode') in ('preview', 'automatic') and record.get('branch') == vs.branch(root)
            and record.get('binding') and record.get('permission'), 'Review correction permission and branch.')
    scope(record.get('rules'), record.get('files'))
    return record


def validate(root, home, record):
    require(record == current(root, home) and record['mode'] in ('preview', 'automatic')
            and binding(root, home, record) == record['binding'],
            'Review changed permissions, source scope, installation or governance.')


def configure(root, home, mode, rules=(), files=()):
    private(root, home)
    require(mode in ('verify', 'preview', 'automatic'), 'Choose verify, preview or automatic.')
    record = dict(schema=SCHEMA, project=digest(str(root)), mode=mode, files=[], rules=[], branch=None)
    path = local(home, FILE)
    # Disablement never waits on a browser or the verifier's writer lock.
    if mode == 'verify':
        with vs.lock(home, LOCK, wait=1):
            vs.save(local(home,HEAD),digest(record))
            vs.save(path, record)
        return record
    scope(rules, files)
    with vs.lock(home, LOCK):
        record.update(files=list(files), rules=list(rules), branch=vs.branch(root), permission=uuid.uuid4().hex)
        record['binding'] = binding(root, home, record)
        vs.save(local(home,HEAD),digest(record))
        vs.save(path, record)
    return record
