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

ERR = json.load(open("models/error_analysis.json"))
APP_URL = "https://scamshield-ai-proj.streamlit.app/"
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
        "Expected impact: applicants check a posting in seconds before sending money or personal data, "
        "and moderators can sort a large queue so the riskiest postings are reviewed first.",
        "Input: the five text fields of one posting. Output: Real or Fraudulent, the fraud probability, and the words that drove the verdict.",
        f"Deployed on Streamlit Community Cloud: {APP_URL}",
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
        "Input to the model: one cleaned text string per posting, turned by TF-IDF into a sparse vector of 20,000 numbers "
        "(1-2 word n-grams, English stop words removed, vocabulary learned on training data only). Output: P(fraud) between 0 and 1.",
        f"Logistic Regression parameters: C={LR['C']:g} (inverse regularisation strength, chosen on the validation set from 1, 3, 10, 30, 100), "
        "L2 penalty, lbfgs solver, max_iter=1000, class_weight='balanced'. One learned weight per feature plus a bias.",
        "Decision: score = bias + sum(TF-IDF value x weight); P(fraud) = 1 / (1 + e^-score); Fraudulent when P(fraud) >= 0.5. "
        "Text with no known vocabulary gets no verdict (Unclear).",
        "Random Forest parameters: 300 trees, class_weight='balanced', random_state=42.",
        "Why Logistic Regression: the input is sparse high-dimensional text, it trains in seconds, gives a probability, "
        "and each weight shows which words pushed the verdict, which the app displays.",
    ],
    "Implementation Details": [
        "Python, pandas, scikit-learn, joblib and Streamlit. Trained locally on a laptop CPU.",
        "src/data_processing.py loads and cleans. src/train.py trains, evaluates and saves. "
        "src/predict.py runs inference and explains it: each word's push = its TF-IDF weight x the Logistic Regression coefficient. "
        "app.py runs the page: a three.js header plus a custom two-way Streamlit component (assets/scanner.*) that sends the posting to the model and shows the verdict, a gauge and the marked-up text.",
        "Run: pip install -r requirements.txt, then streamlit run app.py (trained models are included; python -m src.train retrains only if the EMSCAD CSV is saved as data/fake_job_postings.csv)",
    ],
    "Testing": [
        "Test script: python -m tests.test_scamshield (6 tests: cleaning, scam and genuine samples, unreadable text, boundary inputs, repeatable outputs, app starts). "
        "All 6 passed; the log is in deliverables/testing_evidence.txt.",
        "Boundary and invalid inputs tested: empty text, whitespace only, symbols only, numbers only, one word, non-English (Urdu) text, HTML/script text, and 340,000 characters of input. None crashed.",
        "Consistency: the same posting gives exactly the same result on every run.",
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
        f"The test F1 of {LR['f1']:.3f} agrees with the cross-validated {CV['mean_f1']:.3f}. ROC-AUC {LR['roc_auc']:.3f} (curve below).",
        f"Error analysis: {ERR['missed_frauds_total']} frauds were missed. The worst misses read like ordinary corporate postings "
        "(change management manager, business development manager, quant analyst) with no scam wording, so a word-based model has nothing to flag.",
        f"Error analysis: {ERR['false_alarms_total']} real postings were flagged. The worst are genuine data-entry and accounting-assistant jobs, "
        "because 'data entry' appears in about 31% fraudulent postings in this dataset, so the model learned it as a warning sign.",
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


from src.data_processing import clean_text  # noqa: E402

_RAW = "Data Entry Clerk - WORK FROM HOME!! Earn $5000/week. Apply at http://jobs-now.example/apply"
EXTRA = {
    "Market Impact and Evidence of the Problem": [
        "Job scams are a measured, growing consumer harm, not a hypothetical one. The US Federal Trade Commission (FTC) reports that "
        "reported losses to job scams grew from about $90 million in 2020 to about $501 million in 2024, and that the number of reports "
        "nearly tripled over the same period [1].",
        "The FTC's category 'business and job opportunities' totalled about $750.6 million in reported losses in 2024, up nearly "
        "$250 million from 2023 [2]. These are only the losses people reported, so the real figure is higher.",
        "The Better Business Bureau (BBB) ScamTracker risk reports rank employment scams as the second riskiest scam type for consumers "
        "(2022, 2023 and 2025 reports) [3].",
        "The harm falls on people who can least afford it: job seekers who are unemployed, recent graduates and people changing careers. "
        "A single fake posting can collect application fees, bank details or identity documents from many applicants.",
        "Job boards and university career offices face the same problem from the other side. Millions of postings cannot be reviewed by hand, "
        "so a fast screening score that ranks the riskiest postings first saves moderator time and protects users before they apply.",
        "Existing safeguards are mostly advice ('never pay to get a job') or manual reporting after the damage is done. "
        "ScamShield gives the user an immediate, explained second opinion at the moment of decision, before any money or data is sent.",
        "Scope note: the figures above are US data, used as evidence that the problem is real and costly. The model itself is trained on "
        "the public EMSCAD dataset of English job postings (see Dataset and Limitations).",
    ],
    "Stakeholders and Use Cases": [
        "Job seeker: pastes a posting received by email or found online and gets Real or Fraudulent, a fraud probability and the words behind the verdict.",
        "Career office: screens postings before sharing them with students.",
        "Job-board moderator: sorts a review queue by fraud probability, so the riskiest postings are checked first.",
        "Decision supported: apply, verify the employer first, or report the posting. The tool never claims proof of fraud.",
    ],
    "Preprocessing Example": [
        f"Raw text: {_RAW}",
        f"After cleaning: {clean_text(_RAW)}",
        "Cleaning lowercases the text, removes URLs and every character except letters, digits and spaces, and collapses repeated spaces. "
        "TF-IDF then removes English stop words and builds word and word-pair features. The same function runs in training and in the app, "
        "so inference sees exactly what training saw.",
    ],
    "Deployment and Application Design": [
        f"The app is deployed on Streamlit Community Cloud: {APP_URL}",
        "Page flow: (1) user fills the five fields or clicks an example; (2) the custom Streamlit component sends the text to Python; "
        "(3) Python cleans, vectorizes and scores it with the saved Logistic Regression model; (4) the page shows the verdict, a gauge of the fraud "
        "probability, and the posting with scam-leaning and real-leaning words marked.",
        "Input validation: empty forms are refused with a hint; each field is capped at 20,000 characters; text with no known words returns "
        "'Cannot judge this text' instead of a guess.",
        "Safety: user text is written to the page as plain text, so typed HTML or script never runs (checked in the browser tests).",
        "The model is loaded once and kept in memory, so each scan takes a fraction of a second after the first start.",
    ],
    "Explainability": [
        "For each posting the app lists the words that pushed the score towards fraud or towards real. A word's push is its TF-IDF value in that "
        "posting multiplied by its Logistic Regression weight. Positive pushes towards fraud, negative towards real.",
        "This lets a user see why a posting was flagged, and lets us inspect what the model learned, for example that phrases such as "
        "'apply using' and 'link url' and the word 'earn' are strongly linked to fraud in this dataset.",
    ],
    "Ethical Considerations": [
        "A wrong 'Fraudulent' label can unfairly hurt a real employer, and a wrong 'Real' label can give false comfort. "
        "The app therefore always shows a probability and tells the user to verify the employer independently.",
        "No user text is stored: the app keeps the result only for the current session.",
    ],
    "References": [
        "[1] US Federal Trade Commission, consumer alert and Consumer Sentinel data on job scams, 2020-2024: https://www.consumer.ftc.gov/consumer-alerts/2025/03/top-scams-2024",
        "[2] US Federal Trade Commission, press release 'New FTC data show a big jump in reported losses to fraud to $12.5 billion in 2024', March 2025: "
        "https://www.ftc.gov/news-events/news/press-releases/2025/03/new-ftc-data-show-big-jump-reported-losses-fraud-125-billion-2024",
        "[3] Better Business Bureau, BBB ScamTracker Risk Reports (2022, 2023, 2025): https://www.bbb.org/EmploymentScams",
        "[4] EMSCAD, 'Real / Fake Job Posting Prediction', Shivam Bansal (Kaggle); copy used: Hugging Face victor/real-or-fake-fake-jobposting-prediction.",
        "[5] scikit-learn documentation: TfidfVectorizer, LogisticRegression, RandomForestClassifier. Streamlit documentation.",
    ],
}
REPORT["Problem Statement"] = [
    "Online job boards, social media and email now carry millions of job postings, and criminals exploit that volume. A fraudulent "
    "posting looks like an ordinary vacancy, but its purpose is to take something from the applicant: an advance 'registration' or "
    "'training' fee, bank account details, copies of identity documents, or unpaid work. The applicant loses money, risks identity theft, "
    "and wastes time at a moment when they are often already under financial pressure.",
    "The specific problem this project addresses is: given the text of one job posting, decide whether it is likely to be fraudulent, "
    "and do so before the applicant replies, pays or shares any personal data. We formulate this as a binary text-classification task "
    "with two classes, Real and Fraudulent. The task is hard for three reasons. Fraudulent postings deliberately imitate genuine ones, "
    "so no single keyword is reliable. The classes are heavily imbalanced: in the EMSCAD dataset only 866 of 17,880 postings (4.8%) are "
    "fraudulent, so a model that always answers 'Real' would be 95% accurate and completely useless. And reviewing every posting by hand "
    "does not scale for a job board or a university career office.",
    "The input to the system is the text of a posting, entered as five fields: job title, company profile, description, requirements and "
    "benefits. The output is a verdict (Real or Fraudulent), the probability that the posting is fraudulent, and the list of words that "
    "pushed the decision towards scam or towards real, marked inside the posting so that the user can judge the reasoning for themselves.",
    "The objectives are measurable. The system must catch as many fraudulent postings as possible while keeping false alarms low, which "
    "we measure with precision, recall and F1 on the fraud class and with ROC-AUC, all computed on postings the model never saw during "
    "training or model selection. It must run as a web application that a non-technical user can operate in seconds, and it must "
    "behave sensibly on unusual input such as empty, non-English or very long text.",
    "The scope is deliberately limited. The tool works on English text, supports a decision rather than proving fraud, and does not "
    "check the employer's identity, logo, salary or location. These boundaries are discussed in the Limitations section.",
]
_order = list(REPORT)
_after = {"Real-World Justification": ["Market Impact and Evidence of the Problem", "Stakeholders and Use Cases"],
          "Methodology": ["Preprocessing Example"],
          "Implementation Details": ["Deployment and Application Design", "Explainability"],
          "Future Work": ["Ethical Considerations"]}
_new = {}
for _k in _order:
    _new[_k] = REPORT[_k]
    for _e in _after.get(_k, []):
        _new[_e] = EXTRA[_e]
_new["References"] = EXTRA["References"]
REPORT = _new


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


BULLETED = {"Objectives", "Testing", "Results", "Limitations", "Stakeholders and Use Cases", "References", "Future Work"}


def build_report():
    doc = Document()
    doc.add_heading("ScamShield: Fake Job Posting Detection", 0)
    doc.add_paragraph("AI2002 Artificial Intelligence, Semester Project, Fall 2026\n" + TEAM)
    for heading, items in REPORT.items():
        doc.add_heading(heading, 1)
        bullets = heading in BULLETED
        for text in items:
            doc.add_paragraph(text, style="List Bullet" if bullets else None)
        if heading == "Methodology":
            doc.add_heading("System Architecture / Pipeline", 1)
            doc.add_picture(OUT + "pipeline.png", width=Inches(4))
        if heading == "Results":
            fill_table(doc.add_table(rows=3, cols=5, style="Light Grid Accent 1"))
            doc.add_picture(OUT + "confusion.png", width=Inches(6))
            doc.add_picture(OUT + "roc.png", width=Inches(3.5))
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
    slide("Problem and Motivation", [
        "Fake job postings steal fees, bank details and identity documents",
        "Task: classify one posting as Real or Fraudulent, before the applicant replies",
        "Hard because fraud imitates real ads and is rare (4.8% of EMSCAD)",
        "Users: job seekers, career offices, job-board moderators",
        "Output: verdict, fraud probability and the words that decided it",
    ])
    slide("Market Impact: A Real, Costly Problem", [
        "FTC: reported job-scam losses grew from ~$90M (2020) to ~$501M (2024)",
        "Job-scam reports nearly tripled in the same period",
        "BBB ranks employment scams the 2nd riskiest scam type",
        "Victims: job seekers, graduates, career changers",
        "Job boards cannot review every posting by hand",
    ])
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
    slide("Live Demo", [APP_URL, "Local: python -m streamlit run app.py"])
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
