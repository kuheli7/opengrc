"""Signing off a control test, and cancelling the sign-off when something changes.

The rules are explained in docs/rules.md.
"""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from accounts.models import HistoryEntry, User
from accounts.services import locked, save

from .models import ControlTest, SignOff

Result = ControlTest.Result


@transaction.atomic
def sign_off(user, test_id):
    test = locked(user, ControlTest, test_id, "sign_off")
    if user.pk in performed_by(test):
        raise ValidationError("You performed this test, so someone else has to sign it off")
    if test.result == Result.NOT_CONCLUDED:
        raise ValidationError({"result": "This test has no result yet"})
    if test.result == Result.FAILED:
        if not test.issues.exists() and not test.no_issue_reason.strip():
            raise ValidationError({"no_issue_reason": "Add an issue, or say why there is none"})
    if test.sign_offs.filter(invalidated_at=None).exists():
        raise ValidationError("This test is already signed off")

    override = user.role == User.Role.ADMIN
    return save(
        user,
        SignOff(organization_id=user.organization_id),
        "signed off (admin override)" if override else "signed off",
        test_id=test.pk,
        signed_by_id=user.pk,
        admin_override=override,
    )


def performed_by(test):
    """The tester, and everyone who recorded a result in the test or its samples."""
    samples = list(test.samples.values_list("pk", flat=True))
    results = HistoryEntry.objects.filter(
        Q(model="controltest", object_id=test.pk) | Q(model="sample", object_id__in=samples),
        Q(changes__has_key="result") | Q(changes__has_key="conclusion"),
        organization_id=test.organization_id,
    )
    return {test.tester_id, *results.values_list("user_id", flat=True)}


@transaction.atomic
def cancel_sign_off(user, test, reason):
    # Wait for anyone who is signing off this test right now, so their sign-off is cancelled too.
    ControlTest.objects.select_for_update().get(pk=test.pk)
    for valid in SignOff.objects.filter(test=test, invalidated_at=None):
        save(
            user,
            valid,
            "invalidated",
            invalidated_by_id=user.pk,
            invalidated_at=timezone.now(),
            invalidated_reason=reason,
        )
