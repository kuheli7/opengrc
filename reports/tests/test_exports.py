from io import BytesIO

import pytest
from docx import Document
from openpyxl import load_workbook

LABELS = {
    "risk": {"one": "Threat", "many": "Threats"},
    "issue": {"one": "Finding", "many": "Findings/open"},
}
FIELDS = [
    {"key": "dept", "label": "Department", "type": "text", "applies_to": "project"},
    {"key": "area", "label": "Area", "type": "text", "applies_to": "risk"},
]


@pytest.fixture
def full(api_as, audit):
    """The small audit, with labels, custom fields, gaps and two issues."""
    admin = api_as("admin")
    settings = {"labels": LABELS, "custom_fields": FIELDS}
    admin.patch(f"/project-types/{audit['type']}", settings=settings)
    admin.patch(f"/projects/{audit['project']}", custom={"dept": "Finance"})
    admin.patch(f"/risks/{audit['risk']}", custom={"area": "Payments"})
    admin.make("/risks", objective_id=audit["objective"], title="Nobody checks", rating="Low")
    admin.make("/controls", project_id=audit["project"], title="Spare control")
    for title, severity in (("Small one", "Low"), ("=1+1", "Critical")):
        made = admin.make(
            "/issues", project_id=audit["project"], title=title, severity=severity, cause="a\x0bb"
        )
    owner = admin.user.pk
    due = {"owner_id": owner, "due_date": "2026-12-31"}
    admin.make("/actions", issue_id=made["id"], title="Fix it", **due)
    return audit["project"]


def test_excel(api_as, full):
    response = api_as("viewer").get(f"/projects/{full}/export.xlsx")
    assert 'filename="payables.xlsx"' in response["Content-Disposition"]
    book = load_workbook(BytesIO(response.content))
    assert book.sheetnames == [
        "Threat and control matrix",
        "Control tests",
        "Samples",
        "Findings open",
        "Actions",
    ]
    rows = list(book["Threat and control matrix"].values)
    assert rows[0][:4] == ("Objective", "Threat", "Rating", "Area")
    assert rows[1][:5] == ("Pay once", "Paid twice", "High", "Payments", "Invoice match")
    assert (rows[2][1], rows[2][4]) == ("Nobody checks", "No control")
    assert (rows[3][1], rows[3][4]) == ("No threat", "Spare control")

    worst = book["Findings open"]["A2"]
    assert (worst.value, worst.data_type) == ("=1+1", "s")  # text, not a formula
    assert book["Samples"]["C2"].value == "P0001"


def test_word(api_as, full):
    response = api_as("viewer").get(f"/projects/{full}/export.docx")
    report = Document(BytesIO(response.content))
    text = [p.text for p in report.paragraphs]
    assert text[0] == "Payables"
    assert "Department: Finance" in text
    assert text.index("=1+1") < text.index("Small one")
    assert "Cause: ab" in text
    assert report.tables[0].rows[0].cells[1].text == "Threat"
    assert report.tables[2].rows[1].cells[1].text == "Fix it"


def test_empty_project(api_as, audit):
    pm = api_as("project_manager")
    empty = pm.make("/projects", project_type_id=audit["type"], name="Пусто")["id"]
    for ending in ("xlsx", "docx"):
        response = pm.get(f"/projects/{empty}/export.{ending}")
        assert response.status_code == 200
        assert f'filename="project.{ending}"' in response["Content-Disposition"]


@pytest.mark.parametrize("ending", ["xlsx", "docx"])
def test_who_can_export(api_as, audit, ending):
    path = f"/projects/{audit['project']}/export.{ending}"
    assert api_as("admin", "Second Org").get(path).status_code == 404
    assert api_as("business_user").get(path).status_code == 403
