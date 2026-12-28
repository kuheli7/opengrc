import json

import pytest

from accounts.models import Organization, User
from ai import pipeline

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def demo_feature(monkeypatch):
    monkeypatch.setitem(pipeline.FEATURES, "demo", pipeline.Feature("Draft.", lambda o, i: None))
    reply = lambda messages: json.dumps({"title": "Draft"})  # noqa: E731
    monkeypatch.setattr(pipeline.suggest, "__defaults__", (reply,))


def login(client, role=User.Role.AUDITOR, org="Kestrel"):
    organization = Organization.objects.get_or_create(name=org)[0]
    name = f"{org}-{role}"
    user = User.objects.create(username=name, organization=organization, role=role)
    client.force_login(user)


def post(client, url, body):
    return client.post(url, json.dumps(body), content_type="application/json")


def draft(client):
    return post(client, "/api/ai/drafts", {"feature": "demo", "inputs": {}})


def test_draft_edit_and_run_log(client):
    login(client)
    made = draft(client).json()
    assert made["status"] == "pending"
    url = f"/api/ai/drafts/{made['id']}"
    bad = post(client, f"{url}/review", {"accept": True, "edited": {"x": 1}})
    assert bad.status_code == 422
    done = post(client, f"{url}/review", {"accept": True, "edited": {"title": "Mine 2"}})
    assert done.json()["output"] == {"title": "Mine 2"}
    assert client.get("/api/ai/runs").json()[0]["status"] == "edited"


def test_roles_and_other_organization(client):
    login(client)
    url = f"/api/ai/drafts/{draft(client).json()['id']}"
    login(client, User.Role.VIEWER)
    assert draft(client).status_code == 403
    assert client.get(url).status_code == 403
    login(client, User.Role.BUSINESS_USER)
    assert client.get("/api/ai/runs").status_code == 403
    login(client, org="Other")
    assert client.get(url).status_code == 404
    assert client.get("/api/ai/runs").json() == []
