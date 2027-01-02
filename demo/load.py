"""Put the two demo companies into the database, through the service layer."""

from datetime import date, timedelta
from pathlib import Path

from django.core.files import File
from django.db import transaction

from accounts.models import Organization, User
from accounts.services import create
from audits.models import Control, ControlTest, Objective, Project, Risk
from config.models import ProjectType
from evidence.models import Evidence
from issues.models import Action, Issue
from issues.services import review_fix, submit_fix

from .generate import CHECK_DATE

PASSWORD = "demo-pass-2026"  # made-up users on a local machine only
COMPANIES = {"kestrel": "Kestrel Supply Co.", "blueheron": "Blue Heron Clinics"}


# title, what was found, severity, action, due date, how far the action got
ISSUES = [
    (
        "Invoice paid twice",
        "The same invoice was paid two times.",
        "High",
        "Block repeated invoice numbers",
        "2026-12-15",
        "open",
    ),
    (
        "Leaver account still active",
        "A former employee can still log in.",
        "Critical",
        "Disable accounts on the exit date",
        "2027-01-15",
        "submitted",
    ),
    (
        "Self-approved invoices",
        "One person entered and approved an invoice.",
        "High",
        "Require a second approver",
        "2027-01-20",
        "rejected",
    ),
    (
        "Payment before approval",
        "Money was sent before sign-off.",
        "Medium",
        "Hold unapproved payments",
        "2026-12-10",
        "done",
    ),
    (
        "Unknown vendor paid",
        "A vendor missing from the list was paid.",
        "High",
        "Check the vendor list before paying",
        None,  # due two days after seeding, so there is always one due soon
        "open",
    ),
]


def add_issues(users, test):
    admin = users[User.Role.ADMIN]
    owner = users[User.Role.BUSINESS_USER]
    manager = users[User.Role.PROJECT_MANAGER]
    project = test.project
    soon = date.today() + timedelta(days=2)
    for title, condition, severity, task, due, stage in ISSUES:
        issue = create(
            admin,
            Issue,
            project_id=project.pk,
            test_id=test.pk,
            title=title,
            condition=condition,
            severity=severity,
        )
        action = create(
            admin, Action, issue_id=issue.pk, title=task, owner_id=owner.pk, due_date=due or soon
        )
        if stage != "open":
            submit_fix(owner, action.pk, f"Done: {task.lower()}", "Screenshot in the shared log")
        if stage == "rejected":
            review_fix(manager, action.pk, False, "No proof that the rule is switched on")
        if stage == "done":
            review_fix(manager, action.pk, True)


NAMES = {
    "kestrel": {
        User.Role.ADMIN: "Asha Menon",
        User.Role.PROJECT_MANAGER: "Rahul Verma",
        User.Role.AUDITOR: "Priya Nair",
        User.Role.VIEWER: "Sanjay Iyer",
        User.Role.BUSINESS_USER: "Neha Kapoor",
    },
    "blueheron": {
        User.Role.ADMIN: "Daniel Brooks",
        User.Role.PROJECT_MANAGER: "Maria Lopez",
        User.Role.AUDITOR: "Kevin Shah",
        User.Role.VIEWER: "Anita Rao",
        User.Role.BUSINESS_USER: "Omar Khan",
    },
}


def add_company(short, name):
    organization = Organization.objects.create(name=name)
    users = {
        role: User.objects.create_user(
            f"{short}_{role}",
            first_name=NAMES[short][role].split()[0],
            last_name=NAMES[short][role].split()[1],
            email=f"{short}_{role}@example.com",
            password=PASSWORD,
            organization=organization,
            role=role,
        )
        for role in User.Role.values
    }
    admin = users[User.Role.ADMIN]
    kind = create(admin, ProjectType, name="Financial audit")
    project = create(
        admin, Project, project_type_id=kind.pk, name="Payables audit", check_date=CHECK_DATE
    )
    objective = create(admin, Objective, project_id=project.pk, title="Payments are valid")
    risk = create(admin, Risk, objective_id=objective.pk, title="Paid twice", rating="High")
    control = create(
        admin, Control, project_id=project.pk, risks=[risk.pk], title="Invoice number check"
    )
    test = create(admin, ControlTest, control_id=control.pk, round="Initial testing")
    return users, test


@transaction.atomic
def load(data_dir):
    """Return False, changing nothing, if the demo companies are already there."""
    if Organization.objects.filter(name__in=COMPANIES.values()).exists():
        return False
    companies = {short: add_company(short, name) for short, name in COMPANIES.items()}
    users, test = companies["kestrel"]
    admin = users[User.Role.ADMIN]
    for path in sorted(Path(data_dir).glob("*.csv")):
        with path.open("rb") as handle:
            file = File(handle, name=path.name)
            create(admin, Evidence, test_id=test.pk, title=path.name, file=file)
    add_issues(users, test)
    return True
