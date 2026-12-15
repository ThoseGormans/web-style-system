"""Category coverage belongs to source identities, never repeated approval entries."""
import json
from pathlib import Path
import unittest

from verify_state_test import SCRIPTS
from preference_discovery import controls, control_id, inventory
from preference_multi_gate import assess


class Multi(unittest.TestCase):
    def test_independent_regression(self):
        results=assess()
        self.assertEqual(results['all']['total'],178)
        self.assertEqual(results['all']['correct'],178)
        self.assertLessEqual(len(results['all']['extra']),8)

    def test_original_overlaps_once_per_source_control(self):
        cases=json.loads(Path(__file__).with_name('preference_sealedpair.json').read_bytes())
        checked=0
        for key,source,expected in cases:
            actual=controls(source,key)
            self.assertEqual(len(actual),len({r['controlId'] for r in actual}))
            for family,tag in expected:
                self.assertTrue(any(r['tag']==tag and family in {o['family'] for o in r['obligations']}
                                    for r in actual), (key,family,tag))
                checked+=1
        self.assertEqual(checked,140)

    def test_discovery_never_grants_permission(self):
        source='<input type="search" required id="sensitive" aria-label="Private label">'
        row,=controls(source,'list')
        self.assertEqual({i['family'] for i in row['obligations']},{'06','07'})
        self.assertTrue(all(i['outcome']=='Unverified' for i in row['obligations']))
        self.assertNotIn('Private',str(row))
        self.assertNotIn('sensitive',str(row))
        self.assertEqual(row['controlId'],control_id('list','input','sensitive',0))
        changed=controls('<button>Menu</button><input id="sensitive" type="file">','list')
        self.assertEqual(changed[1]['controlId'],row['controlId'])
        self.assertNotEqual(controls(source,'another')[0]['controlId'],row['controlId'])
        self.assertEqual(set(inventory(source)[0]),{'family','tag','occurrence'})

    def test_duplicate_ids_are_not_merged_or_silently_adopted(self):
        pages={'one':[],'two':[]}
        warnings=set()
        inventory('<button id="repeat">One</button><button id="repeat">Two</button>',
                  pages=pages,unknowns=warnings)
        self.assertIn('Duplicate control IDs require review.',warnings)
        self.assertEqual(len({r['controlId'] for rows in pages.values() for r in rows}),4)
        self.assertTrue(all(r['duplicateId'] for r in pages['one']))

    def test_malformed_and_visible_identities(self):
        import preference_behavior as behavior
        rows=controls('<button id="x" id="y">One</button><button id="x">Two</button>','list')
        self.assertTrue(all(r['duplicateId'] for r in rows))
        for kind in ('visible','slim-visible'):
            visible=controls(behavior.fixture(kind),'orders')
            self.assertIn(control_id('orders','div','panel',0),[r['controlId'] for r in visible])

    def test_spacing_and_ambiguous_css(self):
        def inspect(css):
            return controls('<style>'+css+'</style><main></main><aside></aside>','sample')
        compact=inspect('main{color:red}aside{color:blue}')
        self.assertEqual(compact,inspect(' main { color: red; } /* gap */  aside { color: blue } '))
        self.assertEqual([r['tag'] for r in compact],['main','aside'])
        self.assertEqual(inspect('main{color:red}aside > div {color:blue}')[0]['tag'],'style')

    def test_upload_cannot_escape_its_parent(self):
        unrelated='<form><input type="file"></form><main><progress></progress></main>'
        related='<form><input type="file"><progress></progress></form>'
        for markup,expected in [(unrelated,False),(related,True)]:
            progress,=[row for row in controls(markup,'list') if row['tag']=='progress']
            self.assertEqual(any(o['family']=='10' for o in progress['obligations']),expected)

    def test_boundaries_and_new_assessments(self):
        for name,expected in [('final',215),('context',179)]:
            row=assess(name)['all']
            self.assertEqual(row['total'],expected)
            self.assertTrue(row['passes'])
            self.assertEqual(row['identifiedControls'],row['expectedControls'])

    def test_warning_and_css_compatibility(self):
        pages={'one':[]}
        source='<style>nav{color:red}</style><nav><div class="widget" role="button">Open</div></nav>'
        warnings=set()
        projected=inventory(source,pages=pages,unknowns=warnings)
        self.assertEqual(projected,inventory(source))
        self.assertTrue(warnings)
        nav,custom=pages['one']
        self.assertEqual(nav['primary'],'02')
        self.assertEqual({o['family'] for o in nav['obligations']},{'01','02'})
        self.assertEqual({o['family'] for o in custom['obligations']},{'05','14'})
