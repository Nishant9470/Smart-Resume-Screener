# Evaluation

The repository includes one synthetic Data Analyst job and eight fixtures: seven valid text resumes plus one invalid-PDF fixture. The dataset is designed to test behavior, not to claim real-world hiring accuracy.

The verified central comparison is:

| Candidate | Baseline | Final | Expected outcome |
|---|---:|---:|---|
| Aisha Patel | 75.0 | 82.0 | Strong match; not recovered. |
| Ravi Mehta | 30.0 | 80.12 | Recovered with eight validated evidence items. |
| Jordan Lee | 55.0 | 40.4 | High keyword-stuffing warning. |

The test suite additionally checks PDF/text parsing, invalid files, protected-field exclusion from evaluation, quote validation, requirement relevance, malformed LLM JSON retry, provider failure handling, deterministic score bounds, requirement weights, recovery conditions, and the end-to-end demo flow.

This demonstrates that the application can recover its intentionally overlooked candidate; it does not establish fairness, legal compliance, or predictive validity in a live hiring environment.
