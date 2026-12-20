"""Fictional V7 report parity and local link safety."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/web-style-system/scripts'))
import usability_reports
from usability_review import build


class ReportTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        folder = self.home / 'usability'
        folder.mkdir()
        blob = b'placeholder for content-address validation'
        self.image = folder / (hashlib.sha256(blob).hexdigest()+'.png')
        self.image.write_bytes(blob)
        required = dict(id='tasks', task='Identify report', page='list', role='viewer',
                        state='default', component='card', viewport='390x844', kind='fit')
        view = dict(**required, metrics={'lines': 2}, style='Match', evidence='usability/'+self.image.name)
        observation = dict(code='fit', priority='medium', observation='Two lines', measurement={'lines': 2},
                           impact='More scrolling', confidence='Observed', protect=['Reading order'],
                           tradeoff='Long names wrap', verify='Compare widths', recommendation='Keep on one line if possible')
        self.report = build([required], [view], 'abc123', '2026-12-13T00:00:00Z',
                            fixture=True, analyze=lambda _: [observation])
        self.report['findings'][0]['ownerResponse'] = '[link](https://invalid.test) <b>label</b>'

    def test_markdown_and_json_when_pdf_unavailable(self):
        with patch.object(usability_reports, 'pdf', side_effect=ImportError):
            usability_reports.export(self.home, self.report)
        folder = self.home / 'usability'
        self.assertFalse(self.report['pdf'])
        self.assertEqual(json.loads((folder/'report.json').read_bytes()), self.report)
        markdown = (folder/'report.md').read_text(encoding='utf-8')
        self.assertNotIn('[link](', markdown)
        self.assertNotIn('<b>', markdown)
        self.assertIn('[Current render]('+self.image.name+')', markdown)
        self.assertIn('1 affected view · 1 pending decision', markdown)
        for key, metric in self.report['metrics'].items():
            self.assertIn(key+' '+metric['name'].replace('-', r'\-')+' · '+(metric['value'] or 'Unknown'), markdown)

    def test_missing_pdf_tools_do_not_publish_with_a_stale_pdf(self):
        folder = self.home / 'usability'
        (folder/'report.pdf').write_bytes(b'previous')
        with patch.object(usability_reports, 'pdf', side_effect=ImportError), self.assertRaises(ValueError):
            usability_reports.export(self.home, self.report)
        self.assertEqual((folder/'report.pdf').read_bytes(), b'previous')
        self.assertFalse((folder/'report.json').exists())

    def test_pdf_pagination_metric_parity_and_only_local_links(self):
        try:
            from pypdf import PdfReader
            import reportlab
        except ImportError:
            self.skipTest('PDF packages unavailable')
        usability_reports.export(self.home, self.report)
        reader = PdfReader(self.home/'usability/report.pdf')
        text = ' '.join(' '.join(page.extract_text() for page in reader.pages).split())
        self.assertTrue(self.report['pdf'])
        self.assertIn('Revision abc123', text)
        self.assertIn('2026-12-13 to 2026-12-13', text)
        self.assertIn('1 affected view · 1 pending decision', text)
        self.assertIn('K01 Review coverage · 1 / 1 task views', text)
        self.assertIn('K02 Detection · Unknown', text)
        self.assertIn('Current render', text)
        self.assertEqual([str(a.get_object()['/A']['/URI']) for page in reader.pages
                          for a in page.get('/Annots', [])], [self.image.name])

    def test_invalid_or_changed_image_rejected_before_writing(self):
        self.image.write_bytes(b'changed')
        with self.assertRaises(ValueError):
            usability_reports.export(self.home, self.report)
        self.report['findings'][0]['views'][0]['evidence'] = '../other.png'
        with self.assertRaises(ValueError):
            usability_reports.export(self.home, self.report)
        self.assertFalse((self.home/'usability/report.json').exists())

    def test_isolated_fixture_rejects_changed_and_misattributed_captures(self):
        from usability_fixture import build as project
        from usability_measure_browser import PINS
        try:
            from PIL import Image
        except ImportError:
            self.skipTest('Pillow unavailable')
        source = self.home / 'fixture'
        source.mkdir()
        manifest = [dict(id='D01', page='Desk', task='Identify page', role='Reader', state='Ready',
                         component='Heading', kind='title', viewport='320x710')]
        sample = BytesIO()
        Image.new('RGB', (320,710), 'white').save(sample, format='PNG')
        checksum = hashlib.sha256(sample.getvalue()).hexdigest()
        (source/'D01.png').write_bytes(sample.getvalue())
        (source/'D01-proposed.png').write_bytes(sample.getvalue())
        view = dict(**manifest[0], engineVersion='test', fixtureSha256=PINS['index.html'],
                    metrics={'titles':0}, evidence='D01.png', sha256=checksum, proposalMetrics={'titles':1},
                    proposed='D01-proposed.png', proposedSha256=checksum)
        (source/'views.json').write_text(json.dumps([view]))
        with self.assertRaises(ValueError):
            project(self.home, source, manifest)
        for index, change in enumerate([{'proposed':'D01.png'}, {'sha256':'0'*64}, {'style':'Match'}]):
            (source/'views.json').write_text(json.dumps([{**view, **change}]))
            output = self.home / str(index)
            output.mkdir()
            with self.assertRaises(ValueError):
                project(output, source, manifest)
            self.assertFalse((output/'dashboard.html').exists())
        raw = json.dumps([view]).encode()
        (source/'views.json').write_bytes(raw)
        output = self.home / 'tampered-review'
        output.mkdir()
        review = dict(measurements=hashlib.sha256(raw).hexdigest(), observations={'D01':True},
                      judgments={'D01':False}, evaluation={'confirmed':1})
        with self.assertRaisesRegex(ValueError, 'Mismatched review totals'):
            project(output, source, manifest, adjudication=review, cases=[('D01','title',True,False)])
        self.assertFalse((output/'dashboard.html').exists())


if __name__ == '__main__':
    unittest.main()
