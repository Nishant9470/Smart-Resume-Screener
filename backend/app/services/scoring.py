FACTORS = {"demonstrated": 1.0, "semantic_equivalent": .85, "transferable_evidence": .70, "not_mentioned": 0, "unsupported_or_insufficient": 0}


def evidence_quality_factor(evidence_items):
    if not evidence_items: return 0
    sections = {item.source_section for item in evidence_items if item.validated}
    if not sections: return 0
    if "experience" in sections or "projects" in sections: return 1.0
    if "certifications" in sections: return .7
    return .7


def match_points(requirement, status, evidence_items):
    return round(float(requirement.weight) * FACTORS[status] * evidence_quality_factor(evidence_items), 2)


def stuffing_penalty(level: str):
    return {"none": 0, "low": 2, "medium": 5, "high": 10}[level]


def final_score(matches, stuffing_level):
    return max(0, min(100, round(sum(float(m.points_awarded) for m in matches) - stuffing_penalty(stuffing_level), 2)))


def recovery_status(keyword_score, final, matches):
    semantic_or_transferable = sum(float(m.points_awarded) for m in matches if m.status in {"semantic_equivalent", "transferable_evidence"})
    validated = sum(1 for m in matches for e in m.evidence_items if e.validated)
    return "recovered" if keyword_score < 50 and final >= 65 and semantic_or_transferable >= 20 and validated >= 2 else "not_recovered"
