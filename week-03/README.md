# Week 03 — Supervised Prediction Comparison

A reproducible mini-lab comparing supervised classification and regression models using scikit-learn. The assignment uses built-in teaching data and a small self-created synthetic regression dataset. It does not claim performance on any unrelated real-world deployment.

## Run

Python 3.10+ recommended. From the repository root:

```bash
python -m pip install -r week-03/requirements.txt
python week-03/run_all.py
```

## Tasks completed

- Wine classification using Logistic Regression, KNN and SVM; each classifier uses StandardScaler inside a Pipeline.
- Model selection on a training/validation split, followed by one evaluation on a held-out test set.
- Synthetic numeric regression comparing DummyRegressor, LinearRegression and a degree-2 polynomial pipeline on the same development split.
- Separate supplied-input walkthrough with fictional values embedded in code.
- Six boundary tests covering empty input, a single row, zero/negative values, duplicate rows, mismatched lengths and non-finite values.
- Generated JSON and Markdown outputs are stored in `outputs/`.

## Data provenance and definitions

- Classification: built-in `sklearn.datasets.load_wine` (178 observations, 13 numeric features, three class labels). Features are the wine measurements; target is the cultivar class.
- Regression: 120 deterministic synthetic rows generated in `regression.py`; feature is numeric `x`, target is continuous numeric `y = 4 + 2.2x + 1.7x² + noise`.
- Walkthrough: fictional study-hours and quiz-score values embedded in `walkthrough/sample_walkthrough.py`.

Classification predicts a category because its target consists of class labels. Regression predicts a number because its target is continuous.

## Results

See `outputs/classification_results.md` and `outputs/regression_results.md`. With the fixed seed, Logistic Regression was selected for classification (held-out accuracy 0.9722), and degree-2 Polynomial Regression was selected for regression (held-out R² 0.9367).

## Limits

The wine dataset is a small teaching dataset; the regression data is synthetic. A single split is instructional, not comprehensive evidence of generalisation. The results must not be presented as performance on a real financial or other deployed system.
