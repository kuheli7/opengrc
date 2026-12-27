"""Who can do what. This is the only place with role rules.

TEMPORARY: replace RULES with the team's permission table once it is agreed.
Anything not listed here is not allowed.
"""

from django.core.exceptions import PermissionDenied

from .models import User

Role = User.Role
EDITORS = {Role.ADMIN, Role.PROJECT_MANAGER, Role.AUDITOR}
READERS = EDITORS | {Role.VIEWER}
AUDIT_WORK = {"view": READERS, "create": EDITORS, "edit": EDITORS}

RULES = {
    "projecttype": {"view": READERS, "create": {Role.ADMIN}, "edit": {Role.ADMIN}},
    "project": {
        "view": READERS,
        "create": {Role.ADMIN, Role.PROJECT_MANAGER},
        "edit": {Role.ADMIN, Role.PROJECT_MANAGER},
    },
    "objective": AUDIT_WORK,
    "risk": AUDIT_WORK,
    "control": AUDIT_WORK,
    "controltest": {**AUDIT_WORK, "sign_off": {Role.ADMIN, Role.PROJECT_MANAGER}},
    "signoff": {"view": READERS},
    "sample": AUDIT_WORK,
    "evidence": {**AUDIT_WORK, "delete": EDITORS},
    "flag": AUDIT_WORK,
    "issue": AUDIT_WORK,
    "action": {
        **AUDIT_WORK,
        "submit": EDITORS,
        "review": {Role.ADMIN, Role.PROJECT_MANAGER},
    },
    "user": {"view": READERS},
    "historyentry": {"view": READERS},
}


def can(user, action, model):
    allowed = RULES.get(model._meta.model_name, {}).get(action, set())
    return user.organization_id is not None and user.role in allowed


def permissions_of(user):
    """Everything this role may do, so the screens know which buttons to show."""
    if user.organization_id is None:
        return {}
    allowed = {
        model: [action for action, roles in rules.items() if user.role in roles]
        for model, rules in RULES.items()
    }
    return {model: actions for model, actions in allowed.items() if actions}


def require(user, action, model):
    if not can(user, action, model):
        raise PermissionDenied
