import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

PAYMENTS = (
    "payment_id,vendor_id,invoice_number,invoice_date,amount,"
    "entered_by,approved_by,approved_date,payment_date\n"
    "P1,V01,INV-1,2026-12-01,500,E01,E01,2026-12-01,2026-12-02\n"
    "P2,V01,INV-2,bad-date,500,E01,E02,2026-12-01,2026-12-02\n"
)


@pytest.fixture(autouse=True)
def media(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path


def run(api, test_id, text=PAYMENTS):
    file = SimpleUploadedFile("payments.csv", text.encode())
    return api.client.post(f"/api/tests/{test_id}/checks", {"payments": file})


def test_run_saves_flags_once(audit, api_as):
    auditor = api_as("auditor")
    response = run(auditor, audit["test"])
    assert response.status_code == 201, response.content
    assert [f["check_name"] for f in response.json()["flags"]] == ["same_person"]
    assert response.json()["bad_rows"][0]["line"] == 3
    assert run(auditor, audit["test"]).json()["flags"] == []
    assert len(auditor.get("/flags", test=audit["test"]).json()) == 1


def test_review_needs_a_reason_to_reject(audit, api_as):
    auditor = api_as("auditor")
    pk = run(auditor, audit["test"]).json()["flags"][0]["id"]
    path = f"/flags/{pk}/review"
    assert auditor.post(path, status="rejected").status_code == 422
    rejected = auditor.post(path, status="rejected", reason="Approved exception")
    assert rejected.json()["rejection_reason"] == "Approved exception"
    assert auditor.post(path, status="confirmed").json()["rejection_reason"] == ""


def test_roles_and_other_organization(audit, api_as):
    pk = run(api_as("auditor"), audit["test"]).json()["flags"][0]["id"]
    viewer = api_as("viewer")
    assert run(viewer, audit["test"]).status_code == 403
    assert viewer.post(f"/flags/{pk}/review", status="confirmed").status_code == 403
    other = api_as("admin", "Second Org")
    assert other.get("/flags").json() == []
    assert run(other, audit["test"]).status_code == 404
    assert other.post(f"/flags/{pk}/review", status="confirmed").status_code == 404


def test_missing_column_rejects_the_file(audit, api_as):
    response = run(api_as("auditor"), audit["test"], "payment_id\nP1\n")
    assert response.status_code == 422
    assert api_as("auditor").get("/evidence").json() == []
