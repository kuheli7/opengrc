from django.contrib.auth.models import AbstractUser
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

    In views, always look records up like this, so that another
    organization's record gives "not found" (404):

        get_object_or_404(Project.objects.for_user(request.user), pk=pk)
    """

    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="+")

    objects = OrgQuerySet.as_manager()

    class Meta:
        abstract = True
