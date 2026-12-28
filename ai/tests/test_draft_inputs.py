"""The two drafts that Django builds from the saved records."""

import json

import pytest

from ai import pipeline
from ai.models import Suggestion

SAMPLE = {"reference": "P0002", "result": "exception", "notes": "Paid twice"}


@pytest.fixture(autouse=True)
def reply(monkeypatch):
    """Stands in for Groq. A test can change what it answers."""
    answer = {}
    call = lambda messages: json.dumps(answer)  # noqa: E731
    monkeypatch.setattr(pipeline.suggest, "__defaults__", (call,))
    return answer


@pytest.fixture
def failed(audit, api_as):
    """The small audit, with a failed test, an issue and an action."""
    auditor = api_as("auditor")
    auditor.patch(f"/samples/{audit['sample']}", result="passed")
    auditor.make("/samples", test_id=audit["test"], **SAMPLE)
    auditor.patch(
        f"/tests/{audit['test']}", result="failed", conclusion="Paid twice", attributes=["Once"]
    )
    issue = {"project_id": audit["project"], "title": "Paid twice", "severity": "High"}
    audit["issue"] = auditor.make("/issues", **issue)["id"]
    action = {"title": "Recover it", "owner_id": auditor.user.pk, "due_date": "2026-01-31"}
    audit["action"] = auditor.make("/actions", issue_id=audit["issue"], **action)["id"]
    return audit


def shape(value):
    """The keys at every level, without the values."""
    if isinstance(value, dict):
        return {key: shape(item) for key, item in value.items()}
    return [shape(value[0])] if isinstance(value, list) else None


def scored_input(feature):
    """An input the prompt was scored with."""
    with open(f"ai/tests/{feature}/cases.jsonl", encoding="utf-8") as file:
        case = json.loads(file.readline())
    del case["id"]
    return case


def test_issue_draft(failed, api_as, reply):
    parts = ("title", "condition", "criteria", "cause", "effect", "recommendation")
    reply.update(dict.fromkeys(parts, "Text"), severity="High", tested=2, exceptions=1)
    before = len(api_as("auditor").get("/issues").json())
    draft = api_as("auditor").post(f"/tests/{failed['test']}/issue-draft").json()
    assert (draft["status"], draft["error"]) == ("pending", "")
    assert len(api_as("auditor").get("/issues").json()) == before

    inputs = Suggestion.objects.get(pk=draft["id"]).inputs
    assert shape(inputs) == shape(scored_input("issue_writer"))
    assert (inputs["control"], inputs["samples"][1]) == ("Invoice match", SAMPLE)


def test_summary_draft(failed, api_as, reply):
    issue, action = f"I{failed['issue']}", f"A{failed['action']}"
    reply.update(overview="{tests_failed} failed.", main_issues=f"[{issue}]", next_steps="Fix it.")
    manager = api_as("project_manager")
    draft = manager.post(f"/projects/{failed['project']}/summary-draft").json()
    assert (draft["status"], draft["error"]) == ("pending", "")
    assert draft["output"]["overview"] == "1 failed."
    assert manager.get(f"/projects/{failed['project']}").json()["summary_overview"] == ""

    inputs = Suggestion.objects.get(pk=draft["id"]).inputs
    assert shape(inputs) == shape(scored_input("report_summary"))
    assert inputs["tests"][0]["reference"] == f"T{failed['test']}"
    assert (inputs["actions"][0]["reference"], inputs["actions"][0]["issue"]) == (action, issue)
    assert inputs["facts"]["actions_late"] == 1


def test_who_can_ask(failed, api_as):
    issue_draft = f"/tests/{failed['test']}/issue-draft"
    summary_draft = f"/projects/{failed['project']}/summary-draft"
    assert api_as("viewer").post(issue_draft).status_code == 403
    assert api_as("business_user").post(issue_draft).status_code == 403
    # An auditor cannot save the summary, so there is no draft for them either.
    assert api_as("auditor").post(summary_draft).status_code == 403
    other = api_as("admin", "Blue Heron Clinics")
    assert other.post(issue_draft).status_code == 404
    assert other.post(summary_draft).status_code == 404
    assert not Suggestion.objects.exists()


def test_only_a_failed_test(audit, api_as):
    response = api_as("auditor").post(f"/tests/{audit['test']}/issue-draft")
    assert response.status_code == 422
