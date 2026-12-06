"""Stage 3-6 of the pipeline: TF-IDF features, train both models, evaluate, save the winner.

Run with: python -m src.train
"""
import json
import os

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

from src.data_processing import build_dataset

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")


def main():
    os.makedirs(MODELS_DIR, exist_ok=True)

    print("Loading and cleaning data...")
    df = build_dataset()
    print(f"Dataset ready: {len(df)} rows, {df['fraudulent'].sum()} fraudulent")

    X_train, X_test, y_train, y_test = train_test_split(
        df["combined_text"], df["fraudulent"], test_size=0.2, random_state=42, stratify=df["fraudulent"]
    )

    print("Fitting TF-IDF vectorizer...")
    vectorizer = TfidfVectorizer(max_features=20000, ngram_range=(1, 2), stop_words="english")
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    models = {
        "logistic_regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "random_forest": RandomForestClassifier(
            n_estimators=300, class_weight="balanced", random_state=42, n_jobs=-1
        ),
    }

    results = {}
    best_name, best_f1 = None, -1

    for name, model in models.items():
        print(f"\nTraining {name}...")
        model.fit(X_train_vec, y_train)
        preds = model.predict(X_test_vec)
        probs = model.predict_proba(X_test_vec)[:, 1]

        f1 = f1_score(y_test, preds)
        results[name] = {
            "precision": precision_score(y_test, preds),
            "recall": recall_score(y_test, preds),
            "f1": f1,
            "roc_auc": roc_auc_score(y_test, probs),
            "confusion_matrix": confusion_matrix(y_test, preds).tolist(),
            "classification_report": classification_report(y_test, preds, output_dict=True),
        }
        print(f"=== {name} ===")
        print(classification_report(y_test, preds, digits=3))

        if f1 > best_f1:
            best_name, best_f1 = name, f1

    joblib.dump(vectorizer, os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"))
    joblib.dump(models["logistic_regression"], os.path.join(MODELS_DIR, "logistic_regression.pkl"))
    joblib.dump(models["random_forest"], os.path.join(MODELS_DIR, "random_forest.pkl"))
    joblib.dump(best_name, os.path.join(MODELS_DIR, "best_model_name.pkl"))

    with open(os.path.join(MODELS_DIR, "metrics.json"), "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nBest model by F1: {best_name} ({best_f1:.4f})")
    print(f"Artifacts saved to {MODELS_DIR}/")


if __name__ == "__main__":
    main()
