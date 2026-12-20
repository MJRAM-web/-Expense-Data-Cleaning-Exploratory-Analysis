"""Boundary and regression checks for basic input validation and edge cases."""
import unittest
import numpy as np
from sklearn.linear_model import LinearRegression


def fit_checked(X, y):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    if X.size == 0 or y.size == 0:
        raise ValueError("Input data must not be empty")
    if X.ndim == 1:
        X = X.reshape(-1, 1)
    if len(X) != len(y):
        raise ValueError("X and y must have the same number of rows")
    if len(X) < 2:
        raise ValueError("At least two rows are required for this demo")
    if not np.isfinite(X).all() or not np.isfinite(y).all():
        raise ValueError("Inputs must be finite numeric values")
    return LinearRegression().fit(X, y)


class BoundaryTests(unittest.TestCase):
    def test_empty_input(self):
        with self.assertRaisesRegex(ValueError, "must not be empty"):
            fit_checked([], [])

    def test_single_item(self):
        with self.assertRaisesRegex(ValueError, "At least two rows"):
            fit_checked([[1]], [2])

    def test_zero_and_negative_values(self):
        model = fit_checked([[-1], [0], [1]], [-2, 0, 2])
        self.assertAlmostEqual(float(model.predict([[2]])[0]), 4.0, places=6)

    def test_duplicate_rows_are_accepted(self):
        model = fit_checked([[1], [1], [2], [2]], [2, 2, 4, 4])
        self.assertAlmostEqual(float(model.predict([[3]])[0]), 6.0, places=6)

    def test_mismatched_lengths(self):
        with self.assertRaisesRegex(ValueError, "same number"):
            fit_checked([[1], [2]], [1])

    def test_non_finite_value(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            fit_checked([[1], [float("nan")]], [1, 2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
