"""Fictional paired disclosure choices and their separate approval obligations."""
from base64 import b64encode
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import sys
import unittest
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from preference_view import render_review


def uri(raw):
    return 'data:image/png;base64,'+b64encode(raw).decode()


def sample(color):
    output=BytesIO()
    Image.new('RGB',(8,8),color).save(output,format='PNG')
    return uri(output.getvalue())


def proposal(current,proposed):
    ban=dict(id='details-55a111f1d10c',task='secondary details',family='disclosure',pages=['Orders','History'],
             pattern='inline',decision='prohibited',reason='Avoid expansion inside these lists.')
    require=dict(ban,id='details-1dc3cf5462db',decision='required',pattern='navigation',
                 reason='Use the details page and return to the list.',
                 exceptions=[dict(page='History',reason='Archive migration',expires='2030-01-01T00:00:00Z')])
    proof=dict(current=current,proposed=proposed,description='Fictional order • Same viewport')
    rules=[ban,require]
    return dict(version='v2',reviewed='a'*64,action='approve',changes=rules,rules=rules,
                evidence=dict(name='Papertrail • Web',comparisons={r['id']:deepcopy(proof) for r in rules}))


class Paired(unittest.TestCase):
    def setUp(self):
        self.preview=proposal(sample('red'),sample('blue'))
        self.first,self.second=self.preview['changes']
        self.pictures=self.preview['evidence']['comparisons']

    def test_both_obligations_survive(self):
        self.first['variants']=['Compact']
        self.second['tokens']={'--accent':'#123456'}
        self.preview['changes'].reverse()
        html=render_review(self.preview)
        for term in ('Compact','#123456','Archive migration','2030-01-01','Prohibited · inline',
                     'Required · navigation','1 covering 2 rules','Review ID · '+'a'*64):
            self.assertIn(term,html)
        for rule in self.preview['changes']:
            self.assertIn('disclosure · '+rule['id'],html)
            self.assertIn(rule['reason'],html)
        for element in ('data-choice=','data-action="defer"','data-action="change"','class="pair"'):
            self.assertEqual(html.count(element),1)

    def test_distinct_obligations_stay_separate(self):
        for field,value in (('task','unrelated'),('family','list'),('pages',['History']),
                            ('pattern','inline'),('decision','preferred')):
            with self.subTest(field=field):
                preview=deepcopy(self.preview)
                preview['changes'][1][field]=value
                self.assertEqual(render_review(preview).count('data-choice='),2)
        self.preview['action']='rollback'
        self.preview['target']='v1'
        self.assertEqual(render_review(self.preview).count('class="pair"'),2)

    def test_different_proof_kept(self):
        for key,value in (('description','Different context'),('current',sample('green')),
                          ('proposed',sample('black'))):
            preview=deepcopy(self.preview)
            preview['evidence']['comparisons'][self.second['id']][key]=value
            html=render_review(preview)
            self.assertIn(value,html)
            self.assertEqual(html.count('data-choice='),2)

    def test_incomplete_proof_never_hidden_or_approvable(self):
        for value in ('',None,uri(b'\x89PNG\r\n\x1a\n')):
            for proof in self.pictures.values():
                proof['proposed']=value
                html=render_review(self.preview)
                self.assertEqual(html.count('data-choice='),2)
                self.assertIn('Unverified',html)
                self.assertNotIn('id="approve"',html)


if __name__=='__main__' and len(sys.argv)==3 and sys.argv[1]=='--fixture':
    out=Path(sys.argv[2])
    preview=proposal(*(uri((out/(name+'.png')).read_bytes()) for name in ('current','proposed')))
    (out/'dual.html').write_text(render_review(preview),encoding='utf8')
elif __name__=='__main__':
    unittest.main()
