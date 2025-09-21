import os
import pdfplumber
import docx2txt

# --------- Extract text from PDF ---------
def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            if page.extract_text():
                text += page.extract_text() + "\n"
    return text.strip()

# --------- Extract text from DOCX ---------
def extract_text_from_docx(docx_path):
    return docx2txt.process(docx_path)

# --------- General Resume Extractor ---------
def extract_resume(file_path):
    if file_path.endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.endswith(".docx"):
        return extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file format. Use PDF or DOCX.")

# --------- JD Extractor ---------
def extract_jd(jd_file):
    with open(jd_file, "r", encoding="utf-8") as f:
        return f.read().strip()

# --------- MAIN ---------
if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    sampledata_dir = os.path.join(BASE_DIR, "sampledata")

    # --------- Auto-detect resume file (PDF or DOCX) ---------
    resume_file = None
    for fname in os.listdir(sampledata_dir):
        if fname.lower().endswith((".pdf", ".docx")):
            resume_file = os.path.join(sampledata_dir, fname)
            break

    jd_file = os.path.join(sampledata_dir, "jd.txt")

    # Debugging: show paths
    print("Resume Path ->", resume_file if resume_file else "❌ No resume file found")
    print("JD Path ->", jd_file)

    # --------- Extract Resume ---------
    if resume_file and os.path.exists(resume_file):
        try:
            resume_text = extract_resume(resume_file)
            print("\n✅ Resume extracted successfully")
            print("Resume Snippet:\n", resume_text[:300], "...\n")
        except Exception as e:
            print("❌ Error reading resume:", e)
    else:
        print("❌ Resume file not found in 'sampledata/' (must be .pdf or .docx)")

    # --------- Extract JD ---------
    if os.path.exists(jd_file):
        jd_text = extract_jd(jd_file)
        print("✅ JD extracted successfully")
        print("JD Snippet:\n", jd_text[:300], "...\n")
    else:
        print("❌ JD file not found in 'sampledata/' (must be jd.txt)")