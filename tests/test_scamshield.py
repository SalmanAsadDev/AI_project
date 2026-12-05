"""Checks with representative inputs. Run: python -m tests.test_scamshield
The browser UI (assets/scanner.*) is checked with Playwright; see the report's Testing section."""
from streamlit.testing.v1 import AppTest

from src.data_processing import clean_text
from src.predict import predict

SCAM = dict(
    title="Data Entry Clerk - Work From Home",
    description="Earn $5000 weekly from home. No experience needed. Send your bank details "
                "and a small registration fee by wire transfer to start immediately. Easy money.",
    requirements="No experience required. Must have internet.",
    benefits="Unlimited income, daily cash payments",
)
REAL = dict(
    title="Senior Software Engineer",
    company_profile="We are a software company building analytics tools for hospitals.",
    description="Design and maintain Python services, review code and mentor junior engineers "
                "as part of an agile team.",
    requirements="5 years of Python, SQL, Git. Degree in computer science or equivalent.",
    benefits="Health insurance, paid time off, retirement plan",
)


if __name__ == "__main__":
    assert clean_text(None) == ""
    assert clean_text("Visit http://x.com NOW!!") == "visit now"
    for name, case, expected in [("scam", SCAM, "Fraudulent"), ("real", REAL, "Real")]:
        r = predict(**case)
        print(f"{name}: expected={expected} got={r['label']} fraud_prob={r['fraud_probability']:.3f}")
        assert r["label"] == expected
        assert r["raised"] or r["lowered"], "explanation words missing"
    app = AppTest.from_file("../app.py", default_timeout=120).run()
    assert not app.exception, app.exception
    print("ALL CHECKS PASSED")
