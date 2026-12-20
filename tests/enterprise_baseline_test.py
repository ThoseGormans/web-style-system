"""V10-01,18,22. V9 standalone registration is never an enterprise enrollment."""
from pathlib import Path
import hashlib
import json
import runpy
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'skills/web-style-system/scripts'))
import portfolio
import portfolio_registry as registry


def inventory(folder):
    return {p.relative_to(folder): (hashlib.sha256(p.read_bytes()).hexdigest(),p.stat().st_mtime_ns)
            for p in folder.rglob('*') if p.is_file()}


def projects(folder):
    apps, store = folder/'apps', folder/'store'
    runpy.run_path(str(ROOT/'examples/verify-v9/prepare.py'))['prepare'](apps)
    entries = []
    for brand in ('Harbor','Papertrail','Cedar'):
        root = apps/brand
        item = json.loads((root/'inventory.json').read_bytes())
        entries.append(registry.register(store,root,item['name'],item['platforms']))
    return store,entries


class Standalone(unittest.TestCase):
    def test_frozen_standalone(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            store,entries = projects(folder)
            self.assertEqual([e['platforms'] for e in entries],[['web','ios'],['web','android'],['web']])
            before = inventory(folder/'apps')
            portfolio.refresh(store)
            self.assertEqual(before,inventory(folder/'apps'))
            frozen = inventory(folder)
            for read in (portfolio.snapshot,portfolio.validate):
                result = read(store)
                self.assertEqual(result['schema'],'portfolio/9')
                self.assertEqual([a['status'] for a in result['apps']],['never-verified']*3)
                self.assertEqual(frozen,inventory(folder))
            self.assertFalse(list(store.glob('*v10*')))
