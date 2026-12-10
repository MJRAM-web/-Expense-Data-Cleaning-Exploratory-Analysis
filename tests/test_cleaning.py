import sys
from pathlib import Path
import unittest
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import clean_expenses, analyze_expenses


class ExpenseCleaningTests(unittest.TestCase):
    def test_normal_case_removes_duplicate_and_fills_missing(self):
        raw = pd.DataFrame([
            ["2026-01-01", " food ", 100, "meal"],
            ["2026-01-01", " food ", 100, "meal"],
            ["2026-01-02", None, None, "unknown category and amount"],
        ], columns=["date", "category", "amount", "description"])
        cleaned = clean_expenses(raw)
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(cleaned.loc[0, "category"], "Food")
        self.assertEqual(cleaned.loc[1, "category"], "Uncategorized")
        self.assertEqual(cleaned.loc[1, "amount"], 100)

    def test_boundary_zero_amount_is_retained(self):
        raw = pd.DataFrame([
            ["2026-01-01", "Transport", 0, "free ride"],
            ["2026-01-02", "Food", 20, "snack"],
        ], columns=["date", "category", "amount", "description"])
        cleaned = clean_expenses(raw)
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(cleaned.loc[0, "amount"], 0)

    def test_negative_amount_is_removed(self):
        raw = pd.DataFrame([
            ["2026-01-01", "Food", -5, "invalid negative"],
            ["2026-01-02", "Food", 20, "valid"],
        ], columns=["date", "category", "amount", "description"])
        cleaned = clean_expenses(raw)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned.loc[0, "amount"], 20)

    def test_all_amounts_missing_uses_zero_fallback(self):
        raw = pd.DataFrame([
            ["2026-01-01", "Food", None, "missing"],
        ], columns=["date", "category", "amount", "description"])
        cleaned = clean_expenses(raw)
        self.assertEqual(cleaned.loc[0, "amount"], 0)

    def test_missing_required_column_raises_error(self):
        raw = pd.DataFrame({"date": ["2026-01-01"], "amount": [10]})
        with self.assertRaises(ValueError):
            clean_expenses(raw)

    def test_category_totals(self):
        cleaned = pd.DataFrame({
            "category": ["Food", "Food", "Travel"],
            "amount": [10, 15, 20]
        })
        totals = analyze_expenses(cleaned)
        self.assertEqual(totals.loc[totals["category"] == "Food", "total_expense"].iloc[0], 25)


if __name__ == "__main__":
    unittest.main()
