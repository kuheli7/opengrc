"""The steps an action goes through. Each step is saved in the history."""

from django.core.exceptions import ValidationError
from django.db import transaction

from accounts.permissions import require
from accounts.services import find, locked, save

from .models import Action

Status = Action.Status


@transaction.atomic
def submit_fix(user, pk, note, proof=""):
    action = locked(user, Action, pk, "submit")
    _must_be(action, Status.OPEN)
    if not note.strip():
        raise ValidationError({"note": "Say what was fixed"})
    values = {"fix_note": note, "fix_proof": proof, "submitted_by_id": user.pk}
    return save(user, action, "submitted", status=Status.SUBMITTED, **values)


@transaction.atomic
def review_fix(user, pk, accept, reason=""):
    """Accept the fix, or send the action back with a reason."""
    action = locked(user, Action, pk, "review")
    _can_be_reviewed_by(user, action)
    if accept:
        return save(user, action, "accepted", status=Status.DONE, rejected_reason="")
    if not reason.strip():
        raise ValidationError({"reason": "Say why the fix is rejected"})
    return save(user, action, "rejected", status=Status.OPEN, rejected_reason=reason)


def fix_to_check(user, pk):
    """What the AI gets about a submitted fix. Only for people who may review it."""
    require(user, "review", Action)
    action = find(user, Action, pk)
    _can_be_reviewed_by(user, action)
    if not action.fix_proof.strip():
        raise ValidationError("There is no proof to check")
    return {
        "issue": action.issue.title,
        "action": f"{action.title}\n{action.description}".strip(),
        "submitted_fix": action.fix_note,
        "evidence": action.fix_proof,
    }


def _can_be_reviewed_by(user, action):
    _must_be(action, Status.SUBMITTED)
    if action.submitted_by_id == user.pk:
        raise ValidationError("Someone else has to review your fix")


def _must_be(action, status):
    if action.status != status:
        raise ValidationError({"status": f"This action is {action.get_status_display().lower()}"})
