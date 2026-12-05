"""ScamShield Streamlit app: the user-facing interface of the pipeline."""
from pathlib import Path

import streamlit as st

from src.predict import predict

ASSETS = Path(__file__).parent / "assets"
FIELDS = ["title", "company_profile", "description", "requirements", "benefits"]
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

        with st.expander("Input used for this check"):
            for field, value in zip(FIELDS, values):
                st.text(f"{field.replace('_', ' ').capitalize()}: {value or '(not provided)'}")

    st.caption(
        "Trained on the EMSCAD dataset: 17,880 postings, 866 of them fraudulent. "
        "This is decision support, not proof."
    )
