"""V10-16. Exercise real export encoding, redaction and byte-level consistency."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from enterprise_authority import fixture
import enterprise_export as bundle
import enterprise
from enterprise_evaluation import evaluate


class Export(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store=Path(tmp.name).resolve()
        self.actor=fixture('auditor','reviewer',['app-private'])
        stamp='2026-12-15T00:00:00Z'
        scope=dict(platform='web',rule='TABLE-01',version='v4',policy='internal-table',component='orders')
        evidence=dict(**scope,app='app-private',checkout='private-root',revision='revision-private',
                      at=stamp,current=True,id='run-private',status='Adjust')
        item=dict(**scope,evidence=evidence,decision='private-decision',mandatory=True,
                  images={'actual':'data:image/png;base64,private-capture'},remedy='Personal@example.invalid')
        app=dict(id='app-private',checkout='private-root',revision='revision-private',
                 name='Sensitive alias',root='/fictional/example/private',obligations=[item])
        self.report=dict(evaluate([app],stamp),simulated=True)
        self.preview=bundle.preview(self.report,self.actor)
        self.token=self.preview['reviewed']

    def publish(self,confirm=lambda:None):
        return self.store/bundle.publish(self.store,self.report,self.actor,self.token,confirm)

    def test_no_policy_selector_on_app_export(self):
        with self.assertRaisesRegex(ValueError,'[Pp]olicy|[Ss]elector'):
            enterprise.export(self.store,['app-private'],self.actor,selected=('Tables','v2'))

    def test_scope_and_synthetic_authority(self):
        for actor in (None,'owner',fixture('author','writer'),fixture('auditor','reader',['other'])):
            with self.assertRaises(ValueError):
                bundle.preview(self.report,actor)
        self.report['simulated']=False
        with self.assertRaises(ValueError):
            self.publish()
        self.assertFalse(list(self.store.iterdir()))

    def test_scoped_contents(self):
        self.assertFalse(list(self.store.iterdir()))
        target=self.publish()
        with ZipFile(target) as archive:
            self.assertEqual(archive.namelist(),['summary.html','manifest.json','checksums.json'])
            payload={name:archive.read(name) for name in archive.namelist()}
        data=json.loads(payload['manifest.json'])
        self.assertEqual(data,self.preview['included'])
        self.assertEqual(data['schema'],'enterprise-export/1')
        self.assertTrue(data['snapshot'])
        self.assertEqual(len(data['applications']),1)
        self.assertEqual(data['kpis']['blockers'],1)
        app=data['applications'][0]
        self.assertEqual(app['counts']['failures'],1)
        self.assertEqual(len(app['checks']),1)
        summary=payload['summary.html'].decode()
        for label in ['Blocked','Adjust',app['application'][:12],app['checks'][0]['evidence'][:12]]:
            self.assertIn(label,summary)
        for name,checksum in json.loads(payload['checksums.json']).items():
            self.assertEqual(sha256(payload[name]).hexdigest(),checksum)
        for value in [b'private',b'internal-table',b'/fictional/',b'Sensitive alias',b'example.invalid',b'data:image']:
            self.assertNotIn(value,b''.join(payload.values()))
        with self.assertRaises(ValueError):
            self.publish()

    def test_changed_scope_and_interrupted_publication(self):
        def changed():
            raise ValueError('New checkout')
        with self.assertRaisesRegex(ValueError,'New checkout'):
            self.publish(changed)
        self.report['apps'][0]['revision']='new-revision'
        with self.assertRaises(ValueError):
            self.publish()
        self.assertFalse(list(self.store.iterdir()))

    def test_same_length_tampering_and_unexpected_files(self):
        original=self.publish().read_bytes()
        for part in ['manifest.json','summary.html','checksums.json','unrelated.png']:
            buf=BytesIO()
            with ZipFile(BytesIO(original)) as src, ZipFile(buf,'w') as dst:
                for name in src.namelist():
                    data=src.read(name)
                    dst.writestr(name,b'!'+data[1:] if part==name else data)
                if part not in src.namelist():
                    dst.writestr(part,b'unrelated')
            with self.assertRaises(ValueError):
                bundle.validate(buf.getvalue(),self.preview['included'])


if __name__=='__main__':
    unittest.main()
