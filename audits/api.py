from datetime import date, datetime

from ninja import Router, Schema, Status

from accounts.services import visible
from config.schemas import ProjectSettings
from opengrc.crud import crud

from . import services
from .models import Control, ControlTest, Objective, Project, Risk, Sample, SignOff

router = Router(tags=["audits"])


class ProjectIn(Schema):
    project_type_id: int
    name: str
    description: str = ""
    status: Project.Status = Project.Status.PLANNING
    start_date: date | None = None
    end_date: date | None = None
    check_date: date | None = None
    summary_overview: str = ""
    summary_main_issues: str = ""
    summary_next_steps: str = ""
    custom: dict = {}


class ProjectOut(ProjectIn):
    id: int
    type_name: str
    # The project's own copy. Use these labels and scales, not the project type's.
    settings: ProjectSettings


class ObjectiveIn(Schema):
    project_id: int
    title: str
    description: str = ""


class ObjectiveOut(ObjectiveIn):
    id: int


class RiskIn(Schema):
    objective_id: int
    title: str
    description: str = ""
    rating: str
    custom: dict = {}


class RiskOut(RiskIn):
    id: int


class ControlIn(Schema):
    project_id: int
    risks: list[int] = []
    title: str
    description: str = ""
    owner_id: int | None = None
    custom: dict = {}


class ControlOut(ControlIn):
    id: int

    @staticmethod
    def resolve_risks(control):
        return [risk.pk for risk in control.risks.all()]


class ControlTestIn(Schema):
    control_id: int
    round: str
    steps: str = ""
    attributes: list[str] = []
    tester_id: int | None = None
    result: ControlTest.Result = ControlTest.Result.NOT_CONCLUDED
    conclusion: str = ""
    no_issue_reason: str = ""


class ControlTestOut(ControlTestIn):
    id: int


class SampleIn(Schema):
    test_id: int
    reference: str
    description: str = ""
    result: Sample.Result = Sample.Result.NOT_TESTED
    notes: str = ""


class SampleOut(SampleIn):
    id: int


crud(router, "/projects", Project, ProjectIn, ProjectOut)
crud(router, "/objectives", Objective, ObjectiveIn, ObjectiveOut)
crud(router, "/risks", Risk, RiskIn, RiskOut)
crud(router, "/controls", Control, ControlIn, ControlOut)
crud(router, "/tests", ControlTest, ControlTestIn, ControlTestOut)
crud(router, "/samples", Sample, SampleIn, SampleOut)


class SignOffOut(Schema):
    id: int
    test_id: int
    signed_by_id: int
    signed_at: datetime
    admin_override: bool
    invalidated_by_id: int | None
    invalidated_at: datetime | None
    invalidated_reason: str


@router.post("/tests/{int:pk}/sign-off", response={201: SignOffOut})
def sign_off(request, pk: int):
    """Sign off a finished test. You cannot sign off a test you performed."""
    return Status(201, services.sign_off(request.user, pk))


@router.get("/sign-offs", response=list[SignOffOut])
def list_sign_offs(request, project: int | None = None, test: int | None = None):
    """Newest first. A sign-off is valid while invalidated_at is empty."""
    rows = visible(request.user, SignOff)
    if project is not None:
        rows = rows.filter(**{SignOff.PROJECT_PATH: project})
    return rows.filter(test=test) if test is not None else rows
