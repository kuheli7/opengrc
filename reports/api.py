from django.http import HttpResponse
from django.utils.text import slugify
from ninja import Router

from accounts.permissions import require
from accounts.services import find
from ai import pipeline, report_summary
from ai.api import DraftOut, shown
from audits.models import Project

from .exports import excel, word

router = Router(tags=["reports"])
OFFICE = "application/vnd.openxmlformats-officedocument."


@router.get("/projects/{int:pk}/export.xlsx")
def export_excel(request, pk: int):
    """All tables of the project, one per sheet."""
    project = find(request.user, Project, pk)
    return _download(project, "xlsx", "spreadsheetml.sheet", excel(request.user, project))


@router.get("/projects/{int:pk}/export.docx")
def export_word(request, pk: int):
    """The audit report."""
    project = find(request.user, Project, pk)
    return _download(project, "docx", "wordprocessingml.document", word(request.user, project))


@router.post("/projects/{int:pk}/summary-draft", response=DraftOut)
def draft_summary(request, pk: int):
    """The AI drafts the report summary. The project does not change."""
    require(request.user, "edit", Project)  # only for people who can save the summary
    project = find(request.user, Project, pk)
    inputs = report_summary.inputs_for(request.user, project)
    return shown(pipeline.suggest("report_summary", inputs, request.user))


def _download(project, ending, kind, content):
    response = HttpResponse(content, content_type=OFFICE + kind)
    name = slugify(project.name) or "project"
    response["Content-Disposition"] = f'attachment; filename="{name}.{ending}"'
    return response
