"""Error analysis on the held-out test set: ROC curve plus the postings the model gets most wrong.

Run with: python -m src.error_analysis   (needs data/fake_job_postings.csv)
Writes models/error_analysis.json and deliverables/roc.png.
"""
import json
import os

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score, roc_curve

from src.data_processing import build_dataset
from src.train import MODELS_DIR, split_data

ROOT = os.path.dirname(MODELS_DIR)


def main():
    df = build_dataset()
    _, _, X_test, _, _, y_test = split_data(df)
    vec = joblib.load(os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"))
    name = joblib.load(os.path.join(MODELS_DIR, "best_model_name.pkl"))
    model = joblib.load(os.path.join(MODELS_DIR, f"{name}.pkl"))
    prob = model.predict_proba(vec.transform(X_test))[:, 1]
    pred = prob >= 0.5

    fpr, tpr, _ = roc_curve(y_test, prob)
    plt.figure(figsize=(4.5, 4))
    plt.plot(fpr, tpr, label=f"AUC = {roc_auc_score(y_test, prob):.3f}")
    plt.plot([0, 1], [0, 1], "--", color="gray")
    plt.xlabel("False positive rate")
    plt.ylabel("True positive rate")
    plt.title("ROC curve, test set")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(ROOT, "deliverables", "roc.png"), dpi=150)

    def snippet(text):
        return text[:160]

    rows = list(zip(X_test, y_test, prob))
    missed = sorted([r for r in rows if r[1] == 1 and r[2] < 0.5], key=lambda r: r[2])[:5]
    false_alarms = sorted([r for r in rows if r[1] == 0 and r[2] >= 0.5], key=lambda r: -r[2])[:5]
    out = {
        "missed_frauds_total": int(((y_test == 1) & ~pred).sum()),
        "false_alarms_total": int(((y_test == 0) & pred).sum()),
        "missed_frauds_examples": [{"fraud_probability": round(float(p), 3), "text": snippet(t)} for t, _, p in missed],
        "false_alarm_examples": [{"fraud_probability": round(float(p), 3), "text": snippet(t)} for t, _, p in false_alarms],
    }
    with open(os.path.join(MODELS_DIR, "error_analysis.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
