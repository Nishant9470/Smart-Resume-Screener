import re

# Evaluation receives a redacted copy. The original text is retained as the evidence source,
# so this safeguard does not delete information from the stored resume.
PROTECTED_ATTRIBUTE_PATTERN = re.compile(
    r"\b(date of birth|dob|age|gender|sex|marital status|religion|nationality|citizenship|"
    r"ethnicity|race|disability|medical condition)\s*[:\-]\s*.*?"
    r"(?=\s+(?:experience|skills|education|projects|certifications|summary)\s*:|[|;\n]|$)",
    re.IGNORECASE,
)


def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value.lower()).strip()


def clean_for_matching(text: str) -> str:
    """Preserve resume structure while making protected field values unavailable to evaluation."""
    return PROTECTED_ATTRIBUTE_PATTERN.sub(lambda match: f"{match.group(1)}: [redacted]", text)


def find_quote(text: str, quote: str):
    """Find a quote in original text while tolerating whitespace differences.

    Offsets always refer to the original extracted text, never an intermediate normalized copy.
    """
    normalized_quote = normalize(quote)
    if not normalized_quote:
        return None
    pattern = re.escape(normalized_quote).replace(r"\ ", r"\s+")
    match = re.search(pattern, text, flags=re.IGNORECASE)
    return (match.start(), match.end()) if match else None


def sentence_candidates(text: str):
    return [piece.strip(" -•\t") for piece in re.split(r"[\n\.]+", text) if piece.strip()]
