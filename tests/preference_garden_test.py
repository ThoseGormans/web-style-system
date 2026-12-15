"""Frozen independently authored garden observations. Preserve every miss in the score."""
import hashlib
import json
from pathlib import Path
import unittest

from verify_state_test import SCRIPTS
from preference_discovery import inventory


GARDEN="79b7e29a6897e91b03ff5e8305da47662dcac9c16ae302392e9c87caf970c561"
THEATER="3fd05be279cec328805e55bf2c9e6eee06ada7fea52391a209dd89178b61f461"


class Garden(unittest.TestCase):
    def frozen(self,name,expected):
        raw=Path(__file__).with_name(name).read_bytes().replace(b'\r\n',b'\n')
        self.assertEqual(hashlib.sha256(raw).hexdigest(),expected)
        return json.loads(raw)

    def test_catalog(self):
        cases=self.frozen('preference_garden.json',GARDEN)
        self.assertEqual(len(cases),70)
        self.assertEqual(len(set(row[0] for row in cases)),70)
        misses=[]
        for key,family,tag,source in cases:
            rows=inventory(source)
            if [(row['family'],row['tag']) for row in rows]!=[(family,tag)]:
                misses.append(key)
        print('Garden inventory',len(cases)-len(misses),'/',len(cases),'misses',misses)
        self.assertGreaterEqual(100*(len(cases)-len(misses)),95*len(cases))

    def test_signal_boundaries(self):
        for markup,family in [
                ('<button>Back up files</button>','05'),
                ('<input required type="search">','07'),
                ('<button aria-expanded="false" aria-controls="notes">Notes</button>','04'),
                ('<button>Close dialog</button>','09'),
                ('<order-card role="tab">Tab</order-card>','14'),
                ('<div role="button" aria-expanded="true">Unmapped</div>','14'),
                ('<button>Save</button><script>Print invoice</script>','05')]:
            with self.subTest(markup=markup):
                self.assertEqual([r['family'] for r in inventory(markup)],[family])
                self.assertNotIn('invoice',str(inventory(markup)))

    def test_semantic_priority_and_equivalent_labels(self):
        for source,family in [
            ('<div role="dialog" class="empty-state">','09'),
            ('<span role="alert" class="currency">','08'),
            ('<input type="FILE">','10'),
            ('<button aria-label="Dark mode">','12'),
            ('<button><span>Dark mode</span></button>','12')]:
            with self.subTest(source=source):
                self.assertEqual([i['family'] for i in inventory(source)],[family])

    def test_theater_regression(self):
        # This is a non-regression check, not a substitute for the separate 95% gate.
        cases=self.frozen('preference_theater.json',THEATER)
        self.assertEqual(len({key for key,*_ in cases}),84)
        disagreements={}
        for key,family,tag,source in cases:
            rows=inventory(source)
            self.assertEqual([r['tag'] for r in rows],[tag],key)
            if rows[0]['family']!=family:
                disagreements[key]=rows[0]['family']
        print('Theater inventory',len(cases)-len(disagreements),'/',len(cases),disagreements)
        known={'bellport-114':'06','bellport-115':'06','bellport-118':'06',
               'bellport-130':'14','bellport-131':'07','bellport-134':'05','bellport-158':'08'}
        for key,actual in disagreements.items():
            self.assertEqual(known.get(key),actual,key)
