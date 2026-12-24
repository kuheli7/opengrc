"""Test helpers that every app can use."""

import pytest
from django.test import Client

from accounts.models import Organization, User


class Api:
    """Calls the API as one logged-in user."""

    def __init__(self, user):
        self.user = user
        self.client = Client()
        self.client.force_login(user)

    def get(self, path, **query):
        return self.client.get(f"/api{path}", query)

    def post(self, path, **data):
        return self.client.post(f"/api{path}", data, content_type="application/json")

    def patch(self, path, **data):
        return self.client.patch(f"/api{path}", data, content_type="application/json")

    def make(self, path, **data):
        """Create a record and return it. Fails the test if the API refuses."""
        response = self.post(path, **data)
        assert response.status_code == 201, response.content
        return response.json()


@pytest.fixture
def api_as(db):
    """api_as("auditor") gives an Api for a new user with that role."""

    def make(role, organization="Kestrel Supply Co."):
        org = Organization.objects.get_or_create(name=organization)[0]
        name = f"{role}{User.objects.count()}"
        return Api(User.objects.create_user(name, organization=org, role=role))

    return make


@pytest.fixture
def audit(api_as):
    """A small audit, from project to sample, made through the API."""
    admin = api_as("admin")

    def build(api, name="Financial", **settings):
        ids = {"type": api.make("/project-types", name=name, settings=settings)["id"]}
        ids["project"] = api.make("/projects", project_type_id=ids["type"], name="Payables")["id"]
        ids["objective"] = api.make("/objectives", project_id=ids["project"], title="Pay once")[
            "id"
        ]
        ids["risk"] = api.make(
            "/risks", objective_id=ids["objective"], title="Paid twice", rating="High"
        )["id"]
        ids["control"] = api.make(
            "/controls", project_id=ids["project"], risks=[ids["risk"]], title="Invoice match"
        )["id"]
        ids["test"] = api.make("/tests", control_id=ids["control"], round="Initial testing")["id"]
        ids["sample"] = api.make("/samples", test_id=ids["test"], reference="P0001")["id"]
        return ids

    ids = build(admin)
    ids["build"] = build
    return ids
