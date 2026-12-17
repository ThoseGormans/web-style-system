"""Synthetic evidence tests. Live captures are recorded separately."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest

from verify_state_test import SCRIPTS
from button_standard_test import facts
from PIL import Image
import style_preserve as sp


class Preservation(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.folder = self.root/'original'
        self.png = self.root/'sample.png'
        self.image = Image.new('RGBA',(160,80),'white')
        self.image.save(self.png)
        body = dict(id='e0',tag='body',parent=None,box=[0,0,160,80],
                    styles=dict.fromkeys(sp.STYLE_KEYS,'initial'),lines=0,overflow=[0,0],
                    focus=False,tab=-1,disabled=False,hidden=False,expanded=False,selected=False)
        self.item = dict(deepcopy(body),id='e1',parent='e0',tag='button',box=[10,10,120,44],
                         tab=0,lines=1,button=facts())
        self.item['styles'].update({'padding-left':'16px','padding-right':'16px',
                                    'padding-top':'10px','padding-bottom':'10px'})
        dom=dict(width=160,height=80,viewport=[160,80],scale=1,fonts='loaded',
                 ready=True,items=[body,self.item])
        self.case=dict(id='a',page='orders',state='default',theme='light',engine='synthetic',
                       viewport=[160,80],scale=1,fixture='v1',image=str(self.png),
                       dom=dom,flows={'submit':True},access={'focus':True})
        self.bundle=dict(revision='old',approval='v1',required=['a'],captures=[self.case])
        self.key=sp.freeze(self.folder,self.bundle)
        self.bundle['revision']='new'

    def compare(self,rule=None):
        allowed=None
        if rule:
            allowed={'a':dict(approval='fixture',items={'e1':rule},
                              imageSha256=sha256(self.png.read_bytes()).hexdigest())}
        return sp.compare(self.folder,self.key,self.bundle,allowed)

    def test_explicit_padding(self):
        for value,ok in [(20,True),(8,False)]:
            rule={'padding-left':str(value)+'px','padding-right':str(value)+'px'}
            self.item['styles'].update(rule)
            self.item['button']['padding'][:2]=[value,value]
            self.assertFalse(self.compare()['passed'])
            self.assertFalse(self.compare({'padding-left':rule['padding-left']})['passed'])
            self.assertEqual(self.compare(rule)['passed'],ok)
            self.item['button']['clipped']=True
            self.assertFalse(self.compare(rule)['passed'])
            self.item['button']['clipped']=False

    def test_immutable_and_exact(self):
        with self.assertRaises(FileExistsError):
            sp.freeze(self.folder,self.bundle)
        original=(self.folder/'page-0.png').read_bytes()
        self.image.putpixel((15,15),(255,255,255,254))
        self.image.save(self.png)
        result=self.compare()
        self.assertFalse(result['passed'])
        self.assertEqual(result['metrics']['unexpectedPixels'],1)
        self.assertTrue((self.root/result['path']/result['artifacts'][0]['preview']).is_file())
        self.assertEqual(original,(self.folder/'page-0.png').read_bytes())
        self.png.write_bytes(original)
        self.assertTrue(self.compare()['passed'])
        (self.folder/'page-0.png').write_bytes(b'bad')
        self.assertEqual(self.compare()['status'],'Unverified')

    def test_limited_region(self):
        self.image.putpixel((20,20),(255,0,0,255))
        self.image.save(self.png)
        rule={'background-color':'red'}
        self.item['styles'].update(rule)
        self.assertTrue(self.compare(rule)['passed'])
        self.image.putpixel((1,1),(255,0,0,255))
        self.image.save(self.png)
        self.assertEqual(self.compare(rule)['metrics']['unexpectedPixels'],1)
        self.assertFalse(self.compare(rule)['passed'])

    def test_missing_stale_or_changed_scope(self):
        for patch in [dict(required=['a','b']),dict(approval='v2'),dict(captures=[])]:
            result=sp.compare(self.folder,self.key,{**self.bundle,**patch})
            self.assertEqual(result['status'],'Unverified')
        self.assertFalse(sp.compare(self.folder,'tampered',self.bundle)['passed'])
        self.case['theme']='dark'
        self.assertIsNone(self.compare()['metrics']['visualEquivalence'])
        self.case['theme']='light'
        self.case['access']={}
        self.assertFalse(self.compare()['passed'])
        with self.assertRaises(ValueError):
            sp.freeze(self.root/'bad',self.bundle)

    def test_nonpixel_regressions(self):
        self.case['access']['focus']=False
        self.case['flows']['submit']=False
        self.item['box'][0]+=1
        self.item['overflow'][0]+=1
        self.item['lines']+=1
        self.item['styles']['font-size']='15px'
        result=self.compare()
        self.assertFalse(result['passed'])
        self.assertEqual({x['kind'] for x in result['findings']},
                         {'access','flows','geometry','overflow','lines','computed-style'})
        for key in ['functionalRegressions','accessibilityRegressions','layoutShifts']:
            self.assertEqual(result['metrics'][key],1)

    def test_incomplete_target(self):
        rule={'padding-left':'20px','padding-right':'20px'}
        self.item['styles'].update(rule)
        self.item['button']['padding'][:2]=[20,20]
        target={'a':dict(approval='fixture',items={'e1':rule})}
        unknown=sp.compare(self.folder,self.key,self.bundle,target)
        self.assertFalse(unknown['passed'])
        self.assertEqual(unknown['metrics']['approvedDifferences'],0)
        target['a']['imageSha256']='0'*64
        mismatch=sp.compare(self.folder,self.key,self.bundle,target)
        self.assertFalse(mismatch['passed'])
        self.assertEqual(mismatch['metrics']['approvedDifferences'],0)

    def test_webdriver_adapter(self):
        """Actual private HTTP server, synthetic driver protocol. No browser claim."""
        import style_render as sr
        from urllib.parse import urlsplit
        from http.client import HTTPConnection
        from base64 import b64encode
        from unittest.mock import patch
        vs=sr.vs
        site=self.root/'site'
        site.mkdir()
        html=site/'orders.html'
        html.write_text('<html><head><link rel="stylesheet" href="site.css"></head>'
                        '<body><button id="go" type="button">Submit</button></body></html>')
        css=site/'site.css'
        css.write_text('button{color:navy}')
        page=dict(id='a',file='site/orders.html',route='/orders.html',styleButtons=['#go'])
        ctx=dict(engine='chrome',role='guest',state='default',theme='light',fixture='v1',
                 viewport=dict(width=160,height=80),scale=1,zoom=1,scroll=dict(x=0,y=0))
        plan=dict(fictional=True,pages=[page],context=ctx,source=['site'])
        current=dict(files={f'site/{p.name}':vs.file_hash(p) for p in (css,html)},
                     pages={'a':['site/orders.html','site/site.css']},standard='v1')
        revision=vs.digest(current)
        folder=self.root/vs.PRIVATE/'trial'
        active=[]
        closed=[]
        expected_css=css.read_bytes()
        def driver(endpoint,method,path,data=None):
            if path=='/session':
                return dict(sessionId='abc',capabilities=dict(browserName='chrome',browserVersion='synthetic'))
            if method=='DELETE':
                closed.append(True)
            elif path.endswith('/url'):
                if method=='GET':
                    return active[-1]
                active.append(data['url'])
                conn=HTTPConnection('127.0.0.1',urlsplit(active[-1]).port)
                for route,expected in [('/orders.html',revision.encode()),('/site.css',expected_css)]:
                    conn.request('GET',route)
                    reply=conn.getresponse()
                    self.assertEqual(reply.status,200)
                    self.assertIn("default-src 'none'",reply.getheader('Content-Security-Policy'))
                    self.assertIn(expected,reply.read())
                conn.close()
            elif path.endswith('/goog/cdp/execute'):
                self.assertEqual(data['cmd'],'Page.captureScreenshot')
                self.assertTrue(data['params']['captureBeyondViewport'])
                return dict(data=b64encode(self.png.read_bytes()).decode())
            elif path.endswith('/execute/sync'):
                js=data['script']
                if js.startswith('return [outerWidth'):
                    return [0,0]
                if js=='return '+sp.MEASURE:
                    return self.case['dom']
                if js==sr.CHECK:
                    self.assertEqual(data['args'],[['#go']])
                    return dict(flows={'activation0':True},access={'target0':True,'label0':True,'focus0':True})
                return dict(**ctx,width=160,height=80,dpr=1,x=0,y=0,revision=revision,
                            ready=True,safe=True,nested=False,extent=80)

        with patch.object(sr,'_snapshot',return_value=('http://127.0.0.1:9520',current)), \
                patch.object(sr.browser,'request',side_effect=driver), \
                patch.object(sr.browser,'chromium_binary',return_value=None):
            bundle=sr.render(self.root,plan,revision,'v1',folder)
            self.assertEqual(closed,[True])
            self.assertEqual(bundle['captures'][0]['engine'],'chrome synthetic')
            frozen=sp.freeze(self.root/'webdriver',bundle)
            self.assertTrue(frozen)
            with self.assertRaises(ValueError):
                sr.render(self.root,dict(plan,fictional=False),revision,'v1',folder.parent/'unsafe')
            expected_css=b'button{color:indigo}'
            preview=sr.render(self.root,plan,revision,'v1',folder.parent/'preview',
                              overlay={'site/site.css':expected_css})
            self.assertTrue(preview['preview'])
            outcome=sp.compare(self.root/'webdriver',frozen,preview)
            self.assertEqual(outcome['status'],'Preview')
            self.assertEqual(outcome['preview'],preview['preview'])
            self.assertEqual(css.read_text(),'button{color:navy}')
            with self.assertRaises(ValueError):
                sp.freeze(self.root/'bad-preview',preview)
            disguised=dict(preview)
            disguised.pop('preview')
            with self.assertRaises(ValueError):
                sp.freeze(self.root/'stripped-preview',disguised)
            self.assertFalse(sp.compare(self.root/'webdriver',frozen,disguised)['passed'])
            for key in ['site/orders.html','outside.css','../site/site.css']:
                with self.assertRaises(ValueError):
                    sr.render(self.root,plan,revision,'v1',folder.parent/'bad',overlay={key:expected_css})
            css.write_text('button{color:red}')
            with self.assertRaises(ValueError):
                sr.render(self.root,plan,revision,'v1',folder.parent/'stale')
            self.assertEqual(closed,[True,True])

    def test_bind_role_and_png_to_the_render_observation(self):
        self.case['role']='reviewer'
        self.case['imageSha256']=sha256(self.png.read_bytes()).hexdigest()
        folder=self.root/'role-baseline'
        original=sp.freeze(folder,self.bundle)
        self.case['role']='guest'
        self.assertEqual(sp.compare(folder,original,self.bundle)['status'],'Unverified')
        self.case['role']='reviewer'
        self.image.putpixel((0,0),(55,55,55,255))
        self.image.save(self.png)
        with self.assertRaises(ValueError):
            sp.freeze(self.root/'swapped',self.bundle)
        self.assertEqual(sp.compare(folder,original,self.bundle)['status'],'Unverified')

    def test_invalid_element_parent_cannot_be_a_baseline(self):
        for parent in ('e1','e5','unknown'):
            self.item['parent']=parent
            with self.subTest(parent=parent),self.assertRaises(ValueError):
                sp.freeze(self.root/parent,self.bundle)

    def test_changed_document_language_or_direction_is_unverified(self):
        for name,value in [('locale','es'),('direction','rtl')]:
            with self.subTest(name=name):
                self.case['dom'][name]=value
                self.assertEqual(self.compare()['status'],'Unverified')
                self.case['dom'].pop(name)

    def test_missing_capture_does_not_inflate_coverage(self):
        self.bundle['captures']=[]
        result=self.compare()
        self.assertEqual(result['metrics']['pagesCaptured'],0)
        self.assertEqual(result['metrics']['unverifiedPages'],1)
        self.assertIsNone(result['metrics']['unexpectedPixels'])

    def test_target_must_not_authorize_an_unrelated_style_regression(self):
        rule={'background-color':'red'}
        self.item['styles'].update(rule)
        self.item['styles']['font-size']='30px'
        self.image.putpixel((20,20),(255,0,0,255))
        self.image.save(self.png)
        result=self.compare(rule)
        self.assertFalse(result['passed'])
        self.assertEqual(result['metrics']['approvedDifferences'],0)
        self.assertEqual(result['metrics']['approvedPixels'],0)
        self.assertEqual(result['metrics']['unexpectedPixels'],1)


class StaticProject(unittest.TestCase):
    def setUp(self):
        import style_render as sr
        self.sr=sr
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()
        (self.root/'site').mkdir()
        self.html=self.root/'site/orders.html'
        self.css=self.root/'site/main.css'
        self.markup=('<html data-wss-state="default" data-wss-role="guest" data-wss-theme="light" '
                     'data-wss-fixture="v1"><head><link rel="stylesheet" href="main.css"></head>'
                     '<body><button type="button" id="save">Save</button></body></html>')
        self.html.write_text(self.markup)
        self.css.write_text('button{color:navy}')
        pages=[dict(id='orders'+str(w),file='site/orders.html',route='/orders.html',styleButtons=['#save'],
                    context=dict(viewport=dict(width=w,height=200))) for w in (599,600,1024)]
        self.plan=dict(fictional=False,styleAuthority=dict(entry='site/main.css',sanitizedStatic=True),
                       source=['site'],pages=pages,context=dict(role='guest',fixture='v1',state='default',
                       theme='light',engine='chrome',zoom=1,scale=1,scroll=dict(x=0,y=0)))

    def test_static_opt_in_and_each_condition_requires_all_three_width_classes(self):
        self.assertTrue(self.sr.permitted(self.plan))
        for flag in (False,'true',1,None):
            other=deepcopy(self.plan)
            other['styleAuthority']['sanitizedStatic']=flag
            self.assertFalse(self.sr.permitted(other))
        for field in ('state','role','theme','fixture','direction','locale'):
            other=deepcopy(self.plan)
            other['pages'][-1]['context'][field]='other'
            self.assertFalse(self.sr.permitted(other))
        for field in ('file','route'):
            other=deepcopy(self.plan)
            other['pages'][-1][field]='other.html'
            self.assertFalse(self.sr.permitted(other))
        for index in range(3):
            short=deepcopy(self.plan)
            short['pages'].pop(index)
            self.assertFalse(self.sr.permitted(short))

    def test_refuse_active_or_remote_content_before_starting_a_driver(self):
        from unittest.mock import patch
        sr=self.sr
        for fragment in ('<p>placeholder&#64;example.invalid</p>', '<script></script>','<link rel="preconnect" href="https://example.invalid">',
                         '<meta http-equiv="refresh">','<input>','<button onclick="return">Save</button>',
                         '<link rel="stylesheet" href="//example.invalid/extra.css">',
                         '<a href="https://example.invalid">External</a>','<form></form>',
                         '<div style="background:url(assets.png)"></div>', '<span contenteditable></span>'):
            with self.subTest(fragment=fragment):
                self.html.write_text(self.markup.replace('<head>','<head>'+fragment))
                source=sr.vs.snapshot(self.root,self.plan)
                # Even if the prior discovery is valid, the adapter must refuse unsafe inputs.
                with self.assertRaises(ValueError):
                    sr._resources(self.root,self.plan['pages'][0],source,sr.digest(source),{})
        self.html.write_text(self.markup)
        source=sr.vs.snapshot(self.root,self.plan)
        for css in (b'@import "https://example.invalid/main.css";',b'body{background:url(asset.png)}',
                    b'@import "missing.css";',b'body{background:image-set("photo" 1x)}'):
            with self.subTest(css=css),self.assertRaises(ValueError):
                sr._resources(self.root,self.plan['pages'][0],source,sr.digest(source),{'site/main.css':css})
        with patch.object(sr.browser,'_capture') as driver,patch.object(sr,'_snapshot',return_value=('test',source)):
            with self.assertRaises(ValueError):
                sr.render(self.root,self.plan,sr.digest(source),'test',self.root/sr.vs.PRIVATE/'unsafe',
                          overlay={'site/main.css':b'body{background:url(asset.png)}'})
            driver.assert_not_called()

    def test_explicit_module_import_resolves_only_the_pinned_relative_sheet(self):
        sr=self.sr
        (self.root/'site/colors.css').write_text(':root{--ink:navy;}')
        self.css.write_text('@import "colors.css";button{color:var(--ink)}')
        source=sr.vs.snapshot(self.root,self.plan)
        stored=sr._resources(self.root,self.plan['pages'][0],source,sr.digest(source),{})
        self.assertEqual(stored['/colors.css'],b':root{--ink:navy;}')
        self.assertEqual(stored['/main.css'],self.css.read_bytes())

    def test_static_mode_uses_only_the_pinned_loopback_copy(self):
        from unittest.mock import patch
        from urllib.request import urlopen
        from io import BytesIO
        sr=self.sr
        source=sr.vs.snapshot(self.root,self.plan)
        revision=sr.digest(source)
        def driver(settings,ctx,rev,rules):
            self.assertTrue(settings['origin'].startswith('http://127.0.0.1:'))
            with urlopen(settings['origin']+ctx['page']) as response:
                self.assertIn(revision.encode(),response.read())
                self.assertEqual(response.getheader('X-DNS-Prefetch-Control'),'off')
                self.assertIn("script-src 'none'",response.getheader('Content-Security-Policy'))
            with urlopen(settings['origin']+'/main.css') as response:
                self.assertEqual(response.read(),self.css.read_bytes())
            width=ctx['viewport']['width']
            body=dict(id='e0',tag='body',parent=None,box=[0,0,width,200],styles=dict.fromkeys(sp.STYLE_KEYS,'initial'),
                      lines=0,overflow=[0,0],focus=False,tab=-1,disabled=False,hidden=False,expanded=False,selected=False)
            button=dict(deepcopy(body),id='e1',parent='e0',tag='button',box=[10,10,120,44],tab=0,button=facts())
            dom=dict(width=width,height=200,viewport=[width,200],scale=1,fonts='loaded',
                     ready=True,items=[body,button])
            png=BytesIO()
            Image.new('RGBA',(width,200),'white').save(png,format='PNG')
            return dict(engineVersion='synthetic',dom=dom,flows={'activation0':True},
                        access={'focus0':True,'target0':True,'label0':True},images=[png.getvalue()])
        with patch.object(sr.browser,'_capture',side_effect=driver),patch.object(sr,'_snapshot',return_value=('test',source)):
            bundle=sr.render(self.root,self.plan,revision,'test',self.root/sr.vs.PRIVATE/'static')
        self.assertEqual(len(bundle['captures']),3)
        for name,value in [('locale','en-US'),('direction','rtl')]:
            selected=deepcopy(self.plan)
            selected['context'][name]=value
            with self.subTest(name=name),patch.object(sr.browser,'_capture',side_effect=driver), \
                    patch.object(sr,'_snapshot',return_value=('test',source)),self.assertRaises(ValueError):
                sr.render(self.root,selected,revision,'test',self.root/sr.vs.PRIVATE/name)
        for case in bundle['captures']:
            self.assertEqual(case['role'],'guest')
            self.assertEqual(case['imageSha256'],sr.vs.file_hash(Path(case['image'])))
        self.assertEqual(self.html.read_text(),self.markup)
        self.assertTrue(sp.freeze(self.root/'static-original',bundle))

    def test_scrollbar_and_overflow_are_distinct(self):
        """Execute the DOM probe against a small deterministic model, without a browser."""
        import subprocess
        script="""
        const assert=require('node:assert/strict');
        const innerWidth=320, innerHeight=400, scrollX=0, scrollY=0, devicePixelRatio=1;
        const root={scrollWidth:305,clientWidth:305,scrollHeight:800,lang:'en-US'};
        const body={localName:'body',getBoundingClientRect:()=>({x:0,y:0,width:305,height:800}),
          parentElement:root,childNodes:[],matches:()=>false,querySelectorAll:()=>[]};
        const document={documentElement:root,body,fonts:{status:'loaded'},readyState:'complete',images:[]};
        const getComputedStyle=()=>({getPropertyValue:()=>'',direction:'ltr'});
        const probe=()=>"""+sp.MEASURE+""";
        assert.equal(probe().width,320);
        assert.equal(probe().locale,'en-US');
        assert.equal(probe().direction,'ltr');
        assert.equal(probe().ready,true);
        root.scrollWidth=310;
        assert.equal(probe().ready,false);
        """
        subprocess.run(['node','-e',script],capture_output=True,check=True)

    def test_transparent_ancestor_cannot_pass_the_target_check(self):
        import subprocess
        script="""
        const assert=require('node:assert/strict');
        const parent={opacity:1};
        let listen;
        const el={localName:'button',type:'button',parentElement:parent,opacity:1,
          closest:()=>null,hasAttribute:()=>false,focus:()=>{},blur:()=>{},tabIndex:0,matches:()=>true,
          getBoundingClientRect:()=>({left:0,top:0,width:120,height:44}),contains:n=>el===n,
          getAttribute:()=>'Sample',addEventListener:(_,f)=>{listen=f},click:()=>listen(),removeEventListener:()=>{}};
        const document={querySelectorAll:()=>[el],activeElement:el,elementFromPoint:()=>el};
        const getComputedStyle=n=>({visibility:'visible',opacity:String(n.opacity),display:'block'});
        const window={scrollTo:()=>{}};
        const check=function(){"""+self.sr.CHECK+"""};
        assert.equal(check(['#save']).access.target0,true);
        parent.opacity=0;
        assert.equal(check(['#save']).access.target0,false);
        """
        subprocess.run(['node','-e',script],capture_output=True,check=True)
