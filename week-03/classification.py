"""Wine classification: compare scaled Logistic Regression, KNN and SVM."""
from pathlib import Path
import json
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix

OUT = Path(__file__).parent / "outputs"
SEED = 42


def main():
    data = load_wine()
    X, y = data.data, data.target
    X_dev, X_test, y_dev, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=SEED
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_dev, y_dev, test_size=0.25, stratify=y_dev, random_state=SEED
    )
    candidates = {
        "Logistic Regression": Pipeline([
            ("scale", StandardScaler()),
            ("model", LogisticRegression(max_iter=3000, random_state=SEED)),
        ]),
        "KNN (k=5)": Pipeline([
            ("scale", StandardScaler()),
            ("model", KNeighborsClassifier(n_neighbors=5)),
        ]),
        "SVM (RBF)": Pipeline([
            ("scale", StandardScaler()),
            ("model", SVC(kernel="rbf", C=1.0)),
        ]),
    }
    results = []
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_val)
        results.append({
            "model": name,
            "validation_accuracy": float(accuracy_score(y_val, pred)),
            "validation_macro_f1": float(f1_score(y_val, pred, average="macro")),
        })
    winner = max(results, key=lambda r: (r["validation_accuracy"], r["validation_macro_f1"]))
    final_model = candidates[winner["model"]]
    final_model.fit(X_dev, y_dev)
    test_pred = final_model.predict(X_test)
    report = {
        "dataset": "scikit-learn wine (built-in)",
        "n_samples": int(X.shape[0]),
        "n_features": int(X.shape[1]),
        "classes": data.target_names.tolist(),
        "split": {
            "development_train_validation": "75/25 of 80% development subset",
            "held_out_test": 0.20,
            "random_state": SEED,
        },
        "validation_comparison": results,
        "selected_model": winner["model"],
        "held_out_test": {
            "accuracy": float(accuracy_score(y_test, test_pred)),
            "macro_f1": float(f1_score(y_test, test_pred, average="macro")),
            "confusion_matrix": confusion_matrix(y_test, test_pred).tolist(),
            "classification_report": classification_report(
                y_test, test_pred, target_names=data.target_names,
                output_dict=True, zero_division=0
            ),
        },
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "classification_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = [
        "# Classification results", "",
        f"Selected model: **{report['selected_model']}**", "",
        "| Model | Validation accuracy | Validation macro-F1 |",
        "|---|---:|---:|",
    ]
    lines += [
        f"| {r['model']} | {r['validation_accuracy']:.4f} | {r['validation_macro_f1']:.4f} |"
        for r in results
    ]
    lines += [
        "", f"Held-out test accuracy: **{report['held_out_test']['accuracy']:.4f}**",
        f"Held-out test macro-F1: **{report['held_out_test']['macro_f1']:.4f}**", "",
        "The held-out test subset was not used to choose the classifier.",
    ]
    (OUT / "classification_results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return report


if __name__ == "__main__":
    main()
