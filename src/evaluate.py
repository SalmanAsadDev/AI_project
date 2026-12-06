"""Extra evidence for the report: 5-fold cross-validation of the chosen Logistic Regression setup.

Run with: python -m src.evaluate   (needs data/fake_job_postings.csv; writes models/evaluation.json)
It is run twice: on the de-duplicated data (honest) and with duplicates kept (shows the leakage).
"""
import json
import os

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline

from src.data_processing import build_dataset
from src.train import MODELS_DIR


def cross_validate(df, c):
    # The vectorizer sits inside the pipeline, so each fold fits TF-IDF on its own training part only.
    pipe = make_pipeline(
        TfidfVectorizer(max_features=20000, ngram_range=(1, 2), stop_words="english"),
        LogisticRegression(C=c, max_iter=1000, class_weight="balanced"),
    )
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    f1 = cross_val_score(pipe, df["combined_text"], df["fraudulent"], cv=folds, scoring="f1", n_jobs=-1)
    return {"mean_f1": float(f1.mean()), "std_f1": float(f1.std()), "folds": [float(x) for x in f1]}


def main():
    with open(os.path.join(MODELS_DIR, "metrics.json")) as f:
        c = json.load(f)["logistic_regression"]["C"]
    out = {
        "C": c,
        "deduplicated": cross_validate(build_dataset(), c),
        "with_duplicates": cross_validate(build_dataset(drop_duplicates=False), c),
    }
    for name in ("deduplicated", "with_duplicates"):
        print(f"{name}: mean F1 {out[name]['mean_f1']:.3f} (std {out[name]['std_f1']:.3f})")
    with open(os.path.join(MODELS_DIR, "evaluation.json"), "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
