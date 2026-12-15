"""A scoped exception cannot implicitly change personal settings or hard constraints."""
import json

from verify_state_test import Fixture, vs
from preference_store_test import store, rule, PROOF
from preference_choices import interpret
from preference_behavior import evaluate
from preferences import guidance


class Scope(Fixture):
    def test_meaning_and_exception(self):
        home=vs.storage(self.root)
        for page in self.plan['pages']:
            if page['id']=='returns':
                page['context']={'role':'auditor'}
        (self.root/'plan.json').write_text(json.dumps(self.plan))
        self.assertIn('question',interpret('No expanders here'))
        for sentence,level in [('I prefer expanders','preferred'),('Require expanders','required'),
                               ('Permit expansion','allowed'),('Prohibit expanders','prohibited'),
                               ('No preference','undecided')]:
            self.assertEqual(interpret(sentence)['decision'],level)
        expiry='2099-01-01T00:00:00Z'
        value=dict(rule('allowed'),task='secondary details',
                   exceptions=[dict(page='returns',reason='Auditor view',expires=expiry)])
        before=store.preview(home,[value],evidence=PROOF)
        store.record(home,before,before['reviewed'])
        self.assertFalse(guidance(home,['returns'])['rules'])
        self.assertEqual(guidance(home,['orders'])['rules'],[value])
        self.assertTrue(store.applicable(value,'returns',now=expiry))
        inaccessible=dict(complete=True,rows=[dict(pattern='inline',accessible=False)])
        self.assertTrue(evaluate(value,inaccessible)['mandatory'])
        self.assertIn('question',interpret('Only on my phone use expansion and change my device settings'))
        with self.assertRaises(ValueError):
            store.preview(home,[dict(value,deviceSetting='wide')],evidence=PROOF)
        self.assertEqual(len(store.history(home)),1)
