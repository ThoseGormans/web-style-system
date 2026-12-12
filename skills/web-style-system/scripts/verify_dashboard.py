
"""Publish the HTML and JSON from one immutable local snapshot."""
import json
from time import perf_counter
from verify_state import atomic, local
from verify_metrics import collect

SUMMARY='dashboard-summary.v3.json'


def publish(home, data, html):
    target=local(home,SUMMARY)
    page=local(home,'dashboard.html')
    previous=target.read_bytes() if target.is_file() else None
    payload=json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    try:
        atomic(target,payload)
        atomic(page,html)
    except OSError as error:
        if previous is not None:
            atomic(target,previous)
        elif target.is_file() and target.read_bytes()==payload:
            target.unlink()
        raise ValueError('Cannot publish dashboard. Check free space and permissions, then rerun dashboard.') from error
    totals=data['all']
    return dict(path=page.name,summary=target.name,eligible=totals['eligible'],
                missed=totals['eligible']-totals['recorded'],automatic=totals['automatic'])
