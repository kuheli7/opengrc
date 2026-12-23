import pytest
from django.apps import apps
from django.db import connection, models
from django.test.utils import isolate_apps

from accounts.models import Organization, OrgModel, User

pytestmark = pytest.mark.django_db


@pytest.fixture
def kestrel():
    return Organization.objects.create(name="Kestrel Supply Co.")


def make_user(username, organization=None, **extra):
    return User.objects.create_user(username, password="pass", organization=organization, **extra)


def test_pages_need_a_login(client):
    response = client.get("/")
    assert response.status_code == 302
    assert response.url.startswith("/accounts/login/")


def test_user_can_log_in_and_sees_their_organization(client, kestrel):
    make_user("asha", kestrel)
    response = client.post(
        "/accounts/login/", {"username": "asha", "password": "pass"}, follow=True
    )
    assert "Kestrel Supply Co." in response.content.decode()


def test_new_users_get_the_role_with_the_least_access(kestrel):
    assert make_user("new", kestrel).role == User.Role.VIEWER


@isolate_apps("accounts")
def test_for_user_only_returns_records_of_the_users_organization(kestrel):
    class Note(OrgModel):
        class Meta:
            app_label = "accounts"

    other = Organization.objects.create(name="Second Org")
    with connection.schema_editor() as editor:
        editor.create_model(Note)
    mine = Note.objects.create(organization=kestrel)
    theirs = Note.objects.create(organization=other)

    assert list(Note.objects.for_user(make_user("a", kestrel))) == [mine]
    assert list(Note.objects.for_user(make_user("b", other))) == [theirs]
    assert list(Note.objects.for_user(make_user("no-org"))) == []


def test_every_model_with_an_organization_uses_orgmodel():
    """Catches a new model that has an organization but skips the for_user check."""
    ours = {"config", "audits", "evidence", "issues", "reports", "ai", "demo"}
    for model in apps.get_models():
        fields = [f.name for f in model._meta.get_fields() if isinstance(f, models.ForeignKey)]
        if model._meta.app_label in ours and "organization" in fields:
            assert issubclass(model, OrgModel), f"{model.__name__} should extend OrgModel"
