"""Fictional adjudication boundaries. Real capture is a separate opt-in local run."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'examples/verify-v7'))
from adjudicate import frozen, indexed
from usability_measure_browser import check_manifest, source


class FixtureContracts(unittest.TestCase):
    def test_frozen_oracles_and_input_separation(self):
        existing = set()
        for oracle, sample, size, problems, blockers in [
                ('expected', 'views', 40, 20, 3), ('unseen', 'unseen-views', 12, 6, 1)]:
            rows = frozen(oracle)['rows']
            manifest = frozen(sample)
            index = indexed(manifest)
            self.assertEqual(len(rows), size)
            self.assertEqual(len(index), size)
            self.assertEqual(sum(r[2] for r in rows), problems)
            self.assertEqual(sum(r[3] for r in rows), blockers)
            self.assertEqual(set(index), {r[0] for r in rows})
            self.assertTrue(existing.isdisjoint(index))
            existing.update(index)
            for key, kind, problem, blocker, criterion in rows:
                self.assertEqual(index[key]['kind'], kind)
                self.assertNotIn('problem', index[key])
                self.assertNotIn('blocker', index[key])
                self.assertTrue(criterion and (not blocker or problem))
            self.assertTrue(source(check_manifest(manifest)))

    def test_no_mixed_holdout_or_injected_answers(self):
        dev = frozen('views')
        hidden = frozen('unseen-views')
        with self.assertRaises(ValueError):
            check_manifest(dev + hidden)
        with self.assertRaises(ValueError):
            check_manifest([dict(dev[0], problem=True)])
        with self.assertRaises(ValueError):
            indexed(dev + dev[:1])


if __name__ == '__main__':
    unittest.main()
