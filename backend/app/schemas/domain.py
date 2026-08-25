from __future__ import annotations
from typing import List, Literal, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator

MatchStatus = Literal["demonstrated", "semantic_equivalent", "transferable_evidence", "not_mentioned", "unsupported_or_insufficient"]


class EvidenceInput(BaseModel):
    quote_text: str = Field(min_length=1)
    source_section: Literal["experience", "projects", "skills", "education", "certifications", "summary", "other"] = "other"
    evidence_type: Literal["explicit", "equivalent", "transferable"]


class Skill(BaseModel):
    name: str
    category: Literal["technical", "tool", "domain", "soft_skill"] = "technical"
    mentioned_in_sections: List[str] = Field(default_factory=list)


class ExperienceBullet(BaseModel):
    text: str
    evidence_quote: str
    source_section: str = "experience"


class Experience(BaseModel):
    company: Optional[str] = None
    title: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    bullets: List[ExperienceBullet] = Field(default_factory=list)


class Project(BaseModel):
    name: Optional[str] = None
    description: str
    technologies: List[str] = Field(default_factory=list)
    evidence_quote: str


class Education(BaseModel):
    institution: Optional[str] = None
    degree: Optional[str] = None
    field: Optional[str] = None
    graduation_year: Optional[str] = None


class Certification(BaseModel):
    name: str
    evidence_quote: str


class ResumeProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    candidate_name: Optional[str] = None
    summary: Optional[str] = None
    skills: List[Skill] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    projects: List[Project] = Field(default_factory=list)
    education: List[Education] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)
    raw_evidence_spans: List[EvidenceInput] = Field(default_factory=list)


class JobRequirementInput(BaseModel):
    category: Literal["skill", "experience", "education", "responsibility"]
    requirement_text: str
    canonical_skill: Optional[str] = None
    importance: Literal["must_have", "preferred", "transferable"] = "must_have"
    weight: int = Field(ge=1, le=45)
    is_hard_requirement: bool = False
    acceptable_equivalents: List[str] = Field(default_factory=list)
    transferable_signals: List[str] = Field(default_factory=list)


class JobRequirements(BaseModel):
    model_config = ConfigDict(extra="forbid")
    job_title: str
    requirements: List[JobRequirementInput] = Field(min_length=1)

    @model_validator(mode="after")
    def weights_must_total_100(self):
        if sum(requirement.weight for requirement in self.requirements) != 100:
            raise ValueError("Job requirement weights must total exactly 100 before any stuffing penalty.")
        return self


class RequirementMatchInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requirement_id: str
    status: MatchStatus
    evidence_items: List[EvidenceInput] = Field(default_factory=list)
    llm_interpretation: str = ""
    confidence: float = Field(ge=0, le=1)


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description_text: str = Field(min_length=20)


class RequirementUpdate(BaseModel):
    requirement_text: str
    category: Literal["skill", "experience", "education", "responsibility"]
    canonical_skill: Optional[str] = None
    importance: Literal["must_have", "preferred", "transferable"]
    weight: int = Field(ge=1, le=45)
    is_hard_requirement: bool = False
    acceptable_equivalents: List[str] = Field(default_factory=list)
    transferable_signals: List[str] = Field(default_factory=list)


class ReviewCreate(BaseModel):
    decision: Literal["pending", "shortlisted", "not_selected", "needs_review"]
    note: Optional[str] = None


class JobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description_text: str
