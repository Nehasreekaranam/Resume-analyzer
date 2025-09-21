import os
import json
from pdfminer.high_level import extract_text

# ---------------- Config ----------------
resumes_folder = "sampledata"   # folder where your 10 resumes are stored
job_description = """
We are hiring for a Python Developer role.
Must-have: Python, SQL, Data Structures.
Nice-to-have: Machine Learning, Django, Cloud.
"""

# ---------------- Matching Function ----------------
def match_resume(resume_text, jd_text):
    must_have = ["python", "sql", "data structures"]
    nice_to_have = ["machine learning", "django", "cloud"]

    resume_lower = resume_text.lower()

    matched_must = [skill for skill in must_have if skill in resume_lower]
    matched_nice = [skill for skill in nice_to_have if skill in resume_lower]

    hard_score = (len(matched_must) / len(must_have)) * 100
    semantic_score = (len(matched_nice) / len(nice_to_have)) * 100

    final_score = 0.7 * hard_score + 0.3 * semantic_score

    if final_score >= 70:
        verdict = "High"
    elif final_score >= 40:
        verdict = "Medium"
    else:
        verdict = "Low"

    missing_skills = [s for s in must_have + nice_to_have if s not in matched_must + matched_nice]

    return {
        "resume_name": "Unknown",
        "hard_score": round(hard_score, 2),
        "semantic_score": round(semantic_score, 2),
        "final_score": round(final_score, 2),
        "verdict": verdict,
        "matched_must_have": matched_must,
        "matched_nice_to_have": matched_nice,
        "missing_skills": missing_skills
    }

# ---------------- Process All Resumes ----------------
results = []
resumes = [f for f in os.listdir(resumes_folder) if f.endswith(".pdf")]

print("📂 Found resumes:", resumes)

for resume in resumes:
    path = os.path.join(resumes_folder, resume)
    try:
        text = extract_text(path)
        result = match_resume(text, job_description)
        result["resume_name"] = resume
        results.append(result)
    except Exception as e:
        print(f"⚠️ Could not process {resume}: {e}")

# ---------------- Save Results ----------------
with open("resume_scoring_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4)

print("✅ Resume scoring completed. Saved to resume_scoring_results.json")