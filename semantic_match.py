from sentence_transformers import SentenceTransformer
import numpy as np

# Load model
model = SentenceTransformer('all-MiniLM-L6-v2')  # lightweight & fast

def get_embedding(text):
    return model.encode(text)

def cosine_similarity(vec1, vec2):
    return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

# Load JD JSON
import json
with open("parsed_jd.json", "r") as f:
    jd = json.load(f)

resume_text = """
Experienced Data Analyst with Python, SQL, and Excel experience. Familiar with Tableau dashboards and ML projects.
"""

jd_text = "Must-have skills: " + ", ".join(jd["must_have"]) + ". Nice-to-have: " + ", ".join(jd["nice_to_have"])

jd_embedding = get_embedding(jd_text)
resume_embedding = get_embedding(resume_text)

semantic_score = round(cosine_similarity(jd_embedding, resume_embedding) * 100, 2)
print("Semantic Score:", semantic_score)