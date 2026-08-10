"""
Skill taxonomy used to detect skills inside resume text, grouped by category
so the UI can show them in organised badges instead of one big list.

Keep entries lowercase. Multi-word skills are fine ("power bi", "machine
learning") — the matcher does phrase-aware matching, not just single tokens.
"""

SKILL_TAXONOMY = {
    "Programming": [
        "python", "java", "c++", "c#", "javascript", "typescript", "sql",
        "r", "go", "rust", "kotlin", "swift", "php", "scala", "bash",
    ],
    "Data & Analytics": [
        "pandas", "numpy", "excel", "power bi", "tableau", "matplotlib",
        "seaborn", "plotly", "data analysis", "data visualization",
        "statistics", "eda", "exploratory data analysis", "dax",
        "google analytics", "a/b testing",
    ],
    "Machine Learning / AI": [
        "machine learning", "deep learning", "scikit-learn", "tensorflow",
        "pytorch", "nlp", "natural language processing", "computer vision",
        "transformers", "huggingface", "keras",
    ],
    "Databases": [
        "mysql", "postgresql", "mongodb", "sqlite", "oracle", "redis",
        "cassandra", "database design", "etl",
    ],
    "Cloud & DevOps": [
        "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "jenkins",
        "terraform", "git", "github", "gitlab",
    ],
    "Business Systems / ERP": [
        "netsuite", "oracle epm", "pbcs", "suitescript", "sdf",
        "saved searches", "erp", "sap", "salesforce", "data integration",
        "financial reporting", "budgeting", "planning",
    ],
    "Web Development": [
        "html", "css", "react", "node", "express", "django", "flask",
        "rest api", "mongodb", "next.js",
    ],
    "Cybersecurity": [
        "kali linux", "wireshark", "nikto", "penetration testing",
        "network security", "firewall", "siem", "vulnerability assessment",
    ],
    "Soft Skills": [
        "communication", "leadership", "teamwork", "collaboration",
        "problem solving", "presentation", "documentation",
        "stakeholder management", "time management", "adaptability",
    ],
}

# Flat lookup: skill phrase -> category, built once at import time.
SKILL_TO_CATEGORY = {
    skill: category
    for category, skills in SKILL_TAXONOMY.items()
    for skill in skills
}

# Strong action verbs that make resume bullets read as achievements rather
# than duties. Used to score bullet quality.
ACTION_VERBS = [
    "achieved", "analyzed", "analysed", "automated", "built", "created",
    "delivered", "designed", "developed", "drove", "enhanced",
    "established", "executed", "generated", "implemented", "improved",
    "increased", "initiated", "launched", "led", "managed", "optimized",
    "optimised", "orchestrated", "produced", "reduced", "resolved",
    "spearheaded", "streamlined", "supported", "transformed",
]

SECTION_KEYWORDS = {
    "summary": ["profile", "summary", "objective", "about me"],
    "education": ["education", "academic", "qualification"],
    "experience": ["experience", "internship", "work history", "employment"],
    "skills": ["skills", "technical skills", "core competencies"],
    "projects": ["projects", "project work"],
    "certifications": ["certification", "certificate", "licenses"],
}
