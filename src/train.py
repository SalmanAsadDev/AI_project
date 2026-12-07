"""Stage 3-6 of the pipeline: TF-IDF features, train both models, evaluate, save the winner.

Data is split 60/20/20 into train / validation / test (stratified, duplicates removed first).
The validation set picks the settings and the winning model; the test set is scored once at the end.

Run with: python -m src.train   (needs data/fake_job_postings.csv)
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
LR_C_VALUES = [1, 3, 10, 30, 100]


def scores(model, X, y):
    preds = model.predict(X)
    return {
        "precision": precision_score(y, preds),
        "recall": recall_score(y, preds),
        "f1": f1_score(y, preds),
        "roc_auc": roc_auc_score(y, model.predict_proba(X)[:, 1]),
        "confusion_matrix": confusion_matrix(y, preds).tolist(),
        "classification_report": classification_report(y, preds, output_dict=True),
    }


def split_data(df):
    """60/20/20 stratified split (fixed seed), shared with src/error_analysis.py so it sees the same test set."""
    X_rest, X_test, y_rest, y_test = train_test_split(
        df["combined_text"], df["fraudulent"], test_size=0.2, random_state=42, stratify=df["fraudulent"]
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_rest, y_rest, test_size=0.25, random_state=42, stratify=y_rest
    )
    return X_train, X_val, X_test, y_train, y_val, y_test


def main():
    os.makedirs(MODELS_DIR, exist_ok=True)

    print("Loading and cleaning data...")
    raw_rows = len(build_dataset(drop_duplicates=False))
    df = build_dataset()
    print(f"Dataset ready: {len(df)} rows ({raw_rows - len(df)} duplicates removed), {df['fraudulent'].sum()} fraudulent")

    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)

    print("Fitting TF-IDF vectorizer (training data only)...")
    vectorizer = TfidfVectorizer(max_features=20000, ngram_range=(1, 2), stop_words="english")
    X_train_vec = vectorizer.fit_transform(X_train)
    X_val_vec = vectorizer.transform(X_val)
    X_test_vec = vectorizer.transform(X_test)

    # Validation F1 picks the Logistic Regression strength C, then the winning model.
    best_lr, best_lr_f1 = None, -1
    for c in LR_C_VALUES:
        lr = LogisticRegression(C=c, max_iter=1000, class_weight="balanced").fit(X_train_vec, y_train)
        f1 = f1_score(y_val, lr.predict(X_val_vec))
        print(f"LR C={c}: validation F1 {f1:.3f}")
        if f1 > best_lr_f1:
            best_lr, best_lr_f1 = lr, f1
    rf = RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=42, n_jobs=-1)
    rf.fit(X_train_vec, y_train)
    rf_f1 = f1_score(y_val, rf.predict(X_val_vec))
    print(f"Random Forest: validation F1 {rf_f1:.3f}")

    models = {"logistic_regression": (best_lr, best_lr_f1), "random_forest": (rf, rf_f1)}
    best_name = max(models, key=lambda name: models[name][1])

    results = {}
    for name, (model, val_f1) in models.items():
        results[name] = {"val_f1": val_f1, **scores(model, X_test_vec, y_test)}
        print(f"\n=== {name} (test set) ===")
        print(classification_report(y_test, model.predict(X_test_vec), digits=3))
    results["logistic_regression"]["C"] = best_lr.C
    results["best_model"] = best_name
    results["data"] = {
        "rows_before_dedup": raw_rows, "rows": len(df), "duplicates_removed": raw_rows - len(df),
        "fraud_rows": int(df["fraudulent"].sum()), "train": len(X_train), "validation": len(X_val),
        "test": len(X_test), "test_fraud": int(y_test.sum()),
    }

    # Only the selected model is saved: the app never loads the other one.
    for old in ("logistic_regression.pkl", "random_forest.pkl"):
        path = os.path.join(MODELS_DIR, old)
        if os.path.exists(path):
            os.remove(path)
    joblib.dump(vectorizer, os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"))
    joblib.dump(models[best_name][0], os.path.join(MODELS_DIR, f"{best_name}.pkl"))
    joblib.dump(best_name, os.path.join(MODELS_DIR, "best_model_name.pkl"))
    with open(os.path.join(MODELS_DIR, "metrics.json"), "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nBest model by validation F1: {best_name}")
    print(f"Artifacts saved to {MODELS_DIR}/")


if __name__ == "__main__":
    main()
