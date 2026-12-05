"""ScamShield Streamlit app: the user-facing interface of the pipeline."""
import html
import json
import re
from pathlib import Path

import streamlit as st

from src.predict import predict

ASSETS = Path(__file__).parent / "assets"
FIELDS = ["title", "company_profile", "description", "requirements", "benefits"]
LABELS = ["Job title", "Company profile", "Job description", "Requirements", "Benefits"]
SAMPLES = {
    "scam": {
        "title": "Data Entry Clerk - Work From Home",
        "company_profile": "",
        "description": "Earn $5000 weekly from home. No experience needed. Send your bank details and a "
                       "small registration fee by wire transfer to start immediately. Easy money.",
        "requirements": "No experience required. Must have internet.",
        "benefits": "Unlimited income, daily cash payments",
    },
    "real": {
        "title": "Senior Software Engineer",
        "company_profile": "We are a software company building analytics tools for hospitals.",
        "description": "Design and maintain Python services, review code and mentor junior engineers "
                       "as part of an agile team.",
        "requirements": "5 years of Python, SQL, Git. Degree in computer science or equivalent.",
        "benefits": "Health insurance, paid time off, retirement plan",
    },
}
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,400..800&display=swap');
.stApp, .stApp input, .stApp textarea, .stApp button, .stApp h3, .stApp label p, .stApp button p {
    font-family: 'Bricolage Grotesque', 'Segoe UI', sans-serif; }
.stApp { background: #1c32d6; }
header[data-testid="stHeader"] { background: transparent; height: 0; }
.block-container { max-width: 74rem; padding-top: 0; padding-bottom: 3rem; }
.stMain { overflow-x: hidden; }
iframe { border: 0; width: 100vw !important; max-width: 100vw !important; margin-left: calc(50% - 50vw) !important; display: block; }
::selection { background: #d8ff3e; color: #0b1020; }

/* the posting: a white sheet on the cobalt table */
[data-testid="stForm"] { background: #fff; border: 0; border-radius: 6px 28px 6px 6px; padding: 1.8rem;
    box-shadow: 0 30px 60px -24px #050b45a6; }
.stApp input, .stApp textarea { caret-color: #1c32d6; font-size: 1rem; }
.stApp input::placeholder, .stApp textarea::placeholder { color: #5a6080; opacity: 1; }
[data-testid="stForm"] label p { font-weight: 700; }

.stApp h3 { color: #fff; font-stretch: 75%; font-weight: 800; font-size: 2.1rem; padding-bottom: .2rem; }
.stButton button { min-height: 46px; border-radius: 99px; background: transparent; color: #fff;
    border: 2px solid #ffffff80; transition: background .2s, color .2s, transform .2s cubic-bezier(.16,1,.3,1); }
.stButton button:hover { background: #fff; color: #0b1020; border-color: #fff; transform: translateY(-2px); }
.stFormSubmitButton button { min-height: 58px; border: 0; border-radius: 6px; background: #d8ff3e;
    color: #0b1020; transition: transform .2s cubic-bezier(.16,1,.3,1), background .2s; }
.stFormSubmitButton button p { font-size: 1.15rem; font-weight: 800; }
.stFormSubmitButton button:hover, .stFormSubmitButton button:focus { background: #e8ff87; color: #0b1020; }
.stFormSubmitButton button:active { transform: scale(.985); }
button:focus-visible { outline: 3px solid #d8ff3e !important; outline-offset: 3px; }

/* the verdict: the one loud moment */
.slot { border: 2px dashed #ffffff73; border-radius: 14px; padding: 2rem 1.7rem; color: #fff; }
.slot strong { display: block; font: 800 2.4rem/1 'Bricolage Grotesque', sans-serif; font-stretch: 75%; }
.slot p { color: #dfe4ff; margin: .8rem 0 0; line-height: 1.55; }
.verdict { --bg: #d8ff3e; --fg: #0b1020; position: relative; overflow: hidden; background: var(--bg); color: var(--fg);
    border-radius: 14px; padding: 2rem 1.7rem 1.7rem; box-shadow: 0 30px 60px -24px #050b45cc;
    animation: slam .55s cubic-bezier(.16,1,.3,1); }
.verdict.bad { --bg: #ff4a2b; --fg: #1d0400; }
.verdict strong { display: block; font: 800 clamp(3rem, 6vw, 4.6rem)/.9 'Bricolage Grotesque', sans-serif;
    font-stretch: 75%; text-wrap: balance; }
.verdict span { display: block; margin-top: 1rem; font-size: 1.05rem; line-height: 1.5; font-weight: 600; }
.meter { height: 16px; margin-top: 1.5rem; background: #0b102026; border-radius: 3px; overflow: hidden; }
.meter i { display: block; height: 100%; background: var(--fg); transform-origin: left;
    animation: fill 1s .2s cubic-bezier(.16,1,.3,1) backwards; }
.scale { display: flex; justify-content: space-between; margin-top: .4rem; font-size: .85rem; font-weight: 600; }

[data-testid="stMetric"] label p, [data-testid="stMetricValue"], [data-testid="stCaptionContainer"] p { color: #fff; }
[data-testid="stCaptionContainer"] { opacity: 1; }
[data-testid="stMetricValue"] { font-variant-numeric: tabular-nums; font-weight: 800; }
[data-testid="stExpander"] details { background: #fff; border: 0; border-radius: 8px; }
[data-testid="stAlert"] { background: #fff; border-radius: 8px; }
[data-testid="stSpinner"] * { color: #fff; }

@media (min-width: 900px) {
    [data-testid="stColumn"]:has(.slot), [data-testid="stColumn"]:has(.verdict) {
        position: sticky; top: 1rem; align-self: flex-start; }
}
/* why: the words that moved the score */
.why { margin-top: 1.4rem; color: #fff; }
.why h4 { margin: 0 0 .6rem; font: 800 1.35rem/1.1 'Bricolage Grotesque', sans-serif; font-stretch: 75%; color: #fff; }
.why h4 + .chips { margin-bottom: 1.3rem; }
.chips { display: flex; flex-wrap: wrap; gap: .45rem; }
.chip { padding: .38rem .8rem; border-radius: 99px; font-weight: 700; font-size: .95rem; }
.chip.up { background: #ff4a2b; color: #1d0400; }
.chip.down { background: #fff; color: #0b1020; }
.why p { color: #dfe4ff; font-size: .9rem; line-height: 1.5; margin: 0; }

/* the posting, marked up */
.read { margin-top: 1.4rem; background: #fff; color: #0b1020; border-radius: 6px 6px 28px 6px; padding: 1.6rem 1.8rem;
    box-shadow: 0 30px 60px -24px #050b45a6; animation: rise .6s .15s cubic-bezier(.16,1,.3,1) backwards; }
.read h4 { margin: 0 0 1rem; font: 800 1.5rem/1 'Bricolage Grotesque', sans-serif; font-stretch: 75%; }
.read dl, .read dt, .read dd, .steps, .steps li { margin-left: 0 !important; padding-left: 0 !important; }
.read dt { font-weight: 700; font-size: .85rem; color: #4a5070; margin-top: .9rem; }
.read dd { margin: .2rem 0 0; line-height: 1.6; }
.read mark { padding: .05em .25em; border-radius: 4px; font-weight: 700; }
.read mark.up { background: #ff4a2b; color: #1d0400; }
.read mark.down { background: #d8ff3e; color: #0b1020; }
.key { display: flex; gap: 1rem; flex-wrap: wrap; margin-top: 1.2rem; font-size: .85rem; font-weight: 600; color: #4a5070; }
.key b { display: inline-block; width: .8rem; height: .8rem; border-radius: 3px; margin-right: .35rem; vertical-align: -1px; }

/* how it works */
.how { margin-top: 4.5rem; padding-top: 2.5rem; border-top: 2px solid #ffffff40; color: #fff; }
.how h2 { margin: 0; font: 800 clamp(2.4rem, 5vw, 3.8rem)/.95 'Bricolage Grotesque', sans-serif; font-stretch: 75%;
    color: #fff; max-width: 14ch; padding: 0; }
.steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 2rem; margin: 2.2rem 0 0; padding: 0; list-style: none;
    counter-reset: step; }
.steps li { counter-increment: step; }
.steps li::before { content: counter(step); display: block; font: 800 3.4rem/1 'Bricolage Grotesque', sans-serif;
    font-stretch: 75%; color: #d8ff3e; margin-bottom: .5rem; }
.steps b { display: block; font-size: 1.15rem; margin-bottom: .3rem; }
.steps span { color: #dfe4ff; line-height: 1.5; }
.proof { margin-top: 3rem; background: #d8ff3e; color: #0b1020; border-radius: 6px 28px 6px 6px; padding: 2rem;
    display: grid; grid-template-columns: 1.2fr 1fr 1fr; gap: 2rem; align-items: end; }
.proof h3 { margin: 0; padding: 0; color: #0b1020 !important; font-size: 1.6rem !important; line-height: 1.1; }
.proof p { margin: .5rem 0 0; line-height: 1.5; }
.proof strong { display: block; font: 800 3.6rem/1 'Bricolage Grotesque', sans-serif; font-stretch: 75%;
    font-variant-numeric: tabular-nums; }
.proof small { display: block; font-size: .95rem; font-weight: 600; margin-top: .3rem; }
@media (max-width: 800px) { .steps { grid-template-columns: 1fr 1fr; } .proof { grid-template-columns: 1fr; } }

::-webkit-scrollbar { width: 12px; }
::-webkit-scrollbar-track { background: #1c32d6; }
::-webkit-scrollbar-thumb { background: #ffffff66; border-radius: 99px; border: 3px solid #1c32d6; }
@keyframes rise { from { transform: translateY(24px); opacity: 0; } }
@keyframes slam { from { transform: scale(1.12) rotate(-2.5deg); opacity: 0; } }
@keyframes fill { from { transform: scaleX(0); } }
@media (prefers-reduced-motion: reduce) { .stApp * { animation: none !important; transition: none !important; } }
</style>
"""

IDLE = (
    '<div class="slot"><strong>Your verdict lands here.</strong>'
    '<p>Paste a posting or try an example. Be wary of any job that asks for a fee, '
    'wants bank details early, or pays far too much for the work.</p></div>'
)


@st.cache_data
def test_results():
    return json.loads((Path(__file__).parent / "models" / "metrics.json").read_text())["logistic_regression"]


def term_pattern(term):
    """A cleaned term like 'work home' matches 'work from home' in the original text."""
    words = [re.escape(w) for w in term.split()]
    return r"\b" + r"\W+(?:\w+\W+){0,2}?".join(words) + r"\b"


def mark_up(text, raised, lowered):
    """Escape the user's text and wrap the words that moved the score in <mark>."""
    spans = []
    for kind, terms in (("up", raised), ("down", lowered)):
        for term in terms:
            spans += [(m.start(), m.end(), kind) for m in re.finditer(term_pattern(term), text, re.I)]
    out, pos = [], 0
    for start, end, kind in sorted(spans):
        if start < pos:
            continue  # overlaps a mark already placed
        out += [html.escape(text[pos:start]), f'<mark class="{kind}">{html.escape(text[start:end])}</mark>']
        pos = end
    return "".join(out) + html.escape(text[pos:])


def chips(terms, kind):
    return "".join(f'<span class="chip {kind}">{html.escape(t)}</span>' for t in terms) or "<p>None found.</p>"


@st.cache_data
def hero_html():
    """Hero page with three.js inlined, so the demo works without a CDN."""
    page = (ASSETS / "hero.html").read_text(encoding="utf-8")
    return page.replace("/*THREE*/", (ASSETS / "three.min.js").read_text(encoding="utf-8"))


@st.cache_resource(show_spinner="Loading the model, first start only...")
def warm_up():
    """Load the model on page open, so the first check is not slow."""
    predict()


def fill_sample(name):
    for field, value in SAMPLES[name].items():
        st.session_state[field] = value
    st.session_state["run_now"] = True  # one click: fill and check


st.set_page_config(page_title="ScamShield", page_icon=":material/shield:", layout="wide")
st.html(CSS)
st.iframe(hero_html(), height=480)
try:
    warm_up()
except FileNotFoundError:
    st.error("Model files are missing. Run `python -m src.train` first.")
    st.stop()

sheet, side = st.columns([1.35, 1], gap="large")

with sheet:
    st.subheader("Paste a job posting")
    left, right = st.columns(2)
    left.button("Try a scam example", on_click=fill_sample, args=("scam",), key="try_scam", width="stretch")
    right.button("Try a genuine example", on_click=fill_sample, args=("real",), key="try_real", width="stretch")

    with st.form("job_form"):
        title = st.text_input("Job title", key="title", placeholder="e.g. Data Entry Clerk")
        company_profile = st.text_area("Company profile", key="company_profile", height=90,
                                       placeholder="Who is hiring?")
        description = st.text_area("Job description", key="description", height=150,
                                   placeholder="What the posting says the job is")
        col1, col2 = st.columns(2)
        requirements = col1.text_area("Requirements", key="requirements", height=110,
                                      placeholder="Skills and experience asked for")
        benefits = col2.text_area("Benefits", key="benefits", height=110, placeholder="What it offers")
        submitted = st.form_submit_button("Run ScamShield check", width="stretch")

with side:
    values = [title, company_profile, description, requirements, benefits]
    run = st.session_state.pop("run_now", False) or submitted
    if run and not any(value.strip() for value in values):
        st.warning("Fill in at least one field, then run the check.")
        run = False

    if not run:
        st.html(IDLE)
    else:
        result = predict(*values)
        fraud_pct = result["fraud_probability"] * 100
        bad = result["label"] == "Fraudulent"
        headline = "Likely fraudulent" if bad else "Looks real"
        advice = ("Do not send money or personal details. Verify the employer through its official website."
                  if bad else "No strong scam pattern found. Still verify the employer before sharing details.")
        # Only fixed strings and numbers go into this HTML, never user input.
        st.html(
            f'<div class="verdict{" bad" if bad else ""}" role="status"><strong>{headline}</strong>'
            f'<span>{advice}</span><div class="meter" aria-hidden="true">'
            f'<i style="width:{fraud_pct:.1f}%"></i></div>'
            '<div class="scale" aria-hidden="true"><div>Looks real</div><div>Fraudulent</div></div></div>'
        )
        col1, col2 = st.columns(2)
        col1.metric("Fraud probability", f"{fraud_pct:.1f}%")
        col2.metric("Confidence in verdict", f"{result['confidence'] * 100:.1f}%")
        st.html(
            '<div class="why"><h4>Words that pushed towards scam</h4>'
            f'<div class="chips">{chips(result["raised"], "up")}</div>'
            '<h4>Words that pushed towards real</h4>'
            f'<div class="chips">{chips(result["lowered"], "down")}</div>'
            '<p>The verdict weighs every word in the posting. These moved it the most.</p></div>'
        )
        with sheet:
            fields = "".join(
                f"<dt>{label}</dt><dd>{mark_up(value, result['raised'], result['lowered'])}</dd>"
                for label, value in zip(LABELS, values) if value.strip()
            )
            st.html(
                f'<div class="read"><h4>What ScamShield read</h4><dl>{fields}</dl>'
                '<div class="key"><span><b style="background:#ff4a2b"></b>Pushed towards scam</span>'
                '<span><b style="background:#d8ff3e"></b>Pushed towards real</span></div></div>'
            )

    st.caption(
        "Trained on the EMSCAD dataset: 17,880 postings, 866 of them fraudulent. "
        "This is decision support, not proof."
    )

(tn, fp), (fn, tp) = test_results()["confusion_matrix"]
st.html(f"""
<section class="how">
  <h2>How ScamShield decides</h2>
  <ol class="steps">
    <li><b>Read</b><span>The title, company, description, requirements and benefits become one cleaned text.</span></li>
    <li><b>Weigh</b><span>TF-IDF scores 20,000 words and word pairs by how telling they are in this posting.</span></li>
    <li><b>Score</b><span>Logistic Regression adds up each word's push towards scam or real into one probability.</span></li>
    <li><b>Explain</b><span>You get the verdict and the words that moved it most, marked in your own text.</span></li>
  </ol>
  <div class="proof">
    <div><h3>Tested on {tn + fp + fn + tp:,} postings it never saw</h3>
      <p>A held-out 20% of the dataset. On new postings, expect it to do a little worse.</p></div>
    <div><strong>{tp} of {tp + fn}</strong><small>scams caught</small></div>
    <div><strong>{fp} of {tn + fp:,}</strong><small>real jobs wrongly flagged</small></div>
  </div>
</section>
""")
