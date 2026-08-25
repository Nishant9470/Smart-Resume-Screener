# Scoring methodology

Each job has a recruiter-visible requirement set whose weights total exactly 100 before penalties. For a validated requirement match:

```text
points = requirement weight × match factor × evidence-quality factor
```

| Status | Match factor |
|---|---:|
| Demonstrated | 1.00 |
| Semantic equivalent | 0.85 |
| Transferable evidence | 0.70 |
| Not mentioned | 0.00 |
| Unsupported / insufficient | 0.00 |

Evidence from source-derived `experience` or `projects` sections has factor `1.00`. Validated skill-list or certification-only evidence has factor `0.70`. No validated evidence means factor `0.00`.

Keyword-stuffing penalties are deterministic and capped at 10 points: `none=0`, `low=2`, `medium=5`, `high=10`. The final score is clamped to 0–100. `Not mentioned` is neutral: it does not receive a negative penalty.

## Candidate Recovery

A candidate is recovered only when all approved conditions hold:

```text
keyword baseline < 50
final score >= 65
semantic or transferable points >= 20
at least two validated evidence items
```

The baseline contains no LLM or semantic logic. It uses normalized exact keyword variants only, which makes the comparison with evidence-based recovery visible in the demo.
