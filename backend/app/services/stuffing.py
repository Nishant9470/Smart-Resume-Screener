from app.services.taxonomy import taxonomy_for


def stuffing_risk(profile: dict, requirements, resume_text: str):
    relevant = {(r.canonical_skill or "").lower() for r in requirements}
    listed = {(s.get("name") or "").lower() for s in profile.get("skills", [])}
    body = " ".join(b.get("text", "") for x in profile.get("experience", []) for b in x.get("bullets", [])) + " " + " ".join(p.get("description", "") for p in profile.get("projects", []))
    unsupported = []
    for skill in relevant & listed:
        equivalents = taxonomy_for(skill)["equivalents"]
        if skill not in body.lower() and not any(x in body.lower() for x in equivalents): unsupported.append(skill)
    count = len(unsupported)
    return ("none" if not count else "low" if count == 1 else "medium" if count <= 3 else "high"), unsupported
