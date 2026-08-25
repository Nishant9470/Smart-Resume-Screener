from typing import Optional
from app.services.text import find_quote

SECTION_MARKERS = {
    "experience": ("experience", "employment", "work history"),
    "projects": ("project",),
    "skills": ("skills", "technical skills"),
    "education": ("education",),
    "certifications": ("certification", "certifications"),
    "summary": ("summary", "profile"),
}


def validate_evidence(resume_text: str, quote: str):
    span = find_quote(resume_text, quote)
    if span is None:
        return False, None, None
    return True, span[0], span[1]


def infer_source_section(resume_text: str, offset: Optional[int]) -> str:
    """Infer the section from source text; never trust an LLM-provided section label."""
    if offset is None:
        return "other"
    preceding = resume_text[:offset].lower().splitlines()
    current_line = resume_text[offset:].splitlines()[0].lower() if resume_text[offset:] else ""
    for line in [current_line, *reversed(preceding[-20:])]:
        for section, markers in SECTION_MARKERS.items():
            if any(marker in line for marker in markers):
                return section
    return "other"
