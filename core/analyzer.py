"""
Scores overall resume quality (independent of any specific job) and
generates plain-language suggestions. This is the "for any resume" part —
it doesn't need a job description to be useful.
"""

import re

from core.skills_data import ACTION_VERBS

QUANT_RE = re.compile(r"\b\d+(\.\d+)?\s*%|\b\d{2,}\b")


def _score_contact(contact: dict) -> tuple:
    points = 0
    missing = []
    if contact["email"]:
        points += 4
    else:
        missing.append("an email address")
    if contact["phone"]:
        points += 3
    else:
        missing.append("a phone number")
    if contact["linkedin"] or contact["github"]:
        points += 3
    else:
        missing.append("a LinkedIn or GitHub link")
    return points, missing


def _score_sections(sections_found: dict) -> tuple:
    weights = {
        "education": 5, "experience": 5, "skills": 5,
        "projects": 3, "summary": 2,
    }
    points = 0
    missing = []
    for section, weight in weights.items():
        if sections_found.get(section):
            points += weight
        else:
            missing.append(section)
    return points, missing


def _score_skills(skills_by_category: dict) -> tuple:
    total_skills = sum(len(v) for v in skills_by_category.values())
    points = min(20, total_skills * 2)
    return points, total_skills


def _score_action_verbs(bullets: list) -> tuple:
    if not bullets:
        return 0, 0
    verb_hits = sum(
        1 for b in bullets
        if b.split() and b.split()[0].lower().strip(".,") in ACTION_VERBS
    )
    ratio = verb_hits / len(bullets)
    return round(ratio * 15), verb_hits


def _score_quantification(bullets: list) -> tuple:
    if not bullets:
        return 0, 0
    hits = sum(1 for b in bullets if QUANT_RE.search(b))
    ratio = hits / len(bullets)
    return round(ratio * 15), hits


def _score_length(word_count: int) -> int:
    if 300 <= word_count <= 900:
        return 10
    if 200 <= word_count < 300 or 900 < word_count <= 1100:
        return 6
    return 2


def _score_bullets(bullets: list, word_count: int) -> int:
    if not bullets:
        return 0
    # Reward resumes that lean on bullets rather than dense paragraphs.
    return 10 if len(bullets) >= 5 else round(len(bullets) / 5 * 10)


def analyze_resume(parsed: dict) -> dict:
    contact_pts, missing_contact = _score_contact(parsed["contact"])
    section_pts, missing_sections = _score_sections(parsed["sections_found"])
    skill_pts, total_skills = _score_skills(parsed["skills_by_category"])
    verb_pts, verb_hits = _score_action_verbs(parsed["bullets"])
    quant_pts, quant_hits = _score_quantification(parsed["bullets"])
    length_pts = _score_length(parsed["word_count"])
    bullet_pts = _score_bullets(parsed["bullets"], parsed["word_count"])

    breakdown = [
        {"label": "Contact information", "points": contact_pts, "max": 10},
        {"label": "Resume structure", "points": section_pts, "max": 20},
        {"label": "Skill coverage", "points": skill_pts, "max": 20},
        {"label": "Action-driven bullets", "points": verb_pts, "max": 15},
        {"label": "Quantified impact", "points": quant_pts, "max": 15},
        {"label": "Length & readability", "points": length_pts, "max": 10},
        {"label": "Formatting (bullet use)", "points": bullet_pts, "max": 10},
    ]
    total = sum(item["points"] for item in breakdown)

    suggestions = []
    if missing_contact:
        suggestions.append(
            "Add " + " and ".join(missing_contact) + " near the top so recruiters and ATS software can find them."
        )
    if missing_sections:
        suggestions.append(
            "Consider adding a clearly labeled " + ", ".join(missing_sections) +
            " section — many applicant tracking systems look for these headers explicitly."
        )
    if total_skills < 8:
        suggestions.append(
            "List more specific tools and technologies (not just soft skills) so keyword-matching systems and recruiters can find you for the right roles."
        )
    if parsed["bullets"] and verb_hits / max(len(parsed["bullets"]), 1) < 0.5:
        suggestions.append(
            "Start more bullet points with strong action verbs (e.g. 'Built', 'Led', 'Automated') instead of passive phrasing."
        )
    if parsed["bullets"] and quant_hits / max(len(parsed["bullets"]), 1) < 0.3:
        suggestions.append(
            "Add numbers where you can — team size, time saved, percentage improvement, dataset size — quantified results are far more persuasive than descriptions alone."
        )
    if parsed["word_count"] < 250:
        suggestions.append("Your resume looks short — add more detail on projects or achievements.")
    elif parsed["word_count"] > 1100:
        suggestions.append("Your resume is quite long — trim it toward one page of tightly written impact statements.")
    if not parsed["bullets"]:
        suggestions.append("Use bullet points instead of paragraphs — they're easier to scan and easier for ATS parsers to segment.")

    if not suggestions:
        suggestions.append("Solid resume overall — the structure, skills, and quantified results are all in good shape.")

    return {
        "total_score": min(total, 100),
        "breakdown": breakdown,
        "suggestions": suggestions,
        "total_skills": total_skills,
    }
