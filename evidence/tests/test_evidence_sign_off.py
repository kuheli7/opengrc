import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from accounts import permissions, services
from audits.models import SignOff
from evidence.models import Evidence


@pytest.mark.parametrize("change", ["add", "replace", "remove"])
def test_evidence_change_cancels_sign_off(audit, api_as, settings, tmp_path, monkeypatch, change):
    settings.MEDIA_ROOT = tmp_path
    rules = {"view": {"auditor"}, "create": {"auditor"}, "edit": {"auditor"}, "delete": {"auditor"}}
    monkeypatch.setitem(permissions.RULES, "evidence", rules)
    auditor, pm = api_as("auditor"), api_as("project_manager")

    def add():
        file = SimpleUploadedFile("a.txt", b"first")
        return services.create(
            auditor.user, Evidence, test_id=audit["test"], title="Log", file=file
        )

    evidence = None if change == "add" else add()
    auditor.patch(f"/tests/{audit['test']}", result="passed", conclusion="All matched")
    assert pm.post(f"/tests/{audit['test']}/sign-off").status_code == 201

    if change == "add":
        add()
    elif change == "replace":
        new = SimpleUploadedFile("b.txt", b"second")
        services.update(auditor.user, Evidence, evidence.pk, file=new)
    else:
        services.delete(auditor.user, Evidence, evidence.pk)

    assert SignOff.objects.get().invalidated_at is not None
