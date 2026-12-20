"""Isolated deterministic dashboard case. No authentic approvals."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/web-style-system/scripts'))
from enterprise_evaluation import evaluate
from enterprise_dashboard import render


def demo():
    apps=[]
    now='2026-12-15T09:30:00Z'
    for i,name in enumerate(['Harbor','Papertrail','Cedar']):
        app=dict(name=name,id=name.lower(),revision='fixture-01',checkout=name+'-local',
                 mode='Preview only',invited=True,adopted=True,obligations=[],
                 decisions=[dict(role='Owner',reason='Confirm scope',due=now)] if i==1 else [])
        apps.append(app)
        for component in ('Orders','Shipments','Returns'):
            platform='android' if i==2 else 'web'
            scope=dict(platform=platform,component=component,rule='TABLE-01',policy='Tables',version='v3')
            evidence=dict(**scope,app=app['id'],checkout=app['checkout'],revision=app['revision'],
                          at=now,id='test-'+component+name,current=True,status='Adjust' if i==1 else 'Match')
            app['obligations'].append(dict(**scope,mandatory=True,role='Maintainer',severity='High',
                remedy='Restore 16 px' if i==1 else 'Obtain native evidence' if i==2 else 'None',
                decision='Fictional </script><img src=x>',evidence=evidence,
                approved='16 px',observed=['16 px','14 px',None][i]))
    return evaluate(apps,now)


if __name__=='__main__':
    p=Path(sys.argv[1])
    p.mkdir(parents=True,exist_ok=True)
    (p/'review.html').write_text(render(demo()),encoding='utf8')
