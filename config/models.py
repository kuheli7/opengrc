import pydantic
from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import OrgModel

from .schemas import ProjectSettings


def default_settings():
    return ProjectSettings().model_dump(mode="json")


class ProjectType(OrgModel):
    name = models.CharField(max_length=100)
    settings = models.JSONField(default=default_settings)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "name"],
                name="unique_project_type_name",
                violation_error_message="This name is already used",
            )
        ]

    def __str__(self):
        return self.name

    def clean(self):
        try:
            self.settings = ProjectSettings(**self.settings).model_dump(mode="json")
        except pydantic.ValidationError as exc:
            errors = [f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors()]
            raise ValidationError({"settings": errors}) from exc
