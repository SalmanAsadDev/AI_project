"""Stage 7 helper: load the saved artifacts and classify a single new job posting."""
import re
from pathlib import Path

import joblib
import numpy as np

from src.data_processing import clean_text

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"

# Lines that are only a section heading ("Requirements:"), left over when a whole posting is pasted.
# Training text had no such headings, so they are dropped to keep inference consistent with training.
HEADING_LINE = re.compile(
    r"^\s*(company profile|about us|job description|description|responsibilities|requirements?|qualifications|benefits)\s*:?\s*$",
    re.IGNORECASE | re.MULTILINE,
)

_vectorizer = None
_model = None


def _load():
    # joblib.load executes pickle data; safe here because these files are produced
    # by our own src/train.py and never come from an external/untrusted source.
    global _vectorizer, _model
    if _vectorizer is None:
        _vectorizer = joblib.load(MODELS_DIR / "tfidf_vectorizer.pkl")
    if _model is None:
        best_name = joblib.load(MODELS_DIR / "best_model_name.pkl")
        _model = joblib.load(MODELS_DIR / f"{best_name}.pkl")
    return _vectorizer, _model


def predict(title="", company_profile="", description="", requirements="", benefits=""):
    vectorizer, model = _load()
    text = HEADING_LINE.sub(" ", "\n".join([title, company_profile, description, requirements, benefits]))
    combined = clean_text(text)
    vec = vectorizer.transform([combined])
    if vec.nnz == 0:  # no known words (empty, non-English, symbols): the model has nothing to judge
        return {"label": "Unclear", "confidence": 0.0, "fraud_probability": 0.0, "raised": [], "lowered": []}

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
