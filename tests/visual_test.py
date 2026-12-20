"""V4 labeled synthetic captures. These do not replace live verification."""
import verify_capture_test as base


class Visual(base.Fixture):
    check=base.CaptureTests.check

    def setUp(self):
        super().setUp()
        self.page=self.plan['pages'][0]
        self.folder=self.root/'run'
        self.folder.mkdir()
        self.model=base.vs.standard(self.root,self.plan)
        self.ctx=base.vs.context(self.plan,self.page)
        self.capture=base.mock_capture(self.ctx,'hash','16px')
        self.facts=self.capture['findings'][0]
        self.facts.update(font='16px Example',bounds=[0,0,40,40],access={'name':True,'contrast':7})
        self.ref=self.root/'style/test.png'
        self.ref.write_bytes(base.image())
        self.reference=dict(context=self.ctx,engineVersion='fixture',font='16px Example',
            bounds=[0,0,40,40],image=dict(path='style/test.png',sha256=base.vs.file_hash(self.ref)))
        self.model['references']['TABLE-01']=[self.reference]
        self.policy=dict(pixels=0,geometry=0)
        self.rule=self.model['style']['rules'][0]['rule']
        self.rule.update(visual=self.policy,accessibility=['name','contrast'])

    def result(self):
        return self.check()['checks'][0]

    def test_unexplained_pixels_despite_matching_font(self):
        self.capture['images']=[base.image(color='navy')]
        c=self.result()
        self.assertEqual(c['outcome'],'Adjust')
        self.assertEqual(c['visual']['changed'],390*844)
        self.assertTrue((self.folder/c['visual']['diff']['path']).is_file())

    def test_identity_and_geometry(self):
        self.assertEqual(self.result()['outcome'],'Match')
        self.facts['bounds'][0]=1
        self.assertEqual(self.result()['outcome'],'Adjust')
        self.facts['bounds'][0]=0
        for key,value in [('font','other'),('engineVersion',None),('bounds',None)]:
            old=self.reference[key]
            self.reference[key]=value
            self.assertEqual(self.result()['outcome'],'Unverified')
            self.reference[key]=old

    def test_masks_cannot_hide_controls(self):
        self.policy['ignore']=[dict(rect=[1,1,2,2],reason='clock')]
        self.assertEqual(self.result()['outcome'],'Unverified')

    def test_independent_known_failure(self):
        self.model['references']={}
        self.facts['access']={'name':False,'contrast':None}
        c=self.result()
        self.assertEqual(c['outcome'],'Adjust')
        self.assertEqual([x['status'] for x in c['access']],['Adjust','Unverified'])

    def test_low_contrast_and_unknown(self):
        for ratio,expected in [(4.5,'Match'),(4.49,'Adjust'),(None,'Unverified')]:
            self.facts['access']['contrast']=ratio
            self.assertEqual(self.result()['outcome'],expected)

    def test_missing_target_and_incomplete_scroll(self):
        self.capture['findings']=[None]
        self.assertEqual(self.result()['outcome'],'Unverified')
        self.capture['findings']=[{'instances':0}]
        self.assertEqual(self.result()['outcome'],'Adjust')
        self.capture.update(findings=[self.facts],extent=1000,offsets=[0,156],
                            images=[base.image(),base.image()])
        self.assertEqual(self.result()['outcome'],'Unverified')

    def test_access_signals_and_gaps(self):
        for kind in ['role','label','state','relationships','target','visibleFocus','obscured',
                     'heading','landmark','alternative','announcement','reflow','keyboard','modal','fit']:
            self.rule['accessibility']=[kind]
            for fact,status in [(True,'Match'),(False,'Adjust'),(None,'Unverified')]:
                self.facts['access']={kind:fact}
                self.assertEqual(self.result()['outcome'],status,kind)

    def test_scoped_dynamic_region(self):
        from PIL import Image
        from io import BytesIO
        data=BytesIO()
        img=Image.new('RGB',(390,844),'white')
        img.putpixel((111,112),(0,0,0))
        img.save(data,'PNG')
        self.capture['images']=[data.getvalue()]
        self.policy['ignore']=[dict(rect=[110,110,4,4],selector='#clock',reason='fictional clock')]
        self.facts['dynamic']=[[110,110,4,4]]
        self.reference['dynamic']=[[110,110,4,4]]
        self.facts['protected']=[[0,0,40,40]]
        self.reference['protected']=[[0,0,40,40]]
        self.assertEqual(self.result()['outcome'],'Match')
        self.assertEqual(self.result()['visual']['ignored'],1)
        self.facts['protected'].append([111,111,1,1])
        self.assertEqual(self.result()['outcome'],'Unverified')

    def test_bad_second_tile_cannot_hide_first_or_copy_untrusted_bytes(self):
        self.capture.update(extent=1000,offsets=[0,156],images=[base.image(color='red'),base.image()])
        path=self.root/'style/bad.png'
        path.write_bytes(b'not a picture')
        self.reference['scrollImages']={'156':dict(path='style/bad.png',sha256='0'*64)}
        c=self.result()
        self.assertFalse(any(p.read_bytes()==path.read_bytes() for p in self.folder.iterdir()))
        self.assertEqual(c['outcome'],'Adjust')
        self.assertEqual(c['visual']['missing'],[156])

    def test_undecodable_second_tile_keeps_first_difference(self):
        from zlib import crc32
        data=bytearray(base.image())
        start=data.index(b'IDAT')
        end=start+4+int.from_bytes(data[start-4:start],'big')
        data[start+4]=0
        data[end:end+4]=crc32(data[start:end]).to_bytes(4,'big')
        path=self.root/'style/invalid.png'
        path.write_bytes(data)
        self.reference['scrollImages']={'156':dict(path='style/invalid.png',sha256=base.vs.file_hash(path))}
        self.capture.update(extent=1000,offsets=[0,156],images=[base.image(color='red'),base.image()])
        c=self.result()
        self.assertEqual(c['outcome'],'Adjust')
        self.assertEqual(c['visual']['missing'],[156])
        self.assertFalse(any(p.read_bytes()==data for p in self.folder.iterdir()))

    def test_shortened_scroll_range(self):
        self.reference['scrollImages']={'156':self.reference['image']}
        self.assertEqual(self.result()['outcome'],'Adjust')

    def test_hidden_access_only(self):
        del self.rule['visual']
        self.facts.update(visible=False)
        self.assertEqual(self.result()['outcome'],'Unverified')

    def test_missing_reference_invalidates_reuse_but_keeps_independent_checks(self):
        import json
        (self.root/'style/approval.json').write_text(json.dumps(self.model))
        old=base.vs.standard(self.root,self.plan)
        self.ref.unlink()
        self.model=base.vs.standard(self.root,self.plan)
        self.assertNotEqual(base.vs.digest(old),base.vs.digest(self.model))
        self.assertEqual(self.result()['outcome'],'Unverified')
        self.facts['access']['contrast']=2
        self.assertEqual(self.result()['outcome'],'Adjust')

    def test_scroll_reference_change_invalidates_unchanged_source(self):
        import json
        tile=self.root/'style/extra.png'
        tile.write_bytes(base.image())
        self.reference['scrollImages']={'156':dict(path='style/extra.png',sha256=base.vs.file_hash(tile))}
        (self.root/'style/approval.json').write_text(json.dumps(self.model))
        old=base.vs.standard(self.root,self.plan)
        tile.write_bytes(base.image(color='orange'))
        self.assertNotEqual(base.vs.digest(old),base.vs.digest(base.vs.standard(self.root,self.plan)))
