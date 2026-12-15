"""Use the original loopback demonstration with one explicitly pinned V9 fixture."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'skills/web-style-system/scripts'))
from verify_state import require

# SHA-256 over the original demo's ordered, newline-normalized inputs from prepare.py.
PINS = {
    'Harbor': 'ea241854f504c27935354f689221234e4b89c7303418a4f3b966b313839364cb',
    'Papertrail': '26e692f5bdd9079fe984a9da3d1ef3eacae1c3d9bf211aea092f75f1f6457db8',
    'Cedar': '3b144c61e6779dccdd9f7a3f50048be01075af9bb69f930d366ca22fcb6293da',
}


def fixture(root):
    require(root.name in PINS and root.resolve(strict=True)==root, 'Select a generated fictional project.')
    spec = spec_from_file_location('training', HERE.parent/'verify-v2/demo.py')
    demo = module_from_spec(spec)
    spec.loader.exec_module(demo)
    demo.ROOT = root
    demo.FROZEN = PINS[root.name]
    demo.read_fixture()
    return demo


if __name__ == '__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Pass one generated application path.')
    with fixture(Path(sys.argv[1]).absolute()).server() as http:
        http.serve_forever()
