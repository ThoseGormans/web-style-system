"""Optional PDF checks: run explicitly with Python, not node --test."""
import contextlib
import importlib.util
import io
import json
import sys
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/web-style-system/scripts/render-catalog-pdf.py'
HAS_DEPS = all(importlib.util.find_spec(name) for name in ['reportlab', 'PIL'])
if HAS_DEPS:
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location('catalog_pdf', SCRIPT)
    pdf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pdf)
    from PIL import Image
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None
try:
    import pdfplumber
except ImportError:
    pdfplumber = None


def fixture():
    return {'project': {'name': 'Example Site'}, 'acceptance': {'status': 'pending'}, 'catalog': {
        'version': '1.0', 'scopeNote': 'Synthetic test observations, not a live audit.', 'completeness': 'partial',
        'coverage': [{'id': 'buttons', 'label': 'Button roles', 'status': 'observed', 'objectIds': ['primary']}, {'id': 'charts', 'label': 'Chart types', 'status': 'not-inspected', 'objectIds': [], 'reason': 'No chart state inspected.'}],
        'objects': [{'id': 'primary', 'name': 'Primary action', 'category': 'buttons', 'semanticRole': 'primary-action',
            'usage': {'useWhen': 'Confirm an operation.', 'avoidWhen': 'Do not confuse secondary with disabled.'},
            'standard': {'status': 'Proposed', 'styles': {'font-size': '16px', 'font-family': 'system-ui, -apple-system, "Segoe UI", sans-serif'}, 'useWhen': 'Confirm the existing operation.', 'avoidWhen': 'Do not change workflow.', 'stateStyles': {'focus': {'outline-width': '2px'}}},
            'consistency': {'disposition': 'normalize', 'rationale': 'One size per semantic role.'},
            'variants': [
                {'id': 'v1', 'label': 'Baseline example', 'pageIds': ['example'], 'selector': 'button.primary', 'state': 'resting', 'visibility': 'foreground-verified', 'styles': {'font-size': '14px', 'font-family': 'system-ui, -apple-system, "Segoe UI", sans-serif', 'color': '#ffffff'}, 'evidence': [{'pageId': 'example', 'note': 'Synthetic baseline evidence.'}]},
                {'id': 'v2', 'label': 'Larger example', 'pageIds': ['other'], 'selector': 'button.confirm', 'state': 'resting', 'visibility': 'sampled-unverified', 'styles': {'font-size': '18px', 'color': '#ffffff', 'padding': '8px'}, 'evidence': [{'note': 'Synthetic second evidence.'}]},
            ]}],
        'findings': [{'id': 'F1', 'objectId': 'primary', 'property': 'font-size', 'variantIds': ['v1', 'v2'], 'expected': 'Use role standard.', 'classification': 'difference', 'recommendation': 'Review the size difference.'}],
    }}


@unittest.skipUnless(HAS_DEPS, 'Optional reportlab and Pillow dependencies are not installed.')
class CatalogPDFTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='catalog-pdf-test-')
        self.root = Path(self.tmp.name)
        self.inventory = self.root / 'inventory.json'
        self.output = self.root / 'catalog.pdf'
        self.inventory.write_text(json.dumps(fixture()), encoding='utf-8')

    def tearDown(self):
        self.tmp.cleanup()

    def generate(self, extra=None):
        with contextlib.redirect_stdout(io.StringIO()):
            pdf.main([str(self.inventory), '--out', str(self.output), *(extra or [])])

    def test_complete_catalog_values_delta_and_unknown_coverage_are_searchable(self):
        self.generate()
        self.assertTrue(self.output.read_bytes().startswith(b'%PDF'))
        if PdfReader is None:
            return
        reader = PdfReader(self.output)
        text = '\n'.join(page.extract_text() for page in reader.pages)
        for expected in ['Full object index', 'Chart types', 'not-inspected', 'Primary action', '18px', '14px', 'Not recorded here; do not inherit', 'font-family', 'recorded-equal properties', 'inventory.json', 'Current: 14px', 'Current: 18px', 'example [foreground-verified]', 'other [sampled-unverified]', 'Expected standard: Use role standard.', 'Finding: F1']:
            self.assertIn(expected, ' '.join(text.split()))
        # Every style value and variant remains represented, even though technical prose is external.
        compact = ''.join(text.split())
        for variant in fixture()['catalog']['objects'][0]['variants']:
            self.assertIn(variant['id'], text)
            for value in variant['styles'].values(): self.assertIn(''.join(str(value).split()), compact)
        fonts = []
        for page in reader.pages:
            self.assertEqual(tuple(float(n) for n in page.mediabox), (0, 0, 390, 920))
            for font in page['/Resources']['/Font'].get_object().values():
                fonts.append(font.get_object())
        self.assertTrue(any('/FontDescriptor' in f and '/FontFile2' in f['/FontDescriptor'].get_object() for f in fonts))

    def test_human_guide_has_inventory_pointers_and_technical_mode_restores_evidence(self):
        data = fixture()
        selector = 'main > section:nth-of-type(23) > form:nth-of-type(1) > button:nth-of-type(2)'
        data['catalog']['objects'][0]['variants'][0]['selector'] = selector
        self.inventory.write_text(json.dumps(data), encoding='utf-8')
        self.generate()
        if PdfReader is None: return
        human = '\n'.join(p.extract_text() for p in PdfReader(self.output).pages)
        self.assertIn('inventory.json', human)
        self.assertNotIn('nth-of-type', human)
        self.assertNotIn('Synthetic second evidence.', human)
        self.output = self.root / 'technical.pdf'
        self.generate(['--technical'])
        technical = '\n'.join(p.extract_text() for p in PdfReader(self.output).pages)
        self.assertIn(''.join(selector.split()), ''.join(technical.split()))
        self.assertIn('Synthetic second evidence.', technical)

    def test_refuses_overwrite_and_does_not_modify_existing_output(self):
        self.output.write_bytes(b'existing file')
        with self.assertRaisesRegex(ValueError, 'already exists'):
            self.generate()
        self.assertEqual(self.output.read_bytes(), b'existing file')

    def test_rejects_credential_fields_and_token_patterns_before_writing(self):
        for mutate in [lambda p: p['project'].update({'password': 'synthetic-test-value'}), lambda p: p['project'].update({'name': 'Bearer abcdefghijklmnop'})]:
            data = fixture(); mutate(data)
            self.inventory.write_text(json.dumps(data), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'forbidden'):
                self.generate()
            self.assertFalse(self.output.exists())

    def test_relative_images_stay_contained_and_visual_manifest_stays_beside_inventory(self):
        Image.new('RGB', (390, 844), '#f4f1e8').save(self.root / 'safe.png')
        self.assertEqual(pdf.evidence_path(self.root, 'safe.png'), (self.root / 'safe.png').resolve())
        for path in ['../outside.png', 'https://example.invalid/image.png', 'C:/private.png', 'missing.png']:
            with self.assertRaises(ValueError): pdf.evidence_path(self.root, path)
        other = self.root / 'nested'; other.mkdir(); manifest = other / 'visuals.json'; manifest.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'beside inventory'):
            self.generate(['--visuals', str(manifest)])
        self.assertFalse(self.output.exists())

    def test_current_and_proposed_image_pages_are_consecutive(self):
        Image.new('RGB', (390, 844), '#f4f1e8').save(self.root / 'safe.png')
        visuals = {'examples': [{'title': 'Button role comparison', 'caption': 'Synthetic examples.', 'objectIds': ['primary'], 'current': {'path': 'safe.png', 'label': 'Current example label'}, 'proposed': {'path': 'safe.png', 'label': 'Proposed example label'}}]}
        file = self.root / 'visuals.json'; file.write_text(json.dumps(visuals), encoding='utf-8')
        self.generate(['--visuals', str(file)])
        if PdfReader is None: return
        reader = PdfReader(self.output)
        current = next(i for i, p in enumerate(reader.pages) if 'Current example label' in p.extract_text())
        proposed = next(i for i, p in enumerate(reader.pages) if 'Proposed example label' in p.extract_text())
        self.assertEqual(proposed, current + 1)
        self.assertEqual(len(reader.pages[current].images), 1)
        self.assertEqual(len(reader.pages[proposed].images), 1)

    @unittest.skipUnless(pdfplumber, 'pdfplumber is optional for PDF geometry inspection.')
    def test_pathological_long_selector_and_style_rows_wrap_inside_pages(self):
        data = fixture()
        data['catalog']['objects'][0]['standard']['styles']['font-family'] = 'LongFont' * 450
        data['catalog']['objects'][0]['variants'][0]['selector'] = 'section>' * 300
        self.inventory.write_text(json.dumps(data), encoding='utf-8')
        self.generate()
        with pdfplumber.open(self.output) as document:
            self.assertGreater(len(document.pages), 5)
            for page in document.pages:
                for char in page.chars:
                    self.assertGreaterEqual(char['x0'], -0.5)
                    self.assertLessEqual(char['x1'], page.width + 0.5)
                    self.assertGreaterEqual(char['top'], -0.5)
                    self.assertLessEqual(char['bottom'], page.height + 0.5)


if __name__ == '__main__':
    unittest.main()
