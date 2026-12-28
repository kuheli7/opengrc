"""One search box over the audit records the user may see."""

from django.db.models import Q
from ninja import Router, Schema

from accounts.permissions import can, records_for
from audits.models import Control, ControlTest, Objective, Project, Risk
from evidence.models import Evidence
from issues.models import Action, Issue

router = Router()
# How many of each kind to return.
LIMIT = 20
# model: (field shown as the title, other fields searched)
SEARCHED = {
    Project: ("name", ["description"]),
    Objective: ("title", ["description"]),
    Risk: ("title", ["description"]),
    Control: ("title", ["description"]),
    ControlTest: ("control__title", ["steps", "conclusion"]),
    Evidence: ("title", []),
    Issue: ("title", ["condition", "criteria", "cause", "effect", "recommendation"]),
    Action: ("title", ["description", "fix_note"]),
}


class Found(Schema):
    kind: str
    id: int
    title: str
    project_id: int


@router.get("/search", response=list[Found])
def search(request, q: str = ""):
    words = q.split()
    if not words:
        return []
    found = []
    for model, (title, others) in SEARCHED.items():
        if not can(request.user, "view", model):
            continue
        rows = records_for(request.user, model)
        for word in words:  # every word has to be there, in any of the fields
            match = Q()
            for field in [title, *others]:
                match |= Q(**{f"{field}__icontains": word})
            rows = rows.filter(match)
        path = model.PROJECT_PATH
        for row in rows.order_by("-pk").values("pk", title, *{path} - {"pk"})[:LIMIT]:
            found.append(
                {
                    "kind": model._meta.model_name,
                    "id": row["pk"],
                    "title": row[title],
                    "project_id": row[path],
                }
            )
    return found
