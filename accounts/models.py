from django.contrib.auth.models import AbstractUser
from django.core.serializers.json import DjangoJSONEncoder
from django.db import models


class Organization(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        PROJECT_MANAGER = "project_manager", "Project Manager"
        AUDITOR = "auditor", "Auditor"
        VIEWER = "viewer", "Viewer"
        BUSINESS_USER = "business_user", "Business User"

    # Empty only for the superuser made with createsuperuser.
    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, null=True, blank=True, related_name="users"
    )
    # Viewer is the default because it can do the least.
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.VIEWER)


class OrgQuerySet(models.QuerySet):
    def for_user(self, user):
        """Only the records of this user's organization."""
        return self.filter(organization_id=user.organization_id)


class OrgModel(models.Model):
    """Base for every record that belongs to one organization.

    Read and change these through accounts/services.py, which checks the role
    and the organization, and records history.
    """

    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="+")

    objects = OrgQuerySet.as_manager()

    class Meta:
        abstract = True

    def after_change(self, user, reason):
        """The service layer calls this after every change. Control tests, samples and
        evidence use it to cancel the sign-off."""


class HistoryEntry(OrgModel):
    """Who changed what, and when. Only services.save adds these, and nothing edits them."""

    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="+")
    event = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    object_id = models.PositiveBigIntegerField()
    project_id = models.PositiveBigIntegerField(null=True, db_index=True)
    # {"field": [old value, new value]}
    changes = models.JSONField(default=dict, encoder=DjangoJSONEncoder)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        indexes = [models.Index(fields=["model", "object_id"])]

    def __str__(self):
        return f"{self.model} {self.object_id} {self.event}"
