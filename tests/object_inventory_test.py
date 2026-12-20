"""Private object inventories for disposable Phase 1 proposals."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import stage1_test
import stage1
import object_inventory


def control(key, **options):
    record = dict(objectId=key, selector='.action', styleIds=['action'],
                  styles={'font-size':'14px'}, button=True)
    return dict(record, **options)


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.fixture = f = stage1_test.Stage1Tests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.data = f.data
        self.ws = self.data['worksheet']
        self.conditions = self.ws['coverage']['rows']
        self.front, self.pending = self.conditions
        self.sheet = self.data['sheets'][0]
        self.sheet['reference']['callouts'][0]['styles']['font-size'] = '12px'

    def inventory(self):
        return object_inventory.build(self.data)

    def test_each_object_rule_and_state_has_an_independent_stable_row(self):
        self.ws['rules'].append(dict(id='spacing', selector='.action'))
        self.front.update(pageId='exhibit', theme='dark', scroll={'x':0,'y':32},
                          objects=[control('save', styleIds=['action','spacing']),control('save-copy')])
        self.pending['objects'] = [control('save', styles={})]
        before = deepcopy(self.data)
        result = self.inventory()
        self.assertEqual(self.data,before)
        self.assertEqual(result['schema'],'object-worksheet/1')
        self.assertEqual(result['version'],self.data['version'])
        self.assertEqual(len(result['rows']),4)
        self.assertEqual(len({r['id'] for r in result['rows']}),4)
        self.assertTrue(all(r['button'] and r['enumerated'] for r in result['rows']))
        first = next(r for r in result['rows'] if r['objectId']=='save' and r['state']=='populated')
        for k in ('page','pageId','role','theme','fixture','scroll','viewport','system'):
            self.assertEqual(first[k],self.front[k])
        self.assertEqual(first['baseline'], {'font-size':'14px'})
        self.assertEqual(first['decision'],'draft')
        self.front['objects'].reverse()
        self.conditions.reverse()
        self.data['version']='second'
        self.front['objects'][0]['styles']['font-size']='18px'
        self.assertEqual({r['id'] for r in self.inventory()['rows']}, {r['id'] for r in result['rows']})

    def test_explicit_unmapped_and_hidden_occurrences_remain_visible(self):
        self.front['objects']=[control('save'),control('hidden',styles={},styleIds=[])]
        result = self.inventory()
        hidden = next(r for r in result['rows'] if r['objectId']=='hidden')
        self.assertIsNone(hidden['styleId'])
        self.assertEqual(hidden['baseline'],{})
        self.assertTrue(hidden['button'])
        self.assertIn('hidden', ' '.join(result['gaps']))

    def test_legacy_examples_use_current_styles_only_and_never_cover_a_page(self):
        for side in (self.sheet,self.sheet['reference']):
            side['callouts'].append(dict(side['callouts'][0],id='other'))
        self.sheet['reference']['callouts'][1]['styles']={'font-size':'11px'}
        result = self.inventory()
        self.assertTrue(result['gaps'])
        reviewed = [r for r in result['rows'] if r['disposition']=='reviewed']
        self.assertEqual([r['objectId'] for r in reviewed], ['action','other'])
        self.assertEqual([r['baseline']['font-size'] for r in reviewed], ['12px','11px'])
        self.assertTrue(all(not r['enumerated'] and r['button'] for r in result['rows']))
        pending = next(r for r in result['rows'] if r['state']=='focus')
        self.assertEqual(pending['baseline'],{})
        self.assertEqual(pending['styleId'],'action')

    def test_approval_selection_is_not_a_grant_and_retention_keeps_the_baseline(self):
        self.front['objects'] = [control('save')]
        for choice, expected in [('approved','draft'),('retained','retained'),('deferred','deferred'),('rejected','rejected')]:
            self.ws['decisionHistory'] = {'items':[dict(choice=choice,members=['action'])]}
            item = self.inventory()['rows'][0]
            self.assertEqual(item['decision'],expected)
            self.assertEqual(item['baseline'], {'font-size':'14px'})
        self.ws['proposalReview'] = {'action':{'occurrences':{self.front['id']:{'exception':'retain'}}}}
        self.assertEqual(self.inventory()['rows'][0]['decision'],'exception')

    def test_equivalent_proposal_cannot_supply_current_measurements_for_another_condition(self):
        self.ws['proposalReview'] = {'action':{'occurrences':{
            self.front['id']:{'sheet':self.sheet['id']},
            self.pending['id']:{'sheet':self.sheet['id'],'equivalence':'Same pattern'}}}}
        self.pending.update(component='.other',measurements={'font-size':'9px'},disposition='reviewed')
        row = next(r for r in self.inventory()['rows'] if r['conditionId']==self.pending['id'])
        self.assertEqual(row['styleId'],'action')
        self.assertEqual(row['baseline'],{'font-size':'9px'})
        self.assertFalse(row['enumerated'])

    def test_keep_current_preserves_measurements_without_creating_approval(self):
        item = dict(id='choice', choice='rejected', members=['action'], keepCurrent=True,
                    scope='Exhibit', terms='Keep the measured styling.')
        self.ws['decisionHistory'] = dict(phase=1, history=[], items=[item])
        row = self.inventory()['rows'][0]
        self.assertEqual(row['decision'], 'keep-current')
        self.assertEqual(row['baseline']['font-size'], '12px')
        self.assertIn('Keep current', stage1.decision_summary(self.ws)[0][0])
        item['keepCurrent'] = False
        self.assertEqual(self.inventory()['rows'][0]['decision'], 'rejected')
        self.assertIn('Rejected', stage1.decision_summary(self.ws)[0][0])
        item.update(keepCurrent=True, choice='approved')
        for check in (self.inventory, lambda:stage1.decision_summary(self.ws)):
            with self.assertRaises(ValueError):
                check()

    def test_empty_list_does_not_hide_a_known_illustrated_button_or_condition_binding(self):
        self.front['objects']=[]
        with self.assertRaises(ValueError):
            self.inventory()
        self.front['objects']=[control('save')]
        self.ws['proposalReview']={'action':{'occurrences':{self.pending['id']:{'gap':'unavailable'}}}}
        self.pending['objects']=[]
        with self.assertRaises(ValueError):
            self.inventory()

    def test_no_duplicate_or_invalid_object_or_style_ids(self):
        bad = [None,{},[None],[control('')],[control(' ')],[control('a'),control('a')],
               [control('#raw')],[control('../other')],[control('bad', styles={'color':'url(file:///path)'})],
               [control('a',selector='')],[control('a',styleIds='action')],
               [control('a',styleIds=['bad'])],[control('a',styleIds=['action','action'])],
               [control('a',button=1)],[control('a',styles={'color':True})]]
        for name in ('objectId','styleIds','selector'):
            one = control('a')
            one.pop(name)
            bad.append([one])
        for objects in bad:
            with self.subTest(objects=objects), self.assertRaises(ValueError):
                self.front['objects']=objects
                self.inventory()

    def test_duplicate_conditions_and_callouts_fail(self):
        self.conditions.append(deepcopy(self.front))
        with self.assertRaises(ValueError):
            self.inventory()
        self.conditions.pop()
        self.sheet['reference']['callouts'] *= 2
        with self.assertRaises(ValueError):
            self.inventory()

    def test_non_button_and_role_based_button_are_separate(self):
        self.pending.update(component='toolbar',disposition='reviewed',objects=[
            control('plain', button=False,selector='.label',styleIds=[]),
            control('role',button=False,selector='[role="button"]',styleIds=[]),
            control('submit',button=False,selector='input[type=submit]',styleIds=[])])
        records = {r['objectId']:r['button'] for r in self.inventory()['rows']}
        self.assertFalse(records['plain'])
        self.assertTrue(records['role'])
        self.assertTrue(records['submit'])

    def pack(self):
        self.front['objects'] = [control('save'), control('save-copy')]
        self.fixture.save()
        def render(data, root, path, stats):
            path.write_bytes(b'fixture-only')
            return 1
        with patch.object(stage1,'render_pdf',render), redirect_stdout(StringIO()):
            stage1.build(self.fixture.manifest,self.fixture.packs)
        return self.fixture.pack

    def verify(self):
        return stage1.verify_pack(self.fixture.manifest,self.fixture.packs)

    def test_immutable_private_worksheet_and_unchanged_public_file_list(self):
        folder = self.pack()
        path = folder/'OBJECT-WORKSHEET.json'
        receipt = self.verify()[1]
        self.assertEqual(receipt['schemaVersion'],'stage1-build/4')
        self.assertEqual(receipt['objectWorksheetSha256'],stage1.file_hash(path))
        self.assertEqual(set(receipt['artifacts']),set(stage1.FILES))
        self.assertNotIn(path.name,stage1.FILES)
        self.assertEqual(json.loads(path.read_text()),self.inventory())
        if os.name!='nt':
            self.assertEqual(path.stat().st_mode & 0o077,0)
        with self.assertRaisesRegex(ValueError,'already exists'):
            stage1.build(self.fixture.manifest,self.fixture.packs)
        path.unlink()
        with self.assertRaises(ValueError):
            self.verify()

    def test_changed_inventory_stays_invalid_even_after_receipt_rehash(self):
        folder = self.pack()
        path = folder/'OBJECT-WORKSHEET.json'
        receipt = self.verify()[1]
        value = json.loads(path.read_text())
        value['rows'].pop(0)
        path.write_text(json.dumps(value))
        with self.assertRaises(ValueError):
            self.verify()
        receipt['objectWorksheetSha256']=stage1.file_hash(path)
        (folder/'build.json').write_text(json.dumps(receipt))
        with self.assertRaises(ValueError):
            self.verify()

    def test_dropped_receipt_or_linked_inventory_fails_verification(self):
        folder = self.pack()
        path = folder/'OBJECT-WORKSHEET.json'
        receipt = self.verify()[1]
        (folder/'extra').hardlink_to(path)
        with self.assertRaises(ValueError):
            self.verify()
        (folder/'extra').unlink()
        del receipt['objectWorksheetSha256']
        (folder/'build.json').write_text(json.dumps(receipt))
        with self.assertRaises(ValueError):
            self.verify()

    def test_earlier_pack_requires_no_new_file_or_hash(self):
        del self.conditions[1:]
        self.fixture.save()
        folder = self.fixture.pack
        folder.mkdir(parents=True)
        for name in stage1.FILES:
            (folder/name).write_bytes(stage1.checked(self.fixture.manifest)[1] if name=='proposed.css' else b'legacy')
        receipt = dict(schemaVersion='stage1-build/3',version=self.data['version'],
                       manifestSha256=stage1.file_hash(self.fixture.manifest),
                       artifacts={name:stage1.file_hash(folder/name) for name in stage1.FILES})
        (folder/'build.json').write_text(json.dumps(receipt))
        before = {p:stage1.file_hash(p) for p in folder.iterdir()}
        self.assertEqual(self.verify()[1],receipt)
        self.assertEqual(before,{p:stage1.file_hash(p) for p in folder.iterdir()})
