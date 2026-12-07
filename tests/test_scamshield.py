"""Checks with representative inputs. Run: python -m tests.test_scamshield
The browser UI (assets/scanner.*) was checked by hand."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.data_processing import clean_text
from src.predict import predict

SCAM = dict(
    title="Data Entry Clerk - Work From Home",
    description="Earn $5000 weekly from home. No experience needed. Easy money. Apply using the link below, email your CV and a small registration fee to start immediately.",
    requirements="No experience required. Must have internet.",
    benefits="Unlimited income, daily cash",
)
REAL = dict(
    title="Senior Software Engineer",
    company_profile="We are a software company building analytics tools for hospitals.",
    description="Design and maintain Python services, review code and mentor junior engineers "
                "as part of an agile team.",
    requirements="5 years of Python, SQL, Git. Degree in computer science or equivalent.",
    benefits="Health insurance, paid time off, retirement plan",
)


def test_cleaning():
    assert clean_text(None) == ""
    assert clean_text("Visit http://x.com NOW!!") == "visit now"


def test_scam_and_real():
    for case, expected in [(SCAM, "Fraudulent"), (REAL, "Real")]:
        r = predict(**case)
        assert r["label"] == expected, r
        assert r["raised"] or r["lowered"], "explanation words missing"


def test_unreadable_text_gets_no_verdict():
    for text in ["", "!!!", "اردو متن"]:
        assert predict(description=text)["label"] == "Unclear"


def test_boundary_inputs_do_not_crash():
    long_text = "python developer " * 20_000  # far beyond what the app accepts
    for kwargs in [dict(description="engineer"), dict(title="   "), dict(description="1234 5678"),
                   dict(description="<script>alert(1)</script> software engineer"), dict(description=long_text)]:
        r = predict(**kwargs)
        assert r["label"] in ("Real", "Fraudulent", "Unclear"), r
        assert 0.0 <= r["fraud_probability"] <= 1.0


def test_outputs_are_consistent():
    assert predict(**SCAM) == predict(**SCAM)
    assert predict(**REAL) == predict(**REAL)


def test_pasted_headings_do_not_change_the_score():
    body = "Senior Software Engineer\nDesign Python services and mentor engineers.\n5 years of Python and SQL."
    with_headings = ("Senior Software Engineer\n\nJob Description\nDesign Python services and mentor engineers.\n\n"
                     "Requirements:\n5 years of Python and SQL.\n")
    assert predict(description=body)["fraud_probability"] == predict(description=with_headings)["fraud_probability"]


def test_app_starts():
    app = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py"), default_timeout=120).run()
    assert not app.exception, app.exception


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
    print("ALL CHECKS PASSED")
