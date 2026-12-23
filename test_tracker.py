"""Unit tests. They use a temporary data file, never the real expenses.csv."""

import io
import os
import tempfile
import unittest
from unittest import mock

import tracker
from expense_tracker import commands, domain, queries
from expense_tracker.repository import CsvExpenseRepository

SAMPLE = [
    {"date": "2026-11-30", "category": "Food", "amount": 0.1, "note": ""},
    {"date": "2026-12-01", "category": "Food", "amount": 0.2, "note": "a, \"b\""},
    {"date": "2026-12-03", "category": "Transport", "amount": 3.2, "note": "bus"},
]


class TrackerTestCase(unittest.TestCase):
    """Give each test a repository on a throwaway file."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repository = CsvExpenseRepository(
            os.path.join(folder.name, "expenses.csv"))

    def run_main(self, *answers):
        """Run the program with the given keyboard input; return its output."""
        with mock.patch("builtins.input", side_effect=[*answers, EOFError]), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as output:
            tracker.main(self.repository)
        return output.getvalue()


class ReportTests(TrackerTestCase):
    def test_totals_by_category(self):
        self.assertEqual(queries.totals_by_category(SAMPLE),
                         {"Food": 0.3, "Transport": 3.2})
        self.assertEqual(queries.totals_by_category([]), {})

    def test_filter_by_month(self):
        self.assertEqual(queries.filter_by_month(SAMPLE, "2026-12"), SAMPLE[1:])
        self.assertEqual(queries.filter_by_month(SAMPLE, "2025-12"), [])

    def test_month_format(self):
        self.assertTrue(domain.is_valid_month("2026-01"))
        for bad in ["", "2026", "2026-1", "2026-13", "2026-00", "2026-12-01"]:
            self.assertFalse(domain.is_valid_month(bad), bad)


class StorageTests(TrackerTestCase):
    def test_missing_file_is_created_with_header(self):
        self.assertEqual(self.repository.load(), [])
        with open(self.repository.path) as f:
            self.assertEqual(f.read().strip(), "date,category,amount,note")

    def test_save_then_load(self):
        self.repository.save(SAMPLE)
        self.assertEqual(self.repository.load(), SAMPLE)

    def test_damaged_file_is_reported_and_left_alone(self):
        damaged = "date,category,amount,note\n2026-12-01,Food,oops,\n"
        with open(self.repository.path, "w") as f:
            f.write(damaged)
        self.assertIn("bad data on line 2", self.run_main())
        with open(self.repository.path) as f:
            self.assertEqual(f.read(), damaged)


class CommandTests(TrackerTestCase):
    def test_add_validates_before_saving(self):
        with self.assertRaises(ValueError):
            commands.add_expense(self.repository, -1, "Food")
        self.assertEqual(self.repository.load(), [])

    def test_delete_refuses_a_stale_position(self):
        self.repository.save(SAMPLE)
        with self.assertRaises(ValueError):
            commands.delete_expense(self.repository, 1, SAMPLE[1])
        self.assertEqual(self.repository.load(), SAMPLE)


class MenuTests(TrackerTestCase):
    def test_add_rejects_bad_input(self):
        output = self.run_main(
            "9", "1", "abc", "nan", "inf", "-5", "0", "0.001", "12.5",
            "  ", "eating out", "lunch", "6")
        self.assertIn("Invalid choice, try again.", output)
        self.assertEqual(output.count("Please enter a number."), 3)
        self.assertEqual(output.count("Amount must be greater than 0."), 3)
        self.assertIn("Category cannot be blank.", output)
        [saved] = self.repository.load()
        self.assertEqual((saved["category"], saved["amount"], saved["note"]),
                         ("Eating Out", 12.5, "lunch"))

    def test_delete_removes_the_chosen_row(self):
        self.repository.save(SAMPLE)
        self.run_main("5", "x", "0", "4", "2", "y", "6")
        self.assertEqual(self.repository.load(), [SAMPLE[0], SAMPLE[2]])

    def test_delete_can_be_cancelled(self):
        self.repository.save(SAMPLE)
        self.run_main("5", "", "5", "1", "n", "6")
        self.assertEqual(self.repository.load(), SAMPLE)

    def test_delete_with_nothing_recorded(self):
        self.assertIn("No expenses to delete.", self.run_main("5", "6"))

    def test_bad_month_is_asked_again(self):
        self.repository.save(SAMPLE)
        output = self.run_main("4", "december", "2026-11", "6")
        self.assertIn("Please use the format YYYY-MM", output)
        self.assertIn("2026-11-30", output)
        self.assertNotIn("2026-12-03", output)

    def test_end_of_input_says_goodbye(self):
        self.assertIn("Goodbye!", self.run_main())


class WebTests(TrackerTestCase):
    def setUp(self):
        super().setUp()
        try:
            from app import create_app
        except ImportError:
            self.skipTest("Flask is not installed")
        self.client = create_app(self.repository).test_client()

    def test_empty(self):
        self.assertIn("No expenses yet.", self.client.get("/").text)

    def test_totals_and_month_filter(self):
        self.repository.save(SAMPLE)
        self.assertIn("3.50", self.client.get("/").text)
        page = self.client.get("/?month=2026-11").text
        self.assertIn("2026-11-30", page)
        self.assertNotIn("2026-12-03", page)

    def test_bad_month_shows_message(self):
        response = self.client.get("/?month=nope")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Month must look like YYYY-MM", response.text)


if __name__ == "__main__":
    unittest.main()
