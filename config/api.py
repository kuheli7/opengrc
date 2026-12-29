from ninja import PatchDict, Router, Schema, Status

from accounts.services import create, find, update, visible

from .models import ProjectType
from .schemas import ProjectSettings

router = Router(tags=["config"])


class ProjectTypeIn(Schema):
    name: str
    settings: ProjectSettings = ProjectSettings()


class ProjectTypeOut(ProjectTypeIn):
    id: int


@router.get("/project-types", response=list[ProjectTypeOut])
def list_project_types(request):
    return visible(request.user, ProjectType)


@router.post("/project-types", response={201: ProjectTypeOut})
def create_project_type(request, data: ProjectTypeIn):
    return Status(201, create(request.user, ProjectType, **data.model_dump(mode="json")))


@router.get("/project-types/{int:pk}", response=ProjectTypeOut)
def read_project_type(request, pk: int):
    return find(request.user, ProjectType, pk)


@router.patch("/project-types/{int:pk}", response=ProjectTypeOut)
def edit_project_type(request, pk: int, data: PatchDict[ProjectTypeIn]):
    """Settings you leave out stay as they are. A setting you send replaces the old one."""
    if data.get("settings") is not None:
        incoming_settings = data["settings"]

        incoming_settings = ProjectSettings.model_validate(incoming_settings).model_dump(
            mode="json", exclude_unset=True
        )

        data["settings"] = {
            **find(request.user, ProjectType, pk).settings,
            **incoming_settings,
        }

    return update(request.user, ProjectType, pk, **data)
