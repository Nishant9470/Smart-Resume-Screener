# 2–3 minute demonstration script

Use the actual synthetic Data Analyst job and candidates in `sample-data/`. Keep the focus on the baseline-versus-evidence comparison—not on claiming automated hiring accuracy.

## 0:00–0:20 — Problem

“Traditional screening often relies on exact keywords. That can miss candidates who describe the same capability with a different tool or job title. This project is Smart Resume Screener: Evidence-Based Candidate Recovery.”

## 0:20–0:45 — Job requirements

Create the provided Data Analyst job. Point to the weighted requirements: SQL, dashboarding, data cleaning, stakeholder communication, relevant analytical experience, Tableau, and Excel. State that the weights total 100 and are visible for review.

## 0:45–1:05 — Keyword baseline

Upload the seven valid synthetic resumes and run evaluation. Show the paired scores on the dashboard. Point out that Ravi Mehta’s keyword baseline is **30.0**, despite having relevant work evidence.

## 1:05–1:35 — Candidate Recovery

Open the prominent **Recovered Candidates** section. Show Ravi’s final evidence score of **80.12** and explain that the app flags recovery only after meeting all four deterministic conditions, including at least two validated evidence items.

## 1:35–2:00 — Ravi’s evidence

Open Ravi’s detail view. Show the score breakdown and requirement cards. Highlight the visibly separate validated quotes:

- PostgreSQL reporting as evidence for SQL equivalence.
- Power BI visual reports as dashboarding/Tableau-equivalent evidence.
- Performance-insight reporting and leadership communication as transferable evidence.

Point out the `not mentioned` rows, if any, are neutral rather than automatic rejection signals.

## 2:00–2:20 — Keyword stuffing

Open Jordan Lee. Show the high keyword-stuffing warning and explain that keyword-list claims without work/project/certification support are not treated as proof.

## 2:20–2:40 — Deterministic score and human review

Return to Ravi’s score breakdown. Explain: “The LLM proposes structured evidence, but Pydantic validation, quote checks, requirement-signal checks, score calculation, penalties, recovery status, and displayed explanations are deterministic application logic.” Select a recruiter review decision and save it. State that no candidate is automatically hired or rejected.

## 2:40–3:00 — Architecture and impact

Show the short architecture diagram/documentation: React → FastAPI → PostgreSQL, with PyMuPDF and an optional structured LLM adapter. Close with: “The result is not an AI hiring decision. It is an auditable recovery queue that helps a recruiter notice qualified evidence conventional keyword filters may overlook.”
