from io import BytesIO

import pytest
from django.apps import apps
from django.core.files.uploadedfile import SimpleUploadedFile
from docx import Document
from openpyxl import load_workbook

from accounts import permissions, services
from ai.models import Suggestion
from audits.models import ControlTest, Sample, SignOff
from evidence.models import Flag


@pytest.fixture
def auditor(api_as):
    return api_as("auditor")


@pytest.fixture
def pm(api_as):
    return api_as("project_manager")


@pytest.fixture
def tested(audit, auditor):
    """A test that the auditor finished."""
    auditor.patch(f"/samples/{audit['sample']}", result="passed")
    auditor.patch(f"/tests/{audit['test']}", result="passed", conclusion="All matched")
    return audit


def sign(api, ids):
    return api.post(f"/tests/{ids['test']}/sign-off")


# Rule 1: who can sign off


def test_project_manager_signs_off(tested, pm):
    assert sign(pm, tested).status_code == 201
    again = sign(pm, tested)
    assert again.status_code == 422
    assert again.json()["detail"][0]["loc"] == []  # about the whole test, not one field
    (row,) = pm.get("/sign-offs", test=tested["test"]).json()
    assert (row["signed_by_id"], row["admin_override"]) == (pm.user.pk, False)


@pytest.mark.parametrize("role", ["auditor", "viewer", "business_user"])
def test_other_roles_cannot_sign_off(tested, api_as, role):
    assert sign(api_as(role), tested).status_code == 403
    assert not SignOff.objects.exists()


def test_admin_override_is_logged(tested, api_as):
    admin = api_as("admin")
    assert sign(admin, tested).json()["admin_override"] is True
    (entry,) = admin.get("/history", model="signoff").json()
    assert (entry["event"], entry["user"]["id"]) == ("signed off (admin override)", admin.user.pk)


@pytest.mark.parametrize("role", ["project_manager", "admin"])
@pytest.mark.parametrize("work", ["tester", "conclusion", "sample"])
def test_nobody_signs_off_a_test_they_performed(tested, api_as, role, work):
    me = api_as(role)
    if work == "tester":
        me.patch(f"/tests/{tested['test']}", tester_id=me.user.pk)
    elif work == "conclusion":
        me.patch(f"/tests/{tested['test']}", conclusion="My own words")
    else:
        me.patch(f"/samples/{tested['sample']}", result="exception")
    assert sign(me, tested).status_code == 422
    assert not SignOff.objects.exists()


def test_test_must_be_finished(audit, tested, auditor, pm):
    path = f"/tests/{tested['test']}"
    auditor.patch(path, result="not_concluded")
    assert sign(pm, tested).status_code == 422
    auditor.patch(path, result="failed")
    assert sign(pm, tested).status_code == 422  # no issue, and no reason why
    auditor.patch(path, no_issue_reason="Fixed during the audit")
    assert sign(pm, tested).status_code == 201


def test_another_organization_gets_not_found(tested, api_as, pm):
    sign(pm, tested)
    other = api_as("admin", "Second Org")
    assert sign(other, tested).status_code == 404
    assert other.get("/sign-offs").json() == []


# Rule 2: a change cancels the sign-off


@pytest.mark.parametrize(
    "change",
    [
        "result",
        "conclusion",
        "steps",
        "attributes",
        "evidence",
        "flag",
        "sample",
        "new sample",
        "delete",
    ],
)
def test_change_cancels_the_sign_off_and_keeps_it(
    tested, auditor, pm, change, monkeypatch, settings, tmp_path
):
    first = sign(pm, tested).json()["id"]
    test, sample = f"/tests/{tested['test']}", f"/samples/{tested['sample']}"
    if change == "result":
        auditor.patch(test, result="failed", no_issue_reason="Known")
    elif change == "conclusion":
        auditor.patch(test, conclusion="Changed")
    elif change == "steps":
        assert auditor.patch(test, steps="Check approval").status_code == 200
    elif change == "attributes":
        assert auditor.patch(test, attributes=["Approved"]).status_code == 200
    elif change == "evidence":
        settings.MEDIA_ROOT = tmp_path
        file = SimpleUploadedFile("log.txt", b"Approved")
        data = {"test_id": tested["test"], "title": "Log", "file": file}
        assert auditor.client.post("/api/evidence", data).status_code == 201
    elif change == "flag":
        flag = Flag.objects.create(
            organization=auditor.user.organization,
            test_id=tested["test"],
            check_name="duplicate",
            records=["P0001", "P0002"],
            reason="Same invoice",
        )
        assert auditor.post(f"/flags/{flag.pk}/review", status="confirmed").status_code == 200
    elif change == "sample":
        auditor.patch(sample, notes="Changed")
    elif change == "new sample":
        auditor.make("/samples", test_id=tested["test"], reference="P0002")
    else:
        monkeypatch.setitem(permissions.RULES, "sample", {"delete": {"auditor"}})
        services.delete(auditor.user, Sample, tested["sample"])

    old = SignOff.objects.get(pk=first)
    assert old.invalidated_by == auditor.user
    assert old.invalidated_at is not None
    assert old.invalidated_reason
    events = [e["event"] for e in pm.get("/history", model="signoff").json()]
    assert events == ["invalidated", "signed off"]

    assert sign(pm, tested).status_code == 201
    assert SignOff.objects.count() == 2


def test_only_saving_evidence_advice_to_the_sample_cancels_sign_off(tested, auditor, pm):
    assert sign(pm, tested).status_code == 201
    row = {"attribute": "Approved", "result": "fail", "quote": "Denied", "reason": "Refused"}
    draft = Suggestion.objects.create(
        organization=auditor.user.organization,
        created_by=auditor.user,
        feature="evidence_checker",
        inputs={"attributes": ["Approved"], "evidence": "Denied"},
        output={"results": [row]},
    )
    assert SignOff.objects.get().invalidated_at is None
    review = auditor.post(f"/ai/drafts/{draft.pk}/review", accept=True)
    assert review.json()["status"] == "accepted"
    assert SignOff.objects.get().invalidated_at is None

    assert auditor.patch(f"/samples/{tested['sample']}", result="exception").status_code == 200
    assert SignOff.objects.get().invalidated_at is not None


def test_refused_or_empty_changes_keep_the_sign_off(tested, auditor, pm):
    sign(pm, tested)
    path = f"/tests/{tested['test']}"
    assert auditor.patch(path, conclusion="All matched").status_code == 200  # the same text
    assert auditor.patch(path, conclusion="").status_code == 422
    assert SignOff.objects.get().invalidated_at is None


def test_everything_inside_a_test_cancels_its_sign_off():
    """Fails if someone adds a model to a control test, such as evidence, without after_change."""
    allowed = {"SignOff", "Issue"}
    for model in apps.get_models():
        inside = any(f.related_model in (ControlTest, Sample) for f in model._meta.fields)
        if inside and model.__name__ not in allowed:
            assert "after_change" in vars(model), f"{model.__name__} needs after_change"


# Rule 3: each project keeps its own settings


def test_old_project_and_report_stay_the_same(tested, api_as, pm):
    admin = api_as("admin")
    project = f"/projects/{tested['project']}"

    def everything():
        sheets = load_workbook(BytesIO(admin.get(f"{project}/export.xlsx").content))
        report = Document(BytesIO(admin.get(f"{project}/export.docx").content))
        cells = [c.text for t in report.tables for row in t.rows for c in row.cells]
        return (
            admin.get(project).json(),
            {sheet.title: list(sheet.values) for sheet in sheets},
            [p.text for p in report.paragraphs] + cells,
        )

    before = everything()
    new = {
        "labels": {"risk": {"one": "Threat", "many": "Threats"}},
        "risk_ratings": ["1", "2"],
        "rounds": ["Only round"],
        "custom_fields": [
            {"key": "a", "label": "A", "type": "text", "applies_to": "risk", "required": True}
        ],
    }
    changed = admin.patch(f"/project-types/{tested['type']}", name="Renamed", settings=new)
    assert changed.status_code == 200
    assert everything() == before
    assert pm.patch(f"/risks/{tested['risk']}", rating="Low").status_code == 200

    fresh = admin.make("/projects", project_type_id=tested["type"], name="New")
    assert fresh["type_name"] == "Renamed"
    assert fresh["settings"]["labels"]["risk"]["one"] == "Threat"
    assert fresh["settings"]["risk_ratings"] == ["1", "2"]
