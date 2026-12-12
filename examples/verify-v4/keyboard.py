"""Explicit local keyboard observations on fixed, in-memory demonstration bytes only."""
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/".agents/skills/web-style-system/scripts"))
from demo import MARKUP
from verify_capture import MEASURE, chromium_binary, request
from verify_state import require


def fixture():
    markup=(ROOT/'site/dialog.html').read_bytes().replace(b'\r\n',b'\n')
    style=(ROOT/'style/standard.css').read_bytes()
    require(sha256(markup).hexdigest()==MARKUP and sha256(style).hexdigest()==
            'de0d842356b49989e5c5a090b5a2aa523682302fa285542e868c7aa96b587824','Restore fictional inputs.')
    html=markup.replace(b'<link rel="stylesheet" href="./actions.css">',b'<style>'+style+b'</style>')
    return 'data:text/html;charset=utf-8;base64,'+b64encode(html).decode()


def exercise():
    driver='http://127.0.0.1:9515'
    url=fixture()
    binary=chromium_binary()
    require(binary and Path(binary).is_file(),'Choose the approved Chromium binary.')
    caps={'browserName':'chrome','goog:chromeOptions':dict(binary=binary,args=['--headless','--disable-background-networking'])}
    session=request(driver,'POST','/session',dict(capabilities=dict(alwaysMatch=caps)))
    base='/session/'+session['sessionId']

    def send(path,**params):
        return request(driver,'POST',base+'/'+path,params)

    def js(script):
        return send('execute/sync',script=script,args=[])

    def key(value):
        actions=[dict(type=kind,value=value) for kind in ('keyDown','keyUp')]
        send('actions',actions=[dict(type='key',id='keyboard',actions=actions)])

    def check(expected):
        require(js('return '+expected),'Unexpected fictional state. Check '+expected)

    def exposed(role, name=None, *, message=None, **properties):
        tree=send('goog/cdp/execute',cmd='Accessibility.getFullAXTree',params={})
        nodes=[n for n in tree['nodes'] if not n['ignored'] and n['role']['value']==role
               and (name is None or n['name']['value']==name)]
        require(len(nodes)==1,'Unexpected accessibility tree for '+role)
        node=nodes[0]
        actual={p['name']:p['value'].get('value') for p in node.get('properties',[])}
        require(all(actual.get(k)==v for k,v in properties.items()),'Unexpected properties for '+role)
        if message:
            require(any(child['nodeId'] in node['childIds'] and not child['ignored']
                        and child['role']['value']=='StaticText' and child['name']['value']==message
                        for child in tree['nodes']), 'Missing message inside '+role)
        return node

    def signals(selector, *keys):
        rule=dict(selector=selector,names=[],access=keys)
        result=send('execute/sync',script=MEASURE,args=[[rule],0,0])
        return result['findings'][0]['access']

    try:
        send('goog/cdp/execute',cmd='Emulation.setDeviceMetricsOverride',
             params=dict(width=320,height=710,deviceScaleFactor=1,mobile=False))
        send('url',url=url)
        check("modal.matches(':modal') && document.activeElement.id==='cancel'")
        check("document.getElementById(modal.getAttribute('aria-labelledby')).textContent==='Delete document?'")
        check("document.querySelector('#message').textContent==='Move “Sample receipt” to Trash? The product and stored files are kept.'")
        check("!notice.textContent && !error.textContent && !trash.childElementCount")
        dialog=exposed('dialog','Delete document?',modal=True)
        require(dialog['description']['value']==js('return document.querySelector("#message").textContent'),
                'Unexpected modal description.')
        exposed('button','Cancel',focused=True)
        exposed('button','Delete')
        require(not signals('article:first-child','name','role','target'),
                'Background content behind a modal must remain unverified.')
        tab,enter,escape='\ue004','\ue007','\ue00c'
        key(tab)
        check("document.activeElement.id==='delete'")
        exposed('button','Delete',focused=True)
        shift='\ue008'
        reverse=[dict(type='key'+kind,value=value) for kind,value in
                 [('Down',shift),('Down',tab),('Up',tab),('Up',shift)]]
        send('actions',actions=[dict(type='key',id='keyboard',actions=reverse)])
        check("document.activeElement.id==='cancel'")
        key(tab)
        check("document.activeElement.id==='delete'")
        js("window.visits=[]; document.addEventListener('focusin',e=>visits.push(e.target.id))")
        for _ in range(4):
            key(tab)
            check("visits.every(id=>['cancel','delete'].includes(id))")
            if js("return document.activeElement.id==='cancel'"):
                break
        check("document.activeElement.id==='cancel' && visits.join()==='cancel'")
        key(escape)
        check("!modal.open && document.activeElement===opener && !trash.childElementCount")
        key(enter)
        key(enter)
        check("!modal.open && document.activeElement===opener && !trash.childElementCount")
        key(enter)
        js("modal.dataset.fail='1'")
        key(tab)
        key(enter)
        check("modal.open && error.textContent && !notice.textContent && !trash.childElementCount")
        exposed('alert',live='assertive',message='Could not move Sample receipt. Try again.')
        js("delete modal.dataset.fail")
        key(enter)
        check("!modal.open && trash.firstChild===opener && document.activeElement===notice")
        check("notice.textContent==='Sample receipt moved to Trash.' && document.querySelectorAll('article').length===5")
        exposed('status',live='polite',focused=True,message='Sample receipt moved to Trash.')
        js("""document.body.innerHTML='<fieldset disabled><legend><button>Help</button></legend><button>Save</button></fieldset>'""")
        exposed('button','Save',disabled=True)
        require(signals('fieldset > button','keyboard')=={'keyboard':None},
                'Inherited disabled state must not confirm keyboard access.')
        require(signals('legend button','keyboard').get('keyboard') is True,
                'Preserve the enabled button in the first legend.')
        print('Fictional keyboard and state checks passed. Speech output and owner review remain separate.')
    finally:
        request(driver,'DELETE',base)


if __name__=='__main__':
    exercise()
