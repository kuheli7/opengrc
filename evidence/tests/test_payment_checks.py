import unittest  # testing tool

from evidence.checks import paid_before_approved, same_person, unknown_vendors  # tested

ROW = {  # one problem row used by all tests
    "payment_id": "P1",  # row id
    "vendor_id": "V99",  # not a known vendor
    "entered_by": "E05",  # entered by E05
    "approved_by": "E05",  # approved by the same person
    "approved_date": "2026-12-05",  # approved after payment
    "payment_date": "2026-12-03",  # paid first
}  # end of row


class PaymentCheckTests(unittest.TestCase):  # group of tests
    def test_unknown_vendor(self):  # V99 is not in the list
        self.assertEqual(len(unknown_vendors([ROW], [{"vendor_id": "V01"}])), 1)  # flag

    def test_same_person(self):  # same id twice
        self.assertEqual(len(same_person([ROW])), 1)  # flag

    def test_paid_before_approved(self):  # dates in wrong order
        self.assertEqual(len(paid_before_approved([ROW])), 1)  # flag

    def test_unpaid_is_not_flagged(self):  # no payment yet
        row = {**ROW, "payment_date": "", "approved_date": ""}  # unpaid copy
        self.assertEqual(paid_before_approved([row]), [])  # no flag
