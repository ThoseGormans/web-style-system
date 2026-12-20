"""Independent browser sessions must preserve the normal evidence path."""
import os
import sys
from threading import Barrier, current_thread
from unittest.mock import patch

from verify_cli_test import Command, vs
from verify_capture_test import image, mock_capture
import verify


class Sessions(Command):
    def test_uncertain_startup_blocks_new_sessions_only_in_that_batch(self):
        os.environ.update(WSS_CHROMIUM_BINARY=sys.executable,WSS_CHROMIUM_SESSIONS='1')
        model=vs.standard(self.root,self.plan)
        def batch():
            return verify.browser.inspect_pages(self.root,self.home,self.plan,self.plan['pages'],model,'hash',self.config)
        for failure in (ValueError('Local driver startup timed out.'), {'sessionId':'../unsafe'}):
            with self.subTest(failure=failure),patch.object(verify.browser,'request',side_effect=[failure]) as driver:
                rows=batch()
                self.assertEqual(driver.call_count,1)
                self.assertEqual([p['page'] for p in rows],['orders','returns','shipments','about'])
                for page in rows[1:3]:
                    self.assertFalse(page['images'])
                    self.assertIn('session capacity',page['checks'][0]['reason'])
                    self.assertEqual(page['checks'][0]['outcome'],'Unverified')
        # A rejected capture with a confirmed DELETE must leave its slot usable.
        with patch.object(verify.browser,'request',side_effect=[{'sessionId':'id'},None]*3) as driver:
            rows=batch()
            self.assertEqual([c.args[1] for c in driver.call_args_list],['POST','DELETE']*3)
            self.assertNotIn('session capacity',rows[2]['checks'][0]['reason'])

    def test_uncertain_quit_discards_the_image_and_stops_queued_work(self):
        import base64
        os.environ.update(WSS_CHROMIUM_BINARY=sys.executable,WSS_CHROMIUM_SESSIONS='2')
        pair=Barrier(2,timeout=4)
        revision=vs.digest(verify.snapshot(self.root,self.config)[1])
        routes={}
        def request(driver,method,path,data=None):
            if path=='/session':
                return dict(sessionId=str(current_thread().ident),
                            capabilities=dict(browserName='chrome',browserVersion='fixture'))
            if path.endswith('/goog/cdp/execute'):
                return {}
            if path.endswith('/url'):
                if method=='POST':
                    routes[path]=data['url']
                return routes[path]
            if path.endswith('/execute/sync'):
                if path.rsplit('/',2)[0]+'/url' not in routes:
                    return data['args']==[390,844]
                return dict(ready=True,safe=True,x=0,y=0,width=390,height=844,dpr=1,zoom=1,
                            extent=844,nested=False,revision=revision,role='guest',state='default',
                            fixture='training',theme='light',findings=[{'values':{'font-size':'16px'}}])
            if path.endswith('/screenshot'):
                return base64.b64encode(image()).decode()
            if method=='DELETE':
                pair.wait()
                raise ValueError('Local driver cleanup timed out.')
            raise AssertionError('Unexpected browser request')
        with patch.object(verify.browser,'request',side_effect=request) as driver:
            result=verify.run(self.root,self.home,self.config,'manual',full=True)
        calls=driver.call_args_list
        self.assertEqual(sum(c.args[2]=='/session' for c in calls),2)
        self.assertEqual(sum(c.args[2].endswith('/screenshot') for c in calls),2)
        self.assertEqual(sum(c.args[1]=='DELETE' for c in calls),2)
        self.assertEqual(result['counts'],dict(Match=0,Adjust=0,Unverified=4))
        pages=verify.receipt(self.home,vs.load(self.home/'state.json')['last'])['pages']
        for page in pages[:2]:
            self.assertIn('cleanup timed out',page['checks'][0]['reason'])
        self.assertIn('session capacity',pages[2]['checks'][0]['reason'])
        self.assertTrue(all(not page['images'] for page in pages))

    def test_two_sessions_bound_the_number_of_concurrent_browsers(self):
        from threading import Lock
        os.environ['WSS_CHROMIUM_SESSIONS']='2'
        pair=Barrier(2,timeout=4)
        lock=Lock()
        started=[]
        def capture(settings,ctx,revision,rules):
            with lock:
                started.append(current_thread())
                first_pair=len(started)<=2
            if first_pair:
                pair.wait()
            return mock_capture(ctx,revision)
        with patch.object(verify.browser,'capture',side_effect=capture):
            result=verify.run(self.root,self.home,self.config,'manual',full=True)
        self.assertEqual(result['counts']['Adjust'],3)
        self.assertEqual(len(set(started)),2)

    def test_page_id_cannot_overwrite_another_views_reference(self):
        pages=self.plan['pages'][:2]
        pages[1]['id']='orders-ref'
        model=vs.standard(self.root,self.plan)
        approval=self.root/'style/ref.png'
        approval.write_bytes(image(color='navy'))
        model['references']['TABLE-01']=[dict(context=vs.context(self.plan,p),
            image=dict(path='style/ref.png',sha256=vs.file_hash(approval))) for p in pages]
        with patch.object(verify.browser,'capture',side_effect=lambda _,ctx,rev,rules:mock_capture(ctx,rev)):
            rows=verify.browser.inspect_pages(self.root,self.home,self.plan,pages,model,'hash',self.config)
        ref=rows[0]['comparisons'][0]['reference']
        self.assertEqual(vs.file_hash(self.home/ref['path']),ref['sha256'])
        self.assertNotEqual(ref['path'],rows[1]['images'][0]['path'])

    def setUp(self):
        super().setUp()
        self.setup()
        self.config=vs.load(self.home/'config.json')
        self.config.update(driver='http://127.0.0.1:9515',origin='http://127.0.0.1:8124')
        self.env=patch.dict(os.environ,WSS_CHROMIUM_BINARY='synthetic',WSS_CHROMIUM_SESSIONS='3')
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_overlapping_captures_keep_plan_order_and_each_failure(self):
        ready=Barrier(3,timeout=4)
        def capture(settings,ctx,revision,rules):
            ready.wait()
            if ctx['page']=='/returns.html':
                raise OSError('fixture offline')
            return mock_capture(ctx,revision)
        with patch.object(verify.browser,'capture',side_effect=capture) as probe:
            result=verify.run(self.root,self.home,self.config,'manual',full=True)
        self.assertEqual(probe.call_count,3)
        self.assertEqual(result['counts'],dict(Match=0,Adjust=2,Unverified=2))
        receipt=verify.receipt(self.home,vs.load(self.home/'state.json')['last'])
        self.assertEqual([p['page'] for p in receipt['pages']],['orders','returns','shipments','about'])
        self.assertEqual([len(p['images']) for p in receipt['pages']],[1,0,1,0])
        self.assertEqual(len(list((self.home/'results').glob('*.json'))),1)

    def test_default_and_invalid_limits_are_serial(self):
        for limit in ('','1','0','4','two'):
            os.environ['WSS_CHROMIUM_SESSIONS']=limit
            threads=[]
            def capture(settings,ctx,revision,rules):
                threads.append(current_thread())
                return mock_capture(ctx,revision)
            with patch.object(verify.browser,'capture',side_effect=capture):
                verify.run(self.root,self.home,self.config,'manual',full=True)
            self.assertEqual(threads,[current_thread()]*3)

    def test_session_limit_is_part_of_chromium_evidence_identity(self):
        before=verify.snapshot(self.root,self.config)[1]
        os.environ['WSS_CHROMIUM_SESSIONS']='1'
        self.assertNotEqual(before['engine'],verify.snapshot(self.root,self.config)[1]['engine'])

    def test_overlapping_names_and_mixed_engines_stay_serial(self):
        pages=self.plan['pages']
        self.assertEqual(verify.browser.session_limit(self.plan,self.config),3)
        for name in ('ORDERS','Orders-Ref','orders-v4-1'):
            pages[1]['id']=name
            self.assertEqual(verify.browser.session_limit(self.plan,self.config),1)
        pages[1]['id']='returns'
        pages[1]['context']={'engine':'firefox'}
        self.assertEqual(verify.browser.session_limit(self.plan,self.config),1)

    def test_concurrent_captures_avoid_burst_of_fast_quits(self):
        from threading import Lock
        from time import sleep
        os.environ.update(WSS_CHROMIUM_BINARY=sys.executable,WSS_CHROMIUM_SESSIONS='3')
        started=Barrier(3,timeout=4)
        active=Lock()
        closes=[]
        overlap=[]
        def request(driver,method,path,data=None):
            if path=='/session':
                started.wait()
                # Reject the incomplete capabilities and close every allocated session.
                return dict(sessionId=str(current_thread().ident))
            if method=='DELETE':
                closes.append(path)
                if not active.acquire(blocking=False):
                    overlap.append(path)
                    return
                try:
                    sleep(0.04)
                finally:
                    active.release()
                return
            raise AssertionError('Unexpected command')
        with patch.object(verify.browser,'request',side_effect=request):
            rows=verify.browser.inspect_pages(self.root,self.home,self.plan,self.plan['pages'],
                                              vs.standard(self.root,self.plan),'hash',self.config)
        self.assertEqual(len(closes),3)
        self.assertEqual(len(set(closes)),3)
        self.assertFalse(overlap)
        self.assertTrue(all(not row['images'] for row in rows))

    def test_startup_failure_stops_peers_waiting_for_admission(self):
        os.environ["WSS_CHROMIUM_BINARY"]=sys.executable
        from threading import Event
        from time import sleep
        attempts=[]
        def request(driver,method,path,data=None):
            attempts.append(path)
            sleep(0.04)
            raise ValueError('Local driver startup timed out.')
        model=vs.standard(self.root,self.plan)
        long_batch=[dict(self.plan['pages'][0],id=f'item{i}') for i in range(6)]
        for workers,pages in [(n,self.plan['pages']) for n in (1,2,3)]+[(2,long_batch)]:
            with self.subTest(workers=workers,size=len(pages)), patch.object(verify.browser,'request',side_effect=request):
                os.environ['WSS_CHROMIUM_SESSIONS']=str(workers)
                attempts.clear()
                settings=dict(self.config,_capacity_unknown=Event())
                plan=dict(self.plan,pages=pages)
                rows=verify.browser.inspect_pages(self.root,self.home,plan,pages,model,'hash',settings)
                self.assertEqual(attempts,['/session'])
                self.assertTrue(settings['_capacity_unknown'].is_set())
                self.assertEqual(len(rows),len(pages))
                self.assertTrue(all(not row['images'] for row in rows))

    def test_viewport_setup_does_not_burst_after_simultaneous_startup(self):
        os.environ["WSS_CHROMIUM_BINARY"]=sys.executable
        from threading import Lock
        from time import sleep
        ready=Barrier(3,timeout=4)
        active=Lock()
        overlap=[]
        closed=[]
        def request(driver,method,path,data=None):
            if path=='/session':
                ready.wait()
                return dict(sessionId=str(current_thread().ident),
                            capabilities=dict(browserName='chrome',browserVersion='fixture'))
            if method=='DELETE':
                closed.append(path)
                return
            if path.endswith('/goog/cdp/execute'):
                if not active.acquire(blocking=False):
                    overlap.append(path)
                else:
                    try:
                        sleep(0.04)
                    finally:
                        active.release()
                raise ValueError('Local driver browser configuration timed out.')
            raise AssertionError('No navigation after a configuration failure')
        with patch.object(verify.browser,'request',side_effect=request):
            rows=verify.browser.inspect_pages(self.root,self.home,self.plan,self.plan['pages'],
                                              vs.standard(self.root,self.plan),'hash',self.config)
        self.assertEqual(len(set(closed)),3)
        self.assertFalse(overlap)
        for row in rows[:3]:
            self.assertIn('configuration timed out',row['checks'][0]['reason'])
            self.assertFalse(row['images'])

    def test_long_batch_reuses_capacity_before_image_validation_finishes(self):
        from threading import Event, Lock
        os.environ['WSS_CHROMIUM_SESSIONS']='2'
        pages=[dict(self.plan['pages'][0],id=f'item{i}') for i in range(6)]
        model=vs.standard(self.root,self.plan)
        plan=dict(self.plan,pages=pages)
        third=Event()
        lock=Lock()
        started=[]
        def capture(settings,ctx,revision,rules):
            with lock:
                started.append(current_thread())
                if len(started)==3:
                    third.set()
            return mock_capture(ctx,revision)
        def digest(path):
            self.assertTrue(third.wait(4))
            return vs.file_hash(path)
        with patch.object(verify.browser,'capture',side_effect=capture), patch.object(verify.browser,'file_hash',side_effect=digest):
            rows=verify.browser.inspect_pages(self.root,self.home,plan,pages,model,'hash',self.config)
        self.assertEqual([r['page'] for r in rows],[p['id'] for p in pages])
        self.assertEqual(len(started),6)
        self.assertLessEqual(len(set(started)),2)
        self.assertTrue(all(r['images'] for r in rows))

    def test_pdf_reuses_pixels_without_trusting_duplicate_hash_claims(self):
        import json
        import verify_reports
        from pypdf import PdfReader
        with patch.object(verify.browser,'capture',side_effect=lambda _,ctx,rev,rules:mock_capture(ctx,rev)):
            result=verify.run(self.root,self.home,self.config,'manual',full=True)
        folder=self.home/'runs'/result['runId']
        data=json.loads((folder/'page-verification.json').read_bytes())
        pairs=[pair for page in data['pages'] for pair in page['comparisons']]
        self.assertEqual(len(pairs),3)
        for i,pair in enumerate(pairs):
            ref=folder/f'copy{i}.png'
            ref.write_bytes(image(color='navy'))
            pair['reference']=dict(path=ref.name,sha256=vs.file_hash(ref))
        verify_reports.pdf(folder,data)
        reader=PdfReader(folder/'PAGE-VERIFICATION.pdf')
        comparisons=[page for page in reader.pages if 'Approved reference' in page.extract_text()]
        self.assertEqual(len(comparisons),3)
        for page in comparisons:
            objects=page['/Resources']['/XObject']
            drawn=[objects[args[0]] for args,op in page.get_contents().operations if op==b'Do']
            self.assertEqual(len(drawn),2)
            for obj,pixel in zip(drawn,(bytes((0,0,128)),bytes((255,255,255)))):
                self.assertEqual((obj['/Width'],obj['/Height']),(390,844))
                self.assertTrue(obj.get_data()==pixel*(390*844))
        ref.write_bytes(image(color='red'))
        with self.assertRaisesRegex(ValueError,'Report image changed'):
            verify_reports.pdf(folder,data)
