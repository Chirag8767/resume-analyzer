"""
Turns a raw resume PDF into structured data: contact details, detected
skills, section presence, bullet points, and a rough work-duration
estimate. This is the piece that used to not exist at all in the original
project (it only did a substring keyword check against the whole PDF text).
"""

import re
from datetime import datetime

from pypdf import PdfReader

from core.skills_data import SKILL_TO_CATEGORY, SECTION_KEYWORDS

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\+?\d{1,3}[\s-]?)?\d{10}\b|\+?\d{1,3}[\s-]?\d{4,5}[\s-]?\d{4,5}")
LINKEDIN_RE = re.compile(r"(https?://)?(www\.)?linkedin\.com/[a-zA-Z0-9\-_/]+", re.I)
GITHUB_RE = re.compile(r"(https?://)?(www\.)?github\.com/[a-zA-Z0-9\-_/]+", re.I)

MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep",
          "oct", "nov", "dec")
# Matches things like "JAN'24 - PRESENT", "June 2025 - July 2025",
# "12/2025 - present", "2024 - 2026"
DATE_RANGE_RE = re.compile(
    r"(?P<start>(?:%s)[a-z]*\.?\s*['\u2019]?\s*\d{2,4}|\d{4})"
    r"\s*[-\u2013\u2014]\s*"
    r"(?P<end>present|current|(?:%s)[a-z]*\.?\s*['\u2019]?\s*\d{2,4}|\d{4})"
    % ("|".join(MONTHS), "|".join(MONTHS)),
    re.I,
)

BULLET_PREFIXES = ("▪", "-", "•", "*", "◦", "●", "‣")


def extract_text_from_pdf(file_stream) -> str:
    """Extract raw text from an in-memory PDF file object."""
    reader = PdfReader(file_stream)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def _find_contact_info(text: str) -> dict:
    email = EMAIL_RE.search(text)
    phone = PHONE_RE.search(text)
    linkedin = LINKEDIN_RE.search(text)
    github = GITHUB_RE.search(text)
    return {
        "email": email.group(0) if email else None,
        "phone": phone.group(0).strip() if phone else None,
        "linkedin": linkedin.group(0) if linkedin else None,
        "github": github.group(0) if github else None,
    }


def _guess_name(text: str) -> str:
    """Heuristic: the first non-empty line that isn't an email/phone/URL
    and looks like a short name (2-4 words, no digits) is probably the
    candidate's name — resumes conventionally lead with it."""
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if EMAIL_RE.search(line) or PHONE_RE.search(line):
            continue
        words = line.split()
        if 1 <= len(words) <= 4 and not any(ch.isdigit() for ch in line):
            return line
    return "Candidate"


def _detect_sections(lower_text: str) -> dict:
    found = {}
    for section, keywords in SECTION_KEYWORDS.items():
        found[section] = any(kw in lower_text for kw in keywords)
    return found


def _extract_skills(lower_text: str) -> dict:
    """Returns {category: [skills]} for every taxonomy skill found as a
    whole phrase in the resume text."""
    found = {}
    for skill, category in SKILL_TO_CATEGORY.items():
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, lower_text):
            found.setdefault(category, []).append(skill)
    for category in found:
        found[category] = sorted(set(found[category]))
    return found


def _extract_bullets(text: str) -> list:
    bullets = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and stripped[0] in BULLET_PREFIXES:
            bullets.append(stripped.lstrip("".join(BULLET_PREFIXES)).strip())
    return bullets


def _month_to_num(token: str) -> int:
    token = token[:3].lower()
    return MONTHS.index(token) + 1 if token in MONTHS else 1


def _parse_date_token(token: str, ref_year: int):
    token = token.strip().lower()
    if token in ("present", "current"):
        return datetime.now()
    m = re.match(r"([a-z]{3,})[a-z]*\.?\s*['\u2019]?\s*(\d{2,4})", token)
    if m:
        month = _month_to_num(m.group(1))
        year = int(m.group(2))
        year = year + 2000 if year < 100 else year
        return datetime(year, month, 1)
    if re.match(r"^\d{4}$", token):
        return datetime(int(token), 1, 1)
    return None


def _estimate_experience_months(text: str) -> int:
    """Best-effort total months across all detected date ranges. This is a
    heuristic, not a precise HR calculation — resumes format dates too
    inconsistently for anything stronger without a much bigger parser."""
    total_months = 0
    ref_year = datetime.now().year
    for match in DATE_RANGE_RE.finditer(text):
        start = _parse_date_token(match.group("start"), ref_year)
        end = _parse_date_token(match.group("end"), ref_year)
        if start and end and end >= start:
            months = (end.year - start.year) * 12 + (end.month - start.month)
            # Guard against picking up unrelated year ranges (e.g. "2020-2024"
            # education years) being double counted as huge spans.
            if 0 <= months <= 120:
                total_months += months
    return total_months


def parse_resume(file_stream) -> dict:
    """Main entry point: extract everything the analyzer/matcher need."""
    raw_text = extract_text_from_pdf(file_stream)
    lower_text = raw_text.lower()

    word_count = len(raw_text.split())
    bullets = _extract_bullets(raw_text)

    return {
        "raw_text": raw_text,
        "lower_text": lower_text,
        "word_count": word_count,
        "name": _guess_name(raw_text),
        "contact": _find_contact_info(raw_text),
        "sections_found": _detect_sections(lower_text),
        "skills_by_category": _extract_skills(lower_text),
        "bullets": bullets,
        "experience_months": _estimate_experience_months(raw_text),
    }
