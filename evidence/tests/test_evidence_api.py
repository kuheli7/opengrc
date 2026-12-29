import hashlib

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.fixture(autouse=True)
def media(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path


def upload(api, test_id, content=b"proof"):
    file = SimpleUploadedFile("log.txt", content)
    data = {"test_id": test_id, "title": "Log", "file": file}
    return api.client.post("/api/evidence", data)


def test_upload_and_download(audit, api_as):
    auditor = api_as("auditor")
    response = upload(auditor, audit["test"])
    assert response.status_code == 201, response.content
    assert response.json()["sha256"] == hashlib.sha256(b"proof").hexdigest()
    download = auditor.get(f"/evidence/{response.json()['id']}/file")
    assert b"".join(download.streaming_content) == b"proof"
    assert "attachment" in download["Content-Disposition"]


def test_another_organization_gets_not_found(audit, api_as):
    pk = upload(api_as("auditor"), audit["test"]).json()["id"]
    other = api_as("admin", "Second Org")
    assert other.get("/evidence").json() == []
    assert other.get(f"/evidence/{pk}/file").status_code == 404
    assert other.client.delete(f"/api/evidence/{pk}").status_code == 404
    assert upload(other, audit["test"]).status_code == 404


def test_roles(audit, api_as):
    pk = upload(api_as("auditor"), audit["test"]).json()["id"]
    assert upload(api_as("viewer"), audit["test"]).status_code == 403
    assert api_as("business_user").get(f"/evidence/{pk}/file").status_code == 403


def test_replace_and_remove(audit, api_as):
    auditor = api_as("auditor")
    pk = upload(auditor, audit["test"]).json()["id"]
    new = {"file": SimpleUploadedFile("new.txt", b"newer")}
    replaced = auditor.client.post(f"/api/evidence/{pk}/file", new)
    assert replaced.json()["sha256"] == hashlib.sha256(b"newer").hexdigest()
    assert auditor.client.delete(f"/api/evidence/{pk}").status_code == 204
    assert auditor.get("/evidence").json() == []


def test_large_file_is_refused(audit, api_as):
    response = upload(api_as("auditor"), audit["test"], b"x" * (5 * 1024 * 1024 + 1))
    assert response.status_code == 422


def test_project_filter(audit, api_as):
    auditor = api_as("auditor")
    upload(auditor, audit["test"])
    project = auditor.get("/projects").json()[0]["id"]
    assert len(auditor.get("/evidence", project=project).json()) == 1
    assert auditor.get("/evidence", project=project + 999).json() == []
