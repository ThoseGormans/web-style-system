"""Fictional exercise actors. This module cannot authenticate a human."""
from dataclasses import dataclass
import re

from verify_state import require

PERMISSIONS = {
    'owner': {'draft','review','approve','reject','adopt','defer','withdraw','rollback',
              'exception','revoke','expire','evaluate','export'},
    'author': {'draft'},
    'reviewer': {'review','export'},
    'maintainer': {'adopt','defer','evaluate','export'},
    'auditor': {'export'},
}


@dataclass(frozen=True)
class _Fixture:
    role: str
    alias: str
    apps: tuple


def fixture(role, alias, apps=()):
    require(role in PERMISSIONS and isinstance(alias,str) and re.fullmatch(r'[A-Za-z0-9_-]{1,40}',alias)
            and not isinstance(apps,str), 'Use a fictional role and a nonpersonal alias.')
    return _Fixture(role,alias,tuple(apps))


def require_role(actor, operation, simulated, apps=()):
    require(simulated is True and type(actor) is _Fixture,
            'Verified identity unavailable. A role label does not authenticate a person.')
    require(operation in PERMISSIONS[actor.role], 'Operation outside assigned role.')
    if actor.role!='owner' and (operation=='export' or actor.role=='maintainer'):
        require(apps and set(apps)<=set(actor.apps),'Explicit application scope required.')
    return dict(simulated=True,role=actor.role,alias=actor.alias)
