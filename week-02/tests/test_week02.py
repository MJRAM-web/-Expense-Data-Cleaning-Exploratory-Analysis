import sys
from pathlib import Path
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main


class StudyTimeStatisticsTests(unittest.TestCase):
    def test_eight_daily_observations(self):
        self.assertEqual(len(main.study_hours), 8)
        self.assertEqual(len(main.quiz_marks), 8)

    def test_mean_and_median(self):
        self.assertAlmostEqual(float(np.mean(main.study_hours)), 2.8125)
        self.assertAlmostEqual(float(np.median(main.study_hours)), 2.75)

    def test_population_and_sample_variance(self):
        self.assertAlmostEqual(float(np.var(main.study_hours, ddof=0)), 1.55859375)
        self.assertAlmostEqual(float(np.var(main.study_hours, ddof=1)), 1.78125)

    def test_small_vector_dot_product(self):
        self.assertEqual(float(np.dot([1, 2, 3], [4, 5, 6])), 32.0)

    def test_correlation_is_defined_for_varying_vectors(self):
        corr = main.safe_pearson_correlation(main.study_hours, main.quiz_marks)
        self.assertIsNotNone(corr)
        self.assertGreater(corr, 0.99)

    def test_constant_vector_correlation_is_undefined(self):
        constant = [5, 5, 5, 5, 5, 5, 5, 5]
        self.assertIsNone(main.safe_pearson_correlation(constant, main.quiz_marks))

    def test_outlier_moves_mean_and_variance_but_not_median(self):
        original = main.descriptive_statistics(main.study_hours)
        changed = main.study_hours.copy()
        changed[-1] = 25
        outlier = main.descriptive_statistics(changed)
        self.assertGreater(outlier["mean"], original["mean"])
        self.assertGreater(outlier["population_variance_ddof_0"], original["population_variance_ddof_0"])
        self.assertEqual(outlier["median"], original["median"])

    def test_gradient_descent_both_rates_reduce_loss(self):
        result_001 = main.gradient_descent(main.study_hours, main.quiz_marks, 0.01, 500)
        result_01 = main.gradient_descent(main.study_hours, main.quiz_marks, 0.1, 500)
        self.assertLess(result_001[3], result_001[2][0])
        self.assertLess(result_01[3], result_01[2][0])
        self.assertAlmostEqual(result_001[3], result_01[3], places=3)


if __name__ == "__main__":
    unittest.main()
