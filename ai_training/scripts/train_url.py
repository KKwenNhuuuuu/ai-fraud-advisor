
from pathlib import Path
import json
from datetime import datetime

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

BASE = Path("ai_training/datasets/processed")
MODEL_DIR = Path("backend/models/url_classifier")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

FILES = {
    "train": BASE / "url_train.csv",
    "validation": BASE / "url_validation.csv",
    "test": BASE / "url_test.csv",
}

def load_data(path):
    df = pd.read_csv(path)

    required = {"url", "label"}
    if not required.issubset(df.columns):
        raise ValueError(f"Missing columns in {path}")

    df = df.dropna(subset=["url", "label"]).copy()
    df["url"] = df["url"].astype(str)
    df["label"] = df["label"].astype(int)

    if not set(df["label"].unique()).issubset({0, 1}):
        raise ValueError(f"Invalid labels in {path}")

    return df


train = load_data(FILES["train"])
val = load_data(FILES["validation"])

X_train = train["url"]
y_train = train["label"]

X_val = val["url"]
y_val = val["label"]

models = {
    "logistic_regression": Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                analyzer="char",
                ngram_range=(2, 5),
                min_df=1,
                max_features=100000,
                sublinear_tf=True,
                lowercase=True,
            ),
        ),
        (
            "classifier",
            LogisticRegression(
                class_weight="balanced",
                max_iter=3000,
                C=1.0,
                random_state=42,
            ),
        ),
    ]),
    "linear_svc": Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                analyzer="char",
                ngram_range=(2, 5),
                min_df=1,
                max_features=100000,
                sublinear_tf=True,
                lowercase=True,
            ),
        ),
        (
            "classifier",
            LinearSVC(
                class_weight="balanced",
                C=1.0,
                random_state=42,
            ),
        ),
    ]),
}


def evaluate(model, X, y):
    pred = model.predict(X)

    return {
        "accuracy": round(accuracy_score(y, pred), 4),
        "precision_scam": round(
            precision_score(y, pred, pos_label=1, zero_division=0), 4
        ),
        "recall_scam": round(
            recall_score(y, pred, pos_label=1, zero_division=0), 4
        ),
        "f1_scam": round(
            f1_score(y, pred, pos_label=1, zero_division=0), 4
        ),
        "confusion_matrix": confusion_matrix(
            y, pred, labels=[0, 1]
        ).tolist(),
    }


results = {}

for name, model in models.items():
    print(f"\n===== TRAINING {name} =====")

    model.fit(X_train, y_train)
    metrics = evaluate(model, X_val, y_val)

    results[name] = metrics

    print("Validation metrics:")
    print(json.dumps(metrics, indent=2))

# Select model by Scam F1.
best_name = max(
    results,
    key=lambda name: results[name]["f1_scam"],
)

best_model = models[best_name]

model_path = MODEL_DIR / "url_classifier.joblib"
joblib.dump(best_model, model_path)

report = {
    "created_at": datetime.now().isoformat(timespec="seconds"),
    "model_type": best_name,
    "feature": "TF-IDF character n-grams (2-5)",
    "label_policy": "SMS_WEAK_LABEL",
    "training_samples": len(train),
    "validation_samples": len(val),
    "validation_metrics": results,
    "selection_metric": "validation_scam_f1",
    "test_evaluated": False,
}

report_path = MODEL_DIR / "evaluation_report.json"
report_path.write_text(
    json.dumps(report, indent=2, ensure_ascii=False),
    encoding="utf-8",
)

print("\n===== MODEL SELECTION =====")
print("Selected:", best_name)
print("Model saved:", model_path)
print("Report saved:", report_path)
print("\nTest set has NOT been used.")
