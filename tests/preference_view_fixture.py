"""Private reports from controlled, pre-rendered fictional comparison images."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from preference_view import render_result, render_review
from preference_view_test import result
from base64 import b64encode

out=Path(sys.argv[1])
rule=dict(id='detail',family='Lists',task='Secondary details',pages=['Orders','Returns','History'],
          pattern='inline',decision='required',reason='Read details here without leaving the list.')
proof={k:'data:image/png;base64,'+b64encode((out/(k+'.png')).read_bytes()).decode()
       for k in ('current','proposed')}
review=dict(changes=[rule],rules=[rule],reviewed='d'*64,version='v1',
            evidence=dict(name='Harbor • Web',unknowns=['One role unavailable'],comparisons=dict(detail=proof)))
(out/'review.html').write_text(render_review(review),encoding='utf8')
(out/'result.html').write_text(render_result(result()),encoding='utf8')
for action in ('rollback','disable'):
    prior=dict(rule,id='prior',task='Earlier task',tokens={'--font':'16px'},variants=['Compact'])
    proposal=dict(review,action=action,target='v1',version='v2',removed=[prior])
    if action=='disable':
        proposal.update(changes=[],rules=[prior])
    (out/(action+'.html')).write_text(render_review(proposal),encoding='utf8')
earlier=dict(rule,id='old',pattern='navigation',decision='allowed',reason='Existing details page')
updated=dict(review,action='approve',removed=[earlier],superseded=['old'],
             evidence=dict(review['evidence'],contexts=['Guest • Default view']))
(out/'replacement.html').write_text(render_review(updated),encoding='utf8')
rule['task']='</h2><img src=x onerror=alert(1)>'+'長'*100
(out/'hostile.html').write_text(render_review(review),encoding='utf8')
