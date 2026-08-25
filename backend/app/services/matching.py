import re
from app.schemas.domain import RequirementMatchInput, EvidenceInput
from app.services.text import clean_for_matching, sentence_candidates
from app.services.taxonomy import taxonomy_for
from app.services.llm import structured_response
from app.prompts.templates import REQUIREMENT_MATCHING_PROMPT

BASELINE_KEYWORD_VARIANTS = {
    "dashboarding": ["dashboard", "dashboards"],
    "data cleaning": ["data cleaning", "cleaned data", "clean data"],
    "stakeholder communication": ["stakeholder", "stakeholders"],
    "relevant analytics experience": ["analytics experience", "analytical experience"],
}


def keyword_baseline(requirements, resume_text: str):
    text = clean_for_matching(resume_text).lower()
    total = sum(r.weight for r in requirements if r.canonical_skill) or 1
    matched = 0
    for requirement in requirements:
        term = (requirement.canonical_skill or "").lower()
        terms = BASELINE_KEYWORD_VARIANTS.get(term, [term])
        if term and any(re.search(r"(?<!\w)" + re.escape(candidate) + r"(?!\w)", text) for candidate in terms):
            matched += requirement.weight
    return round(matched / total * 100, 2)


def local_requirement_match(requirement, resume_text: str):
    text = clean_for_matching(resume_text)
    lower = text.lower()
    skill = (requirement.canonical_skill or requirement.requirement_text).lower()
    taxonomy = taxonomy_for(skill)
    sentences = sentence_candidates(text)
    direct_terms = [skill]
    equivalent_terms = list(set(requirement.acceptable_equivalents + taxonomy["equivalents"]))
    signal_terms = list(set(requirement.transferable_signals + taxonomy["signals"]))

    def evidence_for(terms, evidence_type):
        chosen = [s for s in sentences if any(re.search(r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)", s.lower()) for term in terms)]
        return [EvidenceInput(quote_text=s, source_section="experience", evidence_type=evidence_type) for s in chosen[:2]]

    direct = evidence_for(direct_terms, "explicit")
    if direct:
        return RequirementMatchInput(requirement_id=str(requirement.id), status="demonstrated", evidence_items=direct, llm_interpretation="The resume explicitly mentions the requirement.", confidence=.9)
    equivalent = evidence_for(equivalent_terms, "equivalent")
    if equivalent:
        return RequirementMatchInput(requirement_id=str(requirement.id), status="semantic_equivalent", evidence_items=equivalent, llm_interpretation="The resume cites an accepted equivalent tool or capability.", confidence=.8)
    transferable = evidence_for(signal_terms, "transferable")
    if transferable:
        return RequirementMatchInput(requirement_id=str(requirement.id), status="transferable_evidence", evidence_items=transferable, llm_interpretation="The resume contains a transferable work signal.", confidence=.7)
    return RequirementMatchInput(requirement_id=str(requirement.id), status="not_mentioned", evidence_items=[], llm_interpretation="No usable evidence was found in this resume.", confidence=.7)


def evidence_supports_claim(requirement, status: str, quote: str) -> bool:
    """Require a deterministic, requirement-relevant signal in each validated quote.

    Existence alone is insufficient: an LLM cannot use an unrelated resume sentence as
    evidence for a positive claim.
    """
    text = clean_for_matching(quote).lower()
    skill = (requirement.canonical_skill or requirement.requirement_text).lower()
    taxonomy = taxonomy_for(skill)
    if status == "demonstrated":
        terms = BASELINE_KEYWORD_VARIANTS.get(skill, [skill])
    elif status == "semantic_equivalent":
        terms = list(set(requirement.acceptable_equivalents + taxonomy["equivalents"]))
    elif status == "transferable_evidence":
        terms = list(set(requirement.transferable_signals + taxonomy["signals"]))
    else:
        return False
    return any(re.search(r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)", text) for term in terms)


def match_requirement(requirement, resume_text: str):
    """LLM semantic interpretation with a conservative, evidence-only fallback."""
    prompt = REQUIREMENT_MATCHING_PROMPT.format(requirement=requirement.requirement_text, resume_text=clean_for_matching(resume_text))
    return structured_response(prompt, RequirementMatchInput, lambda: local_requirement_match(requirement, resume_text).model_dump())
