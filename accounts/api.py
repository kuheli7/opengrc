from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from ninja import Router, Schema, Status
from ninja.errors import HttpError
from ninja.utils import check_csrf

from .models import User

router = Router()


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
