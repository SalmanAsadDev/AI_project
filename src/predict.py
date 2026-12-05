"""Stage 7 helper: load the saved artifacts and classify a single new job posting."""
import os

import joblib
import numpy as np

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

    raised, lowered = _explain(vectorizer, model, vec)
    return {
        "label": "Fraudulent" if pred == 1 else "Real",
        "confidence": float(proba[pred]),
        "fraud_probability": float(proba[1]),
        "raised": raised,
        "lowered": lowered,
    }


def _explain(vectorizer, model, vec, top=6):
    """Words that pushed this posting towards fraud (raised) or towards real (lowered).

    Each word's push = its TF-IDF weight in this posting x the Logistic Regression coefficient.
    Random Forest has no signed weights, so it returns no explanation.
    """
    if not hasattr(model, "coef_"):
        return [], []
    row = vec.tocsr()
    push = row.data * model.coef_[0][row.indices]
    names = vectorizer.get_feature_names_out()[row.indices]
    order = np.argsort(push)
    raised = [str(names[i]) for i in order[::-1] if push[i] > 0][:top]
    lowered = [str(names[i]) for i in order if push[i] < 0][:top]
    return raised, lowered
