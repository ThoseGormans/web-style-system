"""Synthetic protocol events only. No native trust or editor invocation."""
from verify_cli_test import Command
from preference_store_test import rule, PROOF, store
from verify_state_test import vs
import preferences
import verify


class Adapter(Command):
    def test_interrupted_changed_turn_and_recovery_without_browser(self):
        self.setup('codex')
        draft=store.preview(self.home,[rule()],evidence=PROOF)
        store.record(self.home,draft,draft['reviewed'])
        self.edit()
        self.hook('PostToolUse')
        self.hook('Interrupt')
        with self.assertRaises(ValueError):
            preferences.current_result(self.root,self.home)
        self.hook('PostToolUse')
        stop=self.hook('Stop',last_assistant_message='All verified')
        self.assertEqual(stop.get('decision'),'block')
        state=verify.read_state(self.home)
        data=verify.receipt(self.home,state['last'])
        self.assertEqual(data['preferences']['receipt'],data['runId'])
        self.assertTrue(data['preferences']['checks'])
        self.assertTrue(all(c['outcome']=='Unverified' for c in data['preferences']['checks']))
        path=self.root/'.codex/hooks.json'
        original=path.read_bytes()
        path.write_text('{}')
        self.assertEqual(self.call('doctor')['trigger'],'manual')
        self.restore_header()
        with self.assertRaises(ValueError):
            preferences.current_result(self.root,self.home)
        path.write_bytes(original)
        self.assertEqual(vs.load(self.home/'config.json')['host'],'codex')
