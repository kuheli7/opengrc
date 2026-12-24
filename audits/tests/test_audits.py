import pytest

PATHS = ["project-types", "projects", "objectives", "risks", "controls", "tests", "samples"]
KEYS = ["type", "project", "objective", "risk", "control", "test", "sample"]


@pytest.mark.parametrize(("path", "key"), list(zip(PATHS, KEYS, strict=True)))
def test_another_organization_gets_not_found(api_as, audit, path, key):
    other = api_as("admin", "Second Org")
    assert other.get(f"/{path}").json() == []
    assert other.get(f"/{path}/{audit[key]}").status_code == 404
    assert other.patch(f"/{path}/{audit[key]}", description="x").status_code == 404


def test_cannot_link_to_another_organizations_records(api_as, audit):
    other = api_as("admin", "Second Org")
    mine = audit["build"](other)
    links = [
        ("/projects", {"project_type_id": audit["type"], "name": "x"}),
        ("/objectives", {"project_id": audit["project"], "title": "x"}),
        ("/risks", {"objective_id": audit["objective"], "title": "x", "rating": "High"}),
        ("/controls", {"project_id": audit["project"], "title": "x"}),
        ("/controls", {"project_id": mine["project"], "risks": [audit["risk"]], "title": "x"}),
        ("/tests", {"control_id": audit["control"], "round": "Initial testing"}),
        ("/samples", {"test_id": audit["test"], "reference": "x"}),
    ]
    for path, data in links:
        assert other.post(path, **data).status_code == 404, path
    outsider = api_as("auditor").user.pk
    assert other.patch(f"/controls/{mine['control']}", owner_id=outsider).status_code == 404


@pytest.mark.parametrize("path", PATHS[1:])
def test_viewer_can_read_but_not_write(api_as, audit, path):
    viewer = api_as("viewer")
    assert len(viewer.get(f"/{path}").json()) == 1
    assert viewer.patch(f"/{path}/1", description="x").status_code == 403


def test_business_user_and_user_without_organization_see_nothing(api_as, audit):
    business = api_as("business_user")
    assert business.get("/projects").status_code == 403
    assert business.get("/history").status_code == 403
    business.user.organization = None
    business.user.role = "admin"
    business.user.save()
    assert business.get("/projects").status_code == 403


def test_auditor_can_test_but_not_create_projects(api_as, audit):
    auditor = api_as("auditor")
    sample = auditor.patch(f"/samples/{audit['sample']}", result="exception", notes="No approval")
    assert sample.json()["result"] == "exception"
    assert auditor.post("/projects", project_type_id=audit["type"], name="x").status_code == 403


def test_values_must_match_the_project_settings(api_as, audit):
    pm = api_as("project_manager")
    wrong = pm.patch(f"/risks/{audit['risk']}", rating="Huge")
    assert wrong.status_code == 422
    assert wrong.json()["detail"][0]["loc"] == ["rating"]
    assert pm.post("/tests", control_id=audit["control"], round="Round 9").status_code == 422


def test_custom_fields_are_checked(api_as):
    admin = api_as("admin")
    fields = [
        {"key": "dept", "label": "Department", "type": "text", "applies_to": "project"}
        | {"required": True},
        {"key": "due", "label": "Due", "type": "date", "applies_to": "project"},
        {"key": "cost", "label": "Cost", "type": "number", "applies_to": "project"},
        {"key": "tier", "label": "Tier", "type": "choice", "applies_to": "project"}
        | {"options": ["A", "B"]},
    ]
    kind = admin.make("/project-types", name="Custom", settings={"custom_fields": fields})["id"]

    def status(**custom):
        data = {"project_type_id": kind, "name": "P", "custom": custom}
        return admin.post("/projects", **data).status_code

    assert status(dept="Finance", due="2026-12-31", cost=5, tier="A") == 201
    assert status() == 422
    for bad in ({"due": "soon"}, {"cost": "5"}, {"tier": "C"}, {"other": 1}, {"dept": 3}):
        assert status(**({"dept": "Finance"} | bad)) == 422, bad


def test_result_needs_a_conclusion_and_dates_must_make_sense(api_as, audit):
    pm = api_as("project_manager")
    path = f"/tests/{audit['test']}"
    assert pm.patch(path, result="failed").status_code == 422
    assert pm.patch(path, result="failed", conclusion="2 of 5 paid twice").status_code == 200
    dates = {"start_date": "2026-12-10", "end_date": "2026-12-01"}
    assert pm.patch(f"/projects/{audit['project']}", **dates).status_code == 422


def test_records_stay_in_their_project(api_as, audit):
    pm = api_as("project_manager")
    second = pm.make("/projects", project_type_id=audit["type"], name="Second")["id"]
    assert pm.patch(f"/objectives/{audit['objective']}", project_id=second).status_code == 422
    mixed = pm.post("/controls", project_id=second, risks=[audit["risk"]], title="x")
    assert mixed.status_code == 422
    assert [r["id"] for r in pm.get("/risks", project=audit["project"]).json()] == [audit["risk"]]
    assert pm.get("/risks", project=second).json() == []


def test_history_shows_who_changed_what(api_as, audit):
    pm = api_as("project_manager")
    pm.patch(f"/risks/{audit['risk']}", rating="Low")
    pm.patch(f"/risks/{audit['risk']}", rating="Huge")  # refused, so it is not in the history
    newest, oldest = pm.get("/history", model="risk", object_id=audit["risk"]).json()
    assert (newest["event"], newest["user"]["id"]) == ("edited", pm.user.pk)
    assert newest["changes"] == {"rating": ["High", "Low"]}
    assert oldest["event"] == "created"
    assert newest["project_id"] == audit["project"]
    assert api_as("admin", "Second Org").get("/history").json() == []


def test_users_list_shows_only_my_organization(api_as):
    auditor = api_as("auditor")
    api_as("admin", "Second Org")
    assert [u["id"] for u in auditor.get("/users").json()] == [auditor.user.pk]


@pytest.mark.parametrize(
    ("path", "key", "field"),
    [
        ("projects", "project", "custom"),
        ("controls", "control", "risks"),
        ("tests", "test", "conclusion"),
        ("risks", "risk", "objective_id"),
        ("project-types", "type", "settings"),
    ],
)
def test_empty_values_are_refused(api_as, audit, path, key, field):
    response = api_as("admin").patch(f"/{path}/{audit[key]}", **{field: None})
    assert response.status_code == 422
