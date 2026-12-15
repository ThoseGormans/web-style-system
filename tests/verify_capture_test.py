"""Browser protocol simulations. No simulation counts as live browser evidence."""
from copy import deepcopy
from unittest.mock import patch
from io import BytesIO
import json
import os
import sys
from verify_state_test import Fixture, vs
import verify_capture as vc


def image(size=(390,844),color="white"):
    from PIL import Image
    out=BytesIO()
    Image.new("RGB",size,color).save(out,"PNG")
    return out.getvalue()


def mock_capture(conditions, revision, size="14px"):
    return dict(context=conditions,revision=revision,extent=844,covered=True,images=[image()],
                findings=[dict(values={"font-size":size},visible=True,fit=True)],engineVersion="fixture")


class CaptureTests(Fixture):
    def test_ledger_reader_and_lookup_invalidate_runtime_identity(self):
        import verify_hooks
        with patch.object(verify_hooks,'HERE',self.root):
            for name in ('worksheet_io.py','local-result.py'):
                with self.subTest(name=name):
                    helper=self.root/name
                    helper.write_text('# first')
                    before=verify_hooks.fingerprint()
                    helper.write_text('# changed')
                    self.assertNotEqual(before,verify_hooks.fingerprint())

    def test_driver_limits_slow_phases_without_replaying_commands(self):
        for method,path,limit in [('DELETE','/session/id',24),('POST','/session/id/goog/cdp/execute',24),
                                  ('POST','/session/id/window/rect',24),('GET','/session/id/screenshot',12),
                                  ('POST','/session',12),('POST','/session/id/url',12)]:
            with self.subTest(path=path),patch.object(vc,'HTTPConnection') as client:
                client.return_value.getresponse.side_effect=TimeoutError()
                with self.assertRaisesRegex(ValueError,'timed out'):
                    vc.request('http://127.0.0.1:9515',method,path)
                self.assertEqual(client.call_args.kwargs['timeout'],limit)
                client.return_value.request.assert_called_once()
                client.return_value.close.assert_called_once()

    def test_driver_diagnostics_keep_the_stage_without_private_data(self):
        from http.client import RemoteDisconnected
        for method,path,error,expected in [
                ('POST','/session',TimeoutError,'startup timed out'),
                ('POST','/session/private/url',ConnectionRefusedError,'navigation refused'),
                ('GET','/session/private/url',RemoteDisconnected,'route check disconnected'),
                ('GET','/session/private/screenshot',TimeoutError,'screenshot timed out'),
                ('POST','/session/private/execute/sync',TimeoutError,'measurement timed out'),
                ('DELETE','/session/private',TimeoutError,'cleanup timed out')]:
            with self.subTest(path=path),patch.object(vc,'HTTPConnection') as client:
                conn=client.return_value
                conn.getresponse.side_effect=error('private')
                with self.assertRaisesRegex(ValueError,expected) as caught:
                    vc.request('http://127.0.0.1:9515',method,path)
                self.assertNotIn('private',str(caught.exception))
                conn.request.assert_called_once()
                conn.close.assert_called_once()

    def test_ambiguous_driver_responses_fail_without_disclosing_payloads(self):
        cases = [
            ('DELETE', b'{"value":{"error":"private"},"value":null}'),
            ('DELETE', b'{"error":"private","value":null}'),
            ('DELETE', b'{"value":null,"private":"one","private":"two"}'),
            ('POST', b'{"value":{"private":1,"private":2}}'),
            ('GET', b'{"error":"private","value":"expected"}'),
            ('POST', b'{"value":{"height":NaN}}'),
            ('GET', b'{"value":' + b'[' * 2000 + b'0' + b']' * 2000 + b'}'),
        ]
        for method, body in cases:
            with self.subTest(method=method, size=len(body)), patch.object(vc,'HTTPConnection') as client:
                response=client.return_value.getresponse.return_value
                response.status=200
                response.read.return_value=body
                with self.assertRaisesRegex(ValueError,'returned an invalid response') as caught:
                    vc.request('http://127.0.0.1:9515',method,'/session/private')
                self.assertNotIn('private',str(caught.exception))
                client.return_value.close.assert_called_once()

    def test_navigation_and_configuration_reject_disguised_driver_errors(self):
        for suffix in ('url','goog/cdp/execute','window/rect'):
            with self.subTest(suffix=suffix), patch.object(vc,'HTTPConnection') as client:
                response=client.return_value.getresponse.return_value
                response.status=200
                response.length=0
                response.read.return_value=b'{"value":{"error":"private"}}'
                with self.assertRaisesRegex(ValueError,'returned an invalid response') as caught:
                    vc.request('http://127.0.0.1:9515','POST','/session/private/'+suffix)
                self.assertNotIn('private',str(caught.exception))
                client.return_value.close.assert_called_once()

    def test_cleanup_requires_complete_bounded_body(self):
        with patch.object(vc,'HTTPConnection') as client:
            response=client.return_value.getresponse.return_value
            response.status=200
            body=b'{"value":null}'
            response.read.side_effect=BytesIO(body.ljust(32*1024*1024)+b'x').read
            with self.assertRaisesRegex(ValueError,'cleanup returned an invalid response'):
                vc.request('http://127.0.0.1:9515','DELETE','/session/private')
            response.read.side_effect=None
            response.read.return_value=body
            response.length=2
            with self.assertRaisesRegex(ValueError,'cleanup returned an invalid response'):
                vc.request('http://127.0.0.1:9515','DELETE','/session/private')
            response.length=0
            self.assertIsNone(vc.request('http://127.0.0.1:9515','DELETE','/session/private'))

    def test_cleanup_rejects_error_in_success_response(self):
        with patch.object(vc,'HTTPConnection') as client:
            response=client.return_value.getresponse.return_value
            response.status=200
            response.read.return_value=b'{"value":{"error":"private"}}'
            with self.assertRaisesRegex(ValueError,'cleanup returned an invalid response') as caught:
                vc.request('http://127.0.0.1:9515','DELETE','/session/private')
            self.assertNotIn('private',str(caught.exception))

    def test_invalid_driver_payload_stays_private_and_unverified(self):
        with patch.object(vc,'HTTPConnection') as client:
            response=client.return_value.getresponse.return_value
            response.status=200
            response.read.return_value=b'{"private":"not a driver response"}'
            row=vc.inspect(self.root,self.folder,self.plan,self.page,self.model,'hash',
                           dict(driver='http://127.0.0.1:9515',origin='http://127.0.0.1:8124'))
        self.assertEqual(row['checks'][0]['outcome'],'Unverified')
        self.assertIn('startup returned an invalid response',row['checks'][0]['reason'])
        self.assertNotIn('private',str(row))
        self.assertFalse(row['images'])

    def test_driver_deadline_allows_cleanup_without_shortening_client_windows(self):
        settings=dict(driver='http://127.0.0.1:9515',origin='http://127.0.0.1:8124')
        with patch.dict(os.environ,WSS_CHROMIUM_BINARY=sys.executable),patch.object(vc,'HTTPConnection') as client:
            conn=client.return_value
            response=conn.getresponse.return_value
            response.status=200
            response.read.side_effect=[
                b'{"value":{"sessionId":"private","capabilities":{"browserName":"chrome","browserVersion":"151"}}}',
                b'{"value":null}']
            conn.getresponse.side_effect=[response,TimeoutError(),response]
            row=vc.inspect(self.root,self.folder,self.plan,self.page,self.model,'hash',settings)
        start,configure,close=conn.request.call_args_list
        deadline=json.loads(start.args[2])['capabilities']['alwaysMatch']['timeouts']['pageLoad']/1000
        self.assertEqual(configure.args[1],'/session/private/goog/cdp/execute')
        self.assertEqual(close.args[:2],('DELETE','/session/private'))
        _,config_limit,cleanup_limit=[c.kwargs['timeout'] for c in client.call_args_list]
        self.assertGreater(deadline,config_limit)
        self.assertLess(deadline,12+cleanup_limit)
        self.assertEqual(row['checks'][0]['outcome'],'Unverified')
        self.assertIn('browser configuration timed out',row['checks'][0]['reason'])
        self.assertNotIn('cleanup',row['checks'][0]['reason'])
        self.assertFalse(row['images'])

    def test_configuration_stall_and_cleanup_timeout_never_reach_application(self):
        settings=dict(driver='http://127.0.0.1:9515',origin='http://127.0.0.1:8124')
        with patch.dict(os.environ,WSS_CHROMIUM_BINARY=sys.executable),patch.object(vc,'HTTPConnection') as client:
            conn=client.return_value
            response=conn.getresponse.return_value
            response.status=200
            response.read.return_value=b'{"value":{"sessionId":"private","capabilities":{"browserName":"chrome","browserVersion":"151"}}}'
            conn.getresponse.side_effect=[response,TimeoutError('private'),TimeoutError('private')]
            row=vc.inspect(self.root,self.folder,self.plan,self.page,self.model,'hash',settings)
        self.assertEqual([call.args[:2] for call in conn.request.call_args_list],[
            ('POST','/session'),('POST','/session/private/goog/cdp/execute'),('DELETE','/session/private')])
        self.assertEqual(conn.close.call_count,3)
        self.assertEqual(row['checks'][0]['outcome'],'Unverified')
        self.assertIn('browser configuration timed out',row['checks'][0]['reason'])
        self.assertIn('cleanup also failed',row['checks'][0]['reason'])
        self.assertNotIn('private',str(row))
        self.assertFalse(row['images'])
        self.assertFalse(list(self.folder.iterdir()))

    def test_failed_cleanup_cannot_replace_the_original_capture_failure(self):
        def driver(_,method,path,data=None):
            if path=='/session':
                return dict(sessionId='fixture',capabilities=dict(browserName='wrong'))
            raise TimeoutError('private')
        with patch.object(vc,'request',side_effect=driver) as calls:
            row=vc.inspect(self.root,self.folder,self.plan,self.page,self.model,'hash',
                           dict(driver='http://127.0.0.1:9515',origin='http://127.0.0.1:8124'))
        self.assertEqual(calls.call_args.args[1],'DELETE')
        self.assertIn('Browser engine mismatch',row['checks'][0]['reason'])
        self.assertIn('cleanup',row['checks'][0]['reason'])
        self.assertNotIn('private',str(row))

    def setUp(self):
        super().setUp()
        self.page=self.plan['pages'][0]
        self.folder=self.root/'run'
        self.folder.mkdir()
        self.model=vs.standard(self.root,self.plan)
        self.ctx=vs.context(self.plan,self.page)
        self.ref=self.root/'style/test.png'
        self.ref.write_bytes(image(color='navy'))
        self.model["references"]["TABLE-01"]=[dict(context=self.ctx,image=dict(path="style/test.png",sha256=vs.file_hash(self.ref)))]
        self.capture=mock_capture(self.ctx,'hash')

    def check(self):
        with patch.object(vc,'capture',return_value=self.capture):
            return vc.inspect(self.root,self.folder,self.plan,self.page,self.model,'hash',{})

    def test_chromium_selection_invalidates_only_relevant_evidence(self):
        import verify
        config=dict(root=vs.digest(str(self.root)),plan="plan.json",planHash=vs.digest(self.plan))
        def revision():
            return verify.snapshot(self.root,config)[1]["engine"]
        with patch.dict(os.environ,WSS_CHROMIUM_BINARY="one"):
            offline=revision()
            os.environ["WSS_CHROMIUM_BINARY"]="two"
            self.assertEqual(offline,revision())
            config.update(driver="http://127.0.0.1:9515",origin="http://127.0.0.1:8124")
            chrome=revision()
            os.environ["WSS_CHROMIUM_BINARY"]="three"
            self.assertNotEqual(chrome,revision())
            self.plan["context"]["engine"]="firefox"
            config["planHash"]=vs.digest(self.plan)
            with patch.object(vs,"read_plan",return_value=self.plan):
                firefox=revision()
                os.environ["WSS_CHROMIUM_BINARY"]="four"
                self.assertEqual(firefox,revision())

    def test_actual_difference_then_match_requires_approved_reference(self):
        result=self.check()
        self.assertEqual(result['checks'][0]['outcome'],'Adjust')
        self.assertEqual(result['checks'][0]['observed'],{'font-size':'14px'})
        self.assertEqual(result['checks'][0]['expected'],{'font-size':'16px'})
        self.capture=mock_capture(self.ctx,'hash','16px')
        self.assertEqual(self.check()['checks'][0]['outcome'],'Match')
        self.model['references'].clear()
        self.assertEqual(self.check()['checks'][0]['outcome'],'Unverified')
        self.assertEqual(self.header.read_text(),self.original)

    def test_stale_source_partial_scroll_and_wrong_viewport_cannot_pass(self):
        for overrides in [dict(context={**self.ctx,'state':'other'}),dict(revision='previous'),
                          dict(covered=False),dict(images=[image((10,10))])]:
            self.capture={**mock_capture(self.ctx,'hash','16px'),**overrides}
            self.assertEqual(self.check()['checks'][0]['outcome'],'Unverified')

    def test_missing_approval_and_missing_browser(self):
        for model in [None,self.model]:
            item=vc.inspect(self.root,self.folder,self.plan,self.page,model,'hash',{})
            self.assertEqual(item['checks'][0]['outcome'],'Unverified')
            self.assertTrue(item['checks'][0]['reason'])

    def test_local_only_driver_and_no_command_from_plan(self):
        for value in ['https://remote.invalid','http://127.0.0.1:80/foo','http://localhost:9000?x','file:///tmp']:
            with self.assertRaises(ValueError):
                vc.endpoint(value)

    def test_explicit_chromium_sets_viewport_but_still_checks_the_render(self):
        calls=[]
        def driver(endpoint,method,path,data=None):
            calls.append((path,data))
            if path=="/session":
                return dict(sessionId="test",capabilities=dict(browserName="chrome",browserVersion="151"))
            if path.endswith("/url"):
                return "http://127.0.0.1:8124/orders.html"
            if path.endswith("/execute/sync"):
                if data["args"]==[390,844]:
                    return True
                if data["script"]!=vc.MEASURE:
                    return [18,152]
                return dict(ready=True,safe=True,x=0,y=0,width=504,height=844,dpr=1,zoom=1)
        settings=dict(driver="http://127.0.0.1:9515",origin="http://127.0.0.1:8124")
        with patch.dict(os.environ,WSS_CHROMIUM_BINARY=sys.executable),patch.object(vc,"request",side_effect=driver):
            with self.assertRaisesRegex(ValueError,"dimensions"):
                vc.capture(settings,self.ctx,"hash",[])
        options=calls[0][1]["capabilities"]["alwaysMatch"]["goog:chromeOptions"]
        self.assertEqual(options["binary"],sys.executable)
        self.assertIn("--headless",options["args"])
        self.assertIn(("/session/test/goog/cdp/execute",dict(cmd="Emulation.setDeviceMetricsOverride",
            params=dict(width=390,height=844,deviceScaleFactor=1,mobile=False))),calls)
        self.assertEqual(calls[-1],("/session/test",None))

    def test_unready_chromium_never_navigates(self):
        calls=[]
        def driver(endpoint,method,path,data=None):
            calls.append((method,path))
            if path=="/session":
                return dict(sessionId="test",capabilities=dict(browserName="chrome",browserVersion="151"))
            if path.endswith("/execute/sync"):
                self.assertEqual(data["args"],[390,844])
                return False
        settings=dict(driver="http://127.0.0.1:9515",origin="http://127.0.0.1:8124")
        with patch.dict(os.environ,WSS_CHROMIUM_BINARY=sys.executable),patch.object(vc,"request",side_effect=driver):
            with self.assertRaisesRegex(ValueError,"startup viewport"):
                vc.capture(settings,self.ctx,"hash",[])
        self.assertEqual(calls[-1],("DELETE","/session/test"))
        self.assertFalse(any(path.endswith("/url") for _,path in calls))

    def test_approved_tolerance_and_scope(self):
        rule=self.model['style']['rules'][0]
        rule['tolerance']={'font-size':2}
        self.assertEqual(self.check()['checks'][0]['outcome'],'Match')
        rule['pages']=['/about.html']
        self.assertEqual(self.check()['checks'][0]['outcome'],'Unverified')

    def test_stale_reference_and_overflow(self):
        self.capture['findings'][0].update(fit=False,values={'font-size':'16px'})
        result=self.check()
        self.assertTrue(result['concerns'])
        self.assertEqual(result['checks'][0]['outcome'],'Unverified')
        self.assertIn('fit',result['checks'][0]['reason'])
        self.capture['findings'][0]['fit']=True
        self.assertEqual(self.check()['checks'][0]['outcome'],'Match')
        self.ref.write_bytes(image(color='green'))
        self.assertEqual(self.check()['checks'][0]['outcome'],'Unverified')


    def test_unexpected_navigation_discards_capture_and_closes_session(self):
        import base64
        settings=dict(driver='http://127.0.0.1:9634',origin='http://127.0.0.1:8234')
        expected=settings['origin']+'/orders.html'
        private=settings['origin']+'/returns.html?private=fixture'
        for initial,wrong,binary in [(True,'data:,',None),(True,private,None),(False,private,None),
                                     (True,'data:,',sys.executable),(True,private,sys.executable),
                                     (False,private,sys.executable)]:
            with self.subTest(initial=initial,wrong=wrong,binary=bool(binary)):
                calls=[]
                def browser(driver,method,path,data=None):
                    calls.append((method,path))
                    if path=='/session':
                        return dict(sessionId='trial',capabilities=dict(browserName='chrome',browserVersion='test'))
                    if path.endswith('/url') and method=='GET':
                        return wrong if initial or ('GET','/session/trial/screenshot') in calls else expected
                    if path.endswith('/execute/sync'):
                        if data['args']==[390,844]:
                            return True
                        if data['script']!=vc.MEASURE:
                            return [0,0]
                        return dict(ready=True,safe=True,x=0,y=0,width=390,height=844,dpr=1,zoom=1,
                                    extent=844,revision='hash',role='guest',state='default',theme='light',
                                    fixture='training',nested=False,findings=self.capture['findings'])
                    if path.endswith('/screenshot'):
                        return base64.b64encode(image()).decode()
                with patch.object(vc,'chromium_binary',return_value=binary), patch.object(vc,'request',side_effect=browser):
                    result=vc.inspect(self.root,self.folder,self.plan,self.page,self.model,'hash',settings)
                self.assertEqual(result['checks'][0]['outcome'],'Unverified')
                self.assertIn('Unexpected navigation',result['checks'][0]['reason'])
                self.assertEqual('blank startup URL' in result['checks'][0]['reason'],wrong=='data:,')
                self.assertNotIn(wrong,str(result))
                self.assertNotIn('private=fixture',str(result))
                self.assertFalse(list(self.folder.iterdir()))
                self.assertFalse(result['images'])
                self.assertEqual(calls.count(('GET','/session/trial/screenshot')),0 if initial else 1)
                self.assertEqual(calls[-1],('DELETE','/session/trial'))

    def test_protocol_reads_full_scroll_and_refuses_private_content(self):
        import base64
        from verify_capture import MEASURE
        visited=[]
        def browser(driver,method,url,data=None):
            visited.append((method,url))
            if url=='/session':
                return dict(sessionId='synthetic',capabilities=dict(browserName='chrome',browserVersion='test'))
            if url.endswith('/execute/sync'):
                if data['args']==[390,844]:
                    return True
                if data['script']!=MEASURE:
                    return [0,0]
                return dict(ready=True,safe=private_free,x=0,y=data['args'][2],width=390,height=844,
                    dpr=1,zoom=1,extent=1200,revision='hash',role='guest',state='default',fixture='training',
                    theme='light',nested=False,findings=self.capture['findings'])
            if url.endswith('/url'):
                return 'http://127.0.0.1:8234/orders.html'
            if url.endswith('/screenshot'):
                return base64.b64encode(image()).decode()
        settings={'driver':'http://127.0.0.1:9634','origin':'http://127.0.0.1:8234'}
        with patch.object(vc,'request',side_effect=browser):
            private_free=True
            result=vc.inspect(self.root,self.folder,self.plan,self.page,self.model,'hash',settings)
            self.assertEqual(result.get('offsets'),[0,356])
            self.assertEqual(visited[-1][0],'DELETE')
            private_free=False
            visited.clear()
            result=vc.inspect(self.root,self.folder,self.plan,self.page,self.model,'hash',settings)
            self.assertIn('Private',result['checks'][0]['reason'])
            self.assertFalse(any(u.endswith('screenshot') for _,u in visited))


    def test_engine_version_and_rule_state_cannot_cross_conditions(self):
        self.capture=mock_capture(self.ctx,'hash','16px')
        ref=self.model['references']['TABLE-01'][0]
        ref['engineVersion']='different version'
        self.assertEqual(self.check()['checks'][0]['outcome'],'Unverified')
        ref['engineVersion']='fixture'
        self.model['style']['rules'][0]['rule']['controlColorScope']={'state':'disabled'}
        self.assertEqual(self.check()['checks'][0]['outcome'],'Unverified')

    def test_reject_incomplete_reference_and_malformed_render_values(self):
        self.capture=mock_capture(self.ctx,'hash','16px')
        self.capture['findings'][0]['values']=None
        self.assertEqual(self.check()['checks'][0]['outcome'],'Unverified')
        self.capture=mock_capture(self.ctx,'hash','16px')
        self.model['references']['TABLE-01'][0]['context']={**self.ctx,'imageCssBounds':dict(x=3,y=3,width=220,height=500)}
        self.assertEqual(self.check()['checks'][0]['outcome'],'Unverified')


    def test_value_cannot_change_between_initial_read_and_first_screenshot(self):
        import base64
        from verify_capture import MEASURE
        samples=[]
        def driver(endpoint,method,path,data=None):
            if path=="/session":
                return dict(sessionId="synthetic",capabilities=dict(browserName="chrome",browserVersion="test"))
            if path.endswith("/execute/sync"):
                if data["args"]==[390,844]:
                    return True
                if data["script"]!=MEASURE:
                    return [0,0]
                size="14px" if samples else "16px"
                samples.append(size)
                return dict(ready=True,safe=True,x=0,y=0,width=390,height=844,dpr=1,zoom=1,extent=844,
                            revision="hash",role="guest",state="default",fixture="training",theme="light",
                            nested=False,findings=[dict(visible=True,fit=True,values={"font-size":size})])
            if path.endswith("/url"):
                return "http://127.0.0.1:8234/orders.html"
            if path.endswith("/screenshot"):
                return base64.b64encode(image()).decode()
        settings=dict(driver="http://127.0.0.1:9634",origin="http://127.0.0.1:8234")
        with patch.object(vc,"request",side_effect=driver):
            result=vc.inspect(self.root,self.folder,self.plan,self.page,self.model,"hash",settings)
        self.assertEqual(samples[:2],["16px","14px"])
        self.assertEqual(result["checks"][0]["outcome"],"Unverified")

    def test_reject_partial_images_and_false_scroll_completion(self):
        self.capture=mock_capture(self.ctx,"hash","16px")
        self.capture.update(extent=1900,offsets=[0])
        self.assertEqual(self.check()["checks"][0]["outcome"],"Unverified")
        self.capture.update(offsets=[0,844,1056],images=[image(),image(),image((120,120))])
        result=self.check()
        self.assertEqual(result["checks"][0]["outcome"],"Unverified")
        self.assertFalse(result["images"])
        self.assertFalse(list(self.folder.glob("*.png")))

    def test_require_full_finite_measurement_evidence(self):
        self.capture=mock_capture(self.ctx,"hash","16px")
        for overrides in [{"engineVersion":""},{"extent":0},{"covered":"no"}]:
            self.capture={**mock_capture(self.ctx,"hash","16px"),**overrides}
            self.assertEqual(self.check()["checks"][0]["outcome"],"Unverified")

