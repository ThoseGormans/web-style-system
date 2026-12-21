"""Private source comparisons for Results. Never execute, render or rewrite the project."""
from collections import Counter, defaultdict
import os
from pathlib import Path
import re

import project_discovery as discovery
import style_scan as css
from verify_metrics import safe
from verify_state import digest, local, require

SCHEMA = 'results-styles/1'
FIELDS = 'sheetsBefore sheetsAfter rulesBefore rulesAfter added modified consolidated removed duplicates conflicts'.split()
GENERATED = re.compile(r'@generated|do not edit|Stage 1 proposed stylesheet', re.I)
COMMENTS = re.compile(css.STRINGS.pattern + r'|/\*.*?\*/', re.S)
SPACE = css.CSS_SPACE
# Bound expansion of large selector lists and declaration blocks in a single source file.
MAX_ENTRIES = 100_000


def _selectors(text):
    # Split a selector list, preserving commas in attributes and functional pseudos.
    start = 0
    members = []
    for end, _ in css._tokens(text.replace(',', ';') + ';', 0, len(text) + 1):
        selector = text[start:end].strip(SPACE)
        require(selector, 'Missing selector.')
        members.append(digest(selector))
        require(len(members) <= MAX_ENTRIES, 'Too many selectors.')
        start = end + 1
    require(members and start == len(text) + 1, 'Unsupported selector.')
    return sorted(set(members))


def _rules(text):
    """Retain block boundaries, including empty rules, without persisting selector or value text."""
    context, rules = [], []
    rule = None
    start = size = 0
    for end, token in css._tokens(text, 0, len(text)):
        part = COMMENTS.sub(lambda m: ' ' if m[0].startswith('/*') else m[0], text[start:end]).strip(SPACE)
        start = end + 1
        if token == '{':
            require(rule is None and part and len(context) < 64, 'Unsupported nesting.')
            if part.startswith('@'):
                require(re.match(r'@(media|supports|layer|container|scope|starting-style)(?=[ \t\f\r\n(]|$)', part, re.I | re.A)
                        and part.lower() != '@layer', 'Unsupported group.')
                context.append(digest(part))
            else:
                rule = dict(context=digest(context), selector=digest(part), members=_selectors(part), declarations=[])
                rules.append(rule)
                size += len(rule['members'])
                require(size <= MAX_ENTRIES, 'Too many selectors.')
            continue
        if part:
            if rule is None:
                require(token == ';' and not context and re.match(r'@(import|charset|namespace|layer)\b', part, re.I | re.A),
                        'Unsupported directive.')
            else:
                left, _, right = part.partition(':')
                prop, value = left.strip(SPACE), right.strip(SPACE)
                require(css.PROP.fullmatch(prop) and prop.isascii() and css._public(prop)
                        and not discovery.PRIVATE.search(prop) and value,
                        'Unsupported declaration.')
                if not prop.startswith('--'):
                    prop = prop.lower()
                rule['declarations'].append([prop, digest(value)])
                size += len(rule['members'])
                require(size <= MAX_ENTRIES, 'Too many declarations.')
        if token == '}':
            if rule is not None:
                rule = None
            else:
                require(context, 'Unbalanced group.')
                context.pop()
    require(not context and rule is None and not COMMENTS.sub('', text[start:]).strip(SPACE), 'Incomplete CSS.')
    return rules


def _ignored(name):
    name = name.lower()
    return name.startswith('.') or name in discovery.EXCLUDE or name == 'proposed.css' or '.min.' in name


def _allowed(name):
    return (css._public(name) and re.fullmatch(r'[a-zA-Z0-9._+()\[\] /-]+', name)
            and not any(discovery.PRIVATE.search(p) for p in name.split('/')))


def _read(root, name):
    raw = discovery._read(root, name, set())
    if raw is not None:
        try:
            return raw.decode('utf-8-sig')
        except UnicodeError:
            pass


def _sheets(root, excluded):
    sheets = {}
    errors = []
    for folder, dirs, files in os.walk(root, onerror=errors.append):
        for name in list(dirs):
            path = Path(folder) / name
            if _ignored(name):
                dirs.remove(name)
            elif not _allowed(name) or path.is_symlink() or path.resolve(strict=True) != path:
                dirs.remove(name)
                errors.append(True)
        for name in sorted(files):
            path = Path(folder) / name
            if path.suffix.lower() not in css.SHEETS or _ignored(name) or path in excluded:
                continue
            relative = path.relative_to(root).as_posix()
            if not _allowed(relative):
                errors.append(True)
                continue
            content = _read(root, relative)
            if content is not None and GENERATED.search(content[:512]):
                continue
            sheets[relative] = None
            if content is not None and path.suffix.lower() == '.css':
                try:
                    sheets[relative] = _rules(content)
                except ValueError:
                    pass
    return None if errors else sheets


def _components(root, components, excluded):
    """A bare binding designates a dedicated definition file. Shared files require distinct spans."""
    if components is None:
        return None
    require(isinstance(components, list), 'Provide a component inventory.')
    groups = defaultdict(list)
    ids = set()
    for item in components:
        require(isinstance(item, dict), 'Expected a component binding.')
        key, name = item.get('id'), item.get('path')
        require(isinstance(key, str) and re.fullmatch(r'[\w.-]{1,128}', key) and css._public(key)
                and not discovery.PRIVATE.search(key) and key not in ids, 'Use unique safe component IDs.')
        ids.add(key)
        path = local(root, name)
        require(_allowed(name) and path not in excluded and path.suffix.lower() in discovery.WEB | discovery.OTHER
                and not any(_ignored(p) for p in name.split('/')), 'Select a maintained component source.')
        groups[path].append(item)
    definitions = {}
    for path, items in groups.items():
        name = path.relative_to(root).as_posix()
        text = _read(root, name)
        if text is None or GENERATED.search(text[:512]):
            return None
        spans = []
        for item in items:
            markers = [item.get('startMarker'), item.get('endMarker')]
            if markers == [None, None] and len(items) == 1:
                start, end = 0, len(text)
            else:
                if not all(isinstance(m, str) and m.strip() and len(m) <= 256
                           and text.find(m) == text.rfind(m) != -1 for m in markers):
                    return None
                start = text.index(markers[0]) + len(markers[0])
                end = text.index(markers[1])
            if start >= end or any(start < b and end > a for a, b in spans):
                return None
            spans.append((start, end))
            definitions[item['id']] = dict(binding=digest([name, markers]), content=digest(text[start:end]))
    return definitions


def snapshot(root, components, *, exclude=()):
    """Capture private evidence. Exclude generated package files in both observations."""
    root = Path(root).absolute()
    require(root.resolve(strict=True) == root and root.is_dir(), 'Select a local application directory.')
    excluded = {local(root, name) for name in exclude}
    try:
        sheets = _sheets(root, excluded)
    except (OSError, RuntimeError):
        sheets = None
    return safe(dict(schema=SCHEMA, scope=digest([str(root), sorted(map(str, excluded))]), sheets=sheets,
                     components=_components(root, components, excluded)))


def _groups(sheets):
    groups = defaultdict(Counter)
    for path, rules in sheets.items():
        for rule in rules:
            key = path, rule['context'], tuple(rule['members'])
            groups[key][tuple(map(tuple, rule['declarations']))] += 1
    return groups


def _changes(before, after):
    old, new = _groups(before), _groups(after)
    added = modified = consolidated = removed = 0
    # Joining identical single-selector blocks into one grouped rule is directly observable.
    for (path, context, selectors), blocks in new.items():
        if len(selectors) < 2:
            continue
        sources = [(path, context, (s,)) for s in selectors]
        for block, count in (blocks - old.get((path, context, selectors), Counter())).items():
            joined = min([count] + [old[k][block] - new.get(k, Counter())[block] if k in old else 0 for k in sources])
            if joined > 0:
                for k in sources:
                    old[k][block] -= joined
                blocks[block] -= joined
                consolidated += joined * (len(selectors) - 1)
    for k in old.keys() | new.keys():
        a, b = old[k], new[k]
        missing, extra = a - b, b - a
        lost, gained = missing.total(), extra.total()
        # Collapse repeated identical blocks only if a copy is retained.
        copies = min(max(0, lost - gained), sum(n for block, n in missing.items() if b[block]))
        consolidated += copies
        lost -= copies
        # Join separate blocks only when the new block carries their exact declarations.
        if lost > gained == 1 and b.total() == 1 and Counter(
                d for block in missing.elements() for d in block) == Counter(next(iter(extra))):
            consolidated += lost - gained
        else:
            modified += min(lost, gained)
            removed += max(0, lost - gained)
            added += max(0, gained - lost)
    return dict(added=added, modified=modified, consolidated=consolidated, removed=removed)


def _properties(sheets, *, include_lists=False):
    values = defaultdict(list)
    for path, rules in sheets.items():
        for rule in rules:
            selectors = set(rule['members'])
            if include_lists:
                selectors.add(rule['selector'])
            for selector in selectors:
                for prop, value in rule['declarations']:
                    values[path, rule['context'], selector, prop].append(value)
    return values


def _compatible(before, after):
    return (all(isinstance(s, dict) and s.get('schema') == SCHEMA and s.get('scope')
                and 'sheets' in s and 'components' in s for s in (before, after))
            and before['scope'] == after['scope'])


def changed_selector_properties(before, after):
    """Observed declaration changes only. The caller must separately verify consumers and rendering."""
    if not _compatible(before, after) or before['sheets'] is None or after['sheets'] is None:
        return set()
    unsupported = {path for s in (before, after) for path, rows in s['sheets'].items() if rows is None}
    a, b = [_properties({k: v for k, v in s['sheets'].items() if k not in unsupported}, include_lists=True)
            for s in (before, after)]
    return {(path, selector, prop) for path, ctx, selector, prop in a.keys() | b.keys()
            if a[path, ctx, selector, prop] != b[path, ctx, selector, prop]}


def changed_properties(before, after):
    return {(path, prop) for path, _, prop in changed_selector_properties(before, after)}


def _origins(sheets):
    """Without a measured condition, only unique unconditional declarations can be paired."""
    origins = {}
    unconditional = digest([])
    for path, rules in sheets.items():
        for rule in rules or []:
            for selector in rule['members']:
                for prop, value in rule['declarations']:
                    key = path, selector, prop
                    origins[key] = value if key not in origins and rule['context'] == unconditional else None
        # A grouped selector can only speak for the whole group if every member is unambiguous.
        for rule in rules or []:
            if rule['members'] != [rule['selector']]:
                for prop, value in rule['declarations']:
                    if all(origins[path, s, prop] == value for s in rule['members']):
                        origins[path, rule['selector'], prop] = value
    return origins


def unambiguous_changes(before, after):
    """Restrict attribution to one unchanged binding with one source value on each side."""
    if not _compatible(before, after) or before['sheets'] is None or after['sheets'] is None:
        return set()
    old, new = _origins(before['sheets']), _origins(after['sheets'])
    return {k for k in old.keys() & new.keys() if old[k] and new[k] and old[k] != new[k]}


def compare(before, after):
    """Return source counts, changed definition IDs and owner-safe limitations."""
    counts = dict.fromkeys(FIELDS)
    if not _compatible(before, after):
        return counts, None, ['The original and current source records could not be compared.']
    gaps = []
    for suffix, snap in [('Before', before), ('After', after)]:
        sheets = snap['sheets']
        if sheets is not None:
            counts['sheets' + suffix] = len(sheets)
            if None not in sheets.values():
                counts['rules' + suffix] = sum(map(len, sheets.values()))
    if counts['rulesBefore'] is not None:
        values = _properties(before['sheets'])
        counts['duplicates'] = sum(len(v) - len(set(v)) for v in values.values())
        counts['conflicts'] = sum(len(set(v)) > 1 for v in values.values())
    if counts['rulesBefore'] is not None and counts['rulesAfter'] is not None:
        counts.update(_changes(before['sheets'], after['sheets']))
    else:
        gaps.append('Some stylesheets could not be read or use unsupported syntax.')
    a, b = before['components'], after['components']
    changed = None
    if a is not None and b is not None and a.keys() == b.keys() and all(a[k]['binding'] == b[k]['binding'] for k in a):
        changed = sorted(k for k in a if a[k]['content'] != b[k]['content'])
    else:
        gaps.append('The original and current shared component definitions could not all be matched.')
    return counts, changed, gaps
