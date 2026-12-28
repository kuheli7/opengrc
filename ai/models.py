from django.conf import settings
from django.db import models
from pgvector.django import VectorField

from accounts.models import OrgModel
from ai.embeddings import SIZE


class Suggestion(OrgModel):
    """AI output waiting for a person. It is not an audit record."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        EDITED = "edited", "Edited"
        REJECTED = "rejected", "Rejected"
        FAILED = "failed", "Failed"

    feature = models.CharField(max_length=50)
    inputs = models.JSONField()
    output = models.JSONField(null=True, blank=True)
    error = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, models.PROTECT, null=True, blank=True, related_name="+"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.feature} ({self.status})"


class RunLog(OrgModel):
    """One row for every AI run."""

    suggestion = models.ForeignKey(
        Suggestion, models.PROTECT, null=True, blank=True, related_name="runs"
    )
    feature = models.CharField(max_length=50)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    prompt_hash = models.CharField(max_length=64, db_index=True)
    reply = models.TextField(blank=True)
    ok = models.BooleanField(default=False)
    cached = models.BooleanField(default=False)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.feature} at {self.created_at}"


class IssueEmbedding(OrgModel):
    """The vector for one issue's text, kept so it is only worked out once."""

    issue = models.OneToOneField("issues.Issue", models.CASCADE, related_name="embedding")
    text_hash = models.CharField(max_length=64)
    vector = VectorField(dimensions=SIZE)

    def __str__(self):
        return f"Embedding of issue {self.issue_id}"
