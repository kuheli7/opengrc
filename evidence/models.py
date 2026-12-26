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

    def after_change(self, user, reason):
        self.test.after_change(user, reason)
