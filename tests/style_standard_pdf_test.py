"""Optional dependency tests: python tests/style_standard_pdf_test.py."""
from pathlib import Path
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from directory_link import directory_link

sys.dont_write_bytecode = True
try:
    from PIL import Image
    from pypdf import PdfReader
    import reportlab
except ImportError:
    Image = PdfReader = reportlab = None
try:
    import pdfplumber
except ImportError:
    pdfplumber = None

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/web-style-system/scripts/render-style-standard-pdf.py'


def fixture():
    return {
        'schemaVersion': 'style-standard-1.0',
        'project': {'name': 'Workshop Demo', 'url': 'https://example.test/'},
        'id': 'workshop-style', 'version': '0.1.0', 'status': 'Proposed', 'createdAt': '2026-11-30T15:00:00Z',
        'stylesheet': 'styles/workshop.css', 'scope': {'stage': 'define', 'note': 'Synthetic Part 1 fixture; no application audit or implementation.'},
        'basis': [{'title': 'Supplied synthetic measurements', 'source': 'fixture.json', 'note': 'Proposed rules; no approval inferred.'}],
        'tokens': [{'name': '--brand-primary', 'value': '#2457b5', 'role': 'Primary action', 'status': 'Proposed'}, {'name': '--font-ui', 'value': 'Arial, sans-serif', 'role': 'Reading family', 'status': 'Proposed'}],
        'typography': [{'id': 'body', 'name': 'Body copy', 'selector': '.body', 'fontFamily': 'Arial, sans-serif', 'fontSize': '16px', 'lineHeight': '24px', 'fontWeight': '400', 'useWhen': 'Reading text.'}],
        'rules': [
            {'id': 'ACTION-PRIMARY', 'name': 'Primary action', 'family': 'Actions', 'status': 'Proposed', 'selectors': ['.button-primary'], 'useWhen': 'Main existing commit action.', 'avoidWhen': 'Do not use for selection or Cancel.', 'styles': {'background-color': 'var(--brand-primary)', 'color': '#ffffff', 'font-size': '16px', 'line-height': '20px'}, 'states': {'focus': {'outline': '2px solid #102030', 'outline-offset': '2px'}, 'disabled': {'background-color': '#e9edf1', 'color': '#697386'}}, 'basis': 'Synthetic selected rule.'},
            {'id': 'ACTION-SECONDARY', 'name': 'Secondary action', 'family': 'Actions', 'status': 'Proposed', 'selectors': ['.button-secondary'], 'useWhen': 'Cancel is enabled and does not commit the form.', 'avoidWhen': 'Do not style Cancel as disabled.', 'styles': {'background-color': '#ffffff', 'color': '#2457b5', 'border': '1px solid #2457b5'}},
            {'id': 'CHART-LINE', 'name': 'Line chart', 'family': 'Charts', 'status': 'Not-defined', 'selectors': [], 'useWhen': 'Only after this existing role is inspected.', 'avoidWhen': 'Do not introduce a new chart for this specimen.', 'styles': {}}
        ],
        'exceptions': [{'id': 'EX-COMPACT', 'title': 'Compact view', 'detail': 'Specific geometry needs owner review.', 'status': 'Proposed'}],
        'recipes': [{'id': 'edit', 'title': 'Edit example', 'path': 'examples/edit.html', 'ruleIds': ['ACTION-PRIMARY', 'ACTION-SECONDARY'], 'notes': ['Imports the same shared stylesheet; controls are inert.']}],
        'visuals': {'examples': [], 'referencePairs': []}
    }


@unittest.skipUnless(Image and PdfReader and reportlab, 'Optional reportlab/Pillow/pypdf dependencies are required.')
class StandardPDFTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='wss-style-pdf-')
        self.root = Path(self.temp.name)
        (self.root/'styles').mkdir()
        (self.root/'styles/workshop.css').write_text(':root{--brand-primary:#2457b5}.button-primary{background:var(--brand-primary)}', encoding='utf-8')
        (self.root/'examples').mkdir()
        (self.root/'examples/edit.html').write_text('<link rel="stylesheet" href="../styles/workshop.css"><button type="button">Save</button>', encoding='utf-8')
        self.data = fixture()
        self.input = self.root/'STYLE-STANDARD.json'
        self.output = self.root/'STYLE-STANDARD.pdf'

    def tearDown(self):
        self.temp.cleanup()

    def generate(self, data=None, success=True):
        self.input.write_text(json.dumps(data or self.data), encoding='utf-8')
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.input), '--out', str(self.output)], capture_output=True, text=True)
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
        return result

    def test_complete_positive_rules_states_tokens_recipes_and_links(self):
        self.generate()
        book = PdfReader(self.output)
        text = '\n'.join(p.extract_text() or '' for p in book.pages)
        for needle in ['Workshop Demo', '0.1.0', 'Proposed', 'ACTION-PRIMARY', 'ACTION-SECONDARY', 'CHART-LINE', 'Not-defined', 'var(--brand-primary)', '#2457b5', '#e9edf1', '#102030', 'Arial, sans-serif', '16px', '24px', 'EX-COMPACT', 'examples/edit.html', 'styles/workshop.css']:
            self.assertIn(needle, text)
        self.assertNotIn('Affected page inventory', text)
        self.assertTrue(all(tuple(round(float(x)) for x in p.mediabox) == (0, 0, 390, 920) for p in book.pages))
        links = [a.get_object() for p in book.pages for a in p.get('/Annots', []) if a.get_object().get('/Subtype') == '/Link']
        self.assertEqual(len(links), len(self.data['rules']))
        embedded = 0
        for page in book.pages:
            for font in page['/Resources'].get('/Font', {}).get_object().values():
                descriptor = font.get_object().get('/FontDescriptor')
                if descriptor and '/FontFile2' in descriptor.get_object():
                    embedded += 1
        self.assertGreater(embedded, 0)

    def test_current_proposed_images_are_embedded_on_consecutive_matching_pages(self):
        for name in ['current.png', 'proposed.png', 'example.png']:
            Image.new('RGB', (390, 844), '#ffffff').save(self.root/name)
        self.data['visuals'] = {'examples': [{'title': 'Local specimen', 'path': 'example.png', 'notes': 'Synthetic example only.'}], 'referencePairs': [{'title': 'Matching pair', 'current': {'path': 'current.png', 'label': 'Current reference label'}, 'proposed': {'path': 'proposed.png', 'label': 'Proposed label'}, 'notes': ['Different values are intentional.']}]}
        self.generate()
        book = PdfReader(self.output)
        current = next(i for i, p in enumerate(book.pages) if 'Current reference label' in p.extract_text())
        proposed = next(i for i, p in enumerate(book.pages) if 'Proposed label' in p.extract_text())
        self.assertEqual(proposed, current + 1)
        self.assertEqual(len(book.pages[current].images), 1)
        self.assertEqual(len(book.pages[proposed].images), 1)
        self.assertEqual(sum(len(p.images) for p in book.pages), 3)
        if pdfplumber:
            with pdfplumber.open(self.output) as pages:
                for key in ['x0', 'top', 'width', 'height']:
                    self.assertAlmostEqual(pages.pages[current].images[0][key], pages.pages[proposed].images[0][key], places=2)

    def test_no_overwrite_preserves_existing_pdf(self):
        self.generate()
        before = self.output.read_bytes()
        self.generate(success=False)
        self.assertEqual(self.output.read_bytes(), before)

    def test_guards_credentials_traversal_missing_css_and_unknown_rule_reference(self):
        cases = []
        bad = copy.deepcopy(self.data); bad['password'] = 'synthetic-secret'; cases.append(bad)
        bad = copy.deepcopy(self.data); bad['scope']['note'] = 'Bearer abcdefghijklmnop'; cases.append(bad)
        bad = copy.deepcopy(self.data); bad['stylesheet'] = '../outside.css'; cases.append(bad)
        bad = copy.deepcopy(self.data); bad['stylesheet'] = 'styles/missing.css'; cases.append(bad)
        bad = copy.deepcopy(self.data); bad['recipes'][0]['ruleIds'] = ['UNKNOWN']; cases.append(bad)
        bad = copy.deepcopy(self.data); bad['visuals']['examples'] = [{'title': 'Unsafe', 'path': 'https://example.test/image.png'}]; cases.append(bad)
        for data in cases:
            with self.subTest(data=data):
                self.generate(data, success=False)
                self.assertFalse(self.output.exists())

    def test_directory_link_image_escape_is_rejected(self):
        link = self.root/'images'
        with tempfile.TemporaryDirectory() as outside, directory_link(link, Path(outside)):
            Image.new('RGB', (10, 10), 'white').save(Path(outside)/'example.png')
            self.assertTrue((link/'example.png').samefile(Path(outside)/'example.png'))
            self.data['visuals']['examples'] = [{'title': 'Escape', 'path': 'images/example.png'}]
            result = self.generate(success=False)
            self.assertIn('contained local artifact', result.stderr)
            self.assertFalse(self.output.exists())

    def test_symlink_image_escape_is_rejected_if_supported(self):
        outside = self.root.parent/(self.root.name+'-outside.png')
        Image.new('RGB', (10, 10), 'white').save(outside)
        self.addCleanup(lambda: outside.unlink(missing_ok=True))
        try:
            (self.root/'escape.png').symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest('File symlinks unavailable in this environment.')
        self.data['visuals']['examples'] = [{'title': 'Escape', 'path': 'escape.png'}]
        self.generate(success=False)

    @unittest.skipUnless(pdfplumber, 'pdfplumber is optional for layout geometry tests.')
    def test_long_style_and_selector_values_wrap_without_page_overflow(self):
        self.data['rules'][0]['selectors'] = ['.long-selector' * 300]
        self.data['rules'][0]['styles']['font-family'] = 'LongFont' * 300
        self.generate()
        with pdfplumber.open(self.output) as book:
            for page in book.pages:
                for char in page.chars:
                    self.assertGreaterEqual(char['x0'], -.5)
                    self.assertLessEqual(char['x1'], page.width+.5)
                    self.assertGreaterEqual(char['top'], -.5)
                    self.assertLessEqual(char['bottom'], page.height+.5)


if __name__ == '__main__':
    unittest.main()
