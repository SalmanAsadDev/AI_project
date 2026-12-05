# ScamShield: Fake Job Posting Detector

Check a job posting before you trust it. ScamShield reads the text of a posting, estimates how likely it is to be fraudulent, and shows which words pushed the verdict.

AI2002 Artificial Intelligence semester project, Fall 2026. Path A (software-based).
Group 46: Salman Asad (24i-3106), Ibrahim Ahmed (24i-3093).

![ScamShield home page](deliverables/app_home.png)

![A scam posting after scanning](deliverables/app_result.png)

## Features

- Verdict (**Likely fraudulent** or **Looks real**) with a fraud probability.
- The words that pushed the verdict towards scam or towards real, highlighted in your own posting.
- Two built-in example postings for a quick demo.
- Streamlit app with a three.js header and a custom scanner component.

## Quick start

You need Python 3 and about a minute. The trained models are already in `models/`.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501. The first page load is slower because the model loads then.

## Retrain the models

1. Download the dataset (see below) and save it as `data/fake_job_postings.csv`.
2. Run:

```bash
python -m src.train
```

This trains both models, saves them to `models/` and writes `models/metrics.json`.

## Dataset

EMSCAD "Real / Fake Job Posting Prediction": 17,880 postings, 866 of them fraudulent (4.8%). Originally published on Kaggle by Shivam Bansal. We used the copy on Hugging Face: `victor/real-or-fake-fake-jobposting-prediction`. The CSV is not stored in this repository.

## How it works

1. **Read:** title, company profile, description, requirements and benefits are merged and cleaned.
2. **Weigh:** TF-IDF scores up to 20,000 words and word pairs.
3. **Score:** Logistic Regression turns those scores into a fraud probability. A Random Forest is trained for comparison.
4. **Explain:** each word's TF-IDF score times its model weight shows how strongly it pushed the verdict.

## Results

Held-out test set: 20% of the data (3,576 postings, 173 fraudulent), stratified.

| Model | Precision (fraud) | Recall (fraud) | F1 (fraud) | ROC-AUC |
|---|---|---|---|---|
| Logistic Regression (used by the app) | 0.750 | 0.902 | 0.819 | 0.987 |
| Random Forest | 0.950 | 0.653 | 0.774 | 0.990 |

Logistic Regression is used because it catches more scams: 156 of 173, with 52 real jobs wrongly flagged.

Under 5-fold cross-validation its F1 is 0.770, and 0.740 with duplicate texts removed. Treat the single-split figure of 0.819 as optimistic.

## Limitations

- English text only, learned from an older dataset, so new scam styles may be missed.
- Duplicate postings in the dataset can leak between training and test data.
- Only text is used. Company logo, salary and location are ignored.
- The model learns word patterns, so some highlighted words may look surprising.
- The result is decision support, not proof. Always verify an employer yourself.

## Project structure

| Path | Purpose |
|---|---|
| `app.py` | Streamlit app |
| `assets/` | Header (`hero.html`, `three.min.js`) and scanner component (`scanner.html`, `.css`, `.js`) |
| `src/data_processing.py` | Load and clean the data |
| `src/train.py` | Train, evaluate and save the models |
| `src/predict.py` | Run the model and explain the verdict |
| `models/` | Saved models and metrics |
| `tests/test_scamshield.py` | End-to-end checks |
| `deliverables/` | Report, slides, diagrams and the script that builds them |

## Test

```bash
python -m tests.test_scamshield
```
