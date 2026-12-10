from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, ConfusionMatrixDisplay
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / "data" / "reviews.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs"
LABELS = ["negative", "neutral", "positive"]


def load_reviews(path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Load and validate labelled reviews from a CSV file."""
    frame = pd.read_csv(path)
    required = {"review", "sentiment"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    frame = frame[["review", "sentiment"]].copy()
    frame["review"] = frame["review"].fillna("").astype(str).str.strip()
    frame["sentiment"] = frame["sentiment"].fillna("").astype(str).str.strip().str.lower()
    frame = frame[(frame["review"] != "") & (frame["sentiment"] != "")]
    invalid = sorted(set(frame["sentiment"]) - set(LABELS))
    if invalid:
        raise ValueError(f"Unsupported sentiment labels: {invalid}. Use {LABELS}.")
    if frame.empty:
        raise ValueError("No valid labelled reviews were found.")
    counts = frame["sentiment"].value_counts()
    too_small = [label for label in LABELS if counts.get(label, 0) < 2]
    if too_small:
        raise ValueError(f"At least two records per sentiment class are required: {too_small}")
    return frame.reset_index(drop=True)


def build_model() -> Pipeline:
    """Build a TF-IDF + Logistic Regression text classifier."""
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=5000,
        )),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42, C=3.0)),
    ])


def train_and_evaluate(frame: pd.DataFrame, output_dir: str | Path = OUTPUT_DIR) -> dict:
    """Evaluate on a held-out split, then fit a final model on all available data."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    x_train, x_test, y_train, y_test = train_test_split(
        frame["review"], frame["sentiment"],
        test_size=0.25,
        random_state=42,
        stratify=frame["sentiment"],
    )
    evaluation_model = build_model()
    evaluation_model.fit(x_train, y_train)
    predictions = evaluation_model.predict(x_test)

    accuracy = float(accuracy_score(y_test, predictions))
    report = classification_report(
        y_test, predictions, labels=LABELS, output_dict=True, zero_division=0
    )
    report_text = classification_report(
        y_test, predictions, labels=LABELS, zero_division=0
    )
    matrix = confusion_matrix(y_test, predictions, labels=LABELS)

    metrics = {
        "records_used": int(len(frame)),
        "training_records": int(len(x_train)),
        "test_records": int(len(x_test)),
        "accuracy": accuracy,
        "labels": LABELS,
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
        "data_provenance": "Self-created synthetic educational review dataset.",
    }
    (output_path / "evaluation_metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    (output_path / "classification_report.txt").write_text(
        f"Held-out accuracy: {accuracy:.4f}\n\n{report_text}", encoding="utf-8"
    )

    display = ConfusionMatrixDisplay(confusion_matrix=matrix, display_labels=LABELS)
    display.plot(cmap="Blues", values_format="d")
    plt.title("Sentiment Classifier – Confusion Matrix")
    plt.tight_layout()
    plt.savefig(output_path / "confusion_matrix.png", dpi=160)
    plt.close()

    counts = frame["sentiment"].value_counts().reindex(LABELS, fill_value=0)
    plt.figure(figsize=(7, 4))
    bars = plt.bar(counts.index, counts.values)
    plt.title("Training Dataset – Sentiment Distribution")
    plt.xlabel("Sentiment")
    plt.ylabel("Number of Reviews")
    plt.bar_label(bars, padding=3)
    plt.tight_layout()
    plt.savefig(output_path / "sentiment_distribution.png", dpi=160)
    plt.close()

    final_model = build_model()
    final_model.fit(frame["review"], frame["sentiment"])
    return {"model": final_model, "metrics": metrics}


def predict_reviews(model: Pipeline, reviews: list[str]) -> pd.DataFrame:
    """Predict a sentiment label and class probabilities for each review."""
    cleaned = [str(review).strip() for review in reviews]
    if not cleaned or any(not review for review in cleaned):
        raise ValueError("Provide at least one non-empty review.")
    predictions = model.predict(cleaned)
    probabilities = model.predict_proba(cleaned)
    classes = list(model.named_steps["classifier"].classes_)
    rows = []
    for review, label, scores in zip(cleaned, predictions, probabilities):
        row = {"review": review, "predicted_sentiment": label}
        row.update({f"probability_{name}": float(scores[classes.index(name)]) for name in LABELS})
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Three-class AI sentiment analyzer using TF-IDF and Logistic Regression.")
    parser.add_argument("--text", help="A single review to classify.")
    parser.add_argument("--input-csv", help="CSV containing a 'review' column for batch prediction.")
    parser.add_argument("--output-csv", default=str(OUTPUT_DIR / "predictions.csv"))
    args = parser.parse_args()

    try:
        frame = load_reviews()
        result = train_and_evaluate(frame)
        model = result["model"]

        if args.text is not None:
            output = predict_reviews(model, [args.text])
            print(output.to_string(index=False))
        elif args.input_csv:
            input_frame = pd.read_csv(args.input_csv)
            if "review" not in input_frame.columns:
                raise ValueError("Input CSV must contain a 'review' column.")
            output = predict_reviews(model, input_frame["review"].fillna("").tolist())
            Path(args.output_csv).parent.mkdir(parents=True, exist_ok=True)
            output.to_csv(args.output_csv, index=False)
            print(f"Predictions saved to: {Path(args.output_csv).resolve()}")
        else:
            demo_reviews = [
                "I absolutely love the quality and friendly service.",
                "The product is broken and I am very disappointed.",
                "The item arrived today and works as described.",
            ]
            output = predict_reviews(model, demo_reviews)
            output.to_csv(OUTPUT_DIR / "sample_predictions.csv", index=False)
            print("Held-out accuracy:", f"{result['metrics']['accuracy']:.4f}")
            print("\nSample predictions:")
            print(output[["review", "predicted_sentiment"]].to_string(index=False))
            print(f"\nEvaluation files saved in: {OUTPUT_DIR}")
        return 0
    except (OSError, ValueError, KeyError) as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
