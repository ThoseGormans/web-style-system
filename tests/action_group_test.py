"""Synthetic browser protocol cases. Real browser and native trials remain separate."""
from unittest.mock import patch

from verify_capture_test import image, vc
from verify_state_test import Fixture, vs


class Actions(Fixture):
    def setUp(self):
        super().setUp()
        self.plan['context']['viewport'] = dict(width=320, height=710)
        self.page = self.plan['pages'][0]
        self.page['rules'] = ['Cancel','Delete','Actions']
        self.ctx = vs.context(self.plan,self.page)
        self.model = vs.standard(self.root,self.plan)
        png = image((320,710))
        ref = self.root/'style/dialog.png'
        ref.write_bytes(png)
        self.group = dict(members=['#cancel','#delete'], gap=12, minTarget=46,
                          clearance=4, layout='auto', tolerance=0)
        rules = [dict(id=name, rule=dict(selector='#'+name.lower()),expected={'font-size':'16px'})
                 for name in self.page['rules'][:2]]
        rules.append(dict(id='Actions',rule=dict(selector='footer',actionGroup=self.group),
                          expected={'gap':'12px'}))
        self.model['style']['rules'] = rules
        self.model['references'] = {r['id']:[dict(context=self.ctx,engineVersion='fixture',
            image=dict(path='style/dialog.png',sha256=vs.file_hash(ref)))] for r in rules}
        self.buttons = [dict(x=x,y=398,w=118,h=46,intrinsic=48,extra=32,minimum=46,
                             lines=1,clearance=4,clipped=False,offscreen=False,focusSafe=True,order=i)
                        for i,x in enumerate([36,166])]
        self.geometry = dict(width=248,rtl=False,buttons=self.buttons)
        self.findings = [dict(values=r['expected'],visible=True,fit=True) for r in rules]
        self.findings[-1]['group'] = self.geometry
        self.capture = dict(context=self.ctx,revision='hash',extent=710,covered=True,images=[png],
                            findings=self.findings,engineVersion='fixture')

    def check(self):
        with patch.object(vc,'capture',return_value=self.capture):
            return vc.inspect(self.root,self.root,self.plan,self.page,self.model,'hash',{})['checks']

    def stack(self):
        self.buttons[0]['w'] = 80
        self.buttons[1].update(x=36,y=456,w=248)

    def test_individual_fit_does_not_excuse_avoidable_stack(self):
        self.stack()
        result = self.check()
        self.assertEqual([c['outcome'] for c in result],['Match','Match','Adjust'])
        self.assertIn('avoidable stack',result[-1]['reason'])
        self.assertEqual(result[-1]['layout']['required'],172)

    def test_boundary_and_intent(self):
        self.stack()
        for width,status in [(171,'Match'),(172,'Adjust'),(173,'Adjust')]:
            self.geometry['width']=self.buttons[1]['w']=width
            self.assertEqual(self.check()[-1]['outcome'],status)
        self.group['layout']='stack'
        self.assertEqual(self.check()[-1]['outcome'],'Match')
        self.group['layout']='auto'
        self.buttons[1]['intrinsic']=122
        self.assertEqual(self.check()[-1]['outcome'],'Match')

    def test_faults_and_missing(self):
        for field,value in dict(lines=2,clipped=True,offscreen=True,focusSafe=False,
                                order=1,h=45,x=55,w=116,intrinsic=100).items():
            old=self.buttons[0][field]
            self.buttons[0][field]=value
            self.assertEqual(self.check()[-1]['outcome'],'Adjust',field)
            self.buttons[0][field]=old
        del self.buttons[1]['lines']
        self.assertEqual(self.check()[-1]['outcome'],'Unverified')
        del self.findings[-1]['group']
        self.assertEqual(self.check()[-1]['outcome'],'Unverified')

    def test_rtl(self):
        self.geometry['rtl']=True
        self.assertEqual(self.check()[-1]['outcome'],'Adjust')
        self.buttons[0]['x'],self.buttons[1]['x']=166,36
        self.assertEqual(self.check()[-1]['outcome'],'Match')

    def test_large_outline(self):
        self.buttons[0]['clearance']=18
        self.assertEqual(self.check()[-1]['outcome'],'Adjust')

    def test_offscreen_group(self):
        self.findings[-1]['visible']=False
        self.buttons[0]['offscreen']=True
        self.assertEqual(self.check()[-1]['outcome'],'Adjust')
