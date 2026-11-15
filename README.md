# ScamShield

AI2002 semester project (Group 46, Path A: software-based).

An NLP classifier that detects fraudulent job postings using TF-IDF with Logistic Regression and Random Forest, served through a Streamlit app.

## Dataset
EMSCAD "Real / Fake Job Posting Prediction" (17,880 postings, 866 fraudulent). Original on Kaggle by Shivam Bansal; copy used from Hugging Face: victor/real-or-fake-fake-jobposting-prediction. The CSV is not stored in this repo; put it in `data/fake_job_postings.csv`.

## Plan
1. Load and explore data
2. Clean text, TF-IDF features
3. Train Logistic Regression and Random Forest (handle class imbalance)
4. Evaluate (precision, recall, F1, confusion matrix)
5. Streamlit app
6. Report and demo
