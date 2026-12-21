"""Local source deltas, ambiguous definitions and private input boundaries."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from directory_link import directory_link
from verify_state_test import SCRIPTS
from verify_state import digest
import results_styles as styles


class ResultsStyles(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return path

    def snap(self, *components, **kw):
        record = styles.snapshot(self.root, list(components), **kw)
        return json.loads(json.dumps(record))

    def test_files_blocks_deltas_and_repeated_declarations_are_distinct(self):
        self.write('base.css', '''
            .go { color: red; padding: 1rem; COLOR: red }
            .go { color: blue }
            .copy { margin: 0 }
            .copy { margin: 0 }
            @media print { .go { color: black } }
            .blank {}
        ''')
        legacy = self.write('app/legacy.css', '.gone {color: red}')
        before = self.snap()
        self.write('base.css', '''
            .go { color: green; padding: 1rem }
            .go { color: blue }
            .copy { margin: 0 }
            @media print { .go { color: black } }
            .blank {}
            .new { padding: 2px }
        ''')
        legacy.unlink()
        after = self.snap()
        counts, definitions, gaps = styles.compare(before, after)
        self.assertEqual(counts, dict(sheetsBefore=2, sheetsAfter=1, rulesBefore=7, rulesAfter=6,
                                     added=1, modified=1, consolidated=1, removed=1, duplicates=2, conflicts=1))
        self.assertEqual((definitions, gaps), ([], []))
        self.assertEqual(styles.changed_selector_properties(before, after), {
            ('base.css', digest('.go'), 'color'), ('base.css', digest('.new'), 'padding'),
            ('app/legacy.css', digest('.gone'), 'color'), ('base.css', digest('.copy'), 'margin')})
        self.assertNotIn(('base.css', 'padding'), styles.changed_properties(before, before))

    def test_source_values_are_private_and_formatting_does_not_invent_changes(self):
        selector = 'a[title="A,B"]:is(.view,.open)'
        body = 'content: "Private ; } /* text */"; background: url("https://example.invalid/a;b")'
        self.write('text.css', selector + ', .next {' + body + '}')
        before = self.snap()
        self.write('text.css', '/* header */\n' + selector + ', .next{\n ' + body + ';\n}')
        after = self.snap()
        self.assertEqual(styles.compare(before, after)[0]['modified'], 0)
        self.assertFalse(styles.changed_properties(before, after))
        self.assertNotIn('Private', json.dumps(before))
        self.assertNotIn('example.invalid', json.dumps(before))
        self.assertNotIn('A,B', json.dumps(before))
        self.assertNotIn(str(self.root), json.dumps(before))
        self.write('text.css', selector + ', .next {' + body.replace('text', 'change') + '}')
        changed = styles.changed_selector_properties(before, self.snap())
        self.assertEqual(changed, {('text.css', digest(s), 'content') for s in [selector, selector + ', .next', '.next']})

    def test_real_grouping_and_joining_declarations_without_counting_renames(self):
        self.write('app.css', '.a{color:red}.b{color:red}.join{margin:0}.join{padding:1px}.old{color:red}')
        before = self.snap()
        self.write('app.css', '.a,.b{color:red}.join{margin:0;padding:1px}.new{color:red}')
        after = self.snap()
        self.assertEqual(styles.compare(before, after)[0],
                         dict(sheetsBefore=1, sheetsAfter=1, rulesBefore=5, rulesAfter=3,
                              added=1, modified=0, consolidated=2, removed=1, duplicates=0, conflicts=0))

    def test_conflicts_respect_condition_sheet_and_case_sensitive_custom_properties(self):
        self.write('a.css', '.go{--X:1;--x:2;color:red} @media screen {.go{color:blue}}')
        self.write('b.css', '.go{color:black}')
        before = self.snap()
        self.write('a.css', '.go{--X:1;--x:3;color:red} @media screen {.go{color:blue}}')
        after = self.snap()
        self.assertEqual(styles.changed_properties(before, after), {('a.css', '--x')})
        self.assertEqual(styles.compare(before, after)[0]['conflicts'], 0)

    def test_duplicate_removal_and_modification_can_coexist(self):
        self.write('a.css', '.a{color:red}.a{color:red}.a{height:3px}.a{width:2px}')
        before = self.snap()
        self.write('a.css', '.a{color:red}.a{height:4px}')
        counts = styles.compare(before, self.snap())[0]
        self.assertEqual((counts['consolidated'], counts['modified'], counts['removed']), (1, 1, 1))

    def test_shared_attribution_requires_one_unconditional_origin_on_both_sides(self):
        self.write('a.css', '''
            .go { color: red; color: red; margin: 0; padding: 0; height: 1px }
            @media print { .go { margin: 2px; width: 1px } }
            .other { color: black }
            .a, .b { color: red } .b { color: green }
        ''')
        before = self.snap()
        self.write('a.css', '''
            .go { color: blue; margin: 1px; padding: 1px; font: inherit }
            @media print { .go { margin: 2px; width: 2px } }
            .other { color: blue; color: black }
            .a, .b { color: blue } .b { color: green }
        ''')
        after = self.snap()
        self.assertEqual(styles.unambiguous_changes(before, after),
                         {('a.css', digest('.go'), 'padding'), ('a.css', digest('.a'), 'color')})
        self.assertEqual(styles.unambiguous_changes(None, after), set())
        self.assertEqual(styles.unambiguous_changes(before, before), set())

    def test_limits_are_unknown_and_different_source_scopes_are_incomparable(self):
        self.write('a.css', 'a,b,c{margin:1px;padding:2px}')
        before = self.snap()
        with patch.object(styles, 'MAX_ENTRIES', 8):
            limited = self.snap()
        stats, changed, gaps = styles.compare(before, limited)
        self.assertEqual((stats['sheetsAfter'], stats['rulesBefore'], changed), (1, 1, []))
        self.assertIsNone(stats['rulesAfter'])
        self.assertTrue(gaps)
        self.assertFalse(styles.changed_properties(before, limited))
        different = self.snap(exclude=['a.css'])
        self.assertIsNone(styles.compare(before, different)[0]['removed'])
        self.assertFalse(styles.changed_properties(before, different))

    def test_generated_outputs_and_approval_artifacts_are_outside_the_baseline(self):
        self.write('src/src.css', '.real{color:blue}')
        before = self.snap(exclude=['pack/style.css'])
        for path in ['.local/dashboard.css', 'dist/output.css', 'build/compiled.css', 'node_modules/pkg.css',
                     'vendor/framework.css', 'app.min.css', 'pack/style.css', 'review/proposed.css']:
            self.write(path, '.generated{color:blue}')
        self.write('copy.css', '/* Stage 1 proposed stylesheet | version 1 */ .a{color:red}')
        self.write('compiled.css', '/* @generated */ .a{color:blue}')
        self.assertEqual(before, self.snap(exclude=['pack/style.css']))

    def test_unsupported_sources_do_not_hide_separate_component_or_known_file_evidence(self):
        component = dict(id='banner', path='src/Banner.tsx')
        self.write('src/Banner.tsx', 'before')
        self.write('src/site.css', 'body{color:red}')
        before = self.snap(component)
        self.write('src/Banner.tsx', 'after')
        self.write('src/site.css', 'body{color:green}')
        for name, source in [('app.scss', '$variable: red'), ('broken.css', 'body { color:red'),
                             ('broken.css', 'a{&.nested {color:red}}'), ('broken.css', 'a {bad}'),
                             ('broken.css', 'body{margin: 1px} /* never closed')]:
            with self.subTest(name=name, source=source):
                path = self.write(name, source)
                after = self.snap(component)
                stats, changed, gaps = styles.compare(before, after)
                self.assertEqual((stats['rulesBefore'], stats['sheetsAfter']), (1, 2))
                self.assertIsNone(stats['rulesAfter'])
                self.assertIsNone(stats['added'])
                self.assertEqual(changed, ['banner'])
                self.assertTrue(gaps)
                self.assertEqual(styles.changed_properties(before, after), {('src/site.css', 'color')})
                path.unlink()

    def test_only_changed_definitions_count_in_a_shared_source(self):
        path = 'src/components.jsx'
        source = '/* A */Alpha/* end A */\n/* B */Bravo/* end B */\nOther text'
        self.write(path, source)
        items = [dict(id=k, path=path, startMarker='/* '+k+' */', endMarker='/* end '+k+' */') for k in 'AB']
        before = self.snap(*items)
        self.assertNotIn('Alpha', json.dumps(before))
        self.assertNotIn('/* A */', json.dumps(before))
        self.write(path, source.replace('Other', 'Unrelated'))
        self.assertEqual(styles.compare(before, self.snap(*items))[1], [])
        self.write(path, source.replace('Bravo', 'Longer definition'))
        self.assertEqual(styles.compare(before, self.snap(*reversed(items)))[1], ['B'])
        for bad in [source.replace('/* B */', ''), source + '/* end A */', '/* A *//* B */data/* end A *//* end B */']:
            self.write(path, bad)
            self.assertIsNone(styles.compare(before, self.snap(*items))[1])
        self.write(path, source)
        ambiguous = self.snap(*[dict(id=k, path=path) for k in 'AB'])
        self.assertIsNone(styles.compare(ambiguous, ambiguous)[1])

    def test_missing_or_rebound_definitions_and_mismatched_projects_are_not_zero(self):
        view = dict(id='widget', path='one.html')
        missing = self.snap(view)
        self.write('one.html', 'one')
        original = self.snap(view)
        self.write('two.html', 'two')
        other = self.snap(dict(view, path='two.html'))
        for snap in (other, missing, self.snap()):
            self.assertIsNone(styles.compare(original, snap)[1])
        elsewhere = Path(self.enterContext(TemporaryDirectory())).resolve()
        for other in (None, {}, styles.snapshot(elsewhere, [])):
            counts, changed, gaps = styles.compare(original, other)
            self.assertTrue(all(value is None for value in counts.values()))
            self.assertIsNone(changed)
            self.assertTrue(gaps)
            self.assertFalse(styles.changed_properties(original, other))

    def test_rejects_unsafe_bindings_and_never_reads_linked_sources(self):
        self.write('src/a.html', 'definition')
        item = dict(id='A', path='src/a.html')
        for name in ('../outside.html', '.env/file.html', '.local/file.html', 'private/x.html',
                     'src/example@example.test.html', 'src/a.html:alternate', '/outside.html'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.snap(dict(item, path=name))
        with self.assertRaises(ValueError):
            self.snap(item, item)
        with self.assertRaises(ValueError):
            self.snap(exclude=['../external.css'])
        external = Path(self.enterContext(TemporaryDirectory())).resolve()
        (external / 'other.css').write_text('a{color:red}')
        with directory_link(self.root / 'link', external):
            record = self.snap()
            self.assertNotIn('other.css', json.dumps(record))
            self.assertIsNone(styles.compare(record, record)[0]['rulesBefore'])
        (self.root / 'hardlink.css').hardlink_to(external / 'other.css')
        record = self.snap()
        self.assertIsNone(styles.compare(record, record)[0]['rulesBefore'])
