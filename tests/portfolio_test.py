"""Cross-project assertions. The fixture uses simulated measurements, never client delivery."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

from verify_state_test import ROOT, SCRIPTS, vs
from verify_capture_test import image, mock_capture
import verify
import correction_policy
import portfolio_registry as registry
import portfolio


def inventory(root):
    return {p.relative_to(root): (vs.file_hash(p), p.stat().st_mtime_ns)
            for p in root.rglob('*') if p.is_file()}


class Portfolio(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.store = base/'store'
        self.apps = base/'apps'
        runpy.run_path(str(ROOT/'examples/verify-v9/prepare.py'))['prepare'](self.apps)
        self.rows = []
        for name in ['Harbor','Papertrail','Cedar']:
            root = self.apps/name
            item = json.loads((root/'inventory.json').read_bytes())
            before = inventory(root)
            row = registry.register(self.store,root,item['name'],item['platforms'])
            self.assertEqual(before, inventory(root))
            self.rows.append(row)

    def test_unavailable_and_never_verified(self):
        before = inventory(self.apps)
        report = portfolio.refresh(self.store)
        self.assertEqual(before, inventory(self.apps))
        self.assertEqual(len(report['apps']),3)
        self.assertTrue(all(r['status']=='never-verified' for r in report['apps']))
        self.assertNotIn(str(self.apps),str(report))
        self.assertEqual(portfolio.snapshot(self.store)['mode'],'snapshot')
        (self.apps/'Cedar').rename(self.apps/'Moved')
        other = portfolio.refresh(self.store)
        self.assertEqual(other['apps'][2]['status'],'unavailable')
        self.assertEqual(other['apps'][2]['observed'],report['apps'][2]['observed'])
        self.assertEqual(other['apps'][2]['fresh'],0)
        self.assertEqual(len(other['apps'][2]['coverage']),1)

    def test_publication_interruption_preserves_snapshot(self):
        portfolio.refresh(self.store)
        before = portfolio.snapshot(self.store)
        with patch.object(vs,'atomic',side_effect=OSError):
            with self.assertRaises((ValueError,OSError)):
                portfolio.refresh(self.store)
        self.assertEqual(before,portfolio.snapshot(self.store))
        with vs.lock(self.store,'registry.lock'):
            with self.assertRaises(ValueError):
                portfolio.refresh(self.store)
        self.assertEqual(before,portfolio.snapshot(self.store))

    def test_snapshot_rejects_stale_association(self):
        portfolio.refresh(self.store)
        registry.archive(self.store,self.rows[1]['id'])
        with self.assertRaises(ValueError):
            portfolio.snapshot(self.store)
        self.assertEqual(portfolio.refresh(self.store)['apps'][1]['status'],'archived')
        registry.restore(self.store,self.rows[1]['id'])
        before=inventory(self.apps)
        registry.unregister(self.store,self.rows[1]['id'])
        self.assertEqual(len(portfolio.refresh(self.store)['apps']),2)
        self.assertEqual(inventory(self.apps),before)

    def test_false_current_snapshot_and_corrupt_cache_do_not_supply_evidence(self):
        data = portfolio.refresh(self.store)
        path = self.store/portfolio.SUMMARY
        app = data['apps'][0]
        app['status']='current'
        for c in app['coverage']:
            c['status']='current'
        vs.save(path,data)
        with self.assertRaises(ValueError):
            portfolio.snapshot(self.store)
        app['coverage']=False
        vs.save(path,data)
        self.assertEqual(portfolio.validate(self.store)['apps'][0]['status'],'never-verified')
        path.write_bytes(b'broken')
        self.assertEqual(len(portfolio.refresh(self.store)['apps']),3)

    def test_snapshot_reads_no_project_files_and_never_restores_detached_identity(self):
        portfolio.refresh(self.store)
        with patch.object(portfolio,'current',side_effect=AssertionError), patch.object(registry,'resolve',side_effect=AssertionError):
            self.assertEqual(len(portfolio.snapshot(self.store,self.rows[1]['id'])['apps']),1)
        with self.assertRaises(ValueError):
            portfolio.snapshot(self.store,'unknown')


    def test_injected_comparison_on_unverified_application_refused(self):
        data = portfolio.refresh(self.store)
        app = data['apps'][0]
        app['comparisons']=[dict(task='Other',rule='TABLE-01',property='font-size',
            approved='18px',observed='18px',status='Match',evidence='foreign / TABLE-01',decision='foreign')]
        vs.save(self.store/portfolio.SUMMARY,data)
        with self.assertRaises(ValueError):
            portfolio.snapshot(self.store)
        with self.assertRaises(ValueError):
            portfolio.dashboard(self.store)
