"""The human-readable projection cannot change decisions or turn missing evidence into a pass."""
from copy import deepcopy
from html.parser import HTMLParser
import subprocess
import sys
import unittest

from worksheet_evidence_test import SCRIPTS
import v114_audit_test


class Structure(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self,tag,attrs):
        self.tags.append(tag)


class PrivateView(unittest.TestCase):
    def test_frozen_view_is_sorted_and_preserves_original_state(self):
        fixture = v114_audit_test.WorksheetAudit()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        path = fixture.checkpoint
        before = {p:p.read_bytes() for p in fixture.root.rglob('*') if p.is_file()}
        r = subprocess.run([sys.executable,'-B',SCRIPTS/'guided.py','objects',path,'--html'],capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr)
        html = r.stdout.decode('utf-8')
        self.assertIn('save-copy',html)
        self.assertIn('16px',html)
        self.assertIn('exhibit',html)
        self.assertIn('No recheck yet',html)
        self.assertNotIn('verified',html.lower())
        self.assertEqual(before, {p:p.read_bytes() for p in fixture.root.rglob('*') if p.is_file()})

    def test_kept_exception_open_approved_missing_and_new_objects(self):
        import object_view
        row = dict(pageId='orders',objectId='save-copy',styleId='primary',baseline={'font-size':'12px'},
                   target={'font-size':'16px'},decision='approved',conditionId='mobile',id='x',
                   state='ready',sourceEvidence={'path':'styles.css'},viewport={'width':375,'height':812},
                   propertySources={'font-size':dict(startLine=18,endLine=19,localOverride=True)})
        kept = dict(row,id='y',decision='keep-current',objectId='keep',target={'font-size':'12px'})
        special = dict(kept,id='z',decision='exception',objectId='<img onerror="x">')
        missing = dict(row,id='m',objectId='gone')
        sheet = dict(version='demo', finalApproval=True,reviewPhase=2,rows=[row,kept,special,missing],
                     conditions=[dict(id='mobile',pageId='orders',state='ready')], gaps=['<script>'],
                     results=[dict(id='x',status='style changed',differences={'font-size':dict(actual='14px',expected='16px')}),
                              dict(id='y',status='verified',differences={}),dict(id='z',status='verified',differences={}),
                              dict(id='new',conditionId='mobile',objectId='new-item',styleId=None,status='new',differences={})],
                     review=dict(total=5,verified=2,open=3,scopeKnown=False))
        before=deepcopy(sheet)
        html=object_view.render(sheet)
        parser=Structure()
        parser.feed(html)
        self.assertEqual(sheet,before)
        for item in ('Keep current','Exception','Approved','12px','16px','14px','375','styles.css','18','19',
                     'Local override','Show only open','Partial coverage','new-item','gone','2 of 5','3 open'):
            self.assertIn(item,html)
        self.assertTrue(set(parser.tags).isdisjoint({'img','script','iframe','a','form'}))
        self.assertNotIn('<script>',html)
        self.assertEqual(parser.tags.count('tbody'),1)
        self.assertNotIn('nth-of-type',html)
