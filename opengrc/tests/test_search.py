import pytest

from accounts.models import Organization, User
from audits.models import Project
from config.models import ProjectType
from issues.models import Issue

pytestmark = pytest.mark.django_db


def make(org_name, role=User.Role.AUDITOR):
    org = Organization.objects.get_or_create(name=org_name)[0]
    user = User.objects.create(username=f"{org_name}-{role}", organization=org, role=role)
    return org, user


def add_issue(org, title):
    kind = ProjectType.objects.get_or_create(organization=org, name="Audit")[0]
    project = Project.objects.create(
        organization=org, project_type=kind, name="Payables", check_date="2026-12-01"
    )
    return Issue.objects.create(
        organization=org, project=project, title=title, condition="paid twice", severity="High"
    )


def found(client, user, q):
    client.force_login(user)
    return [(r["kind"], r["title"]) for r in client.get("/api/search", {"q": q}).json()]


def test_all_words_and_own_organization_only(client):
    org, user = make("Kestrel")
    add_issue(org, "Invoice problem")
    add_issue(make("Other")[0], "Other invoice")
    assert found(client, user, "INVOICE twice") == [("issue", "Invoice problem")]
    assert found(client, user, "invoice missing") == []
    assert found(client, user, "  ") == []


def test_business_user_sees_only_their_own(client):
    org, _ = make("Kestrel")
    add_issue(org, "Invoice problem")
    assert found(client, make("Kestrel", User.Role.BUSINESS_USER)[1], "invoice") == []
