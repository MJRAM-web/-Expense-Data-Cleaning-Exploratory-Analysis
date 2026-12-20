"""Synthetic numeric regression: dummy, linear and polynomial comparison."""
from pathlib import Path
import json
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

OUT = Path(__file__).parent / "outputs"
SEED = 42


def metrics(y_true, y_pred):
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "r2": float(r2_score(y_true, y_pred)),
    }


def main():
    rng = np.random.default_rng(SEED)
    x = np.linspace(-3.0, 3.0, 120)
    y = 4.0 + 2.2 * x + 1.7 * (x ** 2) + rng.normal(0, 1.5, size=x.shape[0])
    X = x.reshape(-1, 1)
    X_dev, X_test, y_dev, y_test = train_test_split(
        X, y, test_size=0.20, random_state=SEED
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_dev, y_dev, test_size=0.25, random_state=SEED
    )
    candidates = {
        "Dummy mean baseline": DummyRegressor(strategy="mean"),
        "Linear Regression": LinearRegression(),
        "Polynomial degree 2": Pipeline([
            ("poly", PolynomialFeatures(degree=2, include_bias=False)),
            ("linear", LinearRegression()),
        ]),
    }
    comparisons = []
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        comparisons.append({"model": name, **metrics(y_val, model.predict(X_val))})
    winner = min(comparisons, key=lambda r: r["rmse"])
    final_model = candidates[winner["model"]]
    final_model.fit(X_dev, y_dev)
    report = {
        "dataset": "self-created synthetic numeric dataset",
        "n_samples": int(len(y)),
        "feature": "x (one numeric predictor)",
        "target": "y (continuous numeric response)",
        "generation": "y = 4 + 2.2*x + 1.7*x^2 + Gaussian noise (seed=42)",
        "split": {
            "development_train_validation": "75/25 of 80% development subset",
            "held_out_test": 0.20,
            "random_state": SEED,
        },
        "validation_comparison": comparisons,
        "selected_model": winner["model"],
        "held_out_test": metrics(y_test, final_model.predict(X_test)),
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "regression_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = [
        "# Regression results", "",
        f"Selected model by validation RMSE: **{winner['model']}**", "",
        "| Model | Validation MAE | Validation RMSE | Validation R² |",
        "|---|---:|---:|---:|",
    ]
    lines += [
        f"| {r['model']} | {r['mae']:.4f} | {r['rmse']:.4f} | {r['r2']:.4f} |"
        for r in comparisons
    ]
    lines += [
        "", f"Held-out test MAE: **{report['held_out_test']['mae']:.4f}**",
        f"Held-out test RMSE: **{report['held_out_test']['rmse']:.4f}**",
        f"Held-out test R²: **{report['held_out_test']['r2']:.4f}**", "",
        "The same development split is used for all candidates. The test set is not used for selection.",
    ]
    (OUT / "regression_results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return report


if __name__ == "__main__":
    main()
