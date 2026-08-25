from __future__ import annotations
import uuid
from typing import Optional
from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON
from app.db.base import Base

JsonType = JSON().with_variant(JSONB, "postgresql")


def uid(): return uuid.uuid4()


class Job(Base):
    __tablename__ = "jobs"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    title: Mapped[str] = mapped_column(String(200))
    description_text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    requirements = relationship("JobRequirement", back_populates="job", cascade="all, delete-orphan")
    evaluations = relationship("Evaluation", back_populates="job", cascade="all, delete-orphan")


class JobRequirement(Base):
    __tablename__ = "job_requirements"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id"))
    category: Mapped[str] = mapped_column(String(40))
    requirement_text: Mapped[str] = mapped_column(Text)
    canonical_skill: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    importance: Mapped[str] = mapped_column(String(30), default="must_have")
    weight: Mapped[int] = mapped_column(default=10)
    is_hard_requirement: Mapped[bool] = mapped_column(Boolean, default=False)
    acceptable_equivalents: Mapped[list] = mapped_column(JsonType, default=list)
    transferable_signals: Mapped[list] = mapped_column(JsonType, default=list)
    job = relationship("Job", back_populates="requirements")
    matches = relationship("RequirementMatch", back_populates="requirement")


class Candidate(Base):
    __tablename__ = "candidates"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    display_name: Mapped[str] = mapped_column(String(200), default="Unnamed candidate")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    resumes = relationship("Resume", back_populates="candidate", cascade="all, delete-orphan")
    profiles = relationship("CandidateProfile", back_populates="candidate", cascade="all, delete-orphan")
    evaluations = relationship("Evaluation", back_populates="candidate", cascade="all, delete-orphan")


class Resume(Base):
    __tablename__ = "resumes"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id"))
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id"))
    filename: Mapped[str] = mapped_column(String(255))
    source_type: Mapped[str] = mapped_column(String(10))
    extracted_text: Mapped[str] = mapped_column(Text, default="")
    parse_status: Mapped[str] = mapped_column(String(30), default="pending")
    parse_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    candidate = relationship("Candidate", back_populates="resumes")
    profiles = relationship("CandidateProfile", back_populates="resume")


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id"))
    resume_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("resumes.id"))
    profile_json: Mapped[dict] = mapped_column(JsonType)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    candidate = relationship("Candidate", back_populates="profiles")
    resume = relationship("Resume", back_populates="profiles")


class Evaluation(Base):
    __tablename__ = "evaluations"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidates.id"))
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id"))
    keyword_baseline_score: Mapped[float] = mapped_column(Numeric(5, 2), default=0)
    final_score: Mapped[float] = mapped_column(Numeric(5, 2), default=0)
    recovery_status: Mapped[str] = mapped_column(String(30), default="not_recovered")
    stuffing_risk_level: Mapped[str] = mapped_column(String(20), default="none")
    evaluation_status: Mapped[str] = mapped_column(String(30), default="completed")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    candidate = relationship("Candidate", back_populates="evaluations")
    job = relationship("Job", back_populates="evaluations")
    matches = relationship("RequirementMatch", back_populates="evaluation", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="evaluation", cascade="all, delete-orphan")


class RequirementMatch(Base):
    __tablename__ = "requirement_matches"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    evaluation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("evaluations.id"))
    requirement_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("job_requirements.id"))
    status: Mapped[str] = mapped_column(String(40))
    confidence: Mapped[float] = mapped_column(Numeric(3, 2), default=0)
    points_awarded: Mapped[float] = mapped_column(Numeric(5, 2), default=0)
    explanation: Mapped[str] = mapped_column(Text, default="")
    evaluation = relationship("Evaluation", back_populates="matches")
    requirement = relationship("JobRequirement", back_populates="matches")
    evidence_items = relationship("EvidenceItem", back_populates="requirement_match", cascade="all, delete-orphan")


class EvidenceItem(Base):
    __tablename__ = "evidence_items"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    requirement_match_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("requirement_matches.id"))
    source_section: Mapped[str] = mapped_column(String(40), default="experience")
    quote_text: Mapped[str] = mapped_column(Text)
    start_offset: Mapped[Optional[int]] = mapped_column(nullable=True)
    end_offset: Mapped[Optional[int]] = mapped_column(nullable=True)
    evidence_type: Mapped[str] = mapped_column(String(30))
    validated: Mapped[bool] = mapped_column(Boolean, default=False)
    requirement_match = relationship("RequirementMatch", back_populates="evidence_items")


class Review(Base):
    __tablename__ = "reviews"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uid)
    evaluation_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("evaluations.id"))
    decision: Mapped[str] = mapped_column(String(30), default="pending")
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    evaluation = relationship("Evaluation", back_populates="reviews")
