"""A refused patch must not suppress other evidence for the same rule."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from verify_capture import MEASURE


class Measurement(unittest.TestCase):
    def test_nested_sheet_retains_bounds(self):
        script="""
        global.window={scrollTo(){}};
        global.document={documentElement:{dataset:{}},querySelector:()=>null,
          querySelectorAll:q=>q==='button'?[{getBoundingClientRect:()=>({x:2,y:4,width:55,height:40})}]:[],
          styleSheets:[{cssRules:[{cssRules:[{}]}]}],adoptedStyleSheets:[]};
        Object.assign(global,{innerHeight:710,innerWidth:320,scrollX:0,scrollY:0,devicePixelRatio:1,
            visualViewport:null,getComputedStyle:()=>({getPropertyValue:()=>'14px'})});
        const measure=function(){"""+MEASURE+"""};
        const rule={selector:'button',governed:true,correction:true,names:['font-size'],visual:true};
        console.log(JSON.stringify(measure([rule],0,0).findings[0]));
        """
        result=json.loads(subprocess.check_output(['node','-'],input=script,text=True))
        self.assertEqual(result['declarations'],{})
        self.assertEqual(result.get('bounds'),[2,4,55,40])
