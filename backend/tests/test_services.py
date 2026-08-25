from types import SimpleNamespace
import fitz
import pytest
from app.services.evidence import infer_source_section, validate_evidence
from app.services.matching import evidence_supports_claim, keyword_baseline, local_requirement_match
from app.services.scoring import final_score, recovery_status, stuffing_penalty
from app.services.pdf_parser import extract_resume_text, ResumeParseError
from app.services.extraction import extract_resume_profile
from app.services.text import clean_for_matching
from app.schemas.domain import JobRequirementInput, JobRequirements, ResumeProfile
from app.services.llm import LlmServiceError, LlmValidationError, structured_response
from app.config import settings
from pydantic import ValidationError

def req(id, skill, weight, equivalents=None, signals=None):
    return SimpleNamespace(id=id, canonical_skill=skill, requirement_text=skill, weight=weight, acceptable_equivalents=equivalents or [], transferable_signals=signals or [])

def test_evidence_is_validated_against_source():
    assert validate_evidence("Built Power BI dashboards", "Power BI dashboards")[0] is True
    assert validate_evidence("Built Power BI dashboards", "Built Tableau dashboards")[0] is False

def test_baseline_is_exact_not_semantic():
    sql=req("1", "SQL", 10)
    assert keyword_baseline([sql], "Used PostgreSQL for reporting") == 0
    assert keyword_baseline([sql], "Used SQL for reporting") == 100

def test_equivalent_is_not_direct_match():
    dashboard=req("1", "dashboarding", 15, ["Power BI"])
    result=local_requirement_match(dashboard, "Created Power BI dashboards for managers.")
    assert result.status == "semantic_equivalent"

def test_not_mentioned_is_neutral():
    result=local_requirement_match(req("1", "Tableau", 5), "Created reports in Excel.")
    assert result.status == "not_mentioned"

def test_invalid_pdf_is_graceful():
    try: extract_resume_text("bad.pdf", b"not a pdf")
    except ResumeParseError: pass
    else: assert False

def test_text_based_pdf_is_extracted():
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Experience: Used SQL for reporting.")
    text, source_type = extract_resume_text("resume.pdf", document.tobytes())
    assert source_type == "pdf"
    assert "Used SQL" in text

def test_section_is_derived_from_source_not_model_label():
    text = "Skills:\nSQL\nExperience:\nBuilt SQL reports."
    valid, offset, _ = validate_evidence(text, "SQL")
    assert valid and infer_source_section(text, offset) == "skills"
    valid, offset, _ = validate_evidence(text, "Built SQL reports")
    assert valid and infer_source_section(text, offset) == "experience"

def test_protected_lines_are_not_extracted_as_evidence():
    source="Name: Ada\nGender: Female Experience: Built SQL reports for managers.\nNationality: Example"
    profile=extract_resume_profile(source)
    rendered=str(profile.model_dump()).lower()
    assert "female" not in rendered
    assert "built sql reports" in clean_for_matching(source).lower()
    assert "female" not in clean_for_matching(source).lower()

def test_recovery_requires_conditions():
    evidence=[SimpleNamespace(validated=True, source_section="experience")]
    matches=[SimpleNamespace(status="semantic_equivalent", points_awarded=25, evidence_items=evidence), SimpleNamespace(status="transferable_evidence", points_awarded=20, evidence_items=evidence)]
    assert recovery_status(30, 70, matches) == "recovered"

def test_positive_claim_needs_requirement_relevant_quote():
    sql=req("1", "SQL", 10, ["PostgreSQL"])
    assert evidence_supports_claim(sql, "semantic_equivalent", "Queried PostgreSQL data.")
    assert not evidence_supports_claim(sql, "semantic_equivalent", "Nationality: Example")
    assert not evidence_supports_claim(sql, "demonstrated", "Built a Tableau dashboard.")

def test_weights_must_total_100():
    try:
        JobRequirements(job_title="Data Analyst", requirements=[JobRequirementInput(category="skill", requirement_text="SQL", weight=99)])
    except ValidationError:
        pass
    else:
        assert False, "non-100 requirement weights must be rejected"

def test_scoring_bounds_and_penalty_cap():
    assert stuffing_penalty("high") == 10
    matches=[SimpleNamespace(points_awarded=200)]
    assert final_score(matches, "high") == 100
    assert final_score([], "high") == 0

def test_malformed_llm_json_is_retried_once(monkeypatch):
    calls = []
    class Completions:
        def create(self, **kwargs):
            calls.append(kwargs)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="{not-json"))])
    class FakeOpenAI:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=Completions())
    monkeypatch.setattr(settings, "openai_api_key", "test-key")
    monkeypatch.setattr("openai.OpenAI", FakeOpenAI)
    with pytest.raises(LlmValidationError):
        structured_response("prompt", ResumeProfile, lambda: {})
    assert len(calls) == 2

def test_llm_provider_failure_is_safe(monkeypatch):
    class Completions:
        def create(self, **kwargs):
            raise RuntimeError("network unavailable")
    class FakeOpenAI:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=Completions())
    monkeypatch.setattr(settings, "openai_api_key", "test-key")
    monkeypatch.setattr("openai.OpenAI", FakeOpenAI)
    with pytest.raises(LlmServiceError):
        structured_response("prompt", ResumeProfile, lambda: {})
