"""Initial project hints are inert, reproducible and independent of approval storage."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from directory_link import directory_link
from verify_state_test import SCRIPTS
import project_discovery as project
import styles


class Discovery(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()

    def write(self, name, text=''):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return path

    def cli(self, *args):
        return subprocess.run([sys.executable, '-B', str(SCRIPTS / 'project_discovery.py'), *args],
                              cwd=self.root, text=True, capture_output=True)

    def test_empty_and_unsupported_projects_are_different(self):
        empty = project.discover(self.root)
        self.assertEqual(empty['projectType'], 'new')
        self.assertEqual(empty['proposedEntry'], 'site/styles.css')
        self.assertEqual(list(self.root.iterdir()), [])
        (self.root / 'src').mkdir()
        self.assertEqual(project.discover(self.root)['proposedEntry'], 'src/styles.css')
        self.write('src/page.php', '<?php exit; ?>')
        result = project.discover(self.root)
        self.assertTrue(result['gaps'])
        self.assertIsNone(result['proposedEntry'])
        self.assertNotEqual(result['projectType'], 'new')

    def test_static_site_follow_up_and_persisted_decisions(self):
        self.write('site/index.html', '<link rel="stylesheet" href="main.css">')
        self.write('site/help.html', '<link rel="stylesheet" href="main.css">')
        self.write('site/main.css', '@import "tokens.css"; button {color: var(--brand)}')
        self.write('site/tokens.css', ':root {--brand: #111}')
        for name in ['AGENTS.md', '.local/web-style-system/v2/style-repeat.json',
                     'style/approval.json', 'style/exceptions.json']:
            self.write(name, 'prior-decision')
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        cli = self.cli()
        self.assertEqual(cli.returncode, 0, cli.stderr)
        result = json.loads(cli.stdout)
        self.assertEqual(result, json.loads(self.cli('--project', str(self.root)).stdout))
        self.assertEqual(result['status'], 'Proposed')
        self.assertEqual(result['sourceRoots'], ['site'])
        self.assertEqual({r['route'] for r in result['routes']}, {'/', '/help.html'})
        self.assertEqual(result['proposedEntry'], 'site/main.css')
        self.assertEqual(result['gaps'], [])
        detailed = styles.run(styles.parse([*result['discoveryArgs'], '--project', str(self.root)]))
        self.assertEqual(detailed['proposedEntry'], result['proposedEntry'])
        self.assertFalse({'approval', 'review', 'edits', 'bound'} & result.keys())
        self.assertNotIn('prior-decision', cli.stdout)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_next_layout_dynamic_routes_and_shared_components(self):
        self.write('package.json', '{"dependencies":{"next":"1","react":"1"},"scripts":{"build":"do-not-run"}}')
        self.write('src/app/layout.tsx', 'import "./globals.css";')
        self.write('src/app/globals.css', 'body { color: red }')
        self.write('src/app/page.tsx', 'import Button from "../components/Button";')
        self.write('src/app/orders/[id]/page.tsx', 'import Button from "../../../components/Button";')
        self.write('src/components/Button.tsx', 'export const Button = () => <button>Go</button>')
        with patch('subprocess.run', side_effect=AssertionError):
            result = project.discover(self.root)
        self.assertIn('Next.js', result['projects'][0]['frameworks'])
        self.assertEqual({r['route'] for r in result['routes']}, {'/', '/orders/[id]'})
        self.assertEqual(result['choices'], ['src/app/globals.css'])
        self.assertIsNone(result['proposedEntry'])
        self.assertIn('dynamic', ' '.join(result['gaps']))
        shared = {s['file']: s['consumers'] for s in result['shared']}
        for name in ('src/app/layout.tsx', 'src/app/globals.css', 'src/components/Button.tsx'):
            self.assertEqual(shared[name], ['src/app/orders/[id]/page.tsx', 'src/app/page.tsx'])
        self.assertNotIn('do-not-run', json.dumps(result))

    def test_multiple_projects_need_scope(self):
        self.write('apps/docs/package.json', '{"devDependencies":{"astro":"1"}}')
        self.write('apps/docs/src/pages/index.astro', '')
        self.write('apps/shop/package.json', '{"dependencies":{"@sveltejs/kit":"1"}}')
        self.write('apps/shop/src/routes/cart/+page.svelte', '')
        result = project.discover(self.root)
        self.assertEqual([p['root'] for p in result['projects']], ['apps/docs', 'apps/shop'])
        self.assertEqual(result['sourceRoots'], ['apps/docs/src', 'apps/shop/src'])
        self.assertEqual({r['route'] for r in result['routes']}, {'/', '/cart'})
        self.assertIsNone(result['proposedEntry'])
        self.assertIsNone(result['discoveryArgs'])
        self.assertIn('multiple projects', ' '.join(result['gaps']))

    def test_root_html_and_competing_styles(self):
        self.write('index.html', '<link rel="stylesheet" href="/a.css"><link rel="stylesheet" href="/b.css">')
        self.write('a.css')
        self.write('b.css')
        result = project.discover(self.root)
        self.assertEqual(result['choices'], ['a.css', 'b.css'])
        self.assertIsNone(result['proposedEntry'])
        self.assertIsNone(result['discoveryArgs'])
        self.assertTrue(result['gaps'])

    def test_unsafe_paths_invalid_manifest_and_ignored_trees(self):
        for folder in ('node_modules', 'dist', '.env', 'vendor', '.local', 'private', 'credentials'):
            self.write(folder + '/hidden.html')
        self.write('src/owner@example.test.html')
        self.write('src/password.js')
        self.write('src/invalid.css').write_bytes(b'\xff\xfe')
        self.write('package.json', '{"dependencies":{"react":"1"},"dependencies":"withhold-me"}')
        self.write('src/index.html', '<link rel="stylesheet" href="style.css">private-copy')
        self.write('src/style.css', 'body {color: red}')
        external = Path(self.enterContext(TemporaryDirectory())).resolve()
        (external / 'outside.html').write_text('external')
        with directory_link(self.root / 'src/link', external):
            result = project.discover(self.root)
            invalid = self.cli('--project', 'src/link')
            self.assertNotEqual(invalid.returncode, 0)
            self.assertNotIn(str(external), invalid.stderr)
        self.assertTrue(result['gaps'])
        self.assertEqual(len(result['routes']), 1)
        self.assertIsNone(result['proposedEntry'])
        self.assertIsNone(result['discoveryArgs'])
        for text in ('hidden.html', 'owner@', 'password.js', 'outside.html', 'private-copy',
                     'withhold-me', str(self.root)):
            self.assertNotIn(text, json.dumps(result))

    def test_unreadable_and_oversized_inputs(self):
        self.write('src/index.html', '<link rel="stylesheet" href="main.css">')
        sheet = self.write('src/main.css', 'body { color: blue }')
        with patch.object(Path, 'read_bytes', side_effect=PermissionError('private detail')):
            unreadable = project.discover(self.root)
        self.assertTrue(unreadable['gaps'])
        self.assertIsNone(unreadable['proposedEntry'])
        self.assertNotIn('private detail', json.dumps(unreadable))
        with sheet.open('wb') as f:
            f.truncate(project.style_scan.MAX_SIZE + 1)
        oversized = project.discover(self.root)
        self.assertTrue(oversized['gaps'])
        self.assertIsNone(oversized['proposedEntry'])

    def test_hard_link_and_sensitive_input_names_never_become_route_suggestions(self):
        self.write('site/index.html')
        external = self.write('.local/outside.html', '<script src="hidden.js"></script>')
        (self.root / 'site/copy.html').hardlink_to(external)
        self.write('site/customer-550e8400-e29b-41d4-a716-446655440000.html')
        result = project.discover(self.root)
        self.assertEqual([r['file'] for r in result['routes']], ['site/index.html'])
        self.assertIsNone(result['discoveryArgs'])
        self.assertNotIn('550e8400', json.dumps(result))

    def test_no_dynamic_style_auto_selection(self):
        self.write('src/index.html', '<link rel="stylesheet" href="a.css"><script src="app.js"></script>')
        self.write('src/app.js', 'document.body.classList.toggle("high-contrast")')
        self.write('src/a.css', 'body { color: blue }')
        result = project.discover(self.root)
        self.assertEqual(result['choices'], ['src/a.css'])
        self.assertIsNone(result['proposedEntry'])
        self.assertIn('runtime', ' '.join(result['gaps']))

    def test_missing_root_gives_a_private_error(self):
        invalid = self.cli('--project', str(self.root / 'no-such-folder'))
        self.assertNotEqual(invalid.returncode, 0)
        self.assertNotIn(str(self.root), invalid.stderr)
        self.assertNotIn('Traceback', invalid.stderr)

    def test_installation_metadata_does_not_hide_a_new_project(self):
        self.write('.agents/skills/web-style-system/scripts/sample.js')
        self.write('.git/HEAD')
        self.write('README.md')
        result = project.discover(self.root)
        self.assertEqual(result['projectType'], 'new')
        self.assertEqual(result['proposedEntry'], 'site/styles.css')
        self.assertFalse((self.root / 'site').exists())

    def test_page_styles_and_api_scripts_are_not_web_routes(self):
        self.write('package.json', '{"dependencies":{"next":"1"}}')
        self.write('src/app/page.css')
        self.write('src/pages/api/status.ts')
        self.write('src/pages/_app.tsx', 'import "./main.css"')
        self.write('src/pages/main.css')
        self.write('src/pages/cart/index.tsx')
        self.write('src/pages/index.tsx')
        result = project.discover(self.root)
        self.assertEqual([r['route'] for r in result['routes']], ['/cart', '/'])
        self.assertEqual(result['choices'], ['src/pages/main.css'])

    def test_router_and_implicit_components_need_review(self):
        self.write('package.json', '{"dependencies":{"vue-router":"1"}}')
        self.write('src/index.html', '<link rel="stylesheet" href="main.css">')
        self.write('src/main.css')
        result = project.discover(self.root)
        self.assertIsNone(result['proposedEntry'])
        self.assertIn('router', ' '.join(result['gaps']))
        self.write('src/components/Modal.vue')
        result = project.discover(self.root)
        self.assertIn('Vue', result['projects'][0]['frameworks'])

    def test_separate_site_entries_and_unlinked_sources_are_visible(self):
        self.write('site/index.html', '<link rel="stylesheet" href="one.css">')
        self.write('site/other.html', '<link rel="stylesheet" href="two.css">')
        self.write('site/one.css')
        self.write('site/two.css')
        self.write('site/unknown.scss')
        result = project.discover(self.root)
        self.assertEqual(result['stylesheets'], ['site/one.css', 'site/two.css', 'site/unknown.scss'])
        self.assertEqual(result['choices'], [])
        self.assertIn('shared stylesheet', ' '.join(result['gaps']))


if __name__ == '__main__':
    unittest.main()
