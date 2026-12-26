import pytest
from django.apps import apps

from accounts.models import User
from accounts.permissions import can


@pytest.mark.parametrize(
    ("role", "allowed"),
    [
        ("admin", {"view", "create", "edit", "delete"}),
        ("project_manager", {"view", "create", "edit", "delete"}),
        ("auditor", {"view", "create", "edit", "delete"}),
        ("viewer", {"view"}),
        ("business_user", set()),
    ],
)
def test_who_can_change_evidence(role, allowed):
    user = User(role=role, organization_id=1)
    evidence = apps.get_model("evidence", "Evidence")
    assert {a for a in ("view", "create", "edit", "delete") if can(user, a, evidence)} == allowed
