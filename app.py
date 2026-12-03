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
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,800&display=swap');
.stApp, .stApp input, .stApp textarea, .stApp button, .stApp h3 {
    font-family: 'Bricolage Grotesque', 'Segoe UI', sans-serif; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 60rem; padding-top: 2.5rem; }
iframe { border: 0; }
[data-testid="stForm"] { background: #0e1c30; border: 1px solid #1f3552; border-radius: 16px; padding: 1.6rem; }
.stApp input, .stApp textarea { caret-color: #3ee58a; }
.stApp input::placeholder, .stApp textarea::placeholder { color: #8fa7c4; opacity: 1; }
::selection { background: #3ee58a; color: #07111f; }
.stButton button, .stFormSubmitButton button { min-height: 44px; border-radius: 10px;
    transition: transform .2s cubic-bezier(.16,1,.3,1); }
.stButton button:hover, .stFormSubmitButton button:hover { transform: translateY(-1px); }
.stFormSubmitButton button { background: #3ee58a; color: #06210f; border: 0; font-weight: 800; }
.stFormSubmitButton button:hover, .stFormSubmitButton button:focus { background: #6bf0a8; color: #06210f; }
button:focus-visible { outline: 2px solid #eaf2fb; outline-offset: 3px; }
.verdict { --tone: #3ee58a; margin: 1.5rem 0 1rem; padding: 1.5rem 1.6rem; border-radius: 16px;
    background: color-mix(in srgb, var(--tone) 11%, #07111f); border: 1px solid var(--tone);
    animation: reveal .6s cubic-bezier(.16,1,.3,1); }
.verdict.bad { --tone: #ff6b6b; }
.verdict strong { display: block; font-size: 1.9rem; line-height: 1.15; color: var(--tone); }
.verdict span { display: block; margin-top: .35rem; color: #c9d9ec; }
.meter { height: 10px; margin-top: 1.1rem; border-radius: 99px; background: #1f3552; overflow: hidden; }
.meter i { display: block; height: 100%; background: var(--tone); transform-origin: left;
    animation: fill .9s cubic-bezier(.16,1,.3,1); }
[data-testid="stMetricValue"] { font-variant-numeric: tabular-nums; }
@keyframes reveal { from { clip-path: inset(0 100% 0 0 round 16px); } to { clip-path: inset(0 0 0 0 round 16px); } }
@keyframes fill { from { transform: scaleX(0); } }
@media (prefers-reduced-motion: reduce) { .stApp * { animation: none !important; transition: none !important; } }
</style>
"""


@st.cache_data
def hero_html():
    """Hero page with three.js inlined, so the demo works without a CDN."""
    page = (ASSETS / "hero.html").read_text(encoding="utf-8")
    return page.replace("/*THREE*/", (ASSETS / "three.min.js").read_text(encoding="utf-8"))


def fill_sample(name):
    for field, value in SAMPLES[name].items():
        st.session_state[field] = value


st.set_page_config(page_title="ScamShield", page_icon=":material/shield:")
st.html(CSS)
st.iframe(hero_html(), height=420)

st.subheader("Paste a job posting")
left, right, _ = st.columns([1, 1, 1])
left.button("Try a scam example", on_click=fill_sample, args=("scam",), width="stretch")
right.button("Try a genuine example", on_click=fill_sample, args=("real",), width="stretch")

with st.form("job_form"):
    title = st.text_input("Job title", key="title", placeholder="e.g. Data Entry Clerk")
    company_profile = st.text_area("Company profile", key="company_profile", height=90,
                                   placeholder="Who is hiring?")
    description = st.text_area("Job description", key="description", height=150,
                               placeholder="What the posting says the job is")
    col1, col2 = st.columns(2)
    requirements = col1.text_area("Requirements", key="requirements", height=110)
    benefits = col2.text_area("Benefits", key="benefits", height=110)
    submitted = st.form_submit_button("Run ScamShield check", width="stretch")

if submitted:
    values = [title, company_profile, description, requirements, benefits]
    if not any(value.strip() for value in values):
        st.warning("Fill in at least one field, then run the check.")
    else:
        try:
            result = predict(*values)
        except FileNotFoundError:
            st.error("Model files are missing. Run `python -m src.train` first.")
            st.stop()
        fraud_pct = result["fraud_probability"] * 100
        bad = result["label"] == "Fraudulent"
        headline = "Likely fraudulent" if bad else "Looks real"
        advice = ("Do not send money or personal details. Verify the employer through its official website."
                  if bad else "No strong scam pattern found. Still verify the employer before sharing details.")
        # Only fixed strings and numbers go into this HTML, never user input.
        st.html(
            f'<div class="verdict{" bad" if bad else ""}" role="status"><strong>{headline}</strong>'
            f'<span>{advice}</span><div class="meter" aria-hidden="true">'
            f'<i style="width:{fraud_pct:.1f}%"></i></div></div>'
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
