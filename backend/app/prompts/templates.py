RESUME_EXTRACTION_PROMPT = """Extract only facts explicitly present in this resume. Return JSON matching ResumeProfile.
Never infer ability, personality, protected attributes, or missing information. Every evidence_quote must be copied verbatim from the resume.
RESUME:\n{resume_text}"""

JOB_REQUIREMENTS_PROMPT = """Convert this Data Analyst job description to JobRequirements JSON. Use only stated requirements.
Requirement weights must total exactly 100. Treat preferred items as preferred, not exclusion gates.
JOB:\n{job_text}"""

REQUIREMENT_MATCHING_PROMPT = """For one job requirement and one resume, return RequirementMatchInput JSON.
Only classify demonstrated/equivalent/transferable when exact supporting quote(s) are present. Otherwise use not_mentioned or unsupported_or_insufficient.
Never infer skills from education alone or personal attributes. Never fabricate quotes.
REQUIREMENT: {requirement}\nRESUME: {resume_text}"""
