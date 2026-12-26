"""Project -> Objectives -> Risks and Controls -> Control tests on samples.

Every model has a `project`, and PROJECT_PATH says how to filter by it.
FIXED fields cannot change after the record is created.
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import OrgModel
from config.models import ProjectType
from config.schemas import ProjectSettings, check_choice, check_custom


class Project(OrgModel):
    class Status(models.TextChoices):
        PLANNING = "planning", "Planning"
        TESTING = "testing", "Testing"
        REPORTING = "reporting", "Reporting"
        CLOSED = "closed", "Closed"

    PROJECT_PATH = "pk"
    FIXED = ("project_type",)

    project_type = models.ForeignKey(ProjectType, on_delete=models.PROTECT)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNING)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    # The leavers check uses this date instead of today, so its results do not change every day.
    check_date = models.DateField(null=True, blank=True)
    # The summary at the top of the report. A person writes it, or accepts an AI draft.
    summary_overview = models.TextField(blank=True, help_text="How the audit went")
    summary_main_issues = models.TextField(blank=True, help_text="The most serious open issues")
    summary_next_steps = models.TextField(blank=True, help_text="What still has to be done")
    custom = models.JSONField(default=dict, blank=True)
    # Copied from the project type when the project is created, and never changed after that.
    type_name = models.CharField(max_length=100, default="", editable=False)
    own_settings = models.JSONField(default=dict, editable=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self._state.adding:
            self.type_name = self.project_type.name
            self.own_settings = self.project_type.settings
        super().save(*args, **kwargs)

    @property
    def project(self):
        return self

    @property
    def settings(self):
        """Screens, exports and AI prompts read settings from here, never from the project type.
        Later changes to the type then only affect new projects."""
        copied = self.project_type.settings if self._state.adding else self.own_settings
        return ProjectSettings(**copied)

    def clean(self):
        check_custom(self.settings, "project", self.custom)
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "The end date is before the start date"})


class Objective(OrgModel):
    PROJECT_PATH = "project"
    FIXED = ("project",)

    project = models.ForeignKey(Project, on_delete=models.PROTECT, related_name="objectives")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title


class Risk(OrgModel):
    PROJECT_PATH = "objective__project"
    FIXED = ("objective",)

    objective = models.ForeignKey(Objective, on_delete=models.PROTECT, related_name="risks")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    rating = models.CharField(max_length=50)
    custom = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title

    @property
    def project(self):
        return self.objective.project

    def clean(self):
        check_choice("rating", self.rating, self.project.settings.risk_ratings)
        check_custom(self.project.settings, "risk", self.custom)


class Control(OrgModel):
    """One control can cover several risks. Together they form the risk control matrix."""

    PROJECT_PATH = "project"
    FIXED = ("project",)

    project = models.ForeignKey(Project, on_delete=models.PROTECT, related_name="controls")
    risks = models.ManyToManyField(Risk, related_name="controls", blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, models.PROTECT, null=True, blank=True, related_name="+"
    )
    custom = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title

    def clean(self):
        check_custom(self.project.settings, "control", self.custom)


class ControlTest(OrgModel):
    """One test of a control in one testing round."""

    class Result(models.TextChoices):
        NOT_CONCLUDED = "not_concluded", "Not concluded"
        PASSED = "passed", "Passed"
        FAILED = "failed", "Failed"

    PROJECT_PATH = "control__project"
    FIXED = ("control",)

    control = models.ForeignKey(Control, on_delete=models.PROTECT, related_name="tests")
    round = models.CharField(max_length=100)
    steps = models.TextField(blank=True)
    # What to check on every sample, for example ["Approved before payment"]
    attributes = models.JSONField(default=list, blank=True)
    tester = models.ForeignKey(
        settings.AUTH_USER_MODEL, models.PROTECT, null=True, blank=True, related_name="+"
    )
    result = models.CharField(max_length=20, choices=Result.choices, default=Result.NOT_CONCLUDED)
    conclusion = models.TextField(blank=True)
    # A failed test needs an issue, or a reason why there is none.
    no_issue_reason = models.TextField(blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.control} ({self.round})"

    @property
    def project(self):
        return self.control.project

    def clean(self):
        check_choice("round", self.round, self.project.settings.rounds)
        if self.result != self.Result.NOT_CONCLUDED and not self.conclusion.strip():
            raise ValidationError({"conclusion": "Write a conclusion for this result"})

    def after_change(self, user, reason):
        from .services import cancel_sign_off

        cancel_sign_off(user, self, reason)


class Sample(OrgModel):
    class Result(models.TextChoices):
        NOT_TESTED = "not_tested", "Not tested"
        PASSED = "passed", "Passed"
        EXCEPTION = "exception", "Exception"

    PROJECT_PATH = "test__control__project"
    FIXED = ("test",)

    test = models.ForeignKey(ControlTest, on_delete=models.PROTECT, related_name="samples")
    reference = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    result = models.CharField(max_length=20, choices=Result.choices, default=Result.NOT_TESTED)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.reference

    @property
    def project(self):
        return self.test.project

    def after_change(self, user, reason):
        self.test.after_change(user, reason)


class SignOff(OrgModel):
    """A manager agrees with a finished test. Cancelled sign-offs are kept, never deleted."""

    PROJECT_PATH = "test__control__project"

    test = models.ForeignKey(ControlTest, on_delete=models.PROTECT, related_name="sign_offs")
    signed_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    signed_at = models.DateTimeField(auto_now_add=True)
    admin_override = models.BooleanField(default=False)
    invalidated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, models.PROTECT, null=True, blank=True, related_name="+"
    )
    invalidated_at = models.DateTimeField(null=True, blank=True)
    invalidated_reason = models.TextField(blank=True)

    class Meta:
        ordering = ["-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["test"],
                condition=models.Q(invalidated_at=None),
                name="one_valid_sign_off_per_test",
            )
        ]

    def __str__(self):
        return f"{self.test} signed off by {self.signed_by}"

    @property
    def project(self):
        return self.test.project
