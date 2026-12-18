"""The generic 500-element sample never proves button coverage."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS=Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'
sys.path.insert(0,str(SCRIPTS))
import object_capture as capture


def control(index,tag='button',visible=True,**changes):
    row=dict(selector=f'html > body:nth-of-type(1) > {tag}:nth-of-type({index})',
             styles={k:'16px' for k in capture.REQUIRED} if visible else {},
             tag=tag,role=None,inputType=None,visible=visible)
    row.update(changes)
    return row


def sample(*rows):
    return dict(schemaVersion='dom-sample-1.0',components=[],buttonInventory={
        'schemaVersion':'button-inventory/1','scanned':len(rows),'captured':len(rows),
        'truncated':False,'gaps':[],'buttons':list(rows)})


class Import(unittest.TestCase):
    def test_independent_capture_keeps_distinct_repeats_and_unknowns(self):
        first,second=control(1),control(2)
        doc=dict(sample(first,second),truncated=True)
        review={first['selector']:dict(objectId='checkout-submit',styleIds=['action','label'])}
        prior=deepcopy(doc)
        a,b=capture.objects(doc,review)
        self.assertEqual(a,dict(button=True,selector=first['selector'],styles=first['styles'],
                                objectId='checkout-submit',styleIds=['action','label']))
        self.assertRegex(b['objectId'],r'^unmapped-[0-9a-f]{16}$')
        self.assertEqual(b['styleIds'],[])
        self.assertEqual(b,capture.objects(sample(second),{})[0])
        a['styles'].clear()
        a['styleIds'].clear()
        self.assertEqual(doc,prior)
        self.assertEqual(review[first['selector']]['styleIds'],['action','label'])
        self.assertEqual(capture.buttons(sample()),[])

    def test_hidden_and_unbound_controls_never_acquire_a_measurement(self):
        hidden=control(1,visible=False)
        doc=sample(hidden,control(1,'input',inputType='image'),control(1,'span',role='button'))
        self.assertFalse(capture.buttons(doc)[0]['visible'])
        review={hidden['selector']:dict(objectId='more',styleIds=['action'])}
        row=capture.objects(doc,review)[0]
        self.assertEqual(row['objectId'],'more')
        self.assertEqual(row['styleIds'],[])
        self.assertEqual(row['styles'],{})

    def test_preserves_real_bounds_and_refuses_invalid_dimensions(self):
        box=dict(x=-17.25,y=2000,width=90,height=44)
        doc=sample(control(1,bounds=box))
        self.assertEqual(capture.buttons(doc)[0]['bounds'],box)
        for invalid in [None,dict(box,width=0),dict(box,x=float('inf')),dict(box,y=True),dict(box,text='raw')]:
            with self.assertRaises(ValueError):
                capture.buttons(sample(control(1,bounds=invalid)))

    def test_legacy_omissions_gaps_partial_and_repeated_selectors_are_rejected(self):
        one=control(1)
        for invalid in [None,{},dict(schemaVersion='dom-sample-1.0',components=[],truncated=True),
                        dict(schemaVersion='dom-sample-1.0',components=[],truncated=False),
                        sample(one,one),dict(sample(),components=[one])]:
            with self.subTest(case=str(invalid)[:30]),self.assertRaises(ValueError):
                capture.buttons(invalid)
        for field,value in [('scanned',True),('captured',2),('gaps',['frame']),
                            ('truncated',True),('buttons',[]),('schemaVersion','unknown')]:
            doc=sample(one)
            doc['buttonInventory'][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):
                capture.buttons(doc)

    def test_strict_structural_identity_and_private_fields(self):
        for row in [control(1,'input',inputType='text'),control(1,'p'),
                    control(1,selector='#PRIVATE_ID'),control(0),control(1,visible=1),
                    control(1,selector=control(1,'div')['selector']),control(1,value='PRIVATE_VALUE'),
                    control(1,styles={}),control(1,styles=dict(control(1)['styles'],content='PRIVATE_TEXT')),
                    control(1,styles=dict(control(1)['styles'],color='url(file:///PRIVATE_PATH)')),
                    control(1,styles=dict(control(1)['styles'],color='../PRIVATE_PATH')),
                    control(1,styles=dict(control(1)['styles'],color='a/PRIVATE_PATH'))]:
            with self.subTest(selector=row['selector']),self.assertRaises(ValueError) as rejected:
                capture.buttons(sample(row))
            self.assertNotIn('PRIVATE_',str(rejected.exception))

    def test_stale_extra_or_duplicate_bindings_are_rejected(self):
        doc=sample(control(1),control(2))
        first,second,missing=[control(i)['selector'] for i in (1,2,3)]
        known=dict(objectId='save',styleIds=['action'])
        for bindings in [{first:known,second:known},{missing:known},{first:dict(known,styleIds=['r','r'])},
                         {first:dict(known,styleIds=['../secret'])},{first:dict(known,objectId='#raw')},
                         {first:dict(known,label='PRIVATE_LABEL')},{first:None},None]:
            with self.assertRaises(ValueError):
                capture.objects(doc,bindings)

    def test_command_imports_only_the_object_rows_and_never_echoes_paths(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            source=root/'PRIVATE_SAMPLE.json'
            mapping=root/'PRIVATE_BINDINGS.json'
            doc=sample(control(1))
            source.write_text(json.dumps(doc))
            mapping.write_text('{}')
            command=[sys.executable,'-B',SCRIPTS/'object_capture.py',source,mapping]
            result=subprocess.run(command,check=True,text=True,capture_output=True)
            self.assertEqual(json.loads(result.stdout),{'objects':capture.objects(doc,{})})
            mapping.write_text('{"duplicate":1,"duplicate":2}')
            result=subprocess.run(command,text=True,capture_output=True)
            self.assertNotEqual(result.returncode,0)
            self.assertNotIn('PRIVATE_',result.stdout+result.stderr)
            self.assertNotIn('objects',result.stdout)
