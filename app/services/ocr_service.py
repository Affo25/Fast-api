import re
from pathlib import Path

from pypdf import PdfReader


def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text)
    return "\n".join(pages).strip()


def parse_mcq_answers(text: str) -> dict[str, str]:
    """Extract MCQ answers like Q1: A, Q1-A, 1) B from text."""
    answers: dict[str, str] = {}
    patterns = [
        r"(?:Q|q|Question\s*)(\d+)\s*[:\-.)]\s*([A-Ea-e])",
        r"^(\d+)\s*[:\-.)]\s*([A-Ea-e])\b",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.MULTILINE):
            q_num = match.group(1)
            answer = match.group(2).upper()
            key = f"Q{q_num}"
            if key not in answers:
                answers[key] = answer
    return answers
