import pytest

from accounts.models import Organization, User
from ai import similar
from ai.embeddings import SIZE
from ai.models import IssueEmbedding
from audits.models import Project
from config.models import ProjectType
from issues.models import Issue
from scorer import score

pytestmark = pytest.mark.django_db
WORDS = ["paid", "access", "backup"]


def fake(texts):
    """Stands in for the model: one number per known word."""
    return [[float(word in t) for word in WORDS] + [0.1] * (SIZE - 3) for t in texts]


def make(org_name):
    org = Organization.objects.create(name=org_name)
    user = User.objects.create(username=org_name, organization=org, role=User.Role.AUDITOR)
    kind = ProjectType.objects.create(organization=org, name="Audit")
    project = Project.objects.create(
        organization=org, project_type=kind, name="P", check_date="2026-12-01"
    )

    def issue(title):
        return Issue.objects.create(organization=org, project=project, title=title, severity="High")

    return user, issue


def test_closest_first_and_only_own_organization():
    user, issue = make("Kestrel")
    _, other_issue = make("Other")
    other_issue("paid twice")
    target, close = issue("paid twice"), issue("paid late")
    issue("access left open")
    found = similar.similar_issues(user, target, limit=2, embed=fake)
    assert found[0] == close
    assert target not in found
    assert all(i.organization_id == user.organization_id for i in found)
    assert IssueEmbedding.objects.count() == 3


def test_edited_issue_is_embedded_again():
    user, issue = make("Kestrel")
    target, other = issue("paid twice"), issue("backup missing")
    similar.similar_issues(user, target, embed=fake)
    before = IssueEmbedding.objects.get(issue=other).text_hash
    other.title = "access left open"
    other.save()
    similar.similar_issues(user, target, embed=fake)
    assert IssueEmbedding.objects.get(issue=other).text_hash != before


def test_endpoint_hides_other_organizations(client, monkeypatch):
    monkeypatch.setattr(similar.embeddings, "embed", fake)
    user, issue = make("Kestrel")
    _, other_issue = make("Other")
    client.force_login(user)
    mine = issue("paid twice")
    assert client.get(f"/api/issues/{mine.pk}/similar").status_code == 200
    theirs = other_issue("paid twice")
    assert client.get(f"/api/issues/{theirs.pk}/similar").status_code == 404


def test_scoring_top_three():
    result = score.similar_issues("ai/tests/similar_issues", embed=fake)
    assert result[1] == "80%"
