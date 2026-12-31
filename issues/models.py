from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import OrgModel, User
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

        old_test_id = Issue.objects.get(pk=self.pk).test_id if self.pk else None
        if old_test_id and old_test_id != self.test_id:
            # Wait for anyone signing off the old test or moving another issue from it.
            old = ControlTest.objects.select_for_update().get(pk=old_test_id)
            if (
                old.result == ControlTest.Result.FAILED
                and not old.no_issue_reason.strip()
                and old.sign_offs.filter(invalidated_at=None).exists()
                and not old.issues.exclude(pk=self.pk).exists()
            ):
                labels = self.project.settings.labels
                test = labels["test"].one.lower()
                issue = labels["issue"].one.lower()
                message = f"This {test} is signed off. Link another {issue} or give a reason."
                raise ValidationError({"test_id": message})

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

    def clean(self):
        old = Action.objects.get(pk=self.pk) if self.pk else None
        if not old:
            issue = Issue.objects.select_for_update().get(pk=self.issue_id)
            if issue.status == Issue.Status.CLOSED:
                name = issue.project.settings.labels["issue"].one.lower()
                raise ValidationError(f"Open the {name} again first")
        elif old.status == self.Status.DONE:
            # Accepting a fix sets the status to done. Only block later edits.
            name = self.project.settings.labels["action"].one.lower()
            raise ValidationError(f"This {name} is already done")

        if not old or old.owner_id != self.owner_id:
            if self.owner.role == User.Role.VIEWER:
                raise ValidationError({"owner_id": "Choose someone who can submit a fix"})
