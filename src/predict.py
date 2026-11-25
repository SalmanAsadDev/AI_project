"""Stage 7 helper: load the saved artifacts and classify a single new job posting."""
import os

import joblib

from src.data_processing import clean_text

MODELS_DIR = "models"

_vectorizer = None
_model = None


def _load():
    # joblib.load executes pickle data; safe here because these files are produced
    # by our own src/train.py and never come from an external/untrusted source.
    global _vectorizer, _model
    if _vectorizer is None:
        _vectorizer = joblib.load(os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"))
    if _model is None:
        best_name = joblib.load(os.path.join(MODELS_DIR, "best_model_name.pkl"))
        _model = joblib.load(os.path.join(MODELS_DIR, f"{best_name}.pkl"))
    return _vectorizer, _model


def predict(title="", company_profile="", description="", requirements="", benefits=""):
    vectorizer, model = _load()
    combined = clean_text(" ".join([title, company_profile, description, requirements, benefits]))
    vec = vectorizer.transform([combined])

    pred = model.predict(vec)[0]
    proba = model.predict_proba(vec)[0]

    return {
        "label": "Fraudulent" if pred == 1 else "Real",
        "confidence": float(proba[pred]),
        "fraud_probability": float(proba[1]),
    }
