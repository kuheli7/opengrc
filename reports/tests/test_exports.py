import re
from io import BytesIO

import pytest
from docx import Document
from openpyxl import load_workbook

LABELS = {
    "project": {"one": "Audit", "many": "Audits"},
    "risk": {"one": "Threat", "many": "Threats"},
    "test": {"one": "Check", "many": "Control tests"},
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
    audit = audit["build"](admin, "Custom", labels=LABELS, custom_fields=FIELDS)
    admin.patch(
        f"/projects/{audit['project']}",
        description="Invoice checks",
        start_date="2026-01-01",
        end_date="2026-03-31",
        custom={"dept": "Finance"},
    )
    admin.patch(f"/risks/{audit['risk']}", custom={"area": "Payments"})
    admin.make("/risks", objective_id=audit["objective"], title="Nobody checks", rating="Low")
    admin.make("/controls", project_id=audit["project"], title="Spare control")
    for title, severity in (("Small one", "Low"), ("=1+1", "Critical")):
        made = admin.make(
            "/issues",
            project_id=audit["project"],
            test_id=audit["test"] if severity == "Critical" else None,
            title=title,
            severity=severity,
            cause="a\x0bb",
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
        "Audit",
        "Threat and control matrix",
        "Control tests",
        "Samples",
        "Findings open",
        "Actions",
    ]
    headings, project = book["Audit"].values
    assert dict(zip(headings, project, strict=True)) == {
        "Audit": "Payables",
        "Audit type": "Custom",
        "Status": "Planning",
        "Dates": "2026-01-01 to 2026-03-31",
        "Description": "Invoice checks",
        "Department": "Finance",
    }
    rows = list(book["Threat and control matrix"].values)
    assert rows[0][:4] == ("Objective", "Threat", "Rating", "Area")
    assert rows[1][:5] == ("Pay once", "Paid twice", "High", "Payments", "Invoice match")
    assert (rows[2][1], rows[2][4]) == ("Nobody checks", "No control")
    assert (rows[3][1], rows[3][4]) == ("No threat", "Spare control")

    assert "Why no finding" in next(book["Control tests"].values)
    worst = book["Findings open"]["B2"]
    assert (worst.value, worst.data_type) == ("=1+1", "s")  # text, not a formula
    assert book["Samples"]["C2"].value == "P0001"
    test_ref = book["Control tests"]["A2"].value
    headings, sample = book["Samples"].values
    assert sample[headings.index("Check ref")] == test_ref
    headings, linked, unlinked = book["Findings open"].values
    assert linked[headings.index("Check ref")] == test_ref
    assert unlinked[headings.index("Check ref")] is None


def test_word(api_as, full):
    response = api_as("viewer").get(f"/projects/{full}/export.docx")
    report = Document(BytesIO(response.content))
    text = [p.text for p in report.paragraphs]
    assert text[0] == "Payables"
    assert "Department: Finance" in text
    findings = [line.split(" ", 1)[1] for line in text if re.match(r"I\d+ ", line)]
    assert findings == ["=1+1", "Small one"]
    assert "Summary" not in text  # nobody wrote one yet
    assert "Cause: ab" in text
    test_ref = report.tables[1].rows[1].cells[0].text
    assert text.count(f"Check ref: {test_ref}") == 1
    assert report.tables[0].rows[0].cells[1].text == "Threat"
    assert "Why no finding" in [cell.text for cell in report.tables[1].rows[0].cells]
    assert report.tables[2].rows[1].cells[2].text == "Fix it"


def test_custom_fields_keep_built_in_values(api_as, audit):
    admin = api_as("admin")
    fields = [
        {"key": "stage", "label": "Status", "type": "text", "applies_to": "project"},
        {"key": "grade", "label": "Severity", "type": "text", "applies_to": "issue"},
        {"key": "score", "label": "Rating", "type": "number", "applies_to": "risk"},
        {"key": "team", "label": "Owner", "type": "text", "applies_to": "control"},
    ]
    ids = audit["build"](admin, "Custom", custom_fields=fields)
    project = ids["project"]
    admin.patch(f"/projects/{project}", custom={"stage": "Draft"})
    admin.patch(f"/risks/{ids['risk']}", custom={"score": 0})
    admin.patch(f"/controls/{ids['control']}", custom={"team": "Finance"})
    admin.make(
        "/issues", project_id=project, title="Late", severity="High", custom={"grade": "Urgent"}
    )

    report = Document(BytesIO(admin.get(f"/projects/{project}/export.docx").content))
    text = [p.text for p in report.paragraphs]
    assert "Status: Planning" in text
    assert "Status (custom): Draft" in text
    assert "Severity: High" in text
    assert "Severity (custom): Urgent" in text

    book = load_workbook(BytesIO(admin.get(f"/projects/{project}/export.xlsx").content))
    headings, row = book["Project"].values
    assert row[headings.index("Status")] == "Planning"
    assert row[headings.index("Status (custom)")] == "Draft"
    headings, row = book["Issues"].values
    assert row[headings.index("Severity")] == "High"
    assert row[headings.index("Severity (custom)")] == "Urgent"
    headings, row = book["Risk and control matrix"].values
    assert row[headings.index("Rating")] == "High"
    assert row[headings.index("Rating (custom)")] == 0
    assert row[headings.index("Owner (custom)")] == "Finance"


def test_summary_is_in_the_report(api_as, full):
    manager = api_as("project_manager")
    issue = manager.get("/issues", project=full).json()[0]
    response = manager.patch(
        f"/projects/{full}",
        summary_overview="Most controls work.\n\nTwo do not.",
        summary_main_issues=f"The worst one is still open [I{issue['id']}].",
    )
    assert response.status_code == 200
    report = Document(BytesIO(manager.get(f"/projects/{full}/export.docx").content))
    text = [p.text for p in report.paragraphs]
    start = text.index("Summary")
    assert text[start : start + 6] == [
        "Summary",
        "Overview",
        "Most controls work.",
        "Two do not.",
        "Main findings/open",
        f"The worst one is still open [I{issue['id']}].",
    ]
    assert start < text.index("Objectives")
    assert "Next steps" not in text  # empty parts are left out
    assert f"I{issue['id']} {issue['title']}" in text  # the reference can be found


def test_only_managers_write_the_summary(api_as, full):
    for role in ("auditor", "viewer", "business_user"):
        response = api_as(role).patch(f"/projects/{full}", summary_overview="Changed")
        assert response.status_code == 403
    other = api_as("admin", "Second Org").patch(f"/projects/{full}", summary_overview="Changed")
    assert other.status_code == 404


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
