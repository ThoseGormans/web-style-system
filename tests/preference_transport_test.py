"""Do not manufacture browser behavior by dropping response metadata."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
import unittest
from verify_state_test import SCRIPTS
import preference_behavior as probe


class Transport(unittest.TestCase):
    def test_only_self_contained_inert_responses(self):
        content=probe.fixture('slim-inline').encode()
        class Page(BaseHTTPRequestHandler):
            def log_message(self,*args):
                pass

            def do_GET(self):
                self.send_response(200)
                self.send_header('Content-Type','text/html; charset=utf-8')
                for key,value in self.server.metadata:
                    self.send_header(key,value)
                self.end_headers()
                self.wfile.write(content)

        with HTTPServer(('127.0.0.1',0),Page) as server:
            worker=Thread(target=server.serve_forever,args=(0.03,),daemon=True)
            worker.start()
            try:
                plan=dict(origin=f'http://127.0.0.1:{server.server_port}',
                          path='/orders.html',fixture='slim-inline')
                server.metadata=[]
                with probe.pinned(plan) as origin:
                    self.assertNotEqual(origin,plan['origin'])
                for key,value in [('Content-Security-Policy',"script-src 'none'"),
                                  ('Content-Disposition','attachment'),
                                  ('Content-Type','text/plain'),('Refresh','0'),
                                  ('Set-Cookie','fictional=1')]:
                    server.metadata=[(key,value)]
                    with self.subTest(key=key),self.assertRaises(ValueError):
                        with probe.pinned(plan):
                            self.fail('Unexpected response accepted')
            finally:
                server.shutdown()
                worker.join()
