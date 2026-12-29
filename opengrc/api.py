"""The JSON API that the Next.js app uses. Docs: http://localhost:8000/api/docs"""

from django.core.exceptions import NON_FIELD_ERRORS, PermissionDenied, ValidationError
from ninja import NinjaAPI
from ninja.security import django_auth

# auth=django_auth: every endpoint needs a login unless it says auth=None.
api = NinjaAPI(title="openGRC API", version="1", auth=django_auth)


@api.exception_handler(PermissionDenied)
def role_not_allowed(request, exc):
    return api.create_response(request, {"detail": "Your role cannot do this"}, status=403)


@api.exception_handler(ValidationError)
def not_valid(request, exc):
    """Same shape as Ninja's own 422 errors, so the frontend handles only one format."""
    errors = exc.message_dict if hasattr(exc, "error_dict") else {NON_FIELD_ERRORS: exc.messages}
    detail = [
        {"type": "value_error", "loc": [] if field == NON_FIELD_ERRORS else [field], "msg": message}
        for field, messages in errors.items()
        for message in messages
    ]
    return api.create_response(request, {"detail": detail}, status=422)


api.add_router("/auth", "accounts.api.router", tags=["auth"])
api.add_router("", "accounts.api.org_router", tags=["organization"])
api.add_router("", "config.api.router")
api.add_router("", "audits.api.router")
api.add_router("", "evidence.api.router")
api.add_router("", "issues.api.router")
api.add_router("", "reports.api.router")
api.add_router("", "ai.api.router")
api.add_router("", "opengrc.search.router", tags=["search"])
