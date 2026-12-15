"""Scoped owner revisions and stale proposal refusal without a browser."""
from unittest.mock import patch
from verify_state_test import Fixture,vs
from preference_store_test import picture
from preference_behavior import fixture
import preferences
import preference_store as store


class Flow(Fixture):
    def setUp(self):
        super().setUp()
        self.home=vs.storage(self.root)
        self.plan=vs.read_plan(self.root,'plan.json')
        for page in self.plan['pages']:
            (self.root/page['file']).write_bytes(fixture('slim-inline').encode())
        self.enterContext(patch.object(preferences,'image',return_value=picture('blue')))

    def review(self,text=None,selected=None):
        return preferences.proposal(self.root,self.home,'http://127.0.0.1:9999',text,selected)

    def test_new_pattern_replaces_one_existing_choice(self):
        proposal=self.review('Require expanders',['orders'])
        store.record(self.home,proposal,proposal['reviewed'])
        changed=self.review('Require always visible details',['orders'])
        self.assertEqual(changed['removed'],proposal['changes'])
        self.assertEqual(changed['rules'][0]['pattern'],'visible')

    def test_changed_review_cancels_previous_sheet(self):
        proposal=self.review()
        vs.save(self.home/'preference-proposal.json',proposal)
        (self.home/'preferences.html').write_bytes(preferences.render_review(proposal).encode())
        with patch('sys.argv',['preferences.py','review','--instruction','Which one?']),patch.object(
                preferences.Path,'cwd',return_value=self.root):
            self.assertIn('question',preferences.main())
        with self.assertRaises((ValueError,KeyError)):
            preferences.confirm(self.home,proposal['reviewed'])
        self.assertFalse(store.active(self.home))

    def test_unchanged_scope_does_not_require_browser_or_choice(self):
        proposal=self.review()
        store.record(self.home,proposal,proposal['reviewed'])
        with patch.object(preferences,'image',side_effect=AssertionError):
            self.assertEqual(self.review()['newChoices'],0)

    def test_unknown_on_mapped_page_is_pending(self):
        import preference_runtime as runtime
        proposal=self.review('Require expanders',['orders'])
        store.record(self.home,proposal,proposal['reviewed'])
        page=next(p for p in self.plan['pages'] if p['id']!='orders')
        (self.root/page['file']).write_bytes(b'<task-panel></task-panel>'*2)
        current=vs.snapshot(self.root,self.plan)
        runtime.bind(self.home,current)
        inputs=runtime.inputs(self.root,self.plan,current,self.home)
        self.assertEqual(len(inputs['unknowns']),1)
        self.assertTrue(inputs['pending'])

    def test_changed_plan_retains_visible_removal(self):
        proposal=self.review()
        store.record(self.home,proposal,proposal['reviewed'])
        self.plan['pages']=[p for p in self.plan['pages'] if p['id']=='orders']
        (self.root/'plan.json').write_text(preferences.json.dumps(self.plan))
        changed=self.review('Require expanders',['orders'])
        self.assertTrue(changed['removed'])
        self.assertEqual(store.active(self.home)['version'],'v1')

    def test_deferred_group_does_not_approve_or_repeat(self):
        first=self.review('Require expanders',['orders'])
        store.record(self.home,first,first['reviewed'])
        later=self.review('Defer',['returns'])
        store.record(self.home,later,later['reviewed'])
        self.assertEqual(self.review(selected=['orders','returns'])['newChoices'],0)
        self.assertFalse(preferences.guidance(self.home,['returns'])['rules'])
        self.assertEqual(preferences.guidance(self.home,['orders'])['rules'],first['rules'])
        self.assertEqual(len(store.history(self.home)),2)

    def test_independent_deferred_choices_keep_scope(self):
        import preference_runtime as runtime
        for page in ('orders','returns'):
            item=self.review('Defer',[page])
            store.record(self.home,item,item['reviewed'])
        current=vs.snapshot(self.root,self.plan)
        runtime.bind(self.home,current)
        pending=runtime.inputs(self.root,self.plan,current,self.home)['pending']
        self.assertEqual(len(pending),2)
        self.assertTrue(all(any(p in label for label in pending) for p in ('orders','returns')))
