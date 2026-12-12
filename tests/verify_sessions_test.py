"""Independent browser sessions must preserve the normal evidence path."""
import os
from threading import Barrier, current_thread
from unittest.mock import patch

from verify_cli_test import Command, vs
from verify_capture_test import image, mock_capture
import verify


class Sessions(Command):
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
