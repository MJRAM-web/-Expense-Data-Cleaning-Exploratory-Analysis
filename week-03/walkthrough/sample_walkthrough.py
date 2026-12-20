"""Separate reproduction of the small supplied-input walkthrough (fictional data)."""
from pathlib import Path
import json
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

OUT = Path(__file__).resolve().parents[1] / "outputs"


def main():
    # Fictional walkthrough inputs: study hours -> quiz score.
    X = np.array([[1.0], [2.0], [3.0], [4.0], [5.0], [6.0]])
    y = np.array([42.0, 49.0, 58.0, 64.0, 72.0, 79.0])
    model = LinearRegression().fit(X, y)
    pred = model.predict(X)
    result = {
        "provenance": "self-created fictional walkthrough values embedded in code",
        "feature": "study_hours",
        "target": "quiz_score",
        "intercept": float(model.intercept_),
        "coefficient": float(model.coef_[0]),
        "training_mae": float(mean_absolute_error(y, pred)),
        "example_prediction_for_7_hours": float(model.predict(np.array([[7.0]]))[0]),
        "observation": (
            "The predicted quiz score rises with study hours in this tiny illustrative sample; "
            "this association is fictional and is not evidence of causation."
        ),
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "walkthrough_results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    main()
