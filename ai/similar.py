"""Finds past issues that mean nearly the same thing. No Groq, nothing leaves the machine."""

import hashlib

from pgvector.django import CosineDistance

from accounts.permissions import records_for, require
from ai import embeddings
from ai.models import IssueEmbedding
from issues.models import Issue


def issue_text(title, condition):
    return f"{title}. {condition}".strip()


def _refresh(issues, embed):
    """Embed the issues that are new or were edited since last time."""
    saved = dict(
        IssueEmbedding.objects.filter(issue__in=issues).values_list("issue_id", "text_hash")
    )
    stale = []
    for issue in issues:
        text = issue_text(issue.title, issue.condition)
        digest = hashlib.sha256(f"{embeddings.MODEL}\n{text}".encode()).hexdigest()
        if saved.get(issue.pk) != digest:
            stale.append((issue, text, digest))
    if not stale:
        return
    for (issue, _, digest), vector in zip(stale, embed([t for _, t, _ in stale]), strict=True):
        IssueEmbedding.objects.update_or_create(
            issue=issue,
            defaults={
                "organization_id": issue.organization_id,
                "text_hash": digest,
                "vector": vector,
            },
        )


def similar_issues(user, issue, limit=3, embed=None):
    """The closest other issues this user may see, best first."""
    require(user, "view", Issue)
    embed = embed or embeddings.embed
    others = records_for(user, Issue).exclude(pk=issue.pk)
    _refresh([issue, *others], embed)
    target = IssueEmbedding.objects.get(issue=issue).vector
    found = (
        IssueEmbedding.objects.for_user(user)
        .filter(issue__in=others)
        .order_by(CosineDistance("vector", target), "issue_id")[:limit]
    )
    return [row.issue for row in found.select_related("issue")]
