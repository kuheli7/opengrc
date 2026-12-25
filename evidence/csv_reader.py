import csv
import io
from datetime import date
from decimal import Decimal, InvalidOperation

COLUMNS = {
    "payments": [
        "payment_id",
        "vendor_id",
        "invoice_number",
        "invoice_date",
        "amount",
        "entered_by",
        "approved_by",
        "approved_date",
        "payment_date",
    ],
    "vendors": ["vendor_id", "vendor_name"],
    "employees": ["employee_id", "employee_name", "exit_date"],
    "accounts": ["account_id", "employee_id", "system_name", "status"],
}
MAY_BE_EMPTY = {"approved_by", "approved_date", "payment_date", "exit_date"}
DATES = {"invoice_date", "approved_date", "payment_date", "exit_date"}


def read_csv(text, kind):
    reader = csv.DictReader(io.StringIO(text.lstrip("\ufeff")))
    missing = [c for c in COLUMNS[kind] if c not in (reader.fieldnames or [])]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    good, bad = [], []
    for row in reader:
        clean = {c: (row[c] or "").strip() for c in COLUMNS[kind]}
        problem = find_problem(clean)
        if problem:
            bad.append({"line": reader.line_num, "reason": problem})
        else:
            good.append(clean)
    return good, bad


def find_problem(row):
    for column, value in row.items():
        if not value:
            if column not in MAY_BE_EMPTY:
                return f"{column} is empty"
        elif column in DATES and not is_date(value):
            return f"{column} must be YYYY-MM-DD"
        elif column == "amount" and not is_amount(value):
            return "amount must be a plain number"
        elif column == "status" and value.lower() not in ("active", "disabled"):
            return "status must be active or disabled"
    return ""


def is_date(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def is_amount(value):
    try:
        return Decimal(value).is_finite()
    except InvalidOperation:
        return False
