# Resume Analyzer

Upload a PDF resume and get:

- **A resume quality score (0–100)** — contact info completeness, section
  structure, action-verb usage, quantified achievements, length, and
  formatting, each broken out separately.
- **Detected skills**, pulled from a categorized taxonomy (programming,
  data/analytics, ML, cloud/DevOps, ERP/business systems, cybersecurity,
  soft skills, etc.) and matched as whole phrases, not loose substrings.
- **Job matches** against a role catalog, scored with a blend of TF-IDF
  cosine similarity (so wording/context counts) and keyword overlap, with
  matched vs. missing keywords shown per role.
- **A downloadable plain-text report** of the whole analysis.

This works for any resume — it doesn't require a target job description.

## What changed from the original project

- **Removed the hardcoded MySQL credentials.** The original `app.py` had a
  real username/password baked in to connect to a MySQL server. That's a
  security problem on its own (plaintext secrets, especially if this ever
  ends up in a public Git history) and made the project unrunnable for
  anyone without that exact database. Job data now lives in a local
  **SQLite** file that's created and seeded automatically on first run —
  no server, no secrets.
- **Real resume parsing**, not just a whole-document substring search:
  contact info, name, section detection, bullet extraction, and a rough
  work-duration estimate.
- **A resume quality score independent of any job** — the original only
  ever compared your resume to job postings; it had no way to tell you the
  resume itself was well-structured.
- **TF-IDF-based job matching** instead of pure substring keyword checks,
  plus a "missing keywords" list per role so you know what to add.
- **A proper UI**: drag-and-drop upload, score breakdown bars, skill
  badges, downloadable report.

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000`.

The SQLite database (`resume_analyzer.db`) and its seed data
(`data/jobs_seed.json`) are created automatically on first run.

## Adding or editing job roles

Edit `data/jobs_seed.json` before the first run (or delete
`resume_analyzer.db` to reseed). Each entry needs a `title`, a short
`description`, and a `keywords` list — keep keywords lowercase and
specific (tool/technology names match better than generic words).

## Project structure

```
app.py                   Flask routes
core/
  extractor.py            PDF -> structured resume data
  analyzer.py              resume quality scoring + suggestions
  matcher.py                TF-IDF + keyword job matching
  db.py                      SQLite job storage
  skills_data.py              skill taxonomy, action verbs, section keywords
data/jobs_seed.json      seed job catalog
templates/               Jinja templates
static/                  CSS + JS
```

## Notes on the scoring

The score is a heuristic, not a certified ATS simulator — no tool can
perfectly replicate every real applicant tracking system. It's meant to
catch the same things a careful human reviewer would flag in the first ten
seconds: missing contact info, no clear sections, weak bullet phrasing, no
measurable outcomes. Treat the suggestions as a checklist, not gospel.

## Production notes

This is set up for local/single-user use out of the box. To put it on the
public internet with your own GitHub repo, see **[DEPLOYMENT.md](DEPLOYMENT.md)**
— it covers pushing to GitHub and deploying to Render, Railway, or
PythonAnywhere, plus the couple of things worth knowing before sharing the
link (single worker, ephemeral SQLite on some free tiers).
