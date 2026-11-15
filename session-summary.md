# Running summary (always loaded at the start of every session)

Last updated: 2026-11-15. Keep this file SHORT (under about 60 lines), plain facts, newest decisions win. No secrets ever.
Full history: `claude-code-session-log.md`.

## Project
- AIProjet: "ScamShield" — AI2002 (NUST/FAST AI course) semester project, Group 46 (Salman Asad 24i-3106, Ibrahim Ahmed 24i-3093). Path A (Software-Based). NLP classifier that detects fraudulent job postings (EMSCAD/Kaggle dataset) using TF-IDF + Logistic Regression and Random Forest, deployed via a mandatory Streamlit app. Final submission due 2026-12-06, demo 2026-12-07/09.
- Current goal: scaffold data loading + training pipeline, then Streamlit app.
- Open questions: none blocking yet.

## Slack bridge
- Set up from the HRAPK claude-slack-kit on 2026-11-15. Slack app "Claude Bridge AIProjet". Launchers: start-claude-slack.bat (new chat), continue-claude-slack.bat (latest chat). One Slack window at a time.

## Status (2026-11-15)
- DECISION: Hugging Face copy of the dataset is OK (project PDFs do not require Kaggle; only that the source is documented). Source to cite: huggingface.co/datasets/victor/real-or-fake-fake-jobposting-prediction (copy of Kaggle "Real / Fake Job Posting Prediction" by Shivam Bansal, EMSCAD).
- Step 1 done: data/fake_job_postings.csv (17,880 rows, 866 fraud / 17,014 legit).
- Playwright was only connected in the laptop VS Code session (ai-projet-38), not in the Slack one; that session was told to stop its Kaggle download.
- Next: step 2, load/clean/explore. Python 3.12, pandas, streamlit, pypdf installed; scikit-learn unchecked.
- The PDFs list a 25 Oct 2026 deadline for "Finalizing Dataset + Models"; check what the group submitted.
- GitHub: private repo https://github.com/ibrahimshaykh/AI_project created 2026-11-15 (README + .gitignore only; data, .env, slack-bridge, PDFs are ignored). Local folder is not yet a git repo.
