"""Put the two demo companies into the database, through the service layer."""

from pathlib import Path

from django.core.files import File
from django.db import transaction

from accounts.models import Organization, User
from accounts.services import create
from audits.models import Control, ControlTest, Objective, Project, Risk
from config.models import ProjectType
from evidence.models import Evidence

from .generate import CHECK_DATE

PASSWORD = "demo-pass-2026"  # made-up users on a local machine only
COMPANIES = {"kestrel": "Kestrel Supply Co.", "blueheron": "Blue Heron Clinics"}


def add_company(short, name):
    organization = Organization.objects.create(name=name)
    users = {
        role: User.objects.create_user(
            f"{short}_{role}", password=PASSWORD, organization=organization, role=role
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
    return admin, test


@transaction.atomic
def load(data_dir):
    """Return False, changing nothing, if the demo companies are already there."""
    if Organization.objects.filter(name__in=COMPANIES.values()).exists():
        return False
    companies = {short: add_company(short, name) for short, name in COMPANIES.items()}
    admin, test = companies["kestrel"]
    for path in sorted(Path(data_dir).glob("*.csv")):
        with path.open("rb") as handle:
            file = File(handle, name=path.name)
            create(admin, Evidence, test_id=test.pk, title=path.name, file=file)
    return True
