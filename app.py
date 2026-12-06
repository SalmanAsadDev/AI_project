"""ScamShield Streamlit app: the user-facing interface of the pipeline.

The page is a three.js header (assets/hero.html) plus one custom two-way component
(assets/scanner.*). The component sends the posting to Python, Python runs the model,
and the result goes back to the component to display.
"""
import json
from pathlib import Path

import streamlit as st

from src.predict import predict

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
FIELDS = ["title", "company_profile", "description", "requirements", "benefits"]
MAX_FIELD_CHARS = 20_000

PAGE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,400..800&display=swap');
.stApp { background: #050816; }
header[data-testid="stHeader"] { display: none; }
.block-container { max-width: none; padding: 0 0 2rem; }
.stMain { overflow-x: hidden; }
iframe { border: 0; display: block; width: 100vw !important; max-width: 100vw !important; }
[data-testid="stVerticalBlock"] { gap: 0; }
::-webkit-scrollbar { width: 12px; }
::-webkit-scrollbar-track { background: #050816; }
::-webkit-scrollbar-thumb { background: #2a46ff; border-radius: 99px; border: 3px solid #050816; }
</style>
"""


def asset(name):
    return (ASSETS / name).read_text(encoding="utf-8")


@st.cache_data
def hero_html():
    """Hero page with three.js inlined, so the demo works without a CDN."""
    return asset("hero.html").replace("/*THREE*/", asset("three.min.js"))


@st.cache_data
def test_stats():
    metrics = json.loads((ROOT / "models" / "metrics.json").read_text())
    (tn, fp), (fn, tp) = metrics[metrics["best_model"]]["confusion_matrix"]
    return {"tn": tn, "fp": fp, "fn": fn, "tp": tp}


@st.cache_resource(show_spinner="Loading the model, first start only...")
def warm_up():
    """Load the model on page open, so the first scan is not slow."""
    predict()


scanner = st.components.v2.component(
    "scamshield_scanner", html=asset("scanner.html"), css=asset("scanner.css"), js=asset("scanner.js"),
)


def on_scan():
    """Runs when the component asks for a scan: check the posting and keep the result for the next render."""
    request = st.session_state.scanner.scan
    if not isinstance(request, dict):
        return
    fields = [str(request.get(name) or "")[:MAX_FIELD_CHARS] for name in FIELDS]
    if not any(value.strip() for value in fields):
        return
    st.session_state.scan_result = {"id": request.get("id"), **predict(*fields)}


st.set_page_config(page_title="ScamShield", page_icon=":material/shield:", layout="wide")
st.html(PAGE_CSS)
st.iframe(hero_html(), height=560)
try:
    warm_up()
except FileNotFoundError:
    st.error("Model files are missing. Run `python -m src.train` first.")
    st.stop()

scanner(
    data={"result": st.session_state.get("scan_result"), "stats": test_stats()},
    key="scanner",
    on_scan_change=on_scan,
)
