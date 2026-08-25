from pathlib import Path
import fitz


class ResumeParseError(ValueError):
    pass


def extract_resume_text(filename: str, payload: bytes) -> tuple[str, str]:
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        try:
            return payload.decode("utf-8"), "text"
        except UnicodeDecodeError:
            return payload.decode("latin-1"), "text"
    if suffix != ".pdf":
        raise ResumeParseError("Only PDF and plain-text resumes are supported.")
    try:
        document = fitz.open(stream=payload, filetype="pdf")
        text = "\n".join(page.get_text() for page in document).strip()
        document.close()
    except Exception as exc:
        raise ResumeParseError("The PDF could not be read. It may be corrupt, password-protected, or image-only.") from exc
    if not text:
        raise ResumeParseError("No selectable text was found. OCR is outside this MVP; upload a text-based PDF.")
    return text, "pdf"
