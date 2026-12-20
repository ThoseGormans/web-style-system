"""Generate an illustrative dashboard for isolated browser tests only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from portfolio_dashboard import render


def demo():
    apps=[]
    for index,(name,devices,status,fresh,required,defects,pending,action,policy,task) in enumerate([
        ('Harbor Maintenance',['web','ios'],'current',21,26,2,1,'Review','Approved corrections','Request form'),
        ('Papertrail Documents',['web','android'],'stale',0,24,3,2,'Preview','Preview only','Metadata'),
        ('Cedar Catalog',['web'],'unavailable',0,8,1,0,'Details','Local standards','Filtering')
    ]):
        findings=[dict(id='case-'+str(n), task=task+' '+str(n+1),platform='web',
                       severity='high' if index+n==0 else 'medium',status='Adjust' if not index else 'Unverified',
                       detail='Check label </script><img src=x> and feedback',history='No exception',evidence='Example '+str(index))
                  for n in range(defects)]
        apps.append(dict(name=name,id='app'+str(index),checkout='checkout'+str(index),
                         branch='example',revision='a83f21b',platforms=devices,status=status,
                         observed='2026-01-01T09:00:00Z',verified='2026-01-01T08:00:00Z',
                         fresh=fresh,required=required,defects=defects,decisions=pending,next=action,policy=policy,
                         coverage=[dict(platform=d,fresh=fresh if d=='web' else 0,required=required-len(devices)+1 if d=='web' else 1,status=status) for d in devices],
                         comparisons=[dict(task=task,rule='Body text',property='font-size',approved='16px',observed='15px',status='Adjust',evidence='Sample') ] if index==0 else [],recurring=0, decisionAgeDays=None, repairs={'attempted':3}, findings=findings,shared='Independent' if index==2 else 'Required fields 2.0',
                         dashboard='javascript:alert(1)'))
    totals={key:sum(app[key] for app in apps) for key in ('fresh','required','defects','decisions')}
    for app in apps:
        for key in ('fresh','required'):
            assert sum(c[key] for c in app['coverage'])==app[key]
        assert app['defects']==len(app['findings'])
    return dict(schema='portfolio/9',mode='snapshot',generated='2026-01-01T09:05:00Z',apps=apps,totals=totals)


if __name__=='__main__':
    Path(sys.argv[1]).write_text(render(demo()),encoding='utf8')

    partial=demo()
    app=partial['apps'][-1]
    app.update(status='never-verified',observed=None,verified=None,required=None,findings=[],defects=None,
               decisions=None,coverage=[dict(platform='web',fresh=0,required=None,status='never-verified')])
    partial['totals'].update(required=None,defects=None,decisions=None)
    Path(sys.argv[1]).with_name('missing.html').write_text(render(partial),encoding='utf8')
