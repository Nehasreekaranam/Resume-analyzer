import json
import os
from sentence_transformers import SentenceTransformer
import numpy as np
import re

# ------------------ Load HuggingFace model ------------------
model = SentenceTransformer('all-MiniLM-L6-v2')

def get_embedding(text):
    return model.encode(text)

def cosine_similarity(vec1, vec2):
    return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

# ------------------ Load JD ------------------
with open("parsed_jd.json", "r") as f:
    jd = json.load(f)

jd_text = "Must-have skills: " + ", ".join(jd["must_have"]) + ". Nice-to-have: " + ", ".join(jd["nice_to_have"])
jd_embedding = get_embedding(jd_text)

# ------------------ Hard Match Function ------------------
def hard_match(resume_text, jd):
    resume_text = resume_text.lower()
    must_have = jd["must_have"]
    nice_to_have = jd["nice_to_have"]

    matched_must = [skill for skill in must_have if skill.lower() in resume_text]
    matched_nice = [skill for skill in nice_to_have if skill.lower() in resume_text]

    total_must = len(must_have) if must_have else 1
    total_nice = len(nice_to_have) if nice_to_have else 1

    hard_score = (len(matched_must)/total_must * 0.7 + len(matched_nice)/total_nice * 0.3) * 100
    missing_skills = list(set(must_have + nice_to_have) - set(matched_must + matched_nice))

    return hard_score, matched_must, matched_nice, missing_skills

# ------------------ Process All Resumes ------------------
resume_folder = "resumes_text"  # folder containing resume text files (.txt)
results = []

for resume_file in os.listdir(resume_folder):
    if resume_file.endswith(".txt"):
        with open(os.path.join(resume_folder, resume_file), "r", encoding="utf-8") as f:
            resume_text = f.read()

        # Hard Match
        hard_score, matched_must, matched_nice, missing_skills = hard_match(resume_text, jd)

        # Semantic Match
        resume_embedding = get_embedding(resume_text)
        semantic_score = cosine_similarity(jd_embedding, resume_embedding) * 100

        # Final Score (weighted)
        final_score = 0.6 * hard_score + 0.4 * semantic_score
        verdict = "High" if final_score >= 75 else "Medium" if final_score >= 50 else "Low"

        # Collect result
        results.append({
            "resume_name": resume_file,
            "hard_score": float(round(hard_score, 2)),
            "semantic_score": float(round(semantic_score, 2)),
            "final_score": float(round(final_score, 2)),
            "verdict": verdict,
            "matched_must_have": matched_must,
            "matched_nice_to_have": matched_nice,
            "missing_skills": missing_skills
        })

# ------------------ Save all results ------------------
with open("resume_scoring_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4)

print("✅ Final scoring completed for all resumes!")