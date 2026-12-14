"""Disposable source trees. No remote, credentials or client runtime."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from directory_link import directory_link

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'skills/web-style-system/scripts'
sys.path.insert(0, str(SCRIPTS))
import verify_state as vs


class VerifierFingerprintTest(unittest.TestCase):
    def test_all_batches_are_bound_and_worker_failure_cannot_publish(self):
        from unittest.mock import patch
        import verify_hooks as hooks

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = [root / f"verify_{i}.py" for i in range(38)]
            for path in files:
                path.write_bytes(path.name.encode())
            (root / "notes.py").write_bytes(b"unrelated")
            with patch.object(hooks, "HERE", root):
                expected = vs.digest({p.name: vs.file_hash(p) for p in files})
                self.assertEqual(hooks.fingerprint(), expected)
                # A damaged metrics module must be hashed without importing it.
                damaged = root / "verify_metrics.py"
                damaged.write_bytes(b"def broken(")
                with patch.dict(sys.modules, {"verify_metrics": None}):
                    self.assertEqual(hooks.fingerprint(), vs.digest(
                        {p.name: vs.file_hash(p) for p in [*files, damaged]}))
                damaged.write_bytes(b"repaired")
                expected = hooks.fingerprint()
                files[-1].write_bytes(b"changed")
                self.assertNotEqual(hooks.fingerprint(), expected)
                if hooks.os.name == "nt":
                    with patch("threading.Thread.start", side_effect=RuntimeError("no thread")):
                        with self.assertRaises(ValueError):
                            hooks.fingerprint()


class Fixture(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.root = Path(home.name).resolve()
        shutil.copytree(ROOT/'examples/verify-v2', self.root, dirs_exist_ok=True)
        self.header = self.root/'site/header.css'
        self.original = self.header.read_text()
        self.plan = vs.read_plan(self.root, 'plan.json')

    def edit(self):
        self.header.write_text(self.original.replace('16px','14px'),newline="\n")

    def restore_header(self):
        self.header.write_text(self.original,newline="\n")

    def snapshot(self):
        return vs.snapshot(self.root, self.plan)


class InventoryTest(Fixture):
    def test_strict_read_rechecks_parent_after_directory_swap(self):
        folder=self.root/'journal'
        folder.mkdir()
        record=folder/'item.json'
        record.write_bytes(b'original')
        self.assertEqual(vs.state_bytes(vs.local(self.root,'journal/item.json',must_exist=True)),b'original')
        moved=self.root/'moved'
        folder.rename(moved)
        with directory_link(folder,moved):
            with self.assertRaises(ValueError):
                vs.local(self.root,'journal/item.json',must_exist=True)
            with self.assertRaises(ValueError):
                vs.state_bytes(record)
        with self.assertRaises(OSError):
            vs.state_bytes(record)

    def test_dependency_matches_hashed_bytes_during_replacement(self):
        from hashlib import sha256
        from unittest.mock import patch
        page=self.root/'site/orders.html'
        original=page.read_bytes()
        self.plan['source'].append('site')
        replacement=b'<p>Changed after opening</p>'
        opened=Path.open
        reads=[]
        def change(path,*args,**kwargs):
            if path==page:
                if reads:
                    with opened(page,'wb') as out:
                        out.write(replacement)
                reads.append(path)
            return opened(path,*args,**kwargs)
        with patch.object(Path,'open',change):
            current=self.snapshot()
        self.assertEqual(current['files']['site/orders.html'],sha256(original).hexdigest())
        self.assertIn('site/table.css',current['pages']['orders'])
        self.assertEqual(reads,[page])
        page.write_bytes(replacement)
        self.assertNotIn('site/table.css',self.snapshot()['pages']['orders'])

    def test_untracked_nested_inputs_are_hashed_as_raw_bytes(self):
        from hashlib import sha256
        folder=self.root/'site/later'
        folder.mkdir()
        module=b"// invalid byte \xff\r\nimport './widget';\r\n"
        (folder/'entry.js').write_bytes(module)
        (folder/'widget.js').write_bytes(b'')
        (self.root/'site/about.html').write_text('<script src="later/entry.js"></script>')
        current=self.snapshot()
        self.assertEqual(current['files']['site/later/entry.js'],sha256(module).hexdigest())
        self.assertIn('site/later/widget.js',current['pages']['about'])

    def test_external_links_and_protocol_relative_gaps(self):
        page=self.root/'site/about.html'
        page.write_text('<img src="data:image/png;base64,AAAA"><script src="https://example.invalid/a.js"></script>')
        self.assertNotIn('site/about.html',self.snapshot()['gaps'])
        page.write_text('<script src="//example.invalid/a.js"></script>')
        self.assertIn('site/about.html',self.snapshot()['gaps'])

    def test_indirect_css_change_and_unrelated_document(self):
        before = self.snapshot()
        (self.root/'notes.md').write_text('report')
        self.assertEqual(self.snapshot(), before)
        self.edit()
        impact = vs.impact(before, self.snapshot())
        self.assertEqual(set(impact['affected']), {'orders','returns','shipments'})
        self.assertEqual(impact['excluded'], ['about'])
        self.assertEqual(impact['affected']['orders'][0], ['site/orders.html','site/table.css','site/header.css'])
        self.assertEqual(impact['gaps'], [])

    def test_one_page_then_global_and_unresolved_consumers(self):
        before = self.snapshot()
        (self.root/'site/about.html').write_text('<p>Visible text</p>')
        self.assertEqual(list(vs.impact(before,self.snapshot())['affected']), ['about'])
        (self.root/'site/base.css').write_text('body{}')
        self.assertEqual(len(vs.impact(before,self.snapshot())['affected']),4)
        (self.root/'site/future.tsx').write_text('export default "new"')
        self.assertTrue(vs.impact(before,self.snapshot())['gaps'])

    def test_git_staged_unstaged_untracked_rename_and_delete(self):
        if not shutil.which('git'):
            self.skipTest('Git unavailable')
        def git(*args):
            subprocess.run(['git',*args],cwd=self.root,check=True,capture_output=True)
        git('init','-q')
        before = self.snapshot()
        self.edit()
        git('add','site/header.css')
        self.assertEqual(len(vs.impact(before,self.snapshot())['affected']),3)
        self.header.write_text('th{}')
        self.assertTrue(vs.impact(before,self.snapshot())['changes'])
        self.header.rename(self.root/'site/renamed.css')
        delta = vs.impact(before,self.snapshot())
        self.assertEqual(delta['changes']['site/header.css'],'deleted')
        self.assertEqual(delta['changes']['site/renamed.css'],'added')
        self.assertTrue(delta['gaps'])
        self.assertTrue(vs.impact(before,dict(before, branch='different'))['invalidate'])

    def test_index_change_is_visible_after_worktree_reversal(self):
        subprocess.run(['git','init','-q'],cwd=self.root,check=True)
        before=self.snapshot()
        self.edit()
        subprocess.run(['git','add','site/header.css'],cwd=self.root,check=True)
        self.restore_header()
        after=self.snapshot()
        self.assertEqual(before["files"],after["files"])
        impact=vs.impact(before,after)
        self.assertIn('site/header.css',impact['indexChanges'])
        self.assertEqual(len(impact['affected']),3)

    def test_nested_script_asset_and_font(self):
        def write(name,body):
            (self.root/'site'/name).write_text(body)
        write('module.ts',"import './widget';")
        write('widget.ts',"export const title = 'Open';")
        write('icon.svg','svg')
        write('font.woff2','font')
        write('about.css','body{background:url(./icon.svg)} @font-face{src:url("font.woff2")}')
        write('about.html','<link href="about.css" rel="stylesheet"><script src="./module.ts"></script>')
        for name in ['widget.ts','icon.svg','font.woff2']:
            before=self.snapshot()
            write(name,'changed')
            self.assertEqual(list(vs.impact(before,self.snapshot())['affected']),['about'])

    def test_invalid_paths_and_changed_approval(self):
        for path in ['../x','/x','site/../x','a\\b','.git/config','site/.env']:
            with self.assertRaises(ValueError):
                vs.local(self.root,path)
        approval=vs.standard(self.root,self.plan)
        self.assertEqual(approval['style']['rules'][0]['expected']['font-size'],'16px')
        (self.root/'style/standard.css').write_text('p{}')
        with self.assertRaisesRegex(ValueError,'digest'):
            vs.standard(self.root,self.plan)

    def test_invalid_input_and_links(self):
        (self.root/'site/link.js').symlink_to(self.root/'site/base.css')
        with self.assertRaises(ValueError):
            self.snapshot()

    def test_invalid_plans(self):
        for plan in [{},dict(self.plan, pages=self.plan['pages']*2),dict(self.plan,source=['..'])]:
            (self.root/'bad.json').write_text(json.dumps(plan))
            with self.assertRaises(ValueError):
                vs.read_plan(self.root,'bad.json')

    def test_nested_directory_link_is_rejected_before_reading_sources(self):
        link = self.root/'site/nested'
        with tempfile.TemporaryDirectory() as outside, directory_link(link, Path(outside)):
            (Path(outside)/'other.css').write_text('body{}')
            self.assertTrue(link.samefile(outside))
            with self.assertRaisesRegex(ValueError, 'Linked source'):
                self.snapshot()
        self.assertNotIn('site/nested/other.css', self.snapshot()['files'])

    def test_interrupted_update_and_two_writers(self):
        home=vs.storage(self.root)
        with vs.lock(home):
            with self.assertRaisesRegex(ValueError,'writer'):
                with vs.lock(home):
                    pass
        vs.save(home/'check.json', {'value':1})
        (home/'check.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'integrity'):
            vs.load(home/'check.json')

    def test_command_waits_for_a_short_writer_without_stealing_the_lock(self):
        from threading import Event, Thread
        home=vs.storage(self.root)
        acquired=Event()
        release=Event()
        def writer():
            with vs.lock(home):
                acquired.set()
                release.wait(timeout=3)
        thread=Thread(target=writer)
        thread.start()
        try:
            self.assertTrue(acquired.wait(timeout=2))
            with self.assertRaisesRegex(ValueError,"writer"):
                with vs.lock(home,wait=.05):
                    self.fail("Stole a live writer's lock")
            from threading import Timer
            Timer(.05,release.set).start()
            with vs.lock(home,wait=1):
                self.assertTrue(release.is_set())
        finally:
            release.set()
            thread.join()

    def test_index_only_conflict_not_normal_unstaged_edit(self):
        def git(*args):
            subprocess.run(["git",*args],cwd=self.root,check=True,capture_output=True)
        git("init","-q")
        git("add","site/header.css")
        self.assertEqual(self.snapshot()["differentIndex"],[])
        git("-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-qm","fixture")
        self.edit()
        self.assertEqual(self.snapshot()["differentIndex"],[])
        git("add","site/header.css")
        self.restore_header()
        self.assertEqual(self.snapshot()["differentIndex"],["site/header.css"])


    def test_deleted_font_without_dot_prefix_has_visible_gap(self):
        (self.root/"site/custom.woff2").write_bytes(b'training')
        (self.root/"site/about.css").write_text('@font-face{src:url(custom.woff2)}')
        initial=self.snapshot()
        (self.root/"site/custom.woff2").unlink()
        self.assertIn("site/about.css",vs.impact(initial,self.snapshot())["gaps"])
