"""Builds the report (docx), slides (pptx), diagrams and the submission zip.

Run from the project root: python deliverables/make_deliverables.py
"""
import json
import sys
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Inches
from pptx import Presentation
from pptx.util import Inches as In, Pt

OUT = "deliverables/"
TEAM = "Group 46: Salman Asad (24i-3106), Ibrahim Ahmed (24i-3093)"
METRICS = json.load(open("models/metrics.json"))
EVAL = json.load(open("models/evaluation.json"))
sys.path.insert(0, ".")
from src.predict import predict  # noqa: E402
from tests.test_scamshield import REAL, SCAM  # noqa: E402

LR, RF, DATA = METRICS["logistic_regression"], METRICS["random_forest"], METRICS["data"]
(_, LR_FP), (LR_FN, LR_TP) = LR["confusion_matrix"]
(_, RF_FP), (RF_FN, RF_TP) = RF["confusion_matrix"]
CV, CV_DUP = EVAL["deduplicated"], EVAL["with_duplicates"]
SCAM_P, REAL_P = predict(**SCAM)["fraud_probability"], predict(**REAL)["fraud_probability"]
NAMES = {"logistic_regression": "Logistic Regression", "random_forest": "Random Forest"}
TABLE = [["Model", "Precision", "Recall", "F1", "ROC-AUC"]] + [
    [name] + [f"{METRICS[key][m]:.3f}" for m in ("precision", "recall", "f1", "roc_auc")]
    for key, name in NAMES.items()
]

REPORT = {
    "Problem Statement": [
        "Fake job postings trick applicants into paying fees or giving away personal and bank data.",
        "Task: classify the text of a job posting as Real or Fraudulent.",
    ],
    "Real-World Justification": [
        "Users: job seekers, university career offices and job-board moderators.",
        "The label and fraud probability support one decision: apply, verify first, or report the posting.",
    ],
    "Selected Path": ["Path A: software-based Machine Learning application with Streamlit deployment."],
    "Objectives": [
        "Build a reproducible text-classification pipeline.",
        "Compare two ML algorithms on the fraud class.",
        "Deploy the selected model in a usable web app.",
    ],
    "Dataset": [
        "EMSCAD 'Real / Fake Job Posting Prediction' (Shivam Bansal, Kaggle). Copy used from Hugging Face: "
        "victor/real-or-fake-fake-jobposting-prediction.",
        "17,880 postings: 866 fraudulent (4.8%) and 17,014 real. Target column: fraudulent.",
        f"{DATA['duplicates_removed']:,} postings repeat the text of another posting. Each text is kept once, leaving "
        f"{DATA['rows']:,} postings ({DATA['fraud_rows']} fraudulent). No identical text carries two different labels.",
        "Features used: title, company_profile, description, requirements and benefits.",
    ],
    "Methodology": [
        "Fill missing text with empty strings and merge the five text fields.",
        "Lowercase the text, remove URLs and punctuation, and collapse spaces.",
        f"Split 60/20/20 into train ({DATA['train']:,}), validation ({DATA['validation']:,}) and test ({DATA['test']:,}), "
        "stratified (random_state=42). TF-IDF is fitted on training data only.",
        "class_weight='balanced' handles class imbalance. The validation set picks the Logistic Regression strength C "
        "and the winning model by fraud-class F1. The test set is scored once, after that choice.",
    ],
    "Algorithm Description and Justification": [
        "TF-IDF gives high weight to words and word pairs frequent in one posting but rare overall "
        "(20,000 features, English stop words removed).",
        "Logistic Regression learns one weight per feature and outputs a probability. It suits sparse text, "
        "trains quickly on a laptop CPU and is explainable.",
        "Random Forest (300 trees) combines the votes of many decision trees. It is the comparison model.",
    ],
    "Implementation Details": [
        "Python, pandas, scikit-learn, joblib and Streamlit. Trained locally on a laptop CPU.",
        "src/data_processing.py loads and cleans. src/train.py trains, evaluates and saves. "
        "src/predict.py runs inference and explains it: each word's push = its TF-IDF weight x the Logistic Regression coefficient. "
        "app.py runs the page: a three.js header plus a custom two-way Streamlit component (assets/scanner.*) that sends the posting to the model and shows the verdict, a gauge and the marked-up text.",
        "Run: pip install -r requirements.txt, then streamlit run app.py (trained models are included; python -m src.train retrains only if the EMSCAD CSV is saved as data/fake_job_postings.csv)",
    ],
    "Testing": [
        "Test script: python -m tests.test_scamshield (cleaning, both samples, unreadable text, app starts without error). All checks passed.",
        f"Sample scam posting: predicted Fraudulent, fraud probability {SCAM_P:.3f}.",
        f"Sample genuine posting: predicted Real, fraud probability {REAL_P:.3f}.",
        "Browser tests (Playwright, desktop and phone width; python -m tests.browser_test): both examples give the right verdict, "
        "the empty form shows a hint, typed HTML is shown as plain text and never runs, unreadable text gets 'Cannot judge this text', no page errors.",
        "The two samples are hand-written sanity checks, not a measure of accuracy.",
    ],
    "Results": [
        f"Held-out test set: {DATA['test']:,} postings, {DATA['test_fraud']} of them fraudulent. It was scored once, after the model was chosen on the validation set.",
        f"Logistic Regression (C={LR['C']:g}) is selected for the higher validation F1: {LR_TP} of {LR_TP + LR_FN} frauds caught, {LR_FP} false alarms.",
        f"Random Forest has only {RF_FP} false alarms but misses {RF_FN} frauds ({RF_TP} of {RF_TP + RF_FN} caught). A missed scam costs more than an extra check.",
        f"5-fold cross-validation (Logistic Regression, python -m src.evaluate): mean F1 {CV['mean_f1']:.3f} (std {CV['std_f1']:.3f}) on de-duplicated data.",
        f"With duplicate texts kept it reads {CV_DUP['mean_f1']:.3f} (std {CV_DUP['std_f1']:.3f}): the gap is the leakage that removing duplicates avoids.",
        f"The test F1 of {LR['f1']:.3f} agrees with the cross-validated {CV['mean_f1']:.3f}.",
    ],
    "Limitations": [
        "The dataset's fraud postings are mostly 'easy work, apply through a link' ads, not advance-fee scams. "
        "'bank' appears in 469 unique postings and only 2.1% are fraud (banks are real employers), 'wire transfer' in 33 with none fraud, and phrases such as 'bank details' never occur. "
        "So bank and wire words push towards real, and a plain 'pay a fee' sentence can still score as real. Fixing it needs new training data with fee and bank-detail scams.",
        "The same split is no longer used to choose and to score the model, but all data comes from one old dataset, so new scam styles may be missed.",
        "English text only. Text with no words the model knows cannot be judged.",
        "Ignores non-text signals such as company logo, salary and location. Very short input is unreliable.",
        "The output is decision support, not proof of fraud.",
    ],
    "Future Work": [
        "Collect postings with advance-fee and bank-detail scams, tune the decision threshold, add metadata features "
        "and test a model that can read word order and meaning.",
    ],
    "Conclusion": [
        "TF-IDF with Logistic Regression catches most fraudulent postings in the test data "
        "and is deployed as a working Streamlit app.",
    ],
}


def draw_pipeline():
    steps = [
        "EMSCAD CSV: 17,880 postings", "Merge 5 text fields, clean, drop duplicates", "60/20/20 train / validation / test split",
        "TF-IDF: 20k features, 1-2 grams", "Train both models, pick on validation set",
        "Score once on test set: precision, recall, F1, ROC-AUC", "Save best model (joblib)",
        "Streamlit app: prediction and probability", "Explain: words that pushed the verdict",
    ]
    fig, ax = plt.subplots(figsize=(6, 8.2))
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, len(steps))
    for i, step in enumerate(steps):
        y = len(steps) - i - 0.5
        ax.text(0.5, y, step, ha="center", va="center", fontsize=11,
                bbox=dict(boxstyle="round,pad=.6", fc="#e8f0fe", ec="#1a4f9c"))
        if i:
            ax.annotate("", (0.5, y + 0.28), (0.5, y + 0.72), arrowprops=dict(arrowstyle="->"))
    fig.savefig(OUT + "pipeline.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def draw_confusion():
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.5))
    for ax, (key, name) in zip(axes, NAMES.items()):
        matrix = METRICS[key]["confusion_matrix"]
        ax.imshow(matrix, cmap="Blues")
        ax.set_title(name)
        ax.set_xticks([0, 1], ["Real", "Fraud"])
        ax.set_yticks([0, 1], ["Real", "Fraud"])
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")
        for i in range(2):
            for j in range(2):
                ax.text(j, i, matrix[i][j], ha="center", va="center", color="darkorange", fontsize=14)
    fig.tight_layout()
    fig.savefig(OUT + "confusion.png", dpi=150)
    plt.close(fig)


def fill_table(table):
    for i, row in enumerate(TABLE):
        for j, value in enumerate(row):
            table.cell(i, j).text = value


def build_report():
    doc = Document()
    doc.add_heading("ScamShield: Fake Job Posting Detection", 0)
    doc.add_paragraph("AI2002 Artificial Intelligence, Semester Project, Fall 2026\n" + TEAM)
    for heading, items in REPORT.items():
        doc.add_heading(heading, 1)
        for text in items:
            doc.add_paragraph(text, style="List Bullet")
        if heading == "Methodology":
            doc.add_heading("System Architecture / Pipeline", 1)
            doc.add_picture(OUT + "pipeline.png", width=Inches(4))
        if heading == "Results":
            fill_table(doc.add_table(rows=3, cols=5, style="Light Grid Accent 1"))
            doc.add_picture(OUT + "confusion.png", width=Inches(6))
        if heading == "Testing":
            for shot in ("app_home.png", "app_result.png"):
                doc.add_picture(OUT + shot, width=Inches(5.5))
    doc.save(OUT + "ScamShield_Report.docx")


def build_slides():
    deck = Presentation()

    def slide(title, bullets=()):
        s = deck.slides.add_slide(deck.slide_layouts[1 if bullets else 5])
        s.shapes.title.text = title
        if bullets:
            frame = s.placeholders[1].text_frame
            frame.word_wrap = True
            frame.text = "\n".join(bullets)
            for paragraph in frame.paragraphs:
                paragraph.font.size = Pt(20)
        return s

    cover = deck.slides.add_slide(deck.slide_layouts[0])
    cover.shapes.title.text = "ScamShield"
    cover.placeholders[1].text = "Fake Job Posting Detector\n" + TEAM
    slide("Problem and Motivation", REPORT["Problem Statement"] + REPORT["Real-World Justification"])
    slide("Proposed Solution and Dataset",
          ["A Streamlit app that flags suspicious job postings"] + REPORT["Dataset"])
    slide("AI/ML Technique", [
        "TF-IDF turns text into weighted word features",
        "Logistic Regression (selected on validation F1): fast, probabilistic, explainable",
        "Random Forest (300 trees): comparison model",
    ])
    slide("Pipeline").shapes.add_picture(OUT + "pipeline.png", In(2.6), In(1.6), height=In(5.6))
    slide("Implementation", REPORT["Implementation Details"])
    slide("Testing", REPORT["Testing"][:4])
    fill_table(slide("Quantitative Results").shapes.add_table(3, 5, In(0.5), In(2.2), In(9), In(1.5)).table)
    slide("Confusion Matrices").shapes.add_picture(OUT + "confusion.png", In(0.5), In(2), width=In(9))
    slide("Qualitative Results", REPORT["Testing"][1:3] + REPORT["Results"][1:3])
    slide("Robustness", REPORT["Results"][3:])
    slide("Limitations", REPORT["Limitations"])
    slide("Conclusion and Future Work", REPORT["Conclusion"] + REPORT["Future Work"])
    slide("Live Demo", ["streamlit run app.py"])
    deck.save(OUT + "ScamShield_Slides.pptx")


def build_zip():
    """One zip for GCR. The dataset and Slack/log files are left out."""
    files = ["app.py", "requirements.txt", "requirements-dev.txt", "README.md", ".streamlit/config.toml"]
    for folder in ("assets", "src", "tests", "models", "deliverables"):
        files += [str(p) for p in Path(folder).glob("*") if p.is_file() and p.suffix != ".zip"]
    with zipfile.ZipFile(OUT + "ScamShield_Group46.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(name)


if __name__ == "__main__":
    draw_pipeline()
    draw_confusion()
    build_report()
    build_slides()
    build_zip()
    print("Built report, slides and zip in", OUT)
