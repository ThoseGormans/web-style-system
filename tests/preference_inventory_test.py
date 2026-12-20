"""Frozen source inventory for the fictional packing review. This is not behavioral evidence."""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/web-style-system/scripts'))
from preference_discovery import inventory

# Independently enumerated in document order, grouped by family. Keep missed tab in denominator.
EXPECTED={
    "01":"h1 h2 h3","02":"header nav main footer","03":"article section figure",
    "04":"details summary","05":"a button","06":"ul table","07":"form label input textarea",
    "08":"output div progress","09":"dialog","10":"img","11":"time data","12":"html",
    "13":"iframe","14":"task-panel div div"
}


class Discovery(unittest.TestCase):
    def test_known_inventory(self):
        content=(ROOT/'examples/verify-v11/inventory.html.txt').read_text(encoding='utf8')
        expected={(family,tag,n) for family,tags in EXPECTED.items()
                  for n,tag in enumerate(tags.split(),1)}
        found=inventory(content)
        actual={(r["family"],r["tag"],r["occurrence"]) for r in found}
        self.assertEqual(len(found),len(actual))
        self.assertFalse(actual-expected)
        self.assertEqual({row[0] for row in actual},set(EXPECTED))
        self.assertGreaterEqual(len(actual & expected)/len(expected),0.95)
        self.assertTrue(expected-actual <= {("14","div",3)})
