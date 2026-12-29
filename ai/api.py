from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404
from ninja import Router, Schema

from accounts.permissions import records_for, require
from ai import pipeline, report_summary
from ai.models import RunLog, Suggestion
from ai.similar import similar_issues
from issues.models import Issue

router = Router()


class SimilarIssue(Schema):
    id: int
    project_id: int
    title: str
    severity: str
    status: str


@router.get("/issues/{issue_id}/similar", response=list[SimilarIssue], tags=["ai"])
def similar(request, issue_id: int):
    require(request.user, "view", Issue)
    issue = get_object_or_404(records_for(request.user, Issue), pk=issue_id)
    return similar_issues(request.user, issue)


class DraftIn(Schema):
    feature: str
    inputs: dict


class ReviewIn(Schema):
    accept: bool
    edited: dict | None = None


class DraftOut(Schema):
    id: int
    feature: str
    status: str
    output: dict | None
    error: str


class RunOut(Schema):
    id: int
    feature: str
    user: str
    ok: bool
    cached: bool
    error: str
    suggestion_id: int | None
    status: str | None
    created_at: str


def shown(suggestion):
    """The report summary has placeholders for counts, which the code fills in."""
    output = suggestion.output
    if suggestion.feature == "report_summary" and output and suggestion.status != "edited":
        facts = report_summary.count_facts(suggestion.inputs)
        output = {key: report_summary.fill(text, facts) for key, text in output.items()}
    return {
        "id": suggestion.pk,
        "feature": suggestion.feature,
        "status": suggestion.status,
        "output": output,
        "error": suggestion.error,
    }


def find(user, suggestion_id):
    """Another organization's draft is "not found"."""
    suggestion = get_object_or_404(Suggestion.objects.for_user(user), pk=suggestion_id)
    pipeline.require_role(user, suggestion.feature)
    return suggestion


@router.post("/ai/drafts", response=DraftOut, tags=["ai"])
def create_draft(request, data: DraftIn):
    if data.feature not in pipeline.FEATURES:
        raise Http404
    return shown(pipeline.suggest(data.feature, data.inputs, request.user))


@router.get("/ai/drafts/{draft_id}", response=DraftOut, tags=["ai"])
def get_draft(request, draft_id: int):
    return shown(find(request.user, draft_id))


@router.post("/ai/drafts/{draft_id}/review", response=DraftOut, tags=["ai"])
def review_draft(request, draft_id: int, data: ReviewIn):
    suggestion = find(request.user, draft_id)
    try:
        pipeline.review(suggestion, request.user, data.accept, data.edited)
    except ValueError as error:
        raise ValidationError(str(error)) from error
    return shown(suggestion)


@router.get("/ai/runs", response=list[RunOut], tags=["ai"])
def run_log(request):
    """The latest AI runs of the user's organization."""
    require(request.user, "view", Issue)
    if request.user.role == request.user.Role.BUSINESS_USER:
        raise PermissionDenied
    runs = RunLog.objects.for_user(request.user).select_related("user", "suggestion")
    return [
        {
            "id": run.pk,
            "feature": run.feature,
            "user": run.user.username,
            "ok": run.ok,
            "cached": run.cached,
            "error": run.error,
            "suggestion_id": run.suggestion_id,
            "status": run.suggestion.status if run.suggestion else None,
            "created_at": run.created_at.isoformat(),
        }
        for run in runs.order_by("-id")[:100]
    ]
