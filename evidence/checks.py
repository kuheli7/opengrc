from collections import defaultdict  # gives new keys an empty list
from decimal import Decimal  # exact numbers for money


def make_flag(check, payment_id, reason):  # builds one flag
    return {"check": check, "payment_ids": [payment_id], "reason": reason}  # flag


def duplicate_payments(rows):  # rows from payments.csv
    groups = defaultdict(list)  # payments that look the same
    for row in rows:  # one payment at a time
        if not row["payment_date"].strip():  # no date means not paid
            continue  # skip unpaid invoices
        key = (  # what makes two payments the same
            row["vendor_id"].strip(),  # vendor
            row["invoice_number"].strip().upper(),  # invoice, any letter case
            Decimal(row["amount"]),  # so 500 equals 500.00
        )  # end of key
        groups[key].append(row["payment_id"])  # add to its group
    flags = []  # problems found
    for (vendor, invoice, amount), ids in groups.items():  # each group
        if len(ids) > 1:  # more than one is a duplicate
            reason = f"{invoice} of {amount} paid {len(ids)} times to {vendor}"  # why
            flags.append(
                {"check": "duplicate_payment", "payment_ids": ids, "reason": reason}
            )  # save
    return flags  # all problems


def unknown_vendors(payments, vendors):  # rows from both files
    known = {v["vendor_id"].strip() for v in vendors}  # valid vendor ids
    flags = []  # problems found
    for row in payments:  # one payment at a time
        vendor = row["vendor_id"].strip()  # vendor on this row
        if vendor not in known:  # not in the list
            reason = f"Vendor {vendor} is not in the vendor list"  # why
            flags.append(make_flag("unknown_vendor", row["payment_id"], reason))  # save
    return flags  # all problems


def same_person(payments):  # entry and approval by one person
    flags = []  # problems found
    for row in payments:  # one payment at a time
        entered = row["entered_by"].strip()  # who entered
        approved = row["approved_by"].strip()  # who approved
        if entered and entered == approved:  # filled in and identical
            reason = f"{entered} both entered and approved this"  # why
            flags.append(make_flag("same_person", row["payment_id"], reason))  # save
    return flags  # all problems


def paid_before_approved(payments):  # payment made too early
    flags = []  # problems found
    for row in payments:  # one payment at a time
        paid = row["payment_date"].strip()  # empty if unpaid
        approved = row["approved_date"].strip()  # empty if not approved
        if not paid:  # unpaid rows are fine
            continue  # skip
        if not approved:  # paid with no approval
            reason = f"Paid on {paid} with no approval date"  # why
        elif paid < approved:  # YYYY-MM-DD text compares correctly
            reason = f"Paid on {paid}, approved later on {approved}"  # why
        else:  # approved in time
            continue  # no problem
        flags.append(make_flag("paid_before_approved", row["payment_id"], reason))  # save
    return flags  # all problems
