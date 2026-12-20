#!/usr/bin/env python3
"""Explicit project permission and manual correction entry point."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import correction_policy as policy
import verify
import verify_state as state


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['status','verify','preview','automatic','run','history','recover'])
    parser.add_argument('--file',action='append',default=[])
    parser.add_argument('--rule',action='append',default=[])
    parser.add_argument('--project',type=Path,default=Path.cwd())
    args=parser.parse_args()
    if (args.rule or args.file) and args.action not in ('preview','automatic'):
        parser.error('Only preview and automatic take a new permission scope.')
    try:
        root=args.project.resolve(strict=True)
        home=state.local(root,state.PRIVATE,must_exist=True)
        if args.action=='status':
            result=policy.current(root,home)
        elif args.action=='history':
            import correction_transaction
            result=correction_transaction.history(home)
        elif args.action=='verify':
            result=policy.configure(root,home,'verify')
        else:
            with state.lock(home):
                config=state.load(state.local(home,'config.json'))
                if args.action=='run':
                    result=verify.run(root,home,config,'manual',allow_correction=True)
                elif args.action=='recover':
                    from correction_engine import recover
                    result=recover(root,home,config)
                else:
                    result=policy.configure(root,home,args.action,args.rule,args.file)
        print(json.dumps(result))
        if args.action=='run':
            return {verify.PASS:0,verify.ADJUST:1,verify.GAP:2}.get(result.get('outcome'),3)
        return 0
    except (OSError,ValueError,TypeError,KeyError,RuntimeError,AttributeError,subprocess.SubprocessError):
        print(json.dumps(dict(error='Check setup, permission, current evidence and recovery history.')))
        return 3


if __name__=='__main__':
    sys.exit(main())
