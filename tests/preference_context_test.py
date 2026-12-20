"""Contextual discovery regression tests. Independent first runs stay separate."""
import unittest
from preference_context_gate import assess, evaluate, frozen, inventory


class Context(unittest.TestCase):
    def families(self, source):
        rows = inventory(source)
        self.assertTrue(all(set(row) == {'family','tag','occurrence'} for row in rows))
        return [row['family'] for row in rows]

    def test_explicit_purpose_precedes_layout(self):
        self.assertEqual(self.families(
            '<a style="display:grid" href="mailto:help@example.org">Email</a>'
            '<button style="display:grid" aria-haspopup="menu">Options</button>'
            '<label>Search<input required></label>'), ['13','04','07','07'])

    def test_scoped_purpose(self):
        self.assertEqual(self.families(
            '<form role="search"><a href="mailto:help@example.org">Email</a>'
            '<button aria-haspopup="menu">Options</button><input required>'
            '<div><input></div></form><input>'), ['06','13','04','07','06','07'])
        self.assertEqual(self.families(
            '<label>Sort by <select><option>Rate</option></select></label>'
            '<label>Department<select><option>Art</option></select></label>'),
            ['06','06','06','07','07'])

    def test_stale_or_conflicting_targets_cannot_override(self):
        opener = '<button aria-expanded="true" aria-controls="x">Open</button>'
        self.assertEqual(self.families(opener + '<ul id="x"></ul>'), ['04','04'])
        self.assertEqual(self.families(opener + '<div id="x"></div><ul id="x"></ul>'), ['04','06'])
        self.assertEqual(self.families(opener + '<div role="dialog" id="x"></div>'), ['04','09'])
        self.assertEqual(self.families('<ul id="x"></ul>'), ['06'])

    def test_context_is_local_and_inert(self):
        source = '<div class="upload"><div><progress></div></div><progress></progress>'
        self.assertEqual(self.families(source), ['10','10','08'])
        self.assertEqual(self.families('<span>19 kg</span><span>words</span>'), ['11'])
        self.assertEqual(self.families('<article>' * 300 + '</figure>' * 300 + '</article>'), ['03']*300)
        self.assertNotIn('private', str(inventory('<button aria-label="private">private</button>')))

    def test_landmark_role_survives_embedded_css(self):
        for tag in ('nav','main','aside','header','footer'):
            with self.subTest(tag=tag):
                source = f'<style>{tag}{{color:red}}</style><{tag}>Title</{tag}>'
                self.assertEqual(self.families(source), ['01','02'])

    def test_context_cannot_remove_unmapped_review(self):
        unknowns=set()
        rows=inventory('<div role="button" aria-label="Open menu"></div>'
                       '<span role="tab" aria-selected="true">Active</span>'
                       '<div role="switch">Dark mode</div>', unknowns=unknowns)
        self.assertEqual([r['family'] for r in rows], ['04','02','12'])
        self.assertEqual(len(unknowns),2)
        self.assertTrue(all(value.startswith('Unmapped control ') for value in unknowns))
        self.assertNotIn('Active',str(unknowns))
        for token in ('widget','simulator','visualizer'):
            with self.subTest(token=token):
                unknowns=set()
                inventory(f'<div class="custom-{token}" style="display:grid"></div>', unknowns=unknowns)
                self.assertEqual(len(unknowns),1)

    def test_static_css_is_inert(self):
        self.assertEqual(self.families('<style>.note{color:red}</style><p class="note">x</p>'), ['01'])
        self.assertEqual(self.families('<style>nav{color:red}</style><nav><a href="/">Home</a></nav>'), ['01','02','02'])
        self.assertEqual(self.families('<style>/* @media print{} */ .x{content:"color:red"}</style>'), [])
        self.assertEqual(self.families('<script>document.write("9 kg")</script>'), [])
        self.assertEqual(self.families('<div role="heading" style="display:grid"></div>'), ['01'])
        self.assertEqual(self.families('<div role="search" style="position:sticky"></div>'), ['06'])

    def test_linked_context_and_privacy(self):
        self.assertEqual(self.families('<label for="a">Sort by</label><select id="a"></select>'), ['07','06'])
        self.assertEqual(self.families('<select id="a" required></select><label for="a">Filter</label>'), ['07','07'])
        self.assertEqual(self.families('<div hidden id="n"></div>'), [])
        self.assertEqual(self.families('<div hidden id="n"></div><button aria-expanded="false" aria-controls="n">Open</button>'), ['04','04'])
        self.assertEqual(self.families('<div>Connection lost</div><p>Attachment unavailable</p>'), ['08','10'])

    def test_frozen_rechecks(self):
        first = evaluate(frozen('finalblind'))
        second = assess()
        self.assertEqual(first['total'], 84)
        self.assertGreaterEqual(first['correct'], 81)
        self.assertGreaterEqual(second['correct'], 168)
        self.assertFalse(any(d[2] in ('insert','replace') for d in second['differences']))
