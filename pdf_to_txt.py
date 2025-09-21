import fitz  # PyMuPDF
import os

# Folder containing PDFs
pdf_folder = "sampledata"
# Folder to save TXT files
txt_folder = "resumes_text"
os.makedirs(txt_folder, exist_ok=True)  # create if not exists

# Loop over all PDFs
for pdf_file in os.listdir(pdf_folder):
    if pdf_file.endswith(".pdf"):
        pdf_path = os.path.join(pdf_folder, pdf_file)
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        # Save as .txt
        txt_file = os.path.join(txt_folder, pdf_file.replace(".pdf", ".txt"))
        with open(txt_file, "w", encoding="utf-8") as f:
            f.write(text)

print("✅ All PDFs converted to TXT files in 'resumes_text' folder")