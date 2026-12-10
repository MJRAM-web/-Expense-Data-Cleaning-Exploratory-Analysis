# AI Sentiment Analyzer – CODTECH Python Programming Internship

## Project overview
This project classifies written reviews into **positive**, **negative**, or **neutral** sentiment. It uses TF-IDF to convert text into numeric features and Logistic Regression to predict a sentiment label. Pandas manages the review dataset, and Matplotlib generates evaluation charts.

## Project structure
- `sentiment_analyzer.py` — data validation, model training, evaluation, prediction and command-line interface.
- `data/reviews.csv` — 360 synthetic labelled review examples (120 per class).
- `sample_input.csv` — example batch prediction input.
- `outputs/evaluation_metrics.json` — held-out evaluation metrics.
- `outputs/classification_report.txt` — precision, recall, F1-score and accuracy.
- `outputs/confusion_matrix.png` and `outputs/sentiment_distribution.png` — charts generated when the script runs.
- `outputs/sample_predictions.csv` — example predictions.
- `tests/test_sentiment_analyzer.py` — normal and boundary tests.

## Data provenance
The 360 labelled examples are self-created synthetic educational review sentences generated from controlled sentence patterns with deterministic indexing. They do not contain real customer data and are not copied from an external benchmark dataset. Because examples are templated, the held-out score is a code-demonstration result and must not be interpreted as real-world model performance.

## Requirements
- Python 3.9+
- pandas
- scikit-learn
- matplotlib

## Installation
Run from this project folder:

```bash
python -m pip install -r requirements.txt
```

## Run the evaluation and sample demo

```bash
python sentiment_analyzer.py
```

The program creates evaluation reports, charts, and sample predictions in `outputs/`.

## Predict one review

```bash
python sentiment_analyzer.py --text "The product quality is excellent and I am happy."
```

## Predict from a CSV file
The input file must contain a column named `review`:

```bash
python sentiment_analyzer.py --input-csv sample_input.csv --output-csv outputs/predictions.csv
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Methodology
1. Load and validate the labelled review data.
2. Split records into a stratified 75% training set and 25% held-out test set.
3. Convert text into unigram and bigram TF-IDF features.
4. Train Logistic Regression on the training set.
5. Report held-out accuracy, precision, recall and F1-score, and create a confusion matrix.
6. Train a final pipeline on all labelled examples for demo and user predictions.
7. Return predicted class probabilities with each sentiment label.

## Actual run and observation
The fixed 75/25 split contains 270 training examples and 90 test examples. On this synthetic set, the held-out accuracy is 0.9889 (98.89%). One sample review, “The item arrived today and works as described,” is classified as positive even though a reader could view it as neutral. This demonstrates that predictions can be sensitive to the training vocabulary and sentence patterns.

## Limitations
- The dataset is synthetic and templated; the high held-out score does not show generalization to real customer language.
- Real reviews may contain sarcasm, mixed opinions, spelling errors, slang, domain-specific language or multiple languages.
- TF-IDF and Logistic Regression are a conventional baseline, not a deep language model.
- The training data is small and manually designed; do not present this result as production accuracy.
- This local script does not send user reviews to a third-party service.

## Responsible use
Use only reviews you are permitted to process. Do not include personal or sensitive information in submitted sample data. Treat predictions as model estimates, not objective facts.
