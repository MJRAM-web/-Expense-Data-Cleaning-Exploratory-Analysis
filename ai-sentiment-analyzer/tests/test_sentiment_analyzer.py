import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sentiment_analyzer import load_reviews, train_and_evaluate, predict_reviews, LABELS

PROJECT = Path(__file__).resolve().parents[1]


class SentimentAnalyzerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_reviews(PROJECT / "data" / "reviews.csv")
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.result = train_and_evaluate(cls.data, cls.temp_dir.name)

    @classmethod
    def tearDownClass(cls):
        cls.temp_dir.cleanup()

    def test_dataset_has_three_classes(self):
        self.assertEqual(set(self.data["sentiment"].unique()), set(LABELS))

    def test_dataset_has_at_least_two_rows_per_class(self):
        self.assertTrue((self.data["sentiment"].value_counts() >= 2).all())

    def test_prediction_returns_valid_label(self):
        result = predict_reviews(self.result["model"], ["I love this excellent product."])
        self.assertIn(result.loc[0, "predicted_sentiment"], LABELS)

    def test_probabilities_are_between_zero_and_one(self):
        result = predict_reviews(self.result["model"], ["The service was average."])
        probs = [result.loc[0, f"probability_{label}"] for label in LABELS]
        self.assertTrue(all(0 <= value <= 1 for value in probs))
        self.assertAlmostEqual(sum(probs), 1.0, places=5)

    def test_empty_review_is_rejected(self):
        with self.assertRaises(ValueError):
            predict_reviews(self.result["model"], ["   "])

    def test_bad_label_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.csv"
            pd.DataFrame({"review": ["ok", "bad", "fine"],
                          "sentiment": ["positive", "negative", "mixed"]}).to_csv(path, index=False)
            with self.assertRaises(ValueError):
                load_reviews(path)

    def test_metrics_and_charts_are_created(self):
        self.assertIn("accuracy", self.result["metrics"])
        self.assertTrue((Path(self.temp_dir.name) / "confusion_matrix.png").exists())
        self.assertTrue((Path(self.temp_dir.name) / "evaluation_metrics.json").exists())


if __name__ == "__main__":
    unittest.main()
