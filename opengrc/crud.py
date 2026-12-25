from ninja import PatchDict, Status

from accounts.services import create, find, update, visible


def crud(router, path, model, In, Out):  # noqa: N803
    """Add the list, read, create and edit endpoints for one model.

    All checks happen in the service layer, not here.
    """
    name = path.strip("/").replace("-", "_")
    parents = [f.name for f in model._meta.fields if f.is_relation and not f.null]
    links = [f.name for f in model._meta.many_to_many]

    @router.get(path, response=list[Out], operation_id=f"list_{name}", summary="List")
    def list_all(request, project: int | None = None):
        rows = visible(request.user, model)
        if project is not None:
            rows = rows.filter(**{model.PROJECT_PATH: project})
        return rows.select_related(*parents).prefetch_related(*links)

    @router.post(path, response={201: Out}, operation_id=f"create_{name}", summary="Create")
    def create_one(request, data: In):
        return Status(201, create(request.user, model, **data.dict()))

    @router.get(path + "/{int:pk}", response=Out, operation_id=f"read_{name}", summary="Read")
    def read_one(request, pk: int):
        return find(request.user, model, pk)

    @router.patch(path + "/{int:pk}", response=Out, operation_id=f"edit_{name}", summary="Edit")
    def edit_one(request, pk: int, data: PatchDict[In]):
        return update(request.user, model, pk, **data)
