from datetime import date, timedelta

import pytest
from django_q.models import Schedule

from issues.models import Action
from issues.reminders import send_reminders

TODAY = date(2026, 12, 24)


@pytest.fixture
def pm(api_as):
    return api_as("project_manager")


@pytest.fixture
def auditor(api_as):
    return api_as("auditor")


@pytest.fixture
def issue(audit, pm):
    data = {"project_id": audit["project"], "test_id": audit["test"], "severity": "High"}
    return pm.make("/issues", title="Paid twice", **data)["id"]


@pytest.fixture
def action(issue, pm, auditor):
    data = {"issue_id": issue, "owner_id": auditor.user.pk, "due_date": str(TODAY)}
    return pm.make("/actions", title="Block repeat invoices", **data)["id"]


def test_fix_is_submitted_rejected_and_then_accepted(pm, auditor, issue, action):
    path = f"/actions/{action}"
    assert pm.patch(f"/issues/{issue}", status="closed").status_code == 422

    assert auditor.post(f"{path}/submit", note=" ").status_code == 422
    assert auditor.post(f"{path}/submit", note="Added a check").json()["status"] == "submitted"
    assert auditor.post(f"{path}/submit", note="Again").status_code == 422

    assert pm.post(f"{path}/review", accept=False).status_code == 422
    back = pm.post(f"{path}/review", accept=False, reason="No proof").json()
    assert (back["status"], back["rejected_reason"]) == ("open", "No proof")
    assert pm.post(f"{path}/review", accept=True).status_code == 422

    again = auditor.post(f"{path}/submit", note="Proof added", proof="Rule is ON").json()
    assert (again["fix_note"], again["fix_proof"]) == ("Proof added", "Rule is ON")
    assert pm.post(f"{path}/review", accept=True).json()["status"] == "done"
    assert pm.patch(f"/issues/{issue}", status="closed").status_code == 200
    events = [e["event"] for e in pm.get("/history", model="action").json()]
    assert events == ["accepted", "submitted", "rejected", "submitted", "created"]


def test_nobody_reviews_their_own_fix(pm, action):
    pm.post(f"/actions/{action}/submit", note="Done by me")
    assert pm.post(f"/actions/{action}/review", accept=True).status_code == 422


def test_a_title_of_only_spaces_is_refused(pm, issue):
    assert pm.patch(f"/issues/{issue}", title="   ").status_code == 422
    assert pm.patch(f"/issues/{issue}", title=" Paid three times ").json()["title"] == (
        "Paid three times"
    )


def test_status_cannot_be_changed_by_editing(pm, action):
    pm.patch(f"/actions/{action}", status="done")
    assert Action.objects.get(pk=action).status == "open"


def test_roles(api_as, auditor, issue, action):
    auditor.post(f"/actions/{action}/submit", note="Done")
    assert auditor.post(f"/actions/{action}/review", accept=True).status_code == 403
    viewer = api_as("viewer")
    assert len(viewer.get("/actions").json()) == 1
    assert viewer.post(f"/actions/{action}/submit", note="x").status_code == 403
    assert viewer.patch(f"/issues/{issue}", title="x").status_code == 403


def test_business_user_sees_and_submits_only_their_own_actions(api_as, pm, issue, action):
    owner = api_as("business_user")
    data = {"issue_id": issue, "owner_id": owner.user.pk, "due_date": str(TODAY)}
    own = [pm.make("/actions", title=title, **data)["id"] for title in ("Train staff", "Report")]
    pm.make(
        "/issues",
        project_id=pm.get(f"/issues/{issue}").json()["project_id"],
        title="Not theirs",
        severity="Low",
    )

    assert [a["id"] for a in owner.get("/actions").json()] == own
    assert [i["id"] for i in owner.get("/issues").json()] == [issue]
    assert owner.get(f"/issues/{issue}").json()["labels"]["issue"]["one"] == "Issue"

    # Someone else's action does not exist for them.
    assert owner.get(f"/actions/{action}").status_code == 404
    assert owner.post(f"/actions/{action}/submit", note="Done").status_code == 404

    assert owner.post(f"/actions/{own[0]}/submit", note="Done").json()["status"] == "submitted"
    assert owner.post(f"/actions/{own[0]}/review", accept=True).status_code == 403
    assert owner.patch(f"/actions/{own[0]}", title="x").status_code == 403
    assert owner.patch(f"/issues/{issue}", title="x").status_code == 403

    # When the action moves to someone else, they no longer see it.
    for pk in own:
        pm.patch(f"/actions/{pk}", owner_id=pm.user.pk)
    assert owner.get("/actions").json() == owner.get("/issues").json() == []


def test_another_organization_gets_not_found(api_as, audit, issue, action):
    other = api_as("admin", "Second Org")
    mine = audit["build"](other)
    assert other.get("/issues").json() == other.get("/actions").json() == []
    assert other.get(f"/issues/{issue}").status_code == 404
    assert other.post(f"/actions/{action}/submit", note="x").status_code == 404
    assert other.post(f"/actions/{action}/review", accept=True).status_code == 404
    data = {"project_id": mine["project"], "title": "x", "severity": "High"}
    assert other.post("/issues", test_id=audit["test"], **data).status_code == 404


def test_issue_must_match_its_project(audit, pm):
    second = pm.make("/projects", project_type_id=audit["type"], name="Second")["id"]
    wrong_test = pm.post(
        "/issues", project_id=second, test_id=audit["test"], title="x", severity="High"
    )
    assert wrong_test.status_code == 422
    data = {"project_id": second, "title": "x"}
    assert pm.post("/issues", severity="Huge", **data).status_code == 422


def test_reminders(pm, auditor, issue, action, mailoutbox):
    auditor.user.email = "auditor@kestrel.test"
    auditor.user.save()
    owner = auditor.user.pk
    for title, days in (("Late", -2), ("Soon", 3), ("Far away", 4)):
        due = str(TODAY + timedelta(days=days))
        pm.make("/actions", issue_id=issue, title=title, owner_id=owner, due_date=due)

    assert send_reminders(TODAY) == 1
    assert mailoutbox[0].to == ["auditor@kestrel.test"]
    body = mailoutbox[0].body
    assert "Late (Payables): overdue since 2026-12-22" in body
    assert "Soon" in body
    assert "Far away" not in body

    assert send_reminders(TODAY) == 0  # not twice on one day
    Action.objects.update(status=Action.Status.SUBMITTED)
    assert send_reminders(TODAY + timedelta(days=1)) == 0


def test_reminders_run_every_day(db):
    schedule = Schedule.objects.get(func="issues.reminders.send_reminders")
    assert schedule.schedule_type == Schedule.DAILY
