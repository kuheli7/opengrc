import unittest

from evidence.checks import duplicate_payments


def payment(payment_id, amount="500", paid="2026-12-01"):
    return {
        "payment_id": payment_id,
        "vendor_id": "V01",
        "invoice_number": "INV-10",
        "amount": amount,
        "payment_date": paid,
    }


class DuplicatePaymentTests(unittest.TestCase):
    def test_duplicate_is_flagged(self):
        flags = duplicate_payments([payment("P1"), payment("P2", amount="500.00")])
        self.assertEqual(flags[0]["payment_ids"], ["P1", "P2"])

    def test_different_amount_is_not_flagged(self):
        self.assertEqual(duplicate_payments([payment("P1"), payment("P2", amount="900")]), [])

    def test_unpaid_row_is_ignored(self):
        self.assertEqual(duplicate_payments([payment("P1"), payment("P2", paid="")]), [])
