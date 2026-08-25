from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session, joinedload
from app.db.session import get_db
from app.config import settings
from app.models.models import Job, JobRequirement, Candidate, Resume, CandidateProfile, Evaluation, RequirementMatch, Review
from app.schemas.domain import JobCreate, RequirementUpdate, ReviewCreate
from app.services.extraction import extract_job_requirements, extract_resume_profile
from app.services.pdf_parser import extract_resume_text, ResumeParseError
from app.services.evaluation import evaluate_job
from app.services.llm import LlmServiceError, LlmValidationError

router = APIRouter(prefix="/api")

def job_payload(job):
    return {"id": str(job.id), "title": job.title, "description_text": job.description_text, "requirements": [{"id": str(r.id), "category": r.category, "requirement_text": r.requirement_text, "canonical_skill": r.canonical_skill, "importance": r.importance, "weight": r.weight, "is_hard_requirement": r.is_hard_requirement, "acceptable_equivalents": r.acceptable_equivalents, "transferable_signals": r.transferable_signals} for r in job.requirements]}

def eval_payload(e):
    return {"id": str(e.id), "candidate_id": str(e.candidate_id), "candidate_name": e.candidate.display_name, "keyword_baseline_score": float(e.keyword_baseline_score), "final_score": float(e.final_score), "recovery_status": e.recovery_status, "stuffing_risk_level": e.stuffing_risk_level, "evaluation_status": e.evaluation_status, "matches": [{"id": str(m.id), "requirement": m.requirement.requirement_text, "status": m.status, "confidence": float(m.confidence), "points_awarded": float(m.points_awarded), "explanation": m.explanation, "evidence_items": [{"quote_text": x.quote_text, "source_section": x.source_section, "evidence_type": x.evidence_type, "validated": True} for x in m.evidence_items if x.validated]} for m in e.matches], "reviews": [{"decision": x.decision, "note": x.note} for x in e.reviews]}

@router.post("/jobs", status_code=201)
def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    try:
        requirements = extract_job_requirements(payload.title, payload.description_text)
        job = Job(title=payload.title, description_text=payload.description_text)
        db.add(job); db.flush()
        for req in requirements.requirements:
            db.add(JobRequirement(job_id=job.id, **req.model_dump()))
        db.commit(); db.refresh(job)
        return job_payload(job)
    except (LlmServiceError, LlmValidationError) as exc:
        db.rollback()
        raise HTTPException(502, str(exc)) from exc

@router.get("/jobs")
def list_jobs(db: Session = Depends(get_db)):
    return [job_payload(job) for job in db.query(Job).all()]

@router.get("/jobs/{job_id}")
def get_job(job_id: UUID, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, "Job not found")
    return job_payload(job)

@router.put("/jobs/{job_id}/requirements")
def update_requirements(job_id: UUID, items: List[RequirementUpdate], db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, "Job not found")
    if sum(item.weight for item in items) != 100:
        raise HTTPException(422, "Requirement weights must total exactly 100.")
    if db.query(Evaluation).filter_by(job_id=job_id).first():
        raise HTTPException(409, "Requirements cannot be changed after evaluation. Create a new job to preserve evaluation evidence.")
    db.query(JobRequirement).filter_by(job_id=job_id).delete()
    for item in items: db.add(JobRequirement(job_id=job_id, **item.model_dump()))
    db.commit(); db.refresh(job)
    return job_payload(job)

@router.post("/jobs/{job_id}/resumes", status_code=201)
async def upload_resumes(job_id: UUID, files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    if not db.get(Job, job_id): raise HTTPException(404, "Job not found")
    responses=[]
    for file in files:
        payload = await file.read()
        if len(payload) > settings.max_upload_bytes: responses.append({"filename": file.filename, "status": "failed", "error": "File exceeds 10 MB limit."}); continue
        candidate = Candidate(display_name="Unnamed candidate")
        resume = Resume(candidate=candidate, job_id=job_id, filename=file.filename or "resume", source_type="unknown")
        db.add_all([candidate, resume]); db.flush()
        try:
            text, source_type = extract_resume_text(file.filename or "", payload)
            resume.extracted_text, resume.source_type = text, source_type
            profile = extract_resume_profile(text)
            candidate.display_name = profile.candidate_name or (file.filename or "Unnamed candidate").rsplit(".", 1)[0]
            db.add(CandidateProfile(candidate_id=candidate.id, resume_id=resume.id, profile_json=profile.model_dump()))
            resume.parse_status="parsed"
            responses.append({"candidate_id": str(candidate.id), "filename": file.filename, "status": "parsed"})
        except (ResumeParseError, LlmServiceError, LlmValidationError, ValueError) as exc:
            resume.parse_status="failed"; resume.parse_error=str(exc)
            responses.append({"candidate_id": str(candidate.id), "filename": file.filename, "status": "failed", "error": str(exc)})
    db.commit()
    return responses

@router.post("/jobs/{job_id}/evaluate")
def run_evaluation(job_id: UUID, db: Session = Depends(get_db)):
    job=db.get(Job, job_id)
    if not job: raise HTTPException(404, "Job not found")
    try:
        items = evaluate_job(db, job)
        db.commit()
        return [eval_payload(x) for x in items]
    except (LlmServiceError, LlmValidationError) as exc:
        db.rollback()
        raise HTTPException(502, str(exc)) from exc
    except Exception:
        db.rollback()
        raise

@router.get("/jobs/{job_id}/candidates")
def candidates(job_id: UUID, db: Session = Depends(get_db)):
    evaluations = db.query(Evaluation).options(joinedload(Evaluation.candidate), joinedload(Evaluation.matches).joinedload(RequirementMatch.requirement), joinedload(Evaluation.matches).joinedload(RequirementMatch.evidence_items), joinedload(Evaluation.reviews)).filter(Evaluation.job_id == job_id).order_by(Evaluation.final_score.desc()).all()
    return [eval_payload(x) for x in evaluations]

@router.get("/jobs/{job_id}/recovered-candidates")
def recovered(job_id: UUID, db: Session = Depends(get_db)):
    return [x for x in candidates(job_id, db) if x["recovery_status"] == "recovered"]

@router.get("/evaluations/{evaluation_id}")
def evaluation(evaluation_id: UUID, db: Session = Depends(get_db)):
    item=db.query(Evaluation).options(joinedload(Evaluation.candidate), joinedload(Evaluation.matches).joinedload(RequirementMatch.requirement), joinedload(Evaluation.matches).joinedload(RequirementMatch.evidence_items), joinedload(Evaluation.reviews)).filter(Evaluation.id == evaluation_id).first()
    if not item: raise HTTPException(404, "Evaluation not found")
    return eval_payload(item)

@router.post("/evaluations/{evaluation_id}/review", status_code=201)
def review(evaluation_id: UUID, payload: ReviewCreate, db: Session = Depends(get_db)):
    if not db.get(Evaluation, evaluation_id): raise HTTPException(404, "Evaluation not found")
    item=Review(evaluation_id=evaluation_id, **payload.model_dump()); db.add(item); db.commit()
    return {"id": str(item.id), "decision": item.decision, "note": item.note}

@router.get("/jobs/{job_id}/metrics")
def metrics(job_id: UUID, db: Session = Depends(get_db)):
    items=db.query(Evaluation).filter_by(job_id=job_id).all()
    return {"candidate_count": len(items), "recovered_count": sum(x.recovery_status == "recovered" for x in items), "average_keyword_baseline": round(sum(float(x.keyword_baseline_score) for x in items)/len(items),2) if items else 0, "average_final_score": round(sum(float(x.final_score) for x in items)/len(items),2) if items else 0}
