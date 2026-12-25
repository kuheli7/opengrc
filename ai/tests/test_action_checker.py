import unittest

from ai.action_checker import check_output

INPUTS = {"evidence": "A102, payroll, disabled"}


def reply(verdict="accept", quotes=("disabled",)):
    return {"verdict": verdict, "reason": "Account is off", "quotes": list(quotes)}


class CheckOutputTests(unittest.TestCase):
    def test_good_reply_passes(self):
        check_output(reply(), INPUTS)

    def test_invented_quote_fails(self):
        with self.assertRaises(ValueError):
            check_output(reply(quotes=["deleted"]), INPUTS)

    def test_unknown_verdict_fails(self):
        with self.assertRaises(ValueError):
            check_output(reply(verdict="maybe"), INPUTS)

    def test_accept_without_quote_fails(self):
        with self.assertRaises(ValueError):
            check_output(reply(quotes=[]), INPUTS)
