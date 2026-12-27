import pytest
from django.apps import apps

from accounts.models import User
from accounts.permissions import RULES, can, records_for

# A = Admin, P = Project Manager, U = Auditor, V = Viewer, B = Business User.
# This is the permission table, written out again on purpose: change it here and in RULES.
TABLE = {
    "config.projecttype": {"view": "APUV", "create": "A", "edit": "A"},
    "audits.project": {"view": "APUV", "create": "AP", "edit": "AP"},
    "audits.objective": {"view": "APUV", "create": "APU", "edit": "APU"},
    "audits.risk": {"view": "APUV", "create": "APU", "edit": "APU"},
    "audits.control": {"view": "APUV", "create": "APU", "edit": "APU"},
    "audits.controltest": {"view": "APUV", "create": "APU", "edit": "APU", "sign_off": "AP"},
    "audits.signoff": {"view": "APUV"},
    "audits.sample": {"view": "APUV", "create": "APU", "edit": "APU"},
    "evidence.evidence": {"view": "APUV", "create": "APU", "edit": "APU", "delete": "APU"},
    "evidence.flag": {"view": "APUV", "create": "APU", "edit": "APU"},
    "issues.issue": {"view": "APUVB", "create": "APU", "edit": "APU"},
    "issues.action": {
        "view": "APUVB",
        "create": "APU",
        "edit": "APU",
        "submit": "APUB",
        "review": "AP",
    },
    "accounts.user": {"view": "APUV"},
    "accounts.historyentry": {"view": "APUV"},
}
ROLES = {
    "A": "admin",
    "P": "project_manager",
    "U": "auditor",
    "V": "viewer",
    "B": "business_user",
}
ACTIONS = ("view", "create", "edit", "delete", "sign_off", "submit", "review")


@pytest.mark.parametrize("name", TABLE)
def test_who_can_do_what(name):
    model = apps.get_model(name)
    for action in ACTIONS:
        allowed = "".join(
            letter
            for letter, role in ROLES.items()
            if can(User(role=role, organization_id=1), action, model)
        )
        assert allowed == TABLE[name].get(action, ""), action


def test_the_table_is_complete():
    assert {name.split(".")[1] for name in TABLE} == set(RULES)
    assert {action for rules in RULES.values() for action in rules} == set(ACTIONS)


def test_nobody_without_an_organization_can_do_anything():
    assert not can(User(role="admin"), "view", apps.get_model("audits.project"))


def test_business_user_gets_nothing_from_a_model_without_an_owner(api_as, audit):
    project = apps.get_model("audits.project")
    assert records_for(api_as("admin").user, project).count() == 1
    assert records_for(api_as("business_user").user, project).count() == 0
