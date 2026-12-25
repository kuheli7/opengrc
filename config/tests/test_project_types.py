import pytest

RATINGS = ["Minor", "Major"]


def test_new_type_gets_default_settings(api_as):
    made = api_as("admin").make("/project-types", name="Financial")
    assert made["settings"]["labels"]["risk"] == {"one": "Risk", "many": "Risks"}
    assert made["settings"]["split_window_days"] == 7


def test_editing_one_setting_keeps_the_others(api_as):
    admin = api_as("admin")
    made = admin.make("/project-types", name="Security", settings={"risk_ratings": RATINGS})
    labels = {"risk": {"one": "Threat", "many": "Threats"}}
    changed = admin.patch(f"/project-types/{made['id']}", settings={"labels": labels}).json()
    assert changed["settings"]["risk_ratings"] == RATINGS
    assert changed["settings"]["labels"]["risk"]["one"] == "Threat"
    assert changed["settings"]["labels"]["control"]["one"] == "Control"


@pytest.mark.parametrize(
    "bad",
    [
        {"risk_ratings": ["High", "High"]},
        {"labels": {"rsk": {"one": "a", "many": "b"}}},
        {"custom_fields": [{"key": "d", "label": "D", "type": "choice", "applies_to": "risk"}]},
        {"split_limit": -1},
        {"unknown_setting": 1},
    ],
)
def test_wrong_settings_are_refused(api_as, bad):
    admin = api_as("admin")
    assert admin.post("/project-types", name="X", settings=bad).status_code == 422
    good = admin.make("/project-types", name="Y")
    assert admin.patch(f"/project-types/{good['id']}", settings=bad).status_code == 422


def test_names_are_unique_inside_one_organization_only(api_as):
    admin = api_as("admin")
    admin.make("/project-types", name="Financial")
    assert admin.post("/project-types", name="Financial").status_code == 422
    api_as("admin", "Second Org").make("/project-types", name="Financial")


def test_only_admins_change_project_types(api_as, audit):
    for role in ("project_manager", "auditor", "viewer"):
        api = api_as(role)
        assert api.get("/project-types").status_code == 200
        assert api.post("/project-types", name=role).status_code == 403
        assert api.patch(f"/project-types/{audit['type']}", name=role).status_code == 403
