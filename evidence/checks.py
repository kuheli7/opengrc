

def make_flag(check, payment_id, reason):  # builds one flag
    return {"check": check, "payment_ids": [payment_id], "reason": reason}  # flag


def unknown_vendors(payments, vendors):  # rows from both CSV files
    known = {v["vendor_id"].strip() for v in vendors}  # all valid vendor ids
    flags = []  # problems found
    for row in payments:  # one payment at a time
        vendor = row["vendor_id"].strip()  # vendor on this row
        if vendor not in known:  # not in the vendor list
            reason = f"Vendor {vendor} is not in the vendor list"  # explanation
            flags.append(make_flag("unknown_vendor", row["payment_id"], reason))  # save
    return flags  # all problems


def same_person(payments):  # entry and approval by one person
    flags = []  # problems found
    for row in payments:  # one payment at a time
        entered = row["entered_by"].strip()  # who entered it
        approved = row["approved_by"].strip()  # who approved it
        if entered and entered == approved:  # filled in and identical
            reason = f"{entered} both entered and approved this"  # explanation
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
            reason = f"Paid on {paid} with no approval date"  # explanation
        elif paid < approved:  # YYYY-MM-DD text compares correctly
            reason = f"Paid on {paid}, approved later on {approved}"  # explanation
        else:  # approved on or before payment
            continue  # no problem
        flags.append(make_flag("paid_before_approved", row["payment_id"], reason))  # save
    return flags  # all problems