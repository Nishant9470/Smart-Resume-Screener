import re
from app.schemas.domain import ResumeProfile, JobRequirements, JobRequirementInput, Skill, Experience, ExperienceBullet, Project, EvidenceInput
from app.services.llm import structured_response
from app.services.text import clean_for_matching, sentence_candidates
from app.prompts.templates import RESUME_EXTRACTION_PROMPT, JOB_REQUIREMENTS_PROMPT
from app.services.taxonomy import SKILL_TAXONOMY


def _resume_fallback(text: str):
    clean = clean_for_matching(text)
    sentences = sentence_candidates(clean)
    skills = []
    for skill, data in SKILL_TAXONOMY.items():
        terms = [skill] + data["equivalents"]
        sections = []
        if any(term in clean.lower() for term in terms): sections.append("skills")
        if sections: skills.append(Skill(name=skill.title(), category="tool", mentioned_in_sections=sections))
    bullets = [ExperienceBullet(text=s, evidence_quote=s, source_section="experience") for s in sentences if any(word in s.lower() for word in ["built", "created", "queried", "automated", "analy", "dashboard", "presented", "cleaned", "report"])]
    projects = [Project(name=None, description=s, technologies=[], evidence_quote=s) for s in sentences if "project" in s.lower()]
    name_match = re.search(r"(?im)^name\s*:\s*(.+)$", clean)
    return ResumeProfile(candidate_name=name_match.group(1).strip() if name_match else None, skills=skills, experience=[Experience(bullets=bullets)] if bullets else [], projects=projects, raw_evidence_spans=[]).model_dump()


def extract_resume_profile(text: str) -> ResumeProfile:
    return structured_response(RESUME_EXTRACTION_PROMPT.format(resume_text=clean_for_matching(text)), ResumeProfile, lambda: _resume_fallback(text))


def _job_fallback(title: str, text: str):
    lower = text.lower()
    definitions = [
        # These total 100, so every score is interpretable before the optional 0–10 stuffing penalty.
        ("SQL", "skill", "must_have", 20), ("dashboarding", "skill", "must_have", 20),
        ("data cleaning", "skill", "must_have", 15), ("stakeholder communication", "responsibility", "must_have", 10),
        ("relevant analytics experience", "experience", "must_have", 25), ("Tableau", "skill", "preferred", 5),
        ("Excel", "skill", "preferred", 5),
    ]
    reqs = []
    for canonical, category, importance, weight in definitions:
        terms = [canonical.lower()] + SKILL_TAXONOMY.get(canonical.lower(), {}).get("equivalents", [])
        if "data analyst" in title.lower() or canonical == "relevant analytics experience" or any(t in lower for t in terms):
            tax = SKILL_TAXONOMY.get(canonical.lower(), {"equivalents": [], "signals": []})
            reqs.append(JobRequirementInput(category=category, requirement_text=canonical, canonical_skill=canonical, importance=importance, weight=weight, acceptable_equivalents=tax["equivalents"], transferable_signals=tax["signals"]))
    if not reqs:
        reqs.append(JobRequirementInput(category="skill", requirement_text="Data analysis", canonical_skill="data analysis", importance="must_have", weight=100))
    return JobRequirements(job_title=title, requirements=reqs).model_dump()


def extract_job_requirements(title: str, text: str) -> JobRequirements:
    return structured_response(JOB_REQUIREMENTS_PROMPT.format(job_text=text), JobRequirements, lambda: _job_fallback(title, text))
