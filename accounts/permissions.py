"""Who can do what. This is the only place with role rules.

Anything not listed here is not allowed. Only evidence can be deleted. Everything else
stays, so the full history of an audit is kept.
"""

from django.core.exceptions import PermissionDenied

from .models import User

Role = User.Role
EDITORS = {Role.ADMIN, Role.PROJECT_MANAGER, Role.AUDITOR}
READERS = EDITORS | {Role.VIEWER}
# Someone in the department that is audited. They only see their own records: see records_for().
BUSINESS = {Role.BUSINESS_USER}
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
    "issue": {**AUDIT_WORK, "view": READERS | BUSINESS},
    "action": {
        **AUDIT_WORK,
        "view": READERS | BUSINESS,
        "submit": EDITORS | BUSINESS,
        "review": {Role.ADMIN, Role.PROJECT_MANAGER},
    },
    "user": {"view": READERS},
    "historyentry": {"view": READERS},
}

# What a Business User sees: the actions they own, and the issues those actions fix.
OWNER = {"action": "owner", "issue": "actions__owner"}


def can(user, action, model):
    allowed = RULES.get(model._meta.model_name, {}).get(action, set())
    return user.organization_id is not None and user.role in allowed


def records_for(user, model):
    """The records in the user's organization, or only their own for a Business User.
    Call require() too: this does not check what they may do with them."""
    rows = model.objects.for_user(user)
    if user.role != Role.BUSINESS_USER:
        return rows
    if model._meta.model_name not in OWNER:
        return rows.none()
    # Two steps, because filtering directly would list an issue once for each of its actions.
    own = model.objects.filter(**{OWNER[model._meta.model_name]: user})
    return rows.filter(pk__in=own.values("pk"))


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
