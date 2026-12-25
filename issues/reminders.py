"""Emails people about their actions. The worker runs this once a day (see migration 0002)."""

from datetime import timedelta
from itertools import groupby

from django.core.mail import send_mail
from django.utils import timezone

from .models import Action

DAYS_BEFORE = 3


def send_reminders(today=None):
    """One email per person, listing their open actions that are due soon or overdue."""
    today = today or timezone.localdate()
    actions = (
        Action.objects.filter(
            status=Action.Status.OPEN,
            due_date__lte=today + timedelta(days=DAYS_BEFORE),
            owner__is_active=True,
        )
        .exclude(owner__email="")
        .exclude(last_reminded=today)  # running twice in a day does not send twice
        .select_related("owner", "issue__project")
        .order_by("owner_id", "due_date")
    )
    sent = 0
    for owner, group in groupby(actions, key=lambda action: action.owner):
        mine = list(group)
        lines = [
            f"- {a.title} ({a.issue.project.name}): "
            f"{'overdue since' if a.due_date < today else 'due'} {a.due_date}"
            for a in mine
        ]
        send_mail(
            f"openGRC: {len(mine)} action(s) need your attention",
            f"Hello {owner.first_name or owner.username},\n\n" + "\n".join(lines) + "\n",
            None,
            [owner.email],
        )
        Action.objects.filter(pk__in=[a.pk for a in mine]).update(last_reminded=today)
        sent += 1
    return sent
