from datetime import date

from ninja import Router, Schema

from opengrc.crud import crud

from .models import Control, ControlTest, Objective, Project, Risk, Sample

router = Router(tags=["audits"])


class ProjectIn(Schema):
    project_type_id: int
    name: str
    description: str = ""
    status: Project.Status = Project.Status.PLANNING
    start_date: date | None = None
    end_date: date | None = None
    check_date: date | None = None
    custom: dict = {}


class ProjectOut(ProjectIn):
    id: int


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
