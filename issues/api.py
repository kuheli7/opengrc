from datetime import date

from django.core.exceptions import ValidationError
from ninja import Router, Schema

from accounts.services import find
from ai import issue_writer, pipeline
from ai.api import DraftOut, shown
from audits.models import ControlTest
from config.schemas import Label
from opengrc.crud import crud

from . import services
from .models import Action, Issue

router = Router(tags=["issues"])


class IssueIn(Schema):
    project_id: int
    test_id: int | None = None
    title: str
    condition: str = ""
    criteria: str = ""
    cause: str = ""
    effect: str = ""
    recommendation: str = ""
    severity: str
    status: Issue.Status = Issue.Status.OPEN
    custom: dict = {}


class IssueOut(IssueIn):
    id: int
    # The project's own words. A Business User cannot open the project to read them there.
    labels: dict[str, Label]

    @staticmethod
    def resolve_labels(issue):
        return issue.project.settings.labels


class ActionIn(Schema):
    issue_id: int
    title: str
    description: str = ""
    owner_id: int
    due_date: date


class ActionOut(ActionIn):
    id: int
    status: Action.Status
    fix_note: str
    fix_proof: str
    submitted_by_id: int | None
    rejected_reason: str


class SubmitIn(Schema):
    note: str
    proof: str = ""


class ReviewIn(Schema):
    accept: bool
    reason: str = ""


crud(router, "/issues", Issue, IssueIn, IssueOut)
crud(router, "/actions", Action, ActionIn, ActionOut)


@router.post("/tests/{int:pk}/issue-draft", response=DraftOut)
def draft_issue(request, pk: int):
    """The AI drafts an issue from a failed test. No issue is saved."""
    test = find(request.user, ControlTest, pk)
    if test.result != ControlTest.Result.FAILED:
        raise ValidationError("Only a failed test can become an issue")
    inputs = issue_writer.inputs_for(request.user, test)
    return shown(pipeline.suggest("issue_writer", inputs, request.user))


@router.post("/actions/{int:pk}/submit", response=ActionOut)
def submit_fix(request, pk: int, data: SubmitIn):
    """The fix is ready to be checked."""
    return services.submit_fix(request.user, pk, data.note, data.proof)


@router.post("/actions/{int:pk}/review", response=ActionOut)
def review_fix(request, pk: int, data: ReviewIn):
    """Accept the fix, or reject it with a reason, which opens the action again."""
    return services.review_fix(request.user, pk, data.accept, data.reason)


@router.post("/actions/{int:pk}/fix-check", response=DraftOut)
def check_fix(request, pk: int):
    """The AI says if the proof shows that the fix is done. The action does not change."""
    inputs = services.fix_to_check(request.user, pk)
    return shown(pipeline.suggest("action_checker", inputs, request.user))
