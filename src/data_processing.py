"""Stage 1-2 of the pipeline: load the raw EMSCAD CSV and clean it into model-ready text."""
import re
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "fake_job_postings.csv"
TEXT_COLUMNS = ["title", "company_profile", "description", "requirements", "benefits"]


def load_raw(path=DATA_PATH):
    return pd.read_csv(path)


def clean_text(text):
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def build_dataset(path=DATA_PATH, drop_duplicates=True):
    """Returns a 2-column DataFrame: combined_text, fraudulent.

    Identical postings are kept once: otherwise a copy in the test set may also be in training,
    which inflates the scores. (No identical text carries two different labels.)
    """
    df = load_raw(path)
    for col in TEXT_COLUMNS:
        df[col] = df[col].fillna("")

    df["combined_text"] = (
        df["title"] + " " + df["company_profile"] + " " + df["description"] + " "
        + df["requirements"] + " " + df["benefits"]
    ).apply(clean_text)

    df = df[df["combined_text"].str.strip() != ""]
    if drop_duplicates:
        df = df.drop_duplicates("combined_text")
    return df[["combined_text", "fraudulent"]].reset_index(drop=True)
