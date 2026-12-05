"""End-to-end checks with representative inputs. Run: python -m tests.test_scamshield"""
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


def check_app(inputs):
    app = AppTest.from_file("../app.py", default_timeout=60).run()
    fields = [app.text_input[0], *app.text_area]
    keys = ["title", "company_profile", "description", "requirements", "benefits"]
    for field, key in zip(fields, keys):
        field.input(inputs.get(key, ""))
    next(b for b in app.button if b.label == "Run ScamShield check").click().run()
    assert not app.exception, app.exception
    return app


if __name__ == "__main__":
    assert clean_text(None) == ""
    assert clean_text("Visit http://x.com NOW!!") == "visit now"
    for name, case, expected in [("scam", SCAM, "Fraudulent"), ("real", REAL, "Real")]:
        r = predict(**case)
        print(f"{name}: expected={expected} got={r['label']} fraud_prob={r['fraud_probability']:.3f}")
        shown = check_app(case)
        assert len(shown.metric) == 2
        assert r["label"] == expected
    assert len(check_app({}).warning) == 1
    sample = AppTest.from_file("../app.py", default_timeout=60).run()
    sample.button[0].click().run()  # "Try a scam example" fills and checks
    assert len(sample.metric) == 2
    assert sample.text_input[0].value == SCAM["title"]
    assert len(check_app({"title": "   "}).exception) == 0
    print("ALL CHECKS PASSED")
