import json

# Load parsed JD
with open("parsed_jd.json", "r") as f:
    jd = json.load(f)

# Example resume text
resume_text = """
Experienced Data Analyst with Python, SQL and Excel experience. Familiar with Tableau dashboards.
"""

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
    
    return {
        "matched_must_have": matched_must,
        "matched_nice_to_have": matched_nice,
        "missing_skills": missing_skills,
        "hard_score": round(hard_score, 2)
    }

# Run hard match
result = hard_match(resume_text, jd)
print(result)