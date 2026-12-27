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
BRIEF_WARNING = "Zero recorded findings means the audit has not collected findings; it is not a clean-site result."
RESULT_WARNING = "Implementation/fix verification: not performed by this audit."


def prepared():
    return {'schemaVersion':'page-audit/1.0','project':{'name':'Synthetic test application','url':'https://example.invalid'},'run':{'id':'test-run','title':'Prepared full-page audit fixture','createdAt':'2026-11-30T00:00:00Z','status':'prepared','kind':'run-brief'},'style':{'version':'example-v1','path':'../style-packs/example/README.md','status':'selected','rules':[{'id':'T-BODY','description':'Use the selected shared reading role.'}]},'scope':{'coverage':'all-discovered-pages','allowedOrigins':['https://example.invalid'],'roles':['standard'],'viewports':[{'width':390,'height':844}],'discoveryComplete':False,'discoverySources':[{'kind':'router','status':'not-inspected','detail':'Reconcile source and rendered destinations.'}]},'pages':[],'findings':[],'notes':['First review the application and define its style, then inspect every rendered text/control object.'],'nextSteps':['Execute the authorized read-only audit; do not repair application source.']}


@unittest.skipUnless(PDF_DEPS and shutil.which('node'),'Optional ReportLab/Pillow/pypdf and Node are required.')
class PageAuditPdfTest(unittest.TestCase):
    def test_read_only_differences_are_visible_even_without_proposed_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            data = self.decision_example(folder)
            data["findings"] = []
            data["pages"][0]["checks"][0]["findingIds"] = []
            data["visualAudit"] = dict(schema="visual-audit/1", editAuthorized=False, complete=False,
                coverage={k: dict(checked=1, known=1, total=None) for k in
                          ("pages","views","states","objects","relationships","measurements")},
                discovery=dict(known=False), limits=["Focused state missing."],
                findings=[dict(impact="Spacing differs.", recommendation="Review the gap.",
                               occurrences=[dict(id="measure-1", checkId="C1")])])
            result, out = self.run_pdf(folder, data)
            self.assertEqual(result.returncode, 0, result.stderr)
            text = " ".join(" ".join(p.extract_text() for p in PdfReader(out).pages).split())
            for label in ("1 difference", "VISUAL-AUDIT.html", "total unknown", "Focused state missing.",
                          "Spacing differs.", "Visual differences recorded"):
                self.assertIn(label, text)
            self.assertNotIn("no recorded findings", text)

    def assert_full_warning(self, warning, text):
        self.assertIn(warning, " ".join(text.split()))

    def test_warning_check_accepts_wrapping_and_rejects_missing_words(self):
        for warning in (BRIEF_WARNING, RESULT_WARNING):
            self.assert_full_warning(warning, warning.replace("not ", "not\n"))
            with self.assertRaises(AssertionError):
                self.assert_full_warning(warning, warning.replace("not ", ""))

    def run_pdf(self,folder,data,name='PAGE-AUDIT.pdf',page_size='a4'):
        record=folder/'page-audit.json';record.write_text(json.dumps(data),encoding='utf-8')
        out=folder/name
        result=subprocess.run([sys.executable,str(SCRIPT),str(record),'--out',str(out),'--page-size',page_size],capture_output=True,text=True,encoding='utf-8')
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
            self.assert_full_warning(BRIEF_WARNING, text)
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
            self.assert_full_warning(RESULT_WARNING, text)
            self.assertIn('14px',text);self.assertIn('16px',text)

    def decision_example(self, root):
        data = prepared()
        data["run"].update(status="in-progress", kind="audit-results", title="Find the project link")
        view = data["scope"]["viewports"][0]
        current = {"path": "current.png", "note": "Synthetic original."}
        reference = {"path": "reference.png", "note": "Synthetic reference."}
        for file, color in [(current, "#234"), (reference, "#654")]:
            Image.new("RGB", (390, 844), color).save(root / file["path"])
        check = dict(id="C1", role="standard", state="default", viewport=view, disposition="reviewed",
                     coverage={k: dict(status="partial", inspected=1, discovered=6, reason="First link only.")
                               for k in ("text", "controls", "scroll")}, evidence=[current], findingIds=["F-06"])
        data["pages"] = [dict(id="P1", name="Projects", route="/projects", pageType="list",
                              discoveryEvidence="Demo", expectedStates=["default"], roles=["standard"],
                              disposition="partially-reviewed", reason="5 links remain.", checks=[check])]
        data["style"]["rules"] = [dict(id="LINK-01", description="Show a persistent link cue.",
                                       expected={"font-size": "16px"})]
        context = dict(page="/projects", viewport=view, scroll=dict(x=0, y=0), role="standard",
                       state="default", fixture="Demo", engine="Fictional", origin="fictional-render")
        data["findings"] = [dict(
            id="F-06", pageIds=["P1"], checkIds=["C1"], ruleId="LINK-01", kind="link", priority="medium",
            classification="candidate", object="Botanical identity", selector=".link",
            current=dict(summary="Gray text.", provenance="supplied", styles={"font-size": "16px"}),
            expected=dict(summary="Green underlined link.", styles={"font-size": "16px"}),
            impact="The underline identifies a link.", scope="First project name only.",
            recommendation="Underline the project name.", evidence=[current, reference],
            comparison=dict(reference=reference["path"], current=current["path"], context=context,
                            differences="Keep the table sizes unchanged.",
                            focusBounds=dict(x=17, y=613, width=344, height=133)))]
        return data

    def test_first_page_shows_one_scoped_comparison_before_the_appendix(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = self.decision_example(root)
            result, out = self.run_pdf(root, data)
            self.assertEqual(result.returncode, 0, result.stderr)
            reader = PdfReader(out)
            first = " ".join(reader.pages[0].extract_text().split())
            for label in ("F-06", "LINK-01", "Botanical identity", "The underline identifies a link.",
                          "First project name only.", "Underline the project name.", "Reference design",
                          "Keep the table sizes unchanged.", "5 links remain.", "Open full comparison",
                          "Pending decision"):
                self.assertIn(label, first)
            self.assertLess(first.index("Current"), first.index("Reference design"))
            self.assertGreaterEqual(len(reader.pages[0].images), 2)
            links = [ref.get_object() for ref in reader.pages[0].annotations or []]
            targets = [a["/Dest"][0].idnum for a in links if "/Dest" in a]
            self.assertTrue(any(p.indirect_reference.idnum in targets and len(p.images) >= 2 for p in reader.pages[1:]))
            self.assertTrue(any(len(p.images) >= 2 for p in reader.pages[1:]))
            summary = json.loads(result.stdout)
            self.assertIn(summary["nextAction"], first)
            for line in summary["progressLines"]:
                self.assertIn(line, first)
            full = " ".join(" ".join(p.extract_text().split()) for p in reader.pages)
            self.assertIn("F-06 · Full comparison", full)
            self.assertIn("Partial coverage", full)
            self.assertNotIn('{"font-size"', full)

    def test_first_page_does_not_invent_a_missing_comparison(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = self.decision_example(root)
            finding = data["findings"][0]
            finding["comparison"] = {"gap": "Reference image unavailable."}
            finding["evidence"] = finding["evidence"][:1]
            finding["object"] = "Long label " * 75
            result, out = self.run_pdf(root, data)
            self.assertEqual(result.returncode, 0, result.stderr)
            reader = PdfReader(out)
            first = " ".join(reader.pages[0].extract_text().split())
            self.assertIn("Reference image unavailable.", first)
            self.assertIn("Scope", first)
            self.assertNotIn("Reference design", first)
            self.assertNotIn("Approved reference", first)
            self.assertIn("Long label " * 74, " ".join(" ".join(p.extract_text().split()) for p in reader.pages))

    def test_first_page_respects_guided_decision_terms_and_scope(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = self.decision_example(root)
            data["findings"].append({**data["findings"][0], "id": "F-07", "priority": "high"})
            data["pages"][0]["checks"][0]["findingIds"].append("F-07")
            choice = dict(id="D-4", terms="Use green links for both names.", members=["F-06", "F-07"],
                          choice="pending", scope="Mobile only", dependsOn=[])
            data["decisionHistory"] = dict(schemaVersion="guided-decisions/2", phase=2,
                                           items=[choice], history=[])
            result, out = self.run_pdf(root, data)
            self.assertEqual(result.returncode, 0, result.stderr)
            first = " ".join(PdfReader(out).pages[0].extract_text().split())
            for label in ("D-4", "F-06", "F-07", choice["terms"], choice["scope"]):
                self.assertIn(label, first)
            self.assertEqual(json.loads(result.stdout)["openDecisions"], 1)
            self.assertNotIn(data["findings"][0]["scope"], first)
            self.assertNotIn(data["findings"][0]["recommendation"], first)
            choice["choice"] = "adjust"
            result, out = self.run_pdf(root, data, name="revision.pdf")
            self.assertEqual(result.returncode, 0, result.stderr)
            first = " ".join(PdfReader(out).pages[0].extract_text().split())
            self.assertIn(json.loads(result.stdout)["nextAction"], first)
            self.assertNotIn("Which option", first)
            reference = data["findings"][1]["comparison"]
            data["findings"][1]["comparison"] = {"gap": "Second reference is missing."}
            result, out = self.run_pdf(root, data, name="gap.pdf")
            self.assertEqual(result.returncode, 0, result.stderr)
            first = " ".join(PdfReader(out).pages[0].extract_text().split())
            self.assertIn("Second reference is missing.", first)
            self.assertIn("F-07", first)
            self.assertIn("D-4", first)
            self.assertNotIn("Which option", first)
            data["findings"][1]["comparison"] = reference
            choice["choice"] = "deferred"
            for finding in data["findings"]:
                finding.update(recommendationStatus="deferred", recommendationDecision=dict(
                    by="Owner", at=data["run"]["createdAt"], scope="Phones below 400 px"))
            result, out = self.run_pdf(root, data, name="deferred.pdf")
            self.assertEqual(result.returncode, 0, result.stderr)
            reader = PdfReader(out)
            self.assertEqual(json.loads(result.stdout)["openDecisions"], 0)
            self.assertNotIn("Pending decision", reader.pages[0].extract_text())
            self.assertIn("Phones below 400 px", " ".join(p.extract_text() for p in reader.pages[1:]))

    def test_long_inputs_keep_the_decision_on_letter_paper_and_details_in_the_appendix(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = self.decision_example(root)
            finding = data["findings"][0]
            long_label = " Long label" * 75
            data["run"]["title"] += long_label
            for field in ("object", "scope", "impact", "recommendation"):
                finding[field] += long_label + " end of " + field
            finding["expected"]["summary"] += long_label
            result, out = self.run_pdf(root, data, page_size="letter")
            self.assertEqual(result.returncode, 0, result.stderr)
            reader = PdfReader(out)
            first = " ".join(reader.pages[0].extract_text().split())
            self.assertIn(json.loads(result.stdout)["nextAction"], first)
            self.assertIn("Open full comparison", first)
            appendix = " ".join(" ".join(p.extract_text().split()) for p in reader.pages[1:])
            for field in ("object", "scope", "impact", "recommendation"):
                self.assertIn("end of " + field, appendix)

    def test_refuse_a_focus_window_outside_the_capture(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = self.decision_example(root)
            data["findings"][0]["comparison"]["focusBounds"]["x"] = 390
            result, out = self.run_pdf(root, data)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(out.exists())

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
