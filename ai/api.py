from django.shortcuts import get_object_or_404
from ninja import Router, Schema

from accounts.permissions import records_for, require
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
