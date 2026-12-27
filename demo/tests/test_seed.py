import pytest
from django.core.management import call_command

from accounts.models import Organization, User
from audits.models import Project
from demo.generate import build
from evidence.models import Evidence
from issues.models import Action, Issue
from issues.reminders import send_reminders


def test_same_seed_gives_same_data():
    assert build(42) == build(42)


@pytest.mark.django_db
def test_command_loads_both_companies_once(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path / "media"
    for _ in range(2):
        call_command("seed_demo", seed=42, out=str(tmp_path))
    assert (tmp_path / "answer_keys" / "checks.json").exists()
    assert Organization.objects.count() == 2
    assert User.objects.count() == 10
    assert Project.objects.count() == 2
    assert Evidence.objects.count() == 4
    assert Issue.objects.count() == 5
    assert not User.objects.filter(email="").exists()
    assert send_reminders() == 1
    statuses = sorted(Action.objects.values_list("status", flat=True))
    assert statuses == ["done", "open", "open", "open", "submitted"]
