"""Stage 1-2 of the pipeline: load the raw EMSCAD CSV and clean it into model-ready text."""
import re

import pandas as pd

TEXT_COLUMNS = ["title", "company_profile", "description", "requirements", "benefits"]


def load_raw(path="data/fake_job_postings.csv"):
    return pd.read_csv(path)


def clean_text(text):
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def build_dataset(path="data/fake_job_postings.csv"):
    """Returns a 2-column DataFrame: combined_text, fraudulent."""
    df = load_raw(path)
    for col in TEXT_COLUMNS:
        df[col] = df[col].fillna("")

    df["combined_text"] = (
        df["title"] + " " + df["company_profile"] + " " + df["description"] + " "
        + df["requirements"] + " " + df["benefits"]
    ).apply(clean_text)

    df = df[df["combined_text"].str.strip() != ""]
    return df[["combined_text", "fraudulent"]].reset_index(drop=True)
