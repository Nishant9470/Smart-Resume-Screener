# Smart Resume Screener: Evidence-Based Candidate Recovery

Smart Resume Screener is a Data Analyst resume-screening **decision-support** application. Its purpose is to recover candidates who conventional exact-keyword screening may under-rank, while giving a recruiter concrete evidence to verify the recommendation.

## The recruitment problem

Traditional screening often treats a missing exact phrase as a missing capability. A candidate who writes “Created Power BI visual reports” and “Queried PostgreSQL data” may be overlooked for a role asking for “Tableau” and “SQL,” even when the resume gives relevant work evidence. Conversely, a skills list can repeat job keywords without showing that the candidate used them.

The central demonstration is intentional:

- **Ravi Mehta:** low keyword baseline, strong evidence-based score, shown as a recovered candidate.
- **Aisha Patel:** normal strong exact-keyword match, not recovered.
- **Jordan Lee:** keyword-rich skills list with a high unsupported-keyword-stuffing warning.

The app never automatically hires or rejects a person. It produces a review recommendation and lets a recruiter record the final human decision.

## What the MVP implements

- PDF and text resume ingestion; PyMuPDF extracts selectable PDF text.
- Structured resume and job-requirement extraction using strict Pydantic schemas.
- A deliberately simple normalized exact-keyword baseline.
- LLM-assisted semantic-equivalence and transferable-capability interpretation.
- Evidence-grounded matching: every positive score contribution needs a verified quote from the original extracted resume and a deterministic, requirement-relevant signal.
- Requirement statuses: `demonstrated`, `semantic equivalent`, `transferable evidence`, `not mentioned`, and `unsupported/insufficient`.
- Deterministic scoring: the LLM never calculates the final score.
- Neutral handling of missing evidence: `not mentioned` receives zero points, not a negative penalty.
- Keyword-stuffing risk flags for relevant skills listed without supporting experience/project/certification evidence.
- Candidate Recovery queue: baseline `<50`, final score `>=65`, semantic/transferable points `>=20`, and at least two validated evidence items.
- Human recruiter review actions and PostgreSQL-ready persistence through SQLAlchemy/Alembic.

## Architecture

One React frontend calls one FastAPI backend, which uses SQLAlchemy with PostgreSQL in deployment. SQLite is supported for local demo/testing. The backend parses files, validates LLM structures, verifies evidence, calculates deterministic scores, and stores evaluations.

See [architecture details](docs/architecture.md), [API reference](docs/api.md), and [scoring methodology](docs/scoring-methodology.md).

## Local run

Prerequisites: Python 3.9+, Node.js, npm. PostgreSQL is optional for the local SQLite demo.

```bash
cp .env.example .env
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
cd backend
../backend/.venv/bin/alembic upgrade head
../backend/.venv/bin/uvicorn app.main:app --reload
```

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Backend Swagger documentation is at `http://localhost:8000/docs`.

Set `OPENAI_API_KEY` in `.env` to use the LLM adapter. Without a key, the app uses its conservative local Data Analyst taxonomy fallback so the synthetic demo remains runnable. Evidence verification and deterministic scoring apply in both modes.

## Demo data

Create a job using `sample-data/jobs/data-analyst.txt`, then upload the seven valid `.txt` files in `sample-data/resumes/`. `08_invalid.pdf` is a deliberate invalid-file fixture.

The current verified results are:

| Candidate | Keyword baseline | Final score | Expected result |
|---|---:|---:|---|
| Aisha Patel | 75.0 | 82.0 | Strong match, not recovered |
| Ravi Mehta | 30.0 | 80.12 | Recovered candidate with validated evidence |
| Jordan Lee | 55.0 | 40.4 | High keyword-stuffing warning |

## Limitations

- No OCR: scanned/image-only PDFs are rejected.
- Semantic equivalence is intentionally limited to a small Data Analyst taxonomy.
- A resume is incomplete, self-reported evidence; this is not a prediction of job performance or hiring suitability.
- The synthetic dataset demonstrates system behavior; it is not a fairness or accuracy study.

## Documentation

- [Architecture](docs/architecture.md)
- [API](docs/api.md)
- [LLM prompts and controls](docs/llm-prompts.md)
- [Scoring methodology](docs/scoring-methodology.md)
- [Evaluation](docs/evaluation.md)
- [Ethics and limitations](docs/ethics-and-limitations.md)
- [2–3 minute demo script](docs/demo-script.md)
