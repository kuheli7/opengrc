from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import OrgModel
from audits.models import ControlTest, Project
from config.schemas import check_choice, check_custom


class Issue(OrgModel):
    """A problem the audit found."""

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"

    PROJECT_PATH = "project"
    FIXED = ("project",)

    project = models.ForeignKey(Project, on_delete=models.PROTECT, related_name="issues")
    # The failed test it came from. Empty if it was found another way.
    test = models.ForeignKey(
        ControlTest, models.PROTECT, null=True, blank=True, related_name="issues"
    )
    title = models.CharField(max_length=200)
    condition = models.TextField(blank=True, help_text="What we found")
    criteria = models.TextField(blank=True, help_text="What should happen")
    cause = models.TextField(blank=True, help_text="Why it happened")
    effect = models.TextField(blank=True, help_text="Why it matters")
    recommendation = models.TextField(blank=True, help_text="What to do about it")
    severity = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    custom = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title

    def clean(self):
        check_choice("severity", self.severity, self.project.settings.severities)
        check_custom(self.project.settings, "issue", self.custom)
        if self.test and self.test.project != self.project:
            raise ValidationError({"test": "This test belongs to another project"})
        if self.pk and self.status == self.Status.CLOSED:
            if self.actions.exclude(status=Action.Status.DONE).exists():
                actions = self.project.settings.labels["action"].many.lower()
                raise ValidationError({"status": f"Finish all its {actions} first"})


class Action(OrgModel):
    """What someone will do to fix an issue: open -> submitted -> done, or back to open."""

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        SUBMITTED = "submitted", "Submitted"
        DONE = "done", "Done"

    PROJECT_PATH = "issue__project"
    FIXED = ("issue",)

    issue = models.ForeignKey(Issue, on_delete=models.PROTECT, related_name="actions")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="actions")
    due_date = models.DateField()

    # Only issues/services.py changes these.
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    fix_note = models.TextField(blank=True, help_text="What was done")
    fix_proof = models.TextField(blank=True, help_text="A record that shows it was done")
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, models.PROTECT, null=True, blank=True, related_name="+"
    )
    rejected_reason = models.TextField(blank=True)
    last_reminded = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["due_date", "id"]

    def __str__(self):
        return self.title

    @property
    def project(self):
        return self.issue.project
