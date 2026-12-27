from datetime import datetime

from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from ninja import Router, Schema, Status
from ninja.errors import HttpError
from ninja.utils import check_csrf

from .models import HistoryEntry, User
from .permissions import permissions_of, require
from .services import visible

router = Router()
org_router = Router()


class LoginIn(Schema):
    username: str
    password: str


class OrganizationOut(Schema):
    id: int
    name: str


class UserOut(Schema):
    id: int
    username: str
    first_name: str
    last_name: str
    role: User.Role
    organization: OrganizationOut | None
    # For example {"risk": ["view", "create", "edit"]}
    permissions: dict[str, list[str]]

    @staticmethod
    def resolve_permissions(user):
        return permissions_of(user)


class CsrfOut(Schema):
    csrf_token: str


@router.get("/csrf", auth=None, response=CsrfOut)
def csrf(request):
    """Call this once before logging in. It also sets the csrftoken cookie."""
    return {"csrf_token": get_token(request)}


@router.post("/login", auth=None, response=UserOut)
def log_in(request, data: LoginIn):
    # Endpoints with auth=None skip the CSRF check, so it is done here.
    if check_csrf(request):
        raise HttpError(403, "CSRF check failed")
    user = authenticate(request, username=data.username, password=data.password)
    if user is None:
        raise HttpError(401, "Wrong username or password")
    login(request, user)
    return user


@router.post("/logout", response={204: None})
def log_out(request):
    logout(request)
    return Status(204, None)


@router.get("/me", response=UserOut)
def me(request):
    return request.user


class PersonOut(Schema):
    id: int
    username: str
    first_name: str
    last_name: str
    role: User.Role


class HistoryOut(Schema):
    id: int
    event: str
    model: str
    object_id: int
    project_id: int | None
    changes: dict
    created_at: datetime
    user: PersonOut


@org_router.get("/users", response=list[PersonOut])
def list_users(request):
    """The people in your organization, for choosing an owner or tester."""
    require(request.user, "view", User)
    people = User.objects.filter(organization_id=request.user.organization_id, is_active=True)
    return people.order_by("username")


@org_router.get("/history", response=list[HistoryOut])
def list_history(
    request, project: int | None = None, model: str | None = None, object_id: int | None = None
):
    """Who changed what, newest first. Shows up to 200 entries."""
    wanted = {"project_id": project, "model": model, "object_id": object_id}
    entries = visible(request.user, HistoryEntry).select_related("user")
    return entries.filter(**{k: v for k, v in wanted.items() if v is not None})[:200]
