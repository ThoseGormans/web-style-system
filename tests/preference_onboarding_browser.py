"""Same-project scripted rehearsal. The participant and host events are simulated."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread

from preference_journey_browser import Page, S, ThreadingHTTPServer, behavior, create, state


def exercise(root, driver):
    create(root, 'slim-inline', driver)
    home = root / state.PRIVATE
    page = root / 'site/orders.html'
    original = page.read_bytes()

    def call(script, *args, event=None):
        process = subprocess.run([sys.executable, '-B', S / script, *args], cwd=root,
                                 input=json.dumps(event) if event else '', text=True,
                                 capture_output=True, timeout=120)
        assert process.returncode == 0, (script, args[0], process.returncode)
        return json.loads(process.stdout)

    def preference(*args):
        return call('preferences.py', *args)

    with ThreadingHTTPServer(('127.0.0.1', 0), Page) as server:
        server.root = root
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            call('verify.py', 'setup', '--host', 'codex', '--plan', 'plan.json',
                 '--driver', driver, '--origin', f'http://127.0.0.1:{server.server_port}')
            assert call('verify.py', 'doctor')['watcher'] == 'inactive'
            inventory=preference('inventory')
            trigger, = [item for item in inventory['controls']['orders'] if item['tag']=='button']
            assert {check['family'] for check in trigger['obligations']} >= {'04','05','12'}
            assert all(check['outcome']=='Unverified' for check in trigger['obligations'])
            review = preference('review', '--instruction', 'Require expanders')
            assert review['choices'] == 1 and (root / review['review']).is_file()
            assert not (home / 'preferences.v11.json').exists()
            assert preference('confirm', '--reviewed', review['reviewed'])['active']
            assert page.read_bytes() == original
            journal = home / 'preferences.v11.json'
            recorded = state.file_hash(journal)
            assert len(state.load(journal)) == 1
            assert set(state.load(journal)[0]['outputs']) == {'guide', 'css', 'rules'}
            for index, (kind, expected) in enumerate([('slim-visible', 'Adjust'), ('slim-inline', 'Match')], 1):
                assert preference('review')['newChoices'] == 0
                rule, = preference('guide', '--page', 'orders')['rules']
                assert rule['decision'] == 'required' and rule['pattern'] == 'inline'
                page.write_bytes(behavior.fixture(kind).encode())
                for event in ('PostToolUse', 'Stop'):
                    response = call('verify.py', 'hook', '--host', 'codex',
                                    event=dict(hook_event_name=event, cwd=str(root),
                                               session_id='simulation', turn_id=str(index),
                                               last_assistant_message='Edited orders.'))
                assert (response.get('decision') == 'block') == (expected == 'Adjust')
                proof = preference('result')
                assert [row['outcome'] for row in proof['checks']] == [expected]
                if expected=='Match':
                    control, = proof['controls']
                    assert control['controlId']==trigger['controlId']
                    assert {check['family'] for check in control['obligations']} >= {'04','05','12'}
                    assert all(check['outcome']=='Match' for check in control['obligations'])
                assert len(list((home / 'results').glob('*.json'))) == index
                assert state.file_hash(journal) == recorded
                print('Simulated event', index, expected, proof['receipt'])
            assert preference('review')['newChoices'] == 0
            assert page.read_bytes() == original
            assert call('verify.py', 'doctor')['watcher'] == 'inactive'
        finally:
            server.shutdown()
            worker.join()


if __name__ == '__main__':
    assert __debug__
    with tempfile.TemporaryDirectory() as folder:
        exercise(Path(folder).resolve() / 'Example', sys.argv[1])
