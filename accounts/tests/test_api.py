import pytest
from django.test import Client

from accounts.models import Organization, User

pytestmark = pytest.mark.django_db
FRONTEND = "http://localhost:3000"


@pytest.fixture
def user():
    organization = Organization.objects.create(name="Kestrel Supply Co.")
    return User.objects.create_user(
        "asha", password="pass", organization=organization, role=User.Role.AUDITOR
    )


@pytest.fixture
def browser():
    """Checks CSRF like a real browser request. Django's normal test client does not."""
    return Client(enforce_csrf_checks=True)


def post(browser, path, data=None, origin=FRONTEND):
    token = browser.get("/api/auth/csrf").json()["csrf_token"]
    return browser.post(
        f"/api/auth/{path}",
        data or {},
        content_type="application/json",
        headers={"X-CSRFToken": token, "Origin": origin},
    )


LOGIN = {"username": "asha", "password": "pass"}


def test_logged_out_gets_401_json_not_a_redirect(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


def test_login_me_and_logout(browser, user):
    assert post(browser, "login", LOGIN).status_code == 200
    me = browser.get("/api/auth/me").json()
    assert (me["username"], me["role"]) == ("asha", "auditor")
    assert me["organization"]["name"] == "Kestrel Supply Co."
    assert me["permissions"]["risk"] == ["view", "create", "edit"]
    assert me["permissions"]["project"] == ["view"]
    assert post(browser, "logout").status_code == 204
    assert browser.get("/api/auth/me").status_code == 401


def test_no_permissions_without_an_organization(client, user):
    user.organization = None
    user.save()
    client.force_login(user)
    assert client.get("/api/auth/me").json()["permissions"] == {}


def test_wrong_password(browser, user):
    assert post(browser, "login", {**LOGIN, "password": "no"}).status_code == 401


def test_requests_without_a_csrf_token_or_from_another_site_are_blocked(browser, user):
    no_token = browser.post("/api/auth/login", LOGIN, content_type="application/json")
    assert no_token.status_code == 403
    assert post(browser, "login", LOGIN, origin="http://evil.test").status_code == 403
    post(browser, "login", LOGIN)
    assert browser.post("/api/auth/logout").status_code == 403
    assert browser.get("/api/auth/me").status_code == 200
