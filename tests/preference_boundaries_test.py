"""Changes after rendering or during evidence reads invalidate the operation."""
import os
from unittest.mock import patch

from verify_cli_test import Command
from verify_state_test import vs
from preference_store_test import PROOF, rule
import preferences
import preference_store as store
import verify


class Boundaries(Command):
    def setUp(self):
        super().setUp()
        self.setup()
        choice=dict(rule(),task='secondary details')
        self.proposal=store.preview(self.home,[choice],evidence=PROOF)
        vs.save(self.home/'preference-proposal.json',self.proposal)
        self.sheet=self.home/'preferences.html'
        self.sheet.write_bytes(preferences.render_review(self.proposal).encode())

    def test_altered_render_cannot_confirm(self):
        stamp=self.sheet.stat()
        text=self.sheet.read_bytes()
        altered=text.replace(b'Harbor',b'Fulton')
        self.assertNotEqual(text,altered)
        self.sheet.write_bytes(altered)
        os.utime(self.sheet,ns=(stamp.st_atime_ns,stamp.st_mtime_ns))
        self.assertEqual(self.sheet.stat().st_size,stamp.st_size)
        with self.assertRaises(ValueError):
            preferences.confirm(self.home,self.proposal['reviewed'])
        self.assertIsNone(store.active(self.home))
        self.sheet.write_bytes(text)
        preferences.confirm(self.home,self.proposal['reviewed'])
        self.assertTrue(store.active(self.home))

    def test_edit_while_reading_historical_receipt(self):
        store.record(self.home,self.proposal,self.proposal['reviewed'])
        self.call('run','--full',code=2)
        self.assertTrue(preferences.current_result(self.root,self.home)['receipt'])
        original=verify.receipt
        def edit_after_read(*args,**kwargs):
            checked=original(*args,**kwargs)
            self.assertTrue(checked)
            self.edit()
            return checked
        with patch.object(verify,'receipt',edit_after_read),self.assertRaises(ValueError):
            preferences.current_result(self.root,self.home)
        self.assertNotEqual(self.header.read_text(),self.original)
