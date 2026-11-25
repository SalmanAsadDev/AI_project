"""ScamShield Streamlit app: Stage 7 of the pipeline — the user-facing interface."""
import streamlit as st

from src.predict import predict

st.set_page_config(page_title="ScamShield", page_icon="shield")

st.title("ScamShield — Fake Job Posting Detector")
st.write(
    "Paste the details of a job posting below. ScamShield will tell you whether it "
    "looks like a real listing or a fraudulent one, based on patterns learned from "
    "17,880 real-world postings."
)

with st.form("job_form"):
    title = st.text_input("Job Title")
    company_profile = st.text_area("Company Profile", height=100)
    description = st.text_area("Job Description", height=150)
    requirements = st.text_area("Requirements", height=100)
    benefits = st.text_area("Benefits", height=80)
    submitted = st.form_submit_button("Run ScamShield Check")

if submitted:
    if not any([title, company_profile, description, requirements, benefits]):
        st.warning("Please fill in at least one field before running the check.")
    else:
        result = predict(title, company_profile, description, requirements, benefits)
        label = result["label"]
        confidence_pct = result["confidence"] * 100
        fraud_pct = result["fraud_probability"] * 100

        if label == "Fraudulent":
            st.error(f"Predicted: {label}")
        else:
            st.success(f"Predicted: {label}")

        col1, col2 = st.columns(2)
        col1.metric("Confidence Score", f"{confidence_pct:.1f}%")
        col2.metric("Fraud Probability", f"{fraud_pct:.1f}%")

        with st.expander("Input conditions used"):
            st.write("**Title:**", title or "(not provided)")
            st.write("**Company Profile:**", company_profile or "(not provided)")
            st.write("**Description:**", description or "(not provided)")
            st.write("**Requirements:**", requirements or "(not provided)")
            st.write("**Benefits:**", benefits or "(not provided)")

        st.info(
            "ScamShield flags listings that textually resemble known scam job postings "
            "from the EMSCAD dataset (17,880 listings, 866 confirmed fraudulent). This is "
            "a decision-support signal, not proof — always verify independently before "
            "sharing personal information or paying any fee to a recruiter."
        )
