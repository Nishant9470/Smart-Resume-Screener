# API

FastAPI serves interactive OpenAPI documentation at `/docs`.

| Method | Endpoint | Current behavior |
|---|---|---|
| `GET` | `/health` | Health response. |
| `POST` | `/api/jobs` | Creates a job and extracts requirement records. LLM failures return a safe `502`. |
| `GET` | `/api/jobs` | Lists jobs. |
| `GET` | `/api/jobs/{job_id}` | Returns a job and its requirements. |
| `PUT` | `/api/jobs/{job_id}/requirements` | Replaces requirements before evaluation only; weights must total 100. |
| `POST` | `/api/jobs/{job_id}/resumes` | Uploads one or more `.pdf` or `.txt` resumes and returns per-file parse status. |
| `POST` | `/api/jobs/{job_id}/evaluate` | Evaluates parsed resumes for that job. |
| `GET` | `/api/jobs/{job_id}/candidates` | Returns score-sorted candidate evaluations with validated evidence only. |
| `GET` | `/api/jobs/{job_id}/recovered-candidates` | Returns candidates with recovery status `recovered`. |
| `GET` | `/api/jobs/{job_id}/metrics` | Returns simple count and average-score metrics. |
| `GET` | `/api/evaluations/{evaluation_id}` | Returns one evaluation and its validated evidence. |
| `POST` | `/api/evaluations/{evaluation_id}/review` | Stores a human review decision and optional note. |

No API endpoint makes a hiring or rejection decision.
