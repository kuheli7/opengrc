"""Made-up payment data for Kestrel Supply Co., with planted problems."""

import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

CHECK_DATE = "2026-12-01"
SPLIT_LIMIT = 50000


def build(seed):
    rng = random.Random(seed)
    staff = [f"E{n:03}" for n in range(1, 21)]
    vendors = [{"vendor_id": f"V{n:03}", "vendor_name": f"Vendor {n}"} for n in range(1, 41)]
    free = [v["vendor_id"] for v in vendors]
    rng.shuffle(free)
    payments = []
    used = {}

    def day(offset):
        return date(2026, 1, 5) + timedelta(days=offset)

    def pay(vendor, when, amount, **changes):
        n = len(payments) + 1
        entered, approver = rng.sample(staff, 2)
        row = {
            "payment_id": f"P{n:04}",
            "vendor_id": vendor,
            "invoice_number": f"INV-{n:05}",
            "invoice_date": when.isoformat(),
            "amount": f"{amount:.2f}",
            "entered_by": entered,
            "approved_by": approver,
            "approved_date": (when + timedelta(days=2)).isoformat(),
            "payment_date": (when + timedelta(days=10)).isoformat(),
        }
        row.update(changes)
        payments.append(row)
        return row

    def plain(vendor=None):
        # Invoices of one vendor are 20 days apart, so normal rows never look split.
        vendor = vendor or rng.choice(free[:30])
        used[vendor] = used.get(vendor, -1) + 1
        return pay(vendor, day(used[vendor] * 20), rng.randint(1000, 40000))

    for _ in range(150):
        plain()

    # Each planted case gets its own vendor, so cases never mix.
    spare = iter(free[30:])
    key = {}

    dup = []
    for lower in (False, True):
        first = plain(next(spare))
        number = first["invoice_number"]
        copy = pay(first["vendor_id"], day(0), float(first["amount"]))
        copy["invoice_number"] = number.lower() if lower else number
        dup += [first["payment_id"], copy["payment_id"]]
    key["duplicate_payment"] = dup
    # Near miss: the second copy was never paid.
    first = plain(next(spare))
    copy = pay(first["vendor_id"], day(0), float(first["amount"]), payment_date="")
    copy["invoice_number"] = first["invoice_number"]

    key["unknown_vendor"] = [plain(v)["payment_id"] for v in ("V901", "V902")]

    same = [plain(), plain()]
    for row in same:
        row["approved_by"] = row["entered_by"]
    key["same_person"] = [r["payment_id"] for r in same]

    late, missing, same_day, unpaid = plain(), plain(), plain(), plain()
    paid_on = date.fromisoformat(late["payment_date"])
    late["approved_date"] = (paid_on + timedelta(days=3)).isoformat()
    missing["approved_date"] = missing["approved_by"] = ""
    same_day["approved_date"] = same_day["payment_date"]
    unpaid["approved_date"] = unpaid["approved_by"] = unpaid["payment_date"] = ""
    key["paid_before_approved"] = [late["payment_id"], missing["payment_id"]]

    split = []
    for gaps, amount in (([0, 3], 30000), ([0, 4, 7], 20000)):
        vendor = next(spare)
        split += [pay(vendor, day(g), amount)["payment_id"] for g in gaps]
    key["split_purchase"] = split
    # Near misses: 8 days apart, and a total exactly equal to the limit.
    for gaps, amount in (([0, 8], 30000), ([0, 2], 25000)):
        vendor = next(spare)
        for g in gaps:
            pay(vendor, day(g), amount)

    employees = [
        {"employee_id": e, "employee_name": f"Employee {e[1:]}", "exit_date": ""} for e in staff
    ]
    exits = {"E001": "2026-09-30", "E002": "2026-11-15", "E003": "2026-10-31", "E004": CHECK_DATE}
    for person in employees:
        person["exit_date"] = exits.get(person["employee_id"], "")
    accounts = [
        {
            "account_id": f"A{n:03}",
            "employee_id": e,
            "system_name": rng.choice(["ERP", "Payroll", "Email"]),
            # E003 is a leaver whose account was correctly disabled.
            "status": "disabled" if e == "E003" else "active",
        }
        for n, e in enumerate(staff, 1)
    ]
    key["leaver_access"] = ["A001", "A002"]

    tables = {
        "payments": payments,
        "vendors": vendors,
        "employees": employees,
        "accounts": accounts,
    }
    return tables, key


def write(seed, out_dir):
    out = Path(out_dir)
    (out / "data").mkdir(parents=True, exist_ok=True)
    (out / "answer_keys").mkdir(exist_ok=True)
    tables, key = build(seed)
    for name, rows in tables.items():
        with open(out / "data" / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    answers = {"check_date": CHECK_DATE, "split_limit": SPLIT_LIMIT, "flags": key}
    (out / "answer_keys" / "checks.json").write_text(json.dumps(answers, indent=2))
