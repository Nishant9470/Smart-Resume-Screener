from sqlalchemy.orm import Session
from app.models.models import Evaluation, RequirementMatch, EvidenceItem, Resume, Candidate
from app.services.matching import evidence_supports_claim, keyword_baseline, match_requirement
from app.services.evidence import infer_source_section, validate_evidence
from app.services.scoring import match_points, final_score, recovery_status
from app.services.stuffing import stuffing_risk


EVIDENCE_TYPE_FOR_STATUS = {
    "demonstrated": "explicit",
    "semantic_equivalent": "equivalent",
    "transferable_evidence": "transferable",
}


def explanation_for(status: str, valid_evidence_count: int) -> str:
    """Only application-generated, validated facts are shown as explanations."""
    if status == "demonstrated":
        return "Validated resume evidence directly demonstrates this requirement."
    if status == "semantic_equivalent":
        return "Validated resume evidence demonstrates an accepted equivalent capability."
    if status == "transferable_evidence":
        return "Validated resume evidence demonstrates a transferable relevant capability."
    if status == "not_mentioned":
        return "No usable evidence was found in this resume. This is not a finding that the candidate lacks the skill."
    return "The proposed claim did not contain sufficient validated resume evidence."


def evaluate_candidate(db: Session, job, candidate, resume, profile):
    old = db.query(Evaluation).filter_by(job_id=job.id, candidate_id=candidate.id).first()
    if old:
        db.delete(old); db.flush()
    requirements = job.requirements
    baseline = keyword_baseline(requirements, resume.extracted_text)
    risk, _ = stuffing_risk(profile.profile_json, requirements, resume.extracted_text)
    evaluation = Evaluation(candidate_id=candidate.id, job_id=job.id, keyword_baseline_score=baseline, stuffing_risk_level=risk)
    db.add(evaluation); db.flush()
    created_matches = []
    for requirement in requirements:
        llm_match = match_requirement(requirement, resume.extracted_text)
        if llm_match.requirement_id != str(requirement.id):
            # A model may not redirect a claim to a different requirement.
            llm_match.status = "unsupported_or_insufficient"
            llm_match.evidence_items = []
        expected_type = EVIDENCE_TYPE_FOR_STATUS.get(llm_match.status)
        match = RequirementMatch(evaluation_id=evaluation.id, requirement_id=requirement.id, status=llm_match.status, confidence=llm_match.confidence, explanation="")
        db.add(match); db.flush()
        for item in llm_match.evidence_items:
            # Evidence type must support the claimed match status; a label alone cannot upgrade it.
            if expected_type is None or item.evidence_type != expected_type:
                continue
            valid, start, end = validate_evidence(resume.extracted_text, item.quote_text)
            valid = valid and evidence_supports_claim(requirement, llm_match.status, item.quote_text)
            if not valid:
                start = end = None
            db.add(EvidenceItem(requirement_match_id=match.id, source_section=infer_source_section(resume.extracted_text, start), quote_text=item.quote_text, start_offset=start, end_offset=end, evidence_type=item.evidence_type, validated=valid))
        db.flush()
        if expected_type is not None and not any(item.validated for item in match.evidence_items):
            match.status = "unsupported_or_insufficient"
        # LLM interpretations never enter user-facing explanations or scoring.
        match.explanation = explanation_for(match.status, sum(item.validated for item in match.evidence_items))
        match.points_awarded = match_points(requirement, match.status, match.evidence_items)
        created_matches.append(match)
    evaluation.final_score = final_score(created_matches, risk)
    evaluation.recovery_status = recovery_status(baseline, evaluation.final_score, created_matches)
    db.flush(); db.refresh(evaluation)
    return evaluation


def evaluate_job(db: Session, job):
    results = []
    resumes = db.query(Resume).filter_by(job_id=job.id, parse_status="parsed").all()
    for resume in resumes:
        candidate = db.get(Candidate, resume.candidate_id)
        profile = next((p for p in reversed(candidate.profiles) if p.resume_id == resume.id), None)
        if resume and profile and resume.parse_status == "parsed": results.append(evaluate_candidate(db, job, candidate, resume, profile))
    return results
