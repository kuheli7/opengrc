import unittest

from evidence.csv_reader import read_csv

HEADER = "employee_id,employee_name,exit_date\n"


class ReadCsvTests(unittest.TestCase):
    def test_good_row_is_kept(self):
        good, bad = read_csv(HEADER + "E01,Asha,\n", "employees")
        self.assertEqual((len(good), bad), (1, []))

    def test_missing_column_rejects_file(self):
        with self.assertRaises(ValueError):
            read_csv("employee_id,employee_name\nE01,Asha\n", "employees")

    def test_bad_date_is_listed(self):
        good, bad = read_csv(HEADER + "E01,Asha,01-11-2026\n", "employees")
        self.assertEqual(good, [])
        self.assertEqual(bad, [{"line": 2, "reason": "exit_date must be YYYY-MM-DD"}])

    def test_empty_name_is_listed(self):
        good, bad = read_csv(HEADER + "E01,,\n", "employees")
        self.assertEqual(bad[0]["reason"], "employee_name is empty")
