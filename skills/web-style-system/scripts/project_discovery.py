"""Find possible web projects, routes, shared sources and stylesheet entries without running project code."""
import argparse
from collections import defaultdict
import json
from pathlib import Path, PurePosixPath
import re

import style_scan
from verify_state import CODE, SKIP, digest, local, require
from worksheet_io import parse_json

FRAMEWORKS = {
    'next': 'Next.js', 'react': 'React', 'vue': 'Vue', 'nuxt': 'Nuxt', '@angular/core': 'Angular',
    'astro': 'Astro', 'svelte': 'Svelte', '@sveltejs/kit': 'SvelteKit', 'vite': 'Vite',
    'tailwindcss': 'Tailwind CSS', 'react-router': 'React Router', 'react-router-dom': 'React Router',
    'vue-router': 'Vue Router', '@angular/router': 'Angular Router',
}
COMPONENTS = {'.vue': 'Vue', '.astro': 'Astro', '.svelte': 'Svelte'}
NEXT_PAGE = {'.ts', '.tsx', '.js', '.jsx', '.mdx'}
PAGES = {'Next.js': NEXT_PAGE, 'Nuxt': {'.vue'}, 'Astro': {'.astro', '.mdx'}}
METADATA = {'.git', '.agents', '.codex', '.claude', '.gitignore', 'README.md', 'AGENTS.md', 'CLAUDE.md'}
EXCLUDE = SKIP | style_scan.VENDOR | style_scan.GENERATED | {'__tests__', '__fixtures__'}
PRIVATE = re.compile(r'(?i)(?:^|[. _-])(?:private|secrets?|credentials?|captures?|cookies?|sessions?)(?:[. _-]|$)'
                     r'|[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}')
WEB = CODE | style_scan.MARKUP | style_scan.SHEETS | {'.cjs', '.mts', '.cts'}
OTHER = {'.php', '.cshtml', '.razor', '.twig', '.ejs', '.erb', '.aspx', '.jsp', '.liquid', '.pug'}
UNREADABLE = 'Some sources were linked, sensitive, oversized or unreadable.'


def _read(root, name, gaps):
    try:
        path = local(root, name, must_exist=True)
        info = path.stat()
        if path.is_file() and info.st_nlink == 1 and info.st_size <= style_scan.MAX_SIZE:
            return path.read_bytes()
    except (OSError, ValueError, RuntimeError):
        pass
    gaps.add(UNREADABLE)


def _frameworks(data, gaps):
    found = set()
    try:
        manifest = parse_json(data)
        for field in ('dependencies', 'devDependencies', 'peerDependencies'):
            packages = manifest.get(field, {})
            if not isinstance(packages, dict):
                raise ValueError
            found.update(FRAMEWORKS[key] for key in packages if key in FRAMEWORKS)
    except (ValueError, AttributeError, RecursionError):
        gaps.add('Review the invalid package manifest.')
        return []
    return sorted(found)


def _inventory(root, gaps):
    files, manifests = [], {}
    pending = [root]
    fresh = None
    while pending:
        folder = pending.pop()
        try:
            entries = sorted(folder.iterdir())
            if folder == root:
                content = [path for path in entries if path.name not in METADATA]
                if not content:
                    fresh = 'site'
                elif len(content) == 1 and content[0].name in ('app', 'src', 'site', 'public'):
                    only = local(root, content[0].name, must_exist=True)
                    if only.is_dir() and not any(only.iterdir()):
                        fresh = only.name
            for path in entries:
                if path.name.startswith('.') or path.name.lower() in EXCLUDE:
                    continue
                name = path.relative_to(root).as_posix()
                if (path.is_symlink() or PRIVATE.search(path.name) or not style_scan._public(name)
                        or not re.fullmatch(r'[a-zA-Z0-9._+()\[\] /-]+', name)):
                    gaps.add(UNREADABLE)
                    continue
                if path.is_dir():
                    pending.append(local(root, name, must_exist=True))
                elif not path.is_file() or path.stat().st_nlink != 1:
                    gaps.add(UNREADABLE)
                elif path.name == 'package.json':
                    data = _read(root, name, gaps)
                    manifests[str(PurePosixPath(name).parent)] = _frameworks(data, gaps) if data is not None else []
                elif path.suffix.lower() in WEB:
                    files.append(name)
                elif path.suffix.lower() in OTHER:
                    gaps.add('Review unsupported templates and server routes.')
        except (OSError, ValueError, RuntimeError):
            gaps.add(UNREADABLE)
    return sorted(files), manifests, fresh if not files and not gaps else None


def _documents(root, names, gaps):
    for name in names:
        data = _read(root, name, gaps)
        if data is not None:
            try:
                yield name, data.decode('utf-8')
            except UnicodeError:
                gaps.add(UNREADABLE)


def _route(file, project, frameworks, names, gaps):
    """Map only static HTML and familiar file routing conventions. Preserve dynamic patterns."""
    relative = PurePosixPath(file).relative_to(project)
    parts = list(relative.parts)
    ext = relative.suffix.lower()
    inherited = []
    if ext in ('.html', '.htm'):
        if any(part in ('components', 'partials', 'templates', 'emails', 'reports') for part in parts[:-1]):
            gaps.add('Review components, reports and email templates with their consumers.')
            return
        if parts[0] in ('app', 'site', 'src', 'web', 'public'):
            parts.pop(0)
        if relative.stem == 'index':
            parts.pop()
    else:
        if parts[0] == 'src':
            parts.pop(0)
        if len(parts) < 2:
            return
        folder = parts.pop(0)
        base = PurePosixPath(file).parents[len(parts)-1]
        if ((folder == 'app' and relative.stem == 'page' and ext in NEXT_PAGE and 'Next.js' in frameworks)
                or (folder == 'routes' and relative.name == '+page.svelte' and 'SvelteKit' in frameworks)):
            layout = '+layout' if folder == 'routes' else 'layout'
            parts.pop()
            for depth in range(len(parts)+1):
                parent = base.joinpath(*parts[:depth])
                for suffix in (('.svelte',) if folder == 'routes' else ('.tsx', '.jsx', '.js', '.ts')):
                    path = str(parent / (layout + suffix))
                    if path in names:
                        inherited.append(path)
        elif (folder == 'pages' and any(ext in PAGES.get(f, ()) for f in frameworks)
              and parts[0] != 'api' and not relative.stem.startswith('_')):
            if relative.stem == 'index':
                parts.pop()
            else:
                parts[-1] = relative.stem
            if 'Next.js' in frameworks:
                inherited = [str(base / ('_app' + suffix)) for suffix in ('.tsx', '.jsx', '.js', '.ts')
                             if str(base / ('_app' + suffix)) in names]
        else:
            return
        gaps.add('Confirm framework routing and rendered states.')
    route = '/' + '/'.join(parts)
    if not re.fullmatch(r'/[a-zA-Z0-9/_\-.]*', route):
        gaps.add('Review dynamic routes and choose safe sample data.')
    return dict(id='page-' + digest([file])[:24], file=file, route=route, dependencies=inherited)


def discover(project='.'):
    root = Path(project).absolute()
    require(root.resolve(strict=True) == root and root.is_dir(), 'Select a local project directory.')
    gaps = set()
    files, manifests, fresh = _inventory(root, gaps)
    groups = defaultdict(list)
    for name in files:
        path = PurePosixPath(name)
        owner = next((str(p) for p in path.parents if str(p) in manifests), '.')
        if owner == '.' and len(path.parts) >= 3 and path.parts[0] in ('apps', 'packages'):
            owner = '/'.join(path.parts[:2])
        groups[owner].append(name)
    if not groups:
        for folder in manifests or ['.']:
            groups[folder] = []
    projects, routes, choices, shared, sources = [], [], [], [], []
    if len(groups) > 1:
        gaps.add('Select a scope for multiple projects.')
    for folder, names in sorted(groups.items()):
        extensions = {PurePosixPath(name).suffix.lower() for name in names}
        frameworks = sorted(set(manifests.get(folder, [])) | {COMPONENTS[k] for k in extensions & COMPONENTS.keys()})
        if any(name.endswith(' Router') for name in frameworks) or 'Angular' in frameworks:
            gaps.add('Check the application router for additional states and routes.')
        roots = set()
        members = set(names)
        pages = []
        for name in names:
            parts = PurePosixPath(name).relative_to(folder).parts
            roots.add(str(PurePosixPath(folder) / parts[0]) if len(parts) > 1 else folder)
            route = _route(name, folder, frameworks, members, gaps)
            if route:
                pages.append(route)
        if fresh and folder == '.' and (root / fresh).is_dir():
            roots.add(fresh)
        if not pages and not fresh:
            gaps.add('Identify application routes, templates and states.')
        if len({p['route'] for p in pages}) != len(pages):
            gaps.add('Resolve overlapping route candidates.')
        if '.' in roots:
            gaps.add('Choose maintained source folders for files at the project root.')
        entry, consumers = style_scan.discovery_graph(
            _documents(root, names, gaps), ['' if r == '.' else r for r in sorted(roots)], pages, gaps)
        if pages and not entry:
            gaps.add('No single shared stylesheet was found for these pages.')
        sources.extend(sorted(roots))
        projects.append(dict(root=folder, frameworks=frameworks, sourceRoots=sorted(roots)))
        choices.extend(entry)
        shared.extend(consumers)
        routes.extend(pages)
    if len(choices) > 1:
        gaps.add('Confirm which shared stylesheet governs the selected pages.')
    proposed = None
    if not gaps:
        if fresh:
            proposed = fresh + '/styles.css'
        elif len(choices) == 1:
            proposed = choices[0]
    args = None
    action = 'Identify maintained source folders and review unresolved routes and styles.'
    if len(groups) == 1 and sources and '.' not in sources and UNREADABLE not in gaps:
        args = ['discover', *['--source=' + name for name in sources]]
        action = 'Review the scope and gaps before running styles.py discover on confirmed folders.'
    if fresh:
        action = 'Review the proposed stylesheet location in Phase 1. Keep the project unchanged until setup is approved.'
    elif len(groups) > 1:
        action = 'Choose the intended application and rerun discovery there.'
    return dict(schema='project-discovery/1', status='Proposed',
                projectType='new' if fresh else 'existing' if files else 'unknown',
                projects=projects, sourceRoots=sources, routes=routes, shared=shared,
                stylesheets=[name for name in files if PurePosixPath(name).suffix.lower() in style_scan.SHEETS],
                choices=choices, proposedEntry=proposed, gaps=sorted(gaps), discoveryArgs=args,
                nextAction=action)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', default='.')
    args = parser.parse_args()
    try:
        print(json.dumps(discover(args.project), indent=2))
    except (ValueError, OSError, RuntimeError):
        raise SystemExit('Select a readable local project directory without links.')
