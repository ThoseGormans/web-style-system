"""RF-31/32. Missing assertions, malformed evidence and unsafe side effects must stay visible."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
import required_fields as rf
import verify_dashboard


def behavior(case, label, attempt='default', **effects):
    baseline = dict.fromkeys(rf.EVENTS, 0)
    counts = {**baseline, **effects}
    return rf.row(case, [15], label, '390x844', 'behavior', {'counts': baseline},
                  {'counts': counts}, counts == baseline, attempt=attempt, events=counts)


class RequiredFields(unittest.TestCase):
    def test_unknown_is_not_zero_or_a_pass(self):
        empty = rf.summarize([])
        self.assertEqual((empty['tested'], empty['applicable']), (0, 12))
        self.assertEqual(empty['byType']['speech']['unverified'], 1)
        self.assertIsNone(empty['events']['duplicates'])
        incomplete = rf.summarize([behavior(4, 'double activation', 'request', duplicates=1)])
        self.assertEqual(incomplete['events']['duplicates'], 'At least 1')
        self.assertEqual(incomplete['byType']['behavior']['adjust'], 1)
        self.assertEqual(incomplete['byType']['behavior']['unverified'], 12)

    def test_cannot_replace_independent_queue_or_forge_speech(self):
        first = behavior(4, 'rapid', 'request')
        with self.assertRaises(ValueError):
            rf.summarize([first, behavior(4, 'again', 'request')])
        bad = behavior(2, 'blank', invalidSubmissions=1)
        for item in [dict(bad, status='Match'), dict(first, artifact='../other.png'),
                     dict(first, events={**first['events'], 'queue': False}),
                     rf.row(12, [26], 'speech', '390x844', 'speech', 'once', 'DOM', True)]:
            with self.subTest(item=item), self.assertRaises(ValueError):
                rf.summarize([item])

    def test_contradictory_match_and_detached_counts_are_refused(self):
        item = behavior(2, 'Save')
        item.update(expected={'blocked': True}, observed={'blocked': False, 'counts': item['events']})
        with self.assertRaisesRegex(ValueError, 'contradicts'):
            rf.summarize([item])
        item['observed'] = {'blocked': True, 'counts': {**item['events'], 'requests': 1}}
        with self.assertRaisesRegex(ValueError, 'Event totals'):
            rf.summarize([item])

    def test_partial_and_unstructured_observations_cannot_claim_zero_effects(self):
        rows = [behavior(case, attempt, attempt) for case in rf.CASES
                for attempt in rf.ATTEMPTS.get(f'AC-{case:02}', {'default'})]
        first = rows[0]
        changed = {'counts': {**first['events'], 'invalidSubmissions': 1}}
        for bad in (dict(first, expected='blocked', observed=changed),
                    dict(first, expected='blocked', observed=first['observed']),
                    dict(first, status='Unverified', observed=None),
                    dict(first, status='Unverified', observed=changed)):
            with self.subTest(item=bad), self.assertRaises(ValueError):
                rf.summarize([bad, *rows[1:]])
        for missing in (dict(first, status='Unverified', observed=None, events=None),
                        dict(first, status='Unverified')):
            summary = rf.summarize([missing, *rows[1:]])
            self.assertEqual(summary['events'], dict.fromkeys(rf.EVENTS))

    def test_duplicate_report_or_receipt_keys_cannot_hide_changed_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            folder = home/'required-fields'
            folder.mkdir()
            rf.publish(folder, [behavior(1, 'Save')], rf.revision())
            self.assertIsNotNone(rf.snapshot(home))
            for name, key in ((rf.REPORT, 'schema'), ('receipt.json', 'sha256')):
                with self.subTest(name=name):
                    path = folder/name
                    original = path.read_bytes()
                    path.write_bytes(b'{"' + key.encode() + b'":"changed",' + original[1:])
                    self.assertIsNone(rf.snapshot(home))
                    path.write_bytes(original)

    def test_optional_dashboard_evidence_is_isolated_and_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            data = dict(rows=[], all=dict(eligible=0, recorded=0, automatic=0))
            verify_dashboard.render(home, data)
            self.assertNotIn('requiredFields', data)
            folder = home/'required-fields'
            folder.mkdir()
            png = folder/'initial.png'
            Image.new('RGB', (390, 844)).save(png)
            item = rf.row(1, [2], 'Label', '390x844', 'presentation', 'Task', '<script>unsafe</script>',
                          False, artifact=png.name)
            self.assertEqual(rf.publish(folder, [item], rf.revision()), 1)
            self.assertNotIn('<script>', (folder/'dashboard.html').read_text())
            verify_dashboard.render(home, data)
            self.assertEqual(data['requiredFields']['byType']['presentation']['adjust'], 1)
            self.assertEqual(data['all']['eligible'], 0)
            self.assertNotIn('unsafe', json.dumps(data))
            for path in [folder/rf.REPORT, folder/'receipt.json', folder/'dashboard.html', png]:
                original = path.read_bytes()
                path.write_bytes(original[:8])
                verify_dashboard.render(home, data)
                self.assertIsNone(data['requiredFields'])
                path.write_bytes(original)
            self.assertIsNotNone(rf.snapshot(home))

    def test_case_coverage_and_separate_speech(self):
        rows = []
        for case, (images, actions) in enumerate(rf.PLAN, 1):
            for i in range(images):
                rows.append(rf.row(case, [2], str(i), '390x844', 'presentation', 'a','a',True,
                                   artifact=f'c{case}-{i}.png'))
            attempts = rf.ATTEMPTS.get(f'AC-{case:02}', {'default'})
            rows.extend(behavior(case, attempt, attempt) for attempt in attempts)
            for i in range(actions-len(attempts)):
                rows.append(rf.row(case, [20], str(i), '390x844', 'behavior',
                                   {'blocked': True}, {'blocked': True}, True))
        full = rf.summarize(rows)
        self.assertEqual(full['tested'], 11)
        self.assertEqual(full['byType']['behavior']['tested'], 12)
        self.assertEqual(full['events']['invalidQueue'], 0)
        self.assertEqual(rf.summarize(rows[1:])['tested'], 10)
