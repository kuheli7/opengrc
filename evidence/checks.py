from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal


def make_flag(check, payment_id, reason):
    return {"check": check, "payment_ids": [payment_id], "reason": reason}


def duplicate_payments(rows):
    groups = defaultdict(list)
    for row in rows:
        if not row["payment_date"].strip():
            continue
            key = (
                row["vendor_id"].strip(),
                row["invoice_number"].strip().upper(),
                Decimal(row["amount"]),
            )
        groups[key].append(row["payment_id"])
    flags = []
    for (vendor, invoice, amount), ids in groups.items():
        if len(ids) > 1:
            reason = f"{invoice} of {amount} paid {len(ids)} times to {vendor}"
            flags.append({"check": "duplicate_payment", "payment_ids": ids, "reason": reason})
    return flags


def unknown_vendors(payments, vendors):
    known = {v["vendor_id"].strip() for v in vendors}
    flags = []
    for row in payments:
        vendor = row["vendor_id"].strip()
        if vendor not in known:
            reason = f"Vendor {vendor} is not in the vendor list"
            flags.append(make_flag("unknown_vendor", row["payment_id"], reason))
    return flags


def same_person(payments):
    flags = []
    for row in payments:
        entered = row["entered_by"].strip()
        approved = row["approved_by"].strip()
        if entered and entered == approved:
            reason = f"{entered} both entered and approved this"
            flags.append(make_flag("same_person", row["payment_id"], reason))
    return flags


def paid_before_approved(payments):
    flags = []
    for row in payments:
        paid = row["payment_date"].strip()
        approved = row["approved_date"].strip()
        if not paid:
            continue
        if not approved:
            reason = f"Paid on {paid} with no approval date"
        elif paid < approved:
            reason = f"Paid on {paid}, approved later on {approved}"
        else:
            continue
        flags.append(make_flag("paid_before_approved", row["payment_id"], reason))
    return flags


def split_purchases(payments, limit, window_days=7):
    limit = Decimal(limit)
    vendors = defaultdict(list)
    for row in payments:
        if Decimal(row["amount"]) < limit:
            vendors[row["vendor_id"].strip()].append(row)

    flags = []
    for vendor, rows in vendors.items():
        rows.sort(key=lambda r: r["invoice_date"])
        start = 0
        while start < len(rows):
            first = date.fromisoformat(rows[start]["invoice_date"])
            last_day = first + timedelta(days=window_days)
            group = [r for r in rows[start:] if date.fromisoformat(r["invoice_date"]) <= last_day]
            invoices = {r["invoice_number"].strip().upper() for r in group}
            total = sum(Decimal(r["amount"]) for r in group)
            if len(invoices) > 1 and total > limit:
                flags.append(
                    {
                        "check": "split_purchase",
                        "payment_ids": [r["payment_id"] for r in group],
                        "reason": f"{vendor}: {len(group)} bills total {total}",
                    }
                )
                start += len(group)
            else:
                start += 1
    return flags


def leavers_with_access(employees, accounts, check_date, grace_days=0):
    check_day = date.fromisoformat(check_date)
    exits = {
        e["employee_id"].strip(): date.fromisoformat(e["exit_date"].strip())
        for e in employees
        if e["exit_date"].strip()
    }
    flags = []
    for account in accounts:
        employee = account["employee_id"].strip()
        active = account["status"].strip().lower() == "active"
        if active and employee in exits:
            if check_day > exits[employee] + timedelta(days=grace_days):
                flags.append(
                    {
                        "check": "leaver_access",
                        "account_ids": [account["account_id"]],
                        "reason": f"{employee} left on {exits[employee]}, still active",
                    }
                )
    return flags
