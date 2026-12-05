from pathlib import Path
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

try:
    from PIL import Image
    from pypdf import PdfReader
    import reportlab
    PDF_DEPS=True
except ImportError:
    PDF_DEPS=False

SCRIPT=Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts/render-page-audit-pdf.py'


def prepared():
    return {'schemaVersion':'page-audit/1.0','project':{'name':'Synthetic test application','url':'https://example.invalid'},'run':{'id':'test-run','title':'Prepared full-page audit fixture','createdAt':'2026-11-30T00:00:00Z','status':'prepared','kind':'run-brief'},'style':{'version':'example-v1','path':'../style-packs/example/README.md','status':'selected','rules':[{'id':'T-BODY','description':'Use the selected shared reading role.'}]},'scope':{'coverage':'all-discovered-pages','allowedOrigins':['https://example.invalid'],'roles':['standard'],'viewports':[{'width':390,'height':844}],'discoveryComplete':False,'discoverySources':[{'kind':'router','status':'not-inspected','detail':'Reconcile source and rendered destinations.'}]},'pages':[],'findings':[],'notes':['First review the application and define its style, then inspect every rendered text/control object.'],'nextSteps':['Execute the authorized read-only audit; do not repair application source.']}


@unittest.skipUnless(PDF_DEPS and shutil.which('node'),'Optional ReportLab/Pillow/pypdf and Node are required.')
class PageAuditPdfTest(unittest.TestCase):
    def run_pdf(self,folder,data,name='PAGE-AUDIT.pdf'):
        record=folder/'page-audit.json';record.write_text(json.dumps(data),encoding='utf-8')
        out=folder/name
        result=subprocess.run([sys.executable,str(SCRIPT),str(record),'--out',str(out)],capture_output=True,text=True,encoding='utf-8')
        return result,out

    def test_prepared_brief_retains_notes_zero_review_and_truthful_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp);data=prepared();data['pages']=[{'id':'P-ONE','name':'Source-only family','route':'source-family:inventory-search','pageType':'detail','discoveryEvidence':'Synthetic source discovery.','expectedStates':['default'],'roles':['standard'],'disposition':'not-inspected','reason':'Runtime screen not resolved.','checks':[]}]
            data['notes'] += ['Process note '+str(n)+': inspect all objects and record unknown states.' for n in range(50)]
            result,out=self.run_pdf(folder,data);self.assertEqual(result.returncode,0,result.stderr)
            reader=PdfReader(out);text='\n'.join(p.extract_text() or '' for p in reader.pages)
            self.assertIn('RUN BRIEF - NOT EXECUTED',text);self.assertIn('Reviewed pages: 0',text)
            self.assertIn('Source-family seeds (not runtime inspections): 1',text)
            self.assertIn('Process note 49',text);self.assertIn('not a clean-site result',text)
            self.assertGreater(len(reader.pages),3)
            for p in reader.pages:self.assertAlmostEqual(float(p.mediabox.width),595.2756,places=2)

    def test_result_embeds_local_finding_image_and_keeps_approval_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp);(folder/'captures').mkdir();Image.new('RGB',(180,48),'#eef2f7').save(folder/'captures/test.png')
            data=prepared();data['run'].update(status='in-progress',kind='audit-results');data['scope']['discoverySources'][0]['status']='reviewed'
            data['pages']=[{'id':'P-ONE','name':'Test page','route':'screen:items','pageType':'detail','discoveryEvidence':'Synthetic fixture only.','expectedStates':['default'],'roles':['standard'],'disposition':'reviewed-findings','checks':[{'id':'C-ONE','role':'standard','state':'default','viewport':{'width':390,'height':844},'disposition':'reviewed','coverage':{k:{'status':'complete','inspected':1,'discovered':1} for k in ['text','controls','scroll']},'evidence':[{'path':'captures/test.png','note':'Synthetic test evidence; not real site coverage.'}],'findingIds':['F-ONE']}]}]
            data['findings']=[{'id':'F-ONE','pageIds':['P-ONE'],'checkIds':['C-ONE'],'ruleId':'T-BODY','kind':'typography','priority':'medium','classification':'candidate','object':'Synthetic label','selector':'.label','current':{'summary':'Supplied fixture label.','provenance':'supplied','styles':{'font-size':'14px'}},'expected':{'summary':'Use selected body role.','styles':{'font-size':'16px'}},'recommendation':'Review the source label before implementation.','evidence':[{'path':'captures/test.png','note':'Synthetic test evidence image.'}]}]
            result,out=self.run_pdf(folder,data);self.assertEqual(result.returncode,0,result.stderr)
            reader=PdfReader(out);text='\n'.join(p.extract_text() or '' for p in reader.pages)
            self.assertGreater(sum(len(p.images) for p in reader.pages),0)
            self.assertIn('Recommendation approval: pending',text);self.assertIn('not performed by this audit',text)
            self.assertIn('14px',text);self.assertIn('16px',text)

    def test_invalid_execution_kind_and_existing_pdf_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp);data=prepared();data['run']['status']='in-progress'
            result,out=self.run_pdf(folder,data);self.assertNotEqual(result.returncode,0);self.assertFalse(out.exists())
            out.write_bytes(b'preserve existing')
            result,out=self.run_pdf(folder,prepared());self.assertNotEqual(result.returncode,0);self.assertEqual(out.read_bytes(),b'preserve existing')

    def test_paired_captures_use_one_css_scale_and_check_the_printed_viewport(self):
        sys.path.insert(0, str(SCRIPT.parent))
        self.addCleanup(sys.path.remove, str(SCRIPT.parent))
        spec = importlib.util.spec_from_file_location("audit_render_pair_test", SCRIPT)
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            Image.new("RGB", (100, 160), "#426").save(root / "before.png")
            Image.new("RGB", (200, 320), "#538").save(root / "after.png")
            viewport = {"width": 100, "height": 160}
            check = dict(id="c1", viewport=viewport, role="reader", state="empty", disposition="reviewed",
                         evidence=[{"path":"after.png"}])
            audit = {"pages": [{"route": "/fiction", "checks": [check]}]}
            pair = dict(reference="before.png", current="after.png",
                        context=dict(page="/fiction", viewport=viewport, role="reader", state="empty"))
            finding = {"checkIds":["c1"]}
            images = renderer.paired_figures(audit, finding, pair, root, 300, 480)
            self.assertEqual([(im.drawWidth, im.drawHeight) for im in images], [(300, 480)] * 2)
            pair["context"]["viewport"] = {"width": 200, "height": 320}
            with self.assertRaisesRegex(ValueError, "Comparison caption"):
                renderer.paired_figures(audit, finding, pair, root, 300, 480)
            context = pair["context"]
            context.update(viewport=viewport, imageCssBounds={"x":0, "y":0, **viewport}, engine="Fictional engine")
            measurement = {"context":dict(context), "imageSha256":renderer.file_hash(root / "after.png"), "rasterScale":2}
            check["evidence"][0]["capture"] = measurement
            renderer.paired_figures(audit, finding, pair, root, 300, 480)
            measurement["context"]["engine"] = "Another engine"
            with self.assertRaisesRegex(ValueError, "current capture measurement"):
                renderer.paired_figures(audit, finding, pair, root, 300, 480)


if __name__=='__main__':unittest.main()
