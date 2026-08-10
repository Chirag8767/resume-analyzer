"""
Matches a resume against the job catalog. The original project only did a
plain substring check ("is this keyword anywhere in the text?") which is
easy to fool and gives no sense of overall fit. This adds a TF-IDF cosine
similarity score on top of keyword overlap, so wording/context counts too.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _keyword_match(resume_lower_text: str, keywords: list) -> tuple:
    matched = [kw for kw in keywords if kw in resume_lower_text]
    missing = [kw for kw in keywords if kw not in matched]
    pct = len(matched) / len(keywords) if keywords else 0
    return matched, missing, pct


def match_jobs(resume_lower_text: str, jobs: list, top_n: int = 8) -> list:
    if not jobs:
        return []

    # Weight each job's keywords into its document so exact skill terms
    # pull more weight than incidental words in the description.
    job_docs = [
        (job["description"] + " ") + (" ".join(job["keywords"]) + " ") * 3
        for job in jobs
    ]
    corpus = [resume_lower_text] + job_docs

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        tfidf = vectorizer.fit_transform(corpus)
        similarities = cosine_similarity(tfidf[0:1], tfidf[1:]).flatten()
    except ValueError:
        # Empty vocabulary (e.g. resume text failed to extract)
        similarities = [0.0] * len(jobs)

    results = []
    for job, sim in zip(jobs, similarities):
        matched, missing, kw_pct = _keyword_match(resume_lower_text, job["keywords"])
        combined = round((0.5 * sim + 0.5 * kw_pct) * 100)
        if matched or sim > 0.05:
            results.append({
                "title": job["title"],
                "description": job["description"],
                "matched_keywords": matched,
                "missing_keywords": missing,
                "score": max(combined, 0),
            })

    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:top_n]
