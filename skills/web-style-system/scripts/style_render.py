"""Pinned fictional fixtures and explicitly reviewed static HTML/CSS copies. See docs/v11-2/comparison/README.md."""
from base64 import b64decode
from contextlib import contextmanager
from hashlib import sha256
from html import unescape
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import posixpath
import re
from threading import Thread

import style_preserve as gate
import verify_capture as browser
import verify_state as vs
from verify_state import digest, local, require


def permitted(plan):
    """Require explicit static opt-in plus 3 widths per declared application condition."""
    if not isinstance(plan,dict) or not plan.get('pages'):
        return False
    if plan.get('fictional') is True:
        return True
    flags=plan.get('styleAuthority')
    if (plan.get('fictional') is not False or not isinstance(flags,dict) or
            flags.get('sanitizedStatic') is not True or not flags.get('entry')):
        return False
    sizes={}
    for page in plan['pages']:
        ctx=vs.context(plan,page)
        key=(page['file'],digest({k:v for k,v in ctx.items() if k!='viewport'}))
        width=ctx['viewport']['width']
        if type(width) is not int or not 1<=width<=8192:
            return False
        sizes.setdefault(key,set()).add('phone' if width<600 else 'tablet' if width<1024 else 'desktop')
    return all(len(group)==3 for group in sizes.values())


def _sheet(href,route,paths):
    require(isinstance(href,str) and re.fullmatch(r'[a-zA-Z0-9_./-]+\.css',href)
            and '//' not in href and posixpath.normpath(posixpath.join(posixpath.dirname(route),href)) in paths,
            'Use a plain local stylesheet in the pinned dependency graph.')


def _static_css(text,route,paths):
    # Reject resource-bearing functions, escapes and ambiguous imports before serving.
    require(not re.search(r'\\|(?:url|image-set|image|src|paint|element|cross-fade)\s*\(',text,re.I),
            'Unsupported CSS resource or escape.')
    local_import=re.compile(r"""\s+(['"])([^'"]+)\1\s*;""")
    for directive in re.finditer(r'@import',text,re.I):
        match=local_import.match(text,directive.end())
        require(match,'Use a plain quoted CSS import.')
        _sheet(match[2],route,paths)


class _Document(HTMLParser):
    """Only passive markup and native non-submitting buttons are eligible."""
    tags=set("""html head meta title link style body main section article header footer aside nav div
                p span strong b i em small pre code br hr h1 h2 h3 h4 h5 h6 ol ul li dl dt dd
                table caption thead tbody tfoot tr th td colgroup col button time blockquote
                address figure figcaption cite mark sub sup abbr s del ins u wbr bdi bdo""".split())

    def __init__(self,route,paths):
        super().__init__()
        self.route=route
        self.paths=paths
        self.style=False

    def handle_starttag(self,tag,attrs):
        props=dict(attrs)
        require(tag in self.tags and len(props)==len(attrs) and
                not any(k.startswith('on') or k in ('src','srcset','contenteditable','autofocus','background',
                    'http-equiv','is','form','formaction','popovertarget','commandfor','ping','shadowrootmode')
                    for k in props) and ('href' not in props or tag=='link'),
                'Remove active content and external references from the reviewed static copy.')
        if tag=='link':
            require((props.get('rel') or '').lower()=='stylesheet' and not {'disabled','media'} & props.keys(),
                    'Only unconditional stylesheet links are supported.')
            _sheet(props.get('href'),self.route,self.paths)
        if tag=='button':
            require((props.get('type') or '').lower()=='button','Use non-submitting buttons only.')
        if props.get('style'):
            _static_css(props['style'],self.route,self.paths)
        if tag=='style':
            self.style=True

    def handle_endtag(self,tag):
        if tag=='style':
            self.style=False

    def handle_data(self,data):
        if self.style:
            _static_css(data,self.route,self.paths)


# Active checks run only inside the private static fixture origin. No project scripts.
CHECK = r"""
const buttons = arguments[0], flows={}, access={};
const nodes=[...document.querySelectorAll('button,[role="button"]')];
if(nodes.length!==buttons.length) return null;
for(const [i,selector] of buttons.entries()){
  const group=document.querySelectorAll(selector), el=group[0];
  if(group.length!==1 || el!==nodes[i] || el.localName!=='button' || el.type!=='button' ||
     el.form || el.closest('a,form,summary') || el.hasAttribute('popovertarget') ||
     el.hasAttribute('commandfor') || el.disabled) return null;
  el.focus();
  const rect=el.getBoundingClientRect();
  let shown=true;
  for(let current=el;current;current=current.parentElement){
    const style=getComputedStyle(current);
    if(style.visibility!=='visible'||style.display==='none'||Number(style.opacity)===0||
       style.contentVisibility==='hidden')shown=false;
  }
  access['target'+i]=shown && rect.width>=44 && rect.height>=44 &&
    el.contains(document.elementFromPoint(rect.left+rect.width/2,rect.top+rect.height/2));
  access['focus'+i]=document.activeElement===el && el.tabIndex===0 && el.matches(':focus');
  access['label'+i]=!!(el.getAttribute('aria-label')||el.innerText).trim() &&
    !el.closest('[aria-hidden=true],[aria-disabled=true],[inert]');
  let clicks=0;
  const increment=()=>clicks++;
  el.addEventListener('click',increment);
  el.click();
  el.removeEventListener('click',increment);
  flows['activation'+i]=clicks===1;
  el.blur();
}
window.scrollTo({top:0,left:0,behavior:'instant'});
return {flows,access};
"""


def _full(driver,base,execute,measure,first,buttons):
    """Capture twice at the initial viewport. Never stitch scrolled or sticky sections."""
    def read():
        return execute('return '+gate.MEASURE)
    dom=read()
    require(dom['ready'] and dom['width']==first['width'] and dom['height']==first['extent']
            and dom['width']*dom['height']<=24_000_000 and not first['nested'],
            'Unsupported full page, document surface or unsettled capture.')
    def png():
        params=dict(format='png',fromSurface=True,captureBeyondViewport=True,
                    clip=dict(x=0,y=0,width=dom['width'],height=dom['height'],scale=1))
        value=browser.request(driver,'POST',base+'/goog/cdp/execute',
                              dict(cmd='Page.captureScreenshot',params=params))
        return b64decode(value['data'],validate=True)
    image=png()
    require(measure(0)==first and read()==dom and png()==image and read()==dom,
            'Unstable full-page capture.')
    observed=execute(CHECK,[buttons])
    require(isinstance(observed,dict) and set(observed.get('flows',{}))=={
            'activation'+str(i) for i in range(len(buttons))} and set(observed.get('access',{}))=={
            check+str(i) for check in ('focus','target','label') for i in range(len(buttons))}
            and measure(0)==first,'Unsupported static button workflow.')
    return dict(dom=dom,**observed,images=[image])


@contextmanager
def _serve(resources):
    """Expose only the pinned fixture resources, never a working directory."""
    served=set()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def do_GET(self):
            if self.path not in resources or self.headers.get('Host')!=address:
                self.send_error(404)
                return
            data=resources[self.path]
            mime='text/css' if self.path.endswith('.css') else 'text/html'
            self.send_response(200)
            self.send_header('Content-Type',mime+'; charset=utf-8')
            self.send_header('Content-Length',str(len(data)))
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Cache-Control','no-store')
            self.send_header('X-DNS-Prefetch-Control','off')
            self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'none'; style-src 'self' 'unsafe-inline'; "
                              "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
            self.end_headers()
            served.add(self.path)
            self.wfile.write(data)

    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        address='127.0.0.1:'+str(server.server_port)
        worker=Thread(target=server.serve_forever,args=(0.05,),daemon=True)
        worker.start()
        try:
            yield 'http://'+address
            require(served==set(resources),'Missing stylesheet or fixture response.')
        finally:
            server.shutdown()
            worker.join()


def _resources(root,page,current,revision,overlay):
    route=page['route']
    name=page['file']
    require(route.endswith('.html') and name.endswith(route) and re.fullmatch('[a-f0-9]{64}',revision),
            'Use a direct HTML route with a pinned build.')
    prefix=name[:-len(route)]
    resources={}
    sources=current['pages'][page['id']]
    paths={name[len(prefix):] for name in sources if name.endswith('.css')}
    for source in sources:
        require(source.startswith(prefix+'/') and (source==name or source.endswith('.css')),
                'Only direct static HTML and linked CSS are supported.')
        path=local(root,source,must_exist=True)
        require(path.stat().st_nlink==1 and path.stat().st_size<=1024*1024,'Unsupported fixture source.')
        raw=vs.state_bytes(path)
        require(sha256(raw).hexdigest()==current['files'][source],'Fixture changed after discovery.')
        raw=overlay.get(source,raw)
        text=raw.decode('utf8')
        vs.scan_private(text)
        if source==name:
            require(text.count('<head>')==1 and not re.search(
                r'wss-revision|<\s*(script|form|iframe|object|embed|base|svg|video|audio|img|canvas)\b|http-equiv|\bon\w+\s*=',text,re.I),
                'Use a plain static document with an explicit head and no active content.')
            decoded=unescape(text)
            vs.scan_private(decoded)
            require(not re.search(r'[\w.+-]+@[\w.-]+\.',decoded),
                    'Remove email addresses from the static copy.')
            document=_Document(route,paths)
            document.feed(text)
            document.close()
            raw=raw.replace(b'<head>',f'<head><meta name="wss-revision" content="{revision}">'.encode())
        else:
            _static_css(text,source[len(prefix):],paths)
        resources[source[len(prefix):]]=raw
    require(route in resources,'Missing page source.')
    return resources


def _snapshot(root,plan,revision,standard):
    import verify
    config=vs.load(local(root,vs.PRIVATE+'/config.json',must_exist=True))
    actual,current,model,issue=verify.snapshot(root,config)
    require(actual==plan and model and not issue and not current['gaps'] and
            digest(current)==revision and current['standard']==standard,'Unbound source or approval.')
    # Design approval remains independent of a new CSS preview or migration grant.
    require(not current.get('governance') and not model.get('governance'),
            'Use the governed workflow for project exceptions.')
    approved={r['id']:r for r in model['style']['rules']}
    selected={}
    for page in plan['pages']:
        ctx=vs.context(plan,page)
        rows=[]
        require(page.get('rules'),'Map approved rules before migrating a page.')
        for key in page['rules']:
            row=approved.get(key) or {}
            spec=row.get('rule',{})
            scope=spec.get('controlColorScope')
            require(spec.get('selector') and row.get('expected')
                    and (not row.get('pages') or page['route'] in row['pages'])
                    and (not scope or scope.get('state')==ctx['state'])
                    and not {'visual','accessibility','actionGroup','listControls'}.intersection(spec),
                    'Review missing, extended or out-of-scope design rules with Verify.')
            rows.append(row)
        selected[page['id']]=rows
    return vs.endpoint(config['driver']),dict(current,_rules=selected)


def _confirm(rules,first):
    import verify_buttons
    findings=first.get('findings',[])
    require(isinstance(findings,list) and len(findings)==len(rules),'Missing approved style measurements.')
    for rule,row in zip(rules,findings):
        require(isinstance(row,dict) and row.get('visible') is True and row.get('fit') is True,
                'Resolve hidden, ambiguous or overflowing approved elements.')
        expected=rule['expected']
        observed=row.get('values')
        require(isinstance(observed,dict) and all(
            isinstance(observed.get(prop),str) and observed[prop] and
            browser.matches(observed[prop],value,rule.get('tolerance',{}).get(prop))
            for prop,value in expected.items()),'Preview or capture conflicts with the approved design.')
        spec=rule['rule']
        if verify_buttons.required(spec) or 'buttonFacts' in row:
            policy=verify_buttons.policy(spec,expected)
            require(verify_buttons.grade(row.get('buttonFacts'),policy)['status']=='Match',
                    'Check the approved button dimensions and spacing.')


def render(root,plan,revision,standard,folder,overlay=None):
    """Return a gate bundle. Caller owns transaction authority and the private evidence root."""
    require(permitted(plan),'Use fictional fixtures or reviewed static copies at phone, tablet and desktop widths.')
    driver,current=_snapshot(root,plan,revision,standard)
    extra={}
    if overlay is None:
        overlay={}
    else:
        known={source for page in plan['pages'] for source in current['pages'][page['id']]}
        require(isinstance(overlay,dict) and overlay and all(
            name in known and name.endswith('.css') and isinstance(data,bytes) and len(data)<=1024*1024
            for name,data in overlay.items()),'Preview only linked CSS source bytes.')
        extra['preview']=digest({k:sha256(v).hexdigest() for k,v in overlay.items()})
    folder=gate._folder(folder)
    require(folder.is_relative_to(local(root,vs.PRIVATE)),'Keep rendered evidence private.')
    folder.mkdir(parents=True,mode=0o700)
    cases=[]
    for i,page in enumerate(plan['pages']):
        ctx=vs.context(plan,page)
        buttons=page.get('styleButtons')
        require(ctx['engine']=='chrome' and ctx['zoom']==ctx['scale']==1 and ctx['scroll']=={'x':0,'y':0}
                and isinstance(buttons,list) and 0<len(buttons)<=64 and
                all(isinstance(b,str) and re.fullmatch(r'#[a-zA-Z][\w-]{0,79}',b) for b in buttons)
                and len(set(buttons))==len(buttons),'Specify native static button IDs in DOM order.')
        with _serve(_resources(root,page,current,revision,overlay)) as origin:
            rules=current['_rules'][page['id']] if page.get('rules') else []
            def collect(driver,base,execute,measure,first):
                _confirm(rules,first)
                return _full(driver,base,execute,measure,first,buttons)
            result=browser._capture(dict(driver=driver,origin=origin,_styleCapture=collect),ctx,revision,rules)
        for field in ('locale','direction'):
            if field in ctx:
                require(isinstance(ctx[field],str) and ctx[field] and result['dom'].get(field)==ctx[field],
                        'Check the declared document language and text direction.')
        path=local(folder,f'capture-{i}.png')
        case=dict(id=page['id'],page=page['route'],state=ctx['state'],theme=ctx['theme'],role=ctx['role'],
                  imageSha256=sha256(result['images'][0]).hexdigest(),
                  engine='chrome '+result['engineVersion'],viewport=[ctx['viewport'][k] for k in ('width','height')],
                  scale=ctx['scale'],fixture=ctx['fixture'],image=str(path),
                  **{k:result[k] for k in ('flows','access','dom')},**extra)
        size=gate._check(case)
        vs.atomic(path,result['images'][0])
        gate._png(path,size,case['imageSha256'])
        cases.append(case)
    require(_snapshot(root,plan,revision,standard)==(driver,current),'Source changed during rendering.')
    return dict(revision=revision,approval=standard,required=[p['id'] for p in plan['pages']],captures=cases,**extra)
