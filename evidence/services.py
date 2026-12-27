from django.core.exceptions import ValidationError
from django.db import transaction

from accounts.permissions import require
from accounts.services import create, find, visible
from audits.models import ControlTest

from . import checks
from .csv_reader import read_csv
from .models import Evidence, Flag


def read_files(files):
    rows, bad_rows = {}, []
    for kind, file in files.items():
        try:
            rows[kind], bad = read_csv(file.read().decode("utf-8-sig"), kind)
        except (ValueError, UnicodeDecodeError) as error:
            raise ValidationError({kind: str(error)}) from error
        bad_rows += [{"file": kind, **row} for row in bad]
    return rows, bad_rows


def find_problems(rows, project):
    settings = project.settings
    found = []
    if "payments" in rows:
        payments = rows["payments"]
        found += checks.duplicate_payments(payments)
        found += checks.same_person(payments)
        found += checks.paid_before_approved(payments)
        found += checks.split_purchases(payments, settings.split_limit, settings.split_window_days)
        if "vendors" in rows:
            found += checks.unknown_vendors(payments, rows["vendors"])
    if "employees" in rows and "accounts" in rows:
        if not project.check_date:
            raise ValidationError("Set the project's check date first")
        found += checks.leavers_with_access(
            rows["employees"],
            rows["accounts"],
            project.check_date.isoformat(),
            settings.leaver_grace_days,
        )
    return found


@transaction.atomic
def run_checks(user, test_id, files):
    require(user, "create", Flag)
    test = find(user, ControlTest, test_id)
    rows, bad_rows = read_files(files)
    if "payments" not in rows and not {"employees", "accounts"} <= set(rows):
        raise ValidationError("Upload payments, or both employees and accounts")
    problems = find_problems(rows, test.project)

    for kind, file in files.items():
        create(user, Evidence, test_id=test.pk, title=f"CSV check: {kind}", file=file)

    known = {(f.check_name, tuple(f.records)) for f in visible(user, Flag).filter(test=test)}
    flags = []
    for problem in problems:
        records = problem.get("payment_ids") or problem["account_ids"]
        if (problem["check"], tuple(records)) in known:
            continue
        values = {
            "test_id": test.pk,
            "check_name": problem["check"],
            "records": records,
            "reason": problem["reason"],
            "check_date": test.project.check_date,
        }
        flags.append(create(user, Flag, **values))
    return flags, bad_rows
