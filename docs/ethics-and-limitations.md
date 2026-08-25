# Ethics and limitations

This is a human-in-the-loop review assistant, not an automated employment decision-maker. The recruiter records the final decision.

The original extracted resume is stored as evidence source text. Before extraction and matching, the application redacts values from labelled protected/irrelevant fields such as age, gender, religion, nationality, ethnicity/race, marital status, and disability/medical condition. It does not delete the original evidence source; these values simply cannot influence matching or scoring.

The prompts and application logic also prohibit inference of personality, protected characteristics, or ability from education alone.

Important limitations:

- The MVP supports only text-based PDFs and `.txt` files; it does not implement OCR.
- Taxonomy coverage is small and Data Analyst-specific.
- Quote grounding demonstrates what is written, not whether the claim is true or sufficient for a job.
- The synthetic dataset is intentionally small and cannot prove accuracy, lack of bias, legal compliance, or hiring outcomes.
- Recruiters must review evidence, use job-relevant criteria, and follow their organization’s legal and ethical obligations.
