import hashlib

from django.core.exceptions import ValidationError
from django.db import models

from accounts.models import OrgModel
from audits.models import ControlTest, Sample


class Evidence(OrgModel):
    PROJECT_PATH = "test__control__project"
    FIXED = ("test",)

    test = models.ForeignKey(ControlTest, on_delete=models.PROTECT, related_name="evidence")
    sample = models.ForeignKey(
        Sample, on_delete=models.PROTECT, null=True, blank=True, related_name="evidence"
    )
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="evidence/")
    sha256 = models.CharField(max_length=64, blank=True, editable=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.title

    @property
    def project(self):
        return self.test.project

    def clean(self):
        if self.sample and self.sample.test_id != self.test_id:
            raise ValidationError({"sample": "This sample belongs to another test"})
        if self.file and not self.file._committed:
            digest = hashlib.sha256()
            for chunk in self.file.chunks():
                digest.update(chunk)
            self.sha256 = digest.hexdigest()

    def after_change(self, user, reason):
        self.test.after_change(user, reason)


class Flag(OrgModel):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        CONFIRMED = "confirmed", "Confirmed"
        REJECTED = "rejected", "Rejected"

    PROJECT_PATH = "test__control__project"
    FIXED = ("test",)

    test = models.ForeignKey(ControlTest, on_delete=models.PROTECT, related_name="flags")
    check_name = models.CharField(max_length=40)
    records = models.JSONField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    rejection_reason = models.TextField(blank=True)
    check_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.check_name}: {self.reason}"

    @property
    def project(self):
        return self.test.project

    def clean(self):
        if self.status == self.Status.REJECTED and not self.rejection_reason.strip():
            raise ValidationError({"rejection_reason": "Say why you reject this flag"})

    def after_change(self, user, reason):
        self.test.after_change(user, reason)
