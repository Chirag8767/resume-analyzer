import io
import os
import uuid

from flask import Flask, render_template, request, redirect, url_for, flash, send_file, abort

from core.db import init_db, load_jobs
from core.extractor import parse_resume
from core.analyzer import analyze_resume
from core.matcher import match_jobs

app = Flask(__name__)
# In production, set a SECRET_KEY environment variable instead of relying on
# the fallback below — see DEPLOYMENT.md.
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit

init_db()

# In-memory store for generated text reports so they can be downloaded
# right after analysis, without re-uploading the PDF. Fine for a local /
# single-user demo app; swap for a real cache/db if you deploy this.
_REPORT_STORE = {}


def _build_report_text(parsed, analysis, matches) -> str:
    lines = [
        f"Resume Analysis Report — {parsed['name']}",
        "=" * 50,
        "",
        f"Overall Resume Score: {analysis['total_score']}/100",
        "",
        "Score Breakdown:",
    ]
    for item in analysis["breakdown"]:
        lines.append(f"  - {item['label']}: {item['points']}/{item['max']}")

    lines += ["", "Suggestions:"]
    for s in analysis["suggestions"]:
        lines.append(f"  - {s}")

    lines += ["", "Detected Skills:"]
    for category, skills in parsed["skills_by_category"].items():
        lines.append(f"  {category}: {', '.join(skills)}")

    lines += ["", "Top Job Matches:"]
    for job in matches:
        lines.append(f"  - {job['title']} ({job['score']}% match)")
        if job["matched_keywords"]:
            lines.append(f"      Matched: {', '.join(job['matched_keywords'])}")
        if job["missing_keywords"]:
            lines.append(f"      Missing: {', '.join(job['missing_keywords'])}")

    return "\n".join(lines)


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    if "resume" not in request.files or request.files["resume"].filename == "":
        flash("Please choose a PDF resume to upload.")
        return redirect(url_for("index"))

    file = request.files["resume"]
    if not file.filename.lower().endswith(".pdf"):
        flash("Only PDF files are supported right now.")
        return redirect(url_for("index"))

    try:
        parsed = parse_resume(io.BytesIO(file.read()))
    except Exception:
        flash("Couldn't read that PDF — it may be scanned/image-based or corrupted. Try a text-based PDF export.")
        return redirect(url_for("index"))

    if not parsed["raw_text"].strip():
        flash("No readable text found in that PDF. If it's a scanned image, try exporting a text-based PDF instead.")
        return redirect(url_for("index"))

    analysis = analyze_resume(parsed)
    jobs = load_jobs()
    matches = match_jobs(parsed["lower_text"], jobs)

    report_id = str(uuid.uuid4())
    _REPORT_STORE[report_id] = _build_report_text(parsed, analysis, matches)

    return render_template(
        "result.html",
        name=parsed["name"],
        contact=parsed["contact"],
        sections_found=parsed["sections_found"],
        skills_by_category=parsed["skills_by_category"],
        experience_months=parsed["experience_months"],
        analysis=analysis,
        matches=matches,
        report_id=report_id,
    )


@app.route("/download/<report_id>")
def download_report(report_id):
    report = _REPORT_STORE.get(report_id)
    if not report:
        abort(404)
    buffer = io.BytesIO(report.encode("utf-8"))
    return send_file(
        buffer,
        mimetype="text/plain",
        as_attachment=True,
        download_name="resume_analysis_report.txt",
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
