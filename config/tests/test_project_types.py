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


def test_admin_can_change_only_split_limit_and_keep_labels(api_as):
    admin = api_as("admin")
    labels = {"risk": {"one": "Threat", "many": "Threats"}}
    made = admin.make("/project-types", name="Security", settings={"labels": labels})
    path = f"/project-types/{made['id']}"
    assert admin.patch(path, settings={"split_limit": 25000}).status_code == 200
    saved = admin.get(path).json()["settings"]
    assert saved["split_limit"] == "25000"
    assert saved["labels"] == made["settings"]["labels"]


@pytest.mark.parametrize(
    "bad",
    [
        {"risk_ratings": ["High", "High"]},
        {"risk_ratings": ["High", "High "]},
        {"labels": {"risk": {"one": " ", "many": "Risks"}}},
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


@pytest.mark.parametrize("field,limit", [("risk_ratings", 50), ("severities", 50), ("rounds", 100)])
def test_settings_fit_the_records(api_as, field, limit):
    admin = api_as("admin")
    value = "x" * limit
    good = admin.make("/project-types", name="X", settings={field: [" A ", f" {value} "]})
    assert good["settings"][field] == ["A", value]

    bad = {field: ["A", value + "x"]}
    response = admin.post("/project-types", name="Y", settings=bad)
    assert response.status_code == 422
    assert str(limit) in response.json()["detail"][0]["msg"]
    assert admin.patch(f"/project-types/{good['id']}", settings=bad).status_code == 422


def test_trim_labels_and_options(api_as):
    admin = api_as("admin")
    field = {"key": "area", "label": " Area ", "type": "choice", "applies_to": "risk"}
    field["options"] = [" East ", " West "]
    labels = {"risk": {"one": " Threat ", "many": " Threats "}}
    settings = {"labels": labels, "custom_fields": [field]}
    saved = admin.make("/project-types", name="X", settings=settings)["settings"]
    assert saved["labels"]["risk"] == {"one": "Threat", "many": "Threats"}
    assert saved["custom_fields"][0]["label"] == "Area"
    assert saved["custom_fields"][0]["options"] == ["East", "West"]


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
