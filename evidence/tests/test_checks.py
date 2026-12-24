import unittest  # testing tool

from evidence.checks import duplicate_payments  # function under test


def payment(payment_id, amount="500", paid="2026-12-01"):  # sample row
    return {
        "payment_id": payment_id,
        "vendor_id": "V01",
        "invoice_number": "INV-10",
        "amount": amount,
        "payment_date": paid,
    }  # row


class DuplicatePaymentTests(unittest.TestCase):  # group of tests
    def test_duplicate_is_flagged(self):  # problem case
        flags = duplicate_payments([payment("P1"), payment("P2", amount="500.00")])  # run
        self.assertEqual(flags[0]["payment_ids"], ["P1", "P2"])  # both reported

    def test_different_amount_is_not_flagged(self):  # normal case
        self.assertEqual(
            duplicate_payments([payment("P1"), payment("P2", amount="900")]), []
        )  # none

    def test_unpaid_row_is_ignored(self):  # not paid yet
        self.assertEqual(duplicate_payments([payment("P1"), payment("P2", paid="")]), [])  # none
