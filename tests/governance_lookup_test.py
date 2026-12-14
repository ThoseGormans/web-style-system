"""End-to-end local checks using synthetic measurements, no native credit."""
from unittest.mock import patch
import json
import runpy
import subprocess
import sys

from verify_cli_test import Command, SCRIPTS, vs
from verify_capture_test import image, mock_capture
import verify
import verify_governance as governance


class Lookup(Command):
    def test_lookup_preserves_help_and_rejects_unexpected_arguments(self):
        for arg,code in [('--help',0),('--run',2)]:
            with self.subTest(arg=arg):
                p=subprocess.run([sys.executable,'-B',SCRIPTS/'local-result.py',arg],
                                 cwd=self.root,capture_output=True,text=True)
                self.assertEqual(p.returncode,code)
                self.assertIn('usage:',p.stderr if code else p.stdout)
                if code:
                    self.assertFalse(p.stdout)

    def test_timing_medians_match_standard_library(self):
        from statistics import median
        for samples in ([0], [3,1], [1.5,2,0,2], [5,2,3,2,1], [2**53-1,2**53-2]):
            with self.subTest(samples=samples):
                self.assertEqual(governance.median(samples),median(samples))

    def test_partial_startup_joins_started_workers(self):
        from threading import Thread
        from verify_metrics import read_history
        started=[]
        class LimitedThread(Thread):
            def start(self):
                if started:
                    raise RuntimeError('no more threads')
                super().start()
                started.append(self)
            def join(self):
                super().join()
                started.remove(self)
        with patch('threading.Thread',LimitedThread), self.assertRaisesRegex(RuntimeError,'no more threads'):
            list(read_history(str,list(range(12)),True))
        self.assertEqual(started,[])

    def test_history_keeps_order_and_propagates_worker_failure(self):
        from verify_metrics import read_history
        edits=list(range(35))
        self.assertEqual(list(read_history(str,edits,True)),list(map(str,edits)))
        def read(i):
            if i==7:
                raise RuntimeError('reader failed')
            return i
        with self.assertRaisesRegex(RuntimeError,'reader failed'):
            next(read_history(read,edits,True))

    def test_small_parallel_history_withholds_rows_until_every_reader_succeeds(self):
        from verify_metrics import read_history

        def read(i):
            if i == 3:
                raise OSError('last receipt unavailable')
            return str(i)

        for size in range(4, 8):
            with self.subTest(size=size):
                edits = list(range(size))
                self.assertEqual(list(read_history(str, edits, True)), list(map(str, edits)))
                with self.assertRaisesRegex(OSError, 'last receipt unavailable'):
                    next(read_history(read, edits, True))

    def test_large_history_reads_each_item_once_and_withholds_on_failure(self):
        from collections import Counter
        from verify_metrics import read_history
        for size in (11, 12, 25, 32):
            with self.subTest(size=size):
                seen=[]
                edits=list(range(size))
                self.assertEqual(list(read_history(lambda i: seen.append(i) or i, edits, True)), edits)
                self.assertEqual(Counter(seen), Counter(edits))

                def broken(i):
                    if i == size - 1:
                        raise OSError("last receipt unavailable")
                    return i

                with self.assertRaisesRegex(OSError, "last receipt unavailable"):
                    next(read_history(broken, edits, True))

    def test_late_failure_withholds_entire_next_history_batch(self):
        from verify_metrics import read_history
        def read(i):
            if i==42:
                raise OSError('unreadable history')
            return i
        rows=read_history(read,list(range(45)),True)
        self.assertEqual([next(rows) for _ in range(32)],list(range(32)))
        with self.assertRaisesRegex(OSError,'unreadable history'):
            next(rows)

    def test_lookup_rejects_redirected_history_even_with_identical_bytes(self):
        from directory_link import directory_link
        first=vs.load(self.home/'state.json')['last']
        self.review()
        original=self.home/'runs'/first['runId']
        moved=self.home/'relocated'
        original.rename(moved)
        try:
            with directory_link(original,moved):
                self.assertIsNone(verify.receipt(self.home,first))
                self.assertEqual(self.lookup(self.root,self.home)['governance']['status'],'Unknown')
        finally:
            moved.rename(original)
        self.assertEqual(self.lookup(self.root,self.home)['governance']['metrics']['reviewCount'],2)

    def test_unresolved_artifact_never_counts_as_evidence(self):
        from pathlib import Path
        entry=vs.load(self.home/'state.json')['last']
        pdf=self.home/'runs'/entry['runId']/'PAGE-VERIFICATION.pdf'
        original=Path.resolve
        def denied(path,strict=False):
            if path==pdf:
                # Non-strict realpath may return the input after an OS error.
                if strict:
                    raise PermissionError('Unable to resolve evidence')
                return path
            return original(path,strict=strict)
        with patch.object(Path,'resolve',denied):
            self.assertIsNone(verify.receipt(self.home,entry))

    def test_lookup_does_not_load_the_browser_transport(self):
        probe = """
import runpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).parent))
def offline(event, args):
    if event == 'import' and args[0] in {'http.client','verify_visual','statistics','argparse','shutil'}:
        raise RuntimeError('unexpected lookup import: '+args[0])
sys.addaudithook(offline)
runpy.run_path(sys.argv.pop(),run_name='__main__')
"""
        p=subprocess.run([sys.executable,'-B','-c',probe,SCRIPTS/'local-result.py'],
                         cwd=self.root,capture_output=True,text=True)
        self.assertEqual(p.returncode,1)
        self.assertFalse(p.stderr,p.stderr)
        self.assertEqual(json.loads(p.stdout)['counts']['Adjust'],3)

    def test_history_rechecks_bytes_when_identity_length_and_mtime_match(self):
        import os
        first=vs.load(self.home/'state.json')['last']
        self.review()
        old=self.home/'runs'/first['runId']/'PAGE-VERIFICATION.pdf'
        original=old.read_bytes()
        prior=self.lookup(self.root,self.home)
        self.assertEqual(prior['governance']['status'],'Current')
        self.assertEqual(prior['governance']['metrics']['reviewCount'],2)
        stamp=old.stat()

        def replace_byte(value):
            with old.open('r+b') as stream:
                stream.write(bytes([value]))
            os.utime(old,ns=(stamp.st_atime_ns,stamp.st_mtime_ns))
            now=old.stat()
            self.assertEqual((now.st_ino,now.st_size,now.st_mtime_ns),
                             (stamp.st_ino,stamp.st_size,stamp.st_mtime_ns))

        replace_byte(original[0]^1)
        self.assertEqual(self.lookup(self.root,self.home)['governance']['status'],'Unknown')
        replace_byte(original[0])
        restored=self.lookup(self.root,self.home)
        self.assertEqual(restored['governance']['status'],'Current')
        self.assertEqual(restored['runId'],prior['runId'])

    def test_large_history_preserves_rows_and_detects_old_tampering(self):
        self.check_history(9)

    def test_longer_history_preserves_rows_and_detects_old_tampering(self):
        self.check_history(13)

    def check_history(self, count):
        import verify_metrics as metrics
        first=vs.load(self.home/'state.json')['last']
        for _ in range(count-1):
            self.review()
        saved=vs.load(self.home/'state.json')
        def compare():
            expected,actual=set(),set()
            report=metrics.records(self.home,self.plan,saved,expected)
            serial=set()
            with patch.object(metrics,'read_history',lambda read,edits,parallel: map(read,edits)):
                self.assertEqual(report,metrics.records(self.home,self.plan,saved,serial))
            self.assertEqual(expected,serial)
            lookup=metrics.records(self.home,self.plan,saved,actual,False,False)
            self.assertEqual(expected,actual)
            self.assertEqual(len(report),count)
            for row in report:
                row.pop('notes',None)
            self.assertEqual(report,lookup)
        compare()
        old=self.home/'runs'/first['runId']/'PAGE-VERIFICATION.pdf'
        old.write_bytes(b'changed')
        compare()
        self.assertEqual(self.lookup(self.root,self.home)['governance']['status'],'Unknown')

    def test_parallel_timings_preserve_binding_and_warnings(self):
        import verify_metrics as metrics
        for _ in range(8):
            self.review()
        saved=vs.load(self.home/'state.json')
        files=sorted((self.home/'timings').glob('*.json'))
        self.assertEqual(len(files),9)
        for i,path in enumerate(files):
            sample=vs.load(path)
            sample['generation']=i
            if i==2:
                sample['run']=vs.load(files[0])['run']
            vs.save(path,sample)
        files[7].write_bytes(b'broken')
        warnings=set()
        rows=metrics.records(self.home,self.plan,saved,warnings,False,False)
        expected={f.stem:i for i,f in enumerate(files) if i not in (2,7)}
        self.assertEqual({r['id']:r['generation'] for r in rows if 'generation' in r},expected)
        self.assertEqual(warnings,{'Invalid timing sample excluded.'})
        self.assertEqual(self.lookup(self.root,self.home)['governance']['status'],'Unknown')

    def test_receipt_parses_only_the_bytes_it_hashed(self):
        from pathlib import Path
        entry=vs.load(self.home/'state.json')['last']
        ledger=self.home/'runs'/entry['runId']/'page-verification.json'
        initial=vs.read_json(ledger)
        original=Path.open
        reads=[]
        def changing(path,*args,**kwargs):
            if path==ledger:
                if reads:
                    with original(path,'w') as stream:
                        json.dump(dict(initial,trigger='changed'),stream)
                reads.append(path)
            return original(path,*args,**kwargs)
        with patch.object(Path,'open',changing):
            run=verify.receipt(self.home,entry)
        self.assertEqual(run,initial)
        self.assertEqual(reads,[ledger])

    def test_lookup_skips_optional_report_notes_but_rechecks_historic_artifacts(self):
        first=vs.load(self.home/'state.json')['last']
        self.review()
        with patch('verify_reports.review_notes',side_effect=AssertionError('dashboard only')):
            self.assertEqual(self.lookup(self.root,self.home)['governance']['metrics']['reviewCount'],2)
        old=self.home/'runs'/first['runId']/'PAGE-VERIFICATION.pdf'
        old.write_bytes(b'corrupt')
        self.assertEqual(self.lookup(self.root,self.home)['governance']['status'],'Unknown')

    def decide(self,*args):
        p=subprocess.run([sys.executable,'-B',SCRIPTS/'governance_decisions.py',*args],
                         cwd=self.root,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
        return json.loads(p.stdout)

    def setUp(self):
        super().setUp()
        ref=self.root/'style/approved.png'
        ref.write_bytes(image(color='navy'))
        path=self.root/'style/approval.json'
        model=vs.read_json(path)
        model['references']={'TABLE-01':[dict(context=vs.context(self.plan,p),
            image=dict(path='style/approved.png',sha256=vs.file_hash(ref))) for p in self.plan['pages'][:3]]}
        path.write_text(json.dumps(model))
        self.setup()
        self.decide('enable')
        self.lookup=runpy.run_path(str(SCRIPTS/'local-result.py'))['current_result']
        self.edit()
        self.review()

    def review(self):
        def capture(settings,ctx,rev,rules):
            found=mock_capture(ctx,rev,'14px')
            found['findings'][0]['declarations']={'font-size':'th'}
            return found
        with patch.object(verify.browser,'capture',side_effect=capture):
            verify.run(self.root,self.home,vs.load(self.home/'config.json'),'manual')

    def test_upgrade_preserves_history_and_owned_instruction_boundaries(self):
        file=self.root/'AGENTS.md'
        config=vs.load(self.home/'config.json')
        head=config['governanceHead']
        legacy='\n\n'.join(block for block in config['added'].split('\n\n')
                           if not block.startswith('If this project opted'))
        prefix='Keep my instructions.\n'
        suffix='Keep this addition too.\n'
        file.write_bytes((prefix+legacy+suffix).encode())
        vs.save(self.home/'config.json',dict(config,added=legacy))
        self.setup()
        self.assertEqual(vs.load(self.home/'config.json')['governanceHead'],head)
        self.assertIn('governance_decisions.py',file.read_text())
        self.call('remove')
        self.assertEqual(file.read_text(),prefix+suffix)

    def test_local_read_retains_other_pages_after_single_edit(self):
        page=self.root/'site/orders.html'
        page.write_text(page.read_text().replace('Maple','Acorn'))
        self.review()
        result=self.lookup(self.root,self.home)
        self.assertEqual(set(result['affected']),{'orders'})
        self.assertEqual(result['governance']['metrics']['activeViews'],3)
        self.assertEqual(result['governance']['metrics']['open'],1)

    def test_edit_during_projection_invalidates_raw_result(self):
        original=governance.project
        def race(*args,**kwargs):
            result=original(*args,**kwargs)
            (self.root/'site/header.css').write_text('th { font-size: 15px }')
            return result
        with patch.object(governance,'project',side_effect=race):
            self.assertIsNone(self.lookup(self.root,self.home))

    def test_mutation_during_decision_read_is_unknown(self):
        original=governance.evaluate
        def race(*args):
            projection=original(*args)
            path=self.home/'decisions.v5.json'
            vs.save(path,dict(vs.load(path),head='changed'))
            return projection
        with patch.object(governance,'evaluate',side_effect=race):
            result=self.lookup(self.root,self.home)
        self.assertEqual(result['governance']['status'],'Unknown')

    def test_exact_expiry_without_edit_or_writer_lock(self):
        prop=self.root/'proposal.json'
        prop.write_text(json.dumps(dict(kind='exception',rule='TABLE-01',pages=['orders'],
              reason='Fictional control',expires='2040-03-02T10:00:00Z')))
        token=self.decide('preview','--proposal',prop.name)['reviewed']
        self.decide('record','--proposal',prop.name,'--owner','Fictional owner','--fictional-consent','--reviewed',token)
        def snapshot():
            return {p:(p.stat().st_mtime_ns,vs.file_hash(p)) for p in self.home.rglob('*') if p.is_file()}
        with vs.lock(self.home):
            pass
        before=snapshot()
        with vs.lock(self.home):
            for t,active in [('09:59:59.999',2),('10:00:00',3),('10:00:01',3)]:
                with patch.object(verify.hooks,'now',return_value='2040-03-02T'+t+'Z'):
                    result=self.lookup(self.root,self.home)
                self.assertEqual(result['governance']['metrics']['activeViews'],active)
                self.assertEqual(result['counts']['Adjust'],3)
        self.assertEqual(before,snapshot())

    def test_unknown_consumer_and_corrupt_decision_never_clear(self):
        (self.root/'site/new.html').write_text('<table></table>')
        self.assertIsNone(self.lookup(self.root,self.home))
        self.review()
        result=self.lookup(self.root,self.home)['governance']
        self.assertEqual(result['status'],'Unknown')
        self.assertIn('site/new.html',result['gaps'])
        (self.home/'decisions.v5.json').write_text('broken')
        self.assertIsNone(self.lookup(self.root,self.home))

    def test_history_rechecks_both_owners_after_artifact_validation(self):
        first=vs.load(self.home/'state.json')['last']
        edit=verify.receipt(self.home,first)['editId']
        self.review()
        original=verify._artifacts
        for directory in ('edits','results'):
            with self.subTest(directory=directory):
                path=self.home/directory/(edit+'.json')
                saved=path.read_bytes()
                def change(folder,data):
                    original(folder,data)
                    if data['editId']==edit:
                        path.write_bytes(b'!' + saved[1:])
                try:
                    with patch.object(verify,'_artifacts',side_effect=change):
                        result=self.lookup(self.root,self.home)
                    self.assertNotEqual(path.read_bytes(),saved)
                    self.assertEqual(result['governance']['status'],'Unknown')
                finally:
                    path.write_bytes(saved)
                self.assertEqual(self.lookup(self.root,self.home)['governance']['status'],'Current')

    def test_direct_receipt_rejects_result_removed_during_last_artifact_read(self):
        entry=vs.load(self.home/'state.json')['last']
        edit=verify.receipt(self.home,entry)['editId']
        path=self.home/'results'/(edit+'.json')
        saved=path.read_bytes()
        original=verify._artifacts
        def remove(folder,data):
            original(folder,data)
            path.unlink()
        try:
            with patch.object(verify,'_artifacts',side_effect=remove):
                self.assertIsNone(verify.receipt(self.home,entry))
        finally:
            path.write_bytes(saved)
        self.assertIsNotNone(verify.receipt(self.home,entry))
