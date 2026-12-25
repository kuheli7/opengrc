import unittest

from evidence.checks import leavers_with_access, split_purchases


def bill(number, day):
    return {
        "payment_id": f"P{number}",
        "vendor_id": "V01",
        "invoice_number": f"INV-{number}",
        "invoice_date": day,
        "amount": "6000",
    }


STAFF = [{"employee_id": "E05", "exit_date": "2026-11-01"}]
ACCOUNTS = [{"account_id": "A1", "employee_id": "E05", "status": "active"}]


class SplitAndLeaverTests(unittest.TestCase):
    def test_split_is_flagged(self):
        rows = [bill(1, "2026-12-01"), bill(2, "2026-12-03")]
        self.assertEqual(len(split_purchases(rows, "10000")), 1)

    def test_far_apart_is_not_flagged(self):
        rows = [bill(1, "2026-12-01"), bill(2, "2026-12-20")]
        self.assertEqual(split_purchases(rows, "10000"), [])

    def test_later_bill_is_not_missed(self):
        rows = [bill(1, "2026-12-01"), bill(2, "2026-12-06"), bill(3, "2026-12-10")]
        flags = split_purchases(rows, "10000")
        self.assertEqual([f["payment_ids"] for f in flags], [["P1", "P2"], ["P2", "P3"]])

    def test_leaver_is_flagged(self):
        flags = leavers_with_access(STAFF, ACCOUNTS, "2026-12-24")
        self.assertEqual(flags[0]["account_ids"], ["A1"])

    def test_grace_period_is_respected(self):
        flags = leavers_with_access(STAFF, ACCOUNTS, "2026-11-05", grace_days=7)
        self.assertEqual(flags, [])
