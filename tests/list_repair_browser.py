"""End-to-end V6A exercise. Supply a dedicated local ChromeDriver and a new destination."""
import json
from pathlib import Path
import subprocess
import sys
import threading
from http.server import ThreadingHTTPServer
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[1]


def run(root, driver):
    py = [sys.executable, '-B']
    package = root / '.agents/skills/web-style-system'
    scripts = package / 'scripts'
    home = root / '.local/web-style-system/v2'
    subprocess.run(py + [REPO/'examples/verify-v6-lists/demo.py', 'create', 'lists', root], check=True)
    subprocess.run(['node', REPO/'skills/web-style-system/scripts/install-codex.mjs', '--dest', package], check=True)
    sys.path[:0] = [str(scripts), str(root)]
    import demo
    from verify_state import require, load

    def call(script, *args, code=0):
        proc = subprocess.run(py + [scripts/(script+'.py'), *args], cwd=root,
                              capture_output=True, timeout=180)
        require(proc.returncode == code, f'Unexpected {script} {args[:1]} exit {proc.returncode}')
        return json.loads(proc.stdout)

    def setup(plan):
        call('verify', 'setup', '--host', 'manual', '--plan', plan, '--driver', driver,
             '--origin', 'http://127.0.0.1:'+str(server.server_port))

    css = root/'site/pager.css'
    original = css.read_bytes()
    fault = original.replace(b'16px', b'14px')
    scope = ['--file', 'site/pager.css', '--rule', 'Previous', '--rule', 'Next']
    render = demo.render

    def wrong_records(route):
        html = render(route)
        if route == '/orders' and css.read_bytes() == original:
            require(b'row.dataset.record=item.id;' in html, 'Missing fault point.')
            return html.replace(b'row.dataset.record=item.id;', b'row.dataset.record="duplicate";')
        return html

    with ThreadingHTTPServer(('127.0.0.1', 0), demo.Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            setup('plan.json')
            subprocess.run(py + [root/'demo.py', 'reference'], cwd=root, check=True)
            setup('.local/web-style-system/v2/training-plan.json')
            call('governance_decisions', 'enable')
            require(call('verify', 'doctor')['watcher'] == 'inactive', 'Watcher active.')
            baseline = call('verify', 'run', '--full')
            require(baseline['counts'] == dict(Match=7, Adjust=0, Unverified=0), 'Baseline failed.')
            call('correct', 'preview', *scope)
            css.write_bytes(fault)
            preview = call('correct', 'run', code=1)
            require(preview['counts']['Adjust'] == 4 and css.read_bytes() == fault, 'Preview failed.')
            css.write_bytes(original)
            call('verify', 'run', '--full')
            call('correct', 'automatic', *scope)
            for repeat in range(2):
                css.write_bytes(fault)
                result = call('correct', 'run')
                event = load(home/'corrections.v6.json')['events'][-1]
                require(event['status'] == 'verified' and result['runId'] == event['corrected']
                        and css.read_bytes() == original and result['counts']['Match'] == 6
                        and set(result['affected']) == {'orders', 'documents'}
                        and call('local-result')['runId'] == result['runId'], 'Repair did not reconcile.')
            css.write_bytes(fault)
            with patch.object(demo, 'render', wrong_records):
                call('correct', 'run', code=1)
            event = load(home/'corrections.v6.json')['events'][-1]
            require(event['status'] == 'rolledBack' and css.read_bytes() == fault, 'Unsafe rollback.')
            failed = demo.verify.correction_evidence(home, event['corrected'])
            require(any(r['behavior'] == 'Adjust' and 'records' in r['reasons']
                        for p in failed['pages'] for r in p['listControls']), 'Missing record failure.')
            print('Shared preview, two verified repairs and record-order rollback passed.')
        finally:
            server.shutdown()
            thread.join()
            if (home/'policy.v6.json').exists():
                require(call('correct', 'verify')['mode'] == 'verify', 'Permission still active.')


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve(), sys.argv[2])
