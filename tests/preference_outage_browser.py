"""Manual control. Stop only our own disposable driver between completed checks."""
from contextlib import contextmanager
from pathlib import Path
import json
import socket
import subprocess
import sys
import time

from preference_journey_browser import S, Page, ThreadingHTTPServer, Thread, create, behavior


@contextmanager
def owned_driver(executable,port):
    with socket.socket() as check:
        check.bind(('127.0.0.1',port))
    child=subprocess.Popen([executable,'--port='+str(port),'--log-level=SEVERE'])
    try:
        time.sleep(.8)
        assert child.poll() is None
        yield
    finally:
        if child.poll() is None:
            child.terminate()
        child.wait(timeout=10)


def exercise(root,executable):
    with socket.socket() as reserve:
        reserve.bind(('127.0.0.1',0))
        port=reserve.getsockname()[1]
    driver=f'http://127.0.0.1:{port}'
    def call(script,*args,expected=0):
        result=subprocess.run([sys.executable,'-B',S/script,*args],cwd=root,
                              capture_output=True,timeout=120)
        assert result.returncode==expected,(args,result.returncode,result.stdout[:160])
        return json.loads(result.stdout)
    with ThreadingHTTPServer(('127.0.0.1',0),Page) as server:
        server.root=root
        worker=Thread(target=server.serve_forever,daemon=True)
        worker.start()
        try:
            with owned_driver(executable,port):
                create(root,'slim-inline',driver)
                call('verify.py','setup','--host','manual','--plan','plan.json','--driver',driver,
                     '--origin',f'http://127.0.0.1:{server.server_port}')
                draft=call('preferences.py','review','--instruction','Require expanders')
                call('preferences.py','confirm','--reviewed',draft['reviewed'])
                first=call('verify.py','run','--full')
            page=root/'site/orders.html'
            page.write_bytes(behavior.fixture('slim-visible').encode())
            call('preferences.py','result',expected=2)
            offline=call('verify.py','run',expected=2)
            proof=call('preferences.py','result')
            assert proof['receipt']==offline['runId']!=first['runId']
            assert [c['outcome'] for c in proof['checks']]==['Unverified']
            with owned_driver(executable,port):
                failure=call('verify.py','run','--full',expected=1)
                assert [c['outcome'] for c in call('preferences.py','result')['checks']]==['Adjust']
                page.write_bytes(behavior.fixture('slim-inline').encode())
                final=call('verify.py','run')
                assert [c['outcome'] for c in call('preferences.py','result')['checks']]==['Match']
                assert len({p['runId'] for p in (first,offline,failure,final)})==4
            print('PASS Match, disconnected Unverified, reconnected Adjust and repaired Match')
        finally:
            server.shutdown()
            worker.join()


if __name__=='__main__':
    assert __debug__
    exercise(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(strict=True))
