"""Source mapping requires both a measured declaration and a precise, safe edit."""
from verify_state_test import Fixture
from correction_source import patch


class Mapping(Fixture):
    def test_families_preserve_bytes(self):
        for prop,old,new in [
            ('font-size','14px','16px'),('font-family','Arial','Verdana, sans-serif'),
            ('font-weight','400','600'),('line-height','22px','24px'),
            ('margin-top','0px','8px'),('padding-left','8px','12px'),
            ('letter-spacing','1px','2px'),('gap','2px','8px'),
            ('text-align','left','center'),('align-items','center','start'),
            ('color','rgb(0, 0, 0)','rgb(0, 94, 84)'),('flex-direction','column','row')]:
            with self.subTest(prop=prop):
                css=('.field {\r\n  '+prop+' : '+old+' ;\r\n}\r\n').encode()
                self.assertEqual(patch(css,'.field',prop,old,new),css.replace(old.encode(),new.encode()))

    def test_no_inference(self):
        for css in ['.field { font-size: 15px }','.other { font-size: 14px }',
                    '.field {font-size:14px !important}', '.field {font-size:14px;font-size:14px}',
                    '.field {font-size:14px} .field {font-size:14px}',
                    '@media screen {.field {font-size:14px}}','/* .field {font-size:14px} */',
                    '.field {font-size:14px} @import "bad.css";']:
            with self.subTest(css=css), self.assertRaises(ValueError):
                patch(css.encode(),'.field','font-size','14px','16px')

    def test_no_unsafe_values_or_properties(self):
        for prop,value in [('display','none'),('zoom','0.8'),('outline','none'),
                           ('font-size','16px; display:none'),('font-size','0px'),
                           ('color','transparent'),('font-family','url(bad)')]:
            with self.subTest(prop=prop),self.assertRaises(ValueError):
                patch(('.field { '+prop+': 14px }').encode(),'.field',prop,'14px',value)

    def test_approved_token_and_color(self):
        self.assertEqual(patch(b'th {color: #000}', 'th','color','rgb(0, 0, 0)','rgb(0, 94, 84)'),
                         b'th {color: rgb(0, 94, 84)}')
        self.assertEqual(patch(b'th {font-size:14px}', 'th','font-size','14px','16px','--heading'),
                         b'th {font-size:var(--heading)}')
