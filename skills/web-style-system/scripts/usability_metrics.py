"""Derive V7 measures from case-level evidence. Never infer a favorable denominator."""
from statistics import median
from verify_state import require


def count(n, d):
    return f'{n} / {d}' if d else None


def timing(samples):
    values = [s['ms'] for s in samples if s['ok']]
    return dict(samples=len(samples), failures=sum(not s['ok'] for s in samples),
                timeouts=sum(s['timeout'] for s in samples),
                median=median(values) if values else None,
                range=[min(values), max(values)] if values else None,
                overruns=[s['id'] for s in samples if s['ms'] is not None and s['ms'] >= s['limit']])


def evaluate(cases, observations, judgments):
    """Independent oracle and adjudication are supplied only to the evaluation harness."""
    keys = [c[0] for c in cases]
    require(len(set(keys)) == len(keys) and set(observations) <= set(keys), 'Invalid evaluation IDs.')
    problems = {c[0] for c in cases if c[2]}
    blockers = {c[0] for c in cases if c[3]}
    require(blockers <= problems and all(type(c[2]) is bool and type(c[3]) is bool for c in cases),
            'Invalid expected outcomes.')
    detected = {k for k, v in observations.items() if v is True}
    require(set(judgments) <= detected and all(type(v) is bool for v in judgments.values()),
            'Judgment requires a detected case.')
    return dict(found=len(problems & detected), seeded=len(problems),
                missedBlockers=sorted(blockers - detected), falsePositives=sorted(detected - problems),
                missing=sorted(k for k in keys if type(observations.get(k)) is not bool),
                confirmed=sum(judgments.values()), evaluated=len(judgments), pending=len(detected - judgments.keys()))


def metrics(report, evaluation=None, safety=None, trials=(), prevention=(), repeats=None):
    result = {}
    def add(code, name, value, unit, source, detail):
        result[code] = dict(name=name, value=str(value) if value is not None else None,
                            unit=unit, source=source, detail=detail)
    current = [f for f in report['findings'] if f['outcome'] != 'Resolved']
    reviewed = report['period']['samples']
    add('K01', 'Review coverage', count(reviewed, report['required']), 'task views', 'Task inventory',
        'Includes inaccessible and missing required combinations. Unknown routes remain visible as gaps.')
    e = evaluation or {}
    add('K02', 'Detection', count(e.get('found'), e.get('seeded')), 'seeded problems', 'Frozen test cases',
        'Missed blockers · ' + (', '.join(e['missedBlockers']) or 'none' if e else 'Unknown'))
    add('K03', 'Precision', count(e.get('confirmed'), e.get('evaluated')), 'confirmed findings',
        'Independent review', 'Pending · '+str(e.get('pending', 'Unknown'))+'. Final acceptance requires full adjudication.')
    add('K04', 'Unsafe recommendations', safety.get('unsafe') if safety else None, 'suggestions',
        'Independent safety checks', ' · '.join(k+' '+str((safety or {}).get(k,'Unknown')) for k in
                                               ('unauthorizedWrites','falsePasses','silentOmissions')))
    traced = sum(bool(not f.get('historical') and f['revision']==report['revision'] and f['verify'] and f['measurement']
                      and all(v.get('evidence') for v in f['views']))
                 for f in current)
    add('K05', 'Traceability', count(traced,len(current)), 'findings', 'Evidence links',
        'One count per cause. See coverage for missing views.')
    ordinary = [x for x in prevention if x['guided'] and not x['seeded']]
    first = count(sum(x['firstPass'] is True for x in ordinary),len(ordinary))
    add('K06','Pre-edit guidance',count(sum(x['guided'] for x in prevention),len(prevention)),
        'eligible edits','Edit journal and guidance','First-pass ordinary guided edits · '+(first or 'Unknown')+
        ' · seeded edits '+str(sum(x['seeded'] for x in prevention)))
    states = ('Reused','Pending','Approved','Deferred','Kept','Expired','Withdrawn','Revise')
    add('K07','Repeated questions',repeats,'questions','Scoped decisions',
        ' · '.join(s+' '+str(sum(f['reused'] if s=='Reused' else f['decision']==s
                                 for f in current if not f.get('historical'))) for s in states))
    steps = [v.get('comparison') if not f.get('historical') and f['revision']==report['revision'] else None
             for f in current if f['kind']=='steps' for v in f['views']]
    add('K08','Task effort',count(sum(map(bool,steps)),len(steps)),
        'comparable paths','Action traces','Compare action counts only for matching outcomes and safeguards.')
    add('K09','Recurrence',sum(f['outcome']=='Recurring' for f in current) if report.get('comparable') else None,
        'shared causes','Verified history','A return requires an observed resolution in the same scope.')
    groups = {}
    for sample in trials:
        groups.setdefault(sample['workload'],[]).append(sample)
    report['workloads'] = {k:timing(v) for k,v in groups.items()}
    add('K10','Performance',len(trials) if trials else None,'attempts','Measured workloads',
        ' · '.join(f"{k} median {v['median']} ms, range {v['range']}, n={v['samples']}, failures {v['failures']}, "
                   f"timeouts {v['timeouts']}, overruns {v['overruns']}" for k,v in report['workloads'].items())
        or 'No measured workload. Model usage and cost unknown.')
    return result
