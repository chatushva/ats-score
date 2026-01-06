import os
import re
import json
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import PyPDF2
import google.generativeai as genai

# =========================
# CONFIG
# =========================
genai.configure(api_key="AIzaSyBsuujZ16kqOPXXK2jU_CYthWoO2_7Z0_I")
model = genai.GenerativeModel("gemini-2.5-flash")

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# =========================
# HOME PAGE (RENDERING)
# =========================
@app.route("/")
def index():
    return render_template("index.html")

# =========================
# PDF TEXT EXTRACTION
# =========================
def extract_text_from_pdf(pdf_file):
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

# =========================
# AI ANALYSIS
# =========================
def analyze_resume(resume_text, job_desc):
    prompt = f"""
Return ONLY valid JSON.

Resume:
{resume_text}

Job Description:
{job_desc}

JSON format:
{{
  "score": 0-100,
  "status": "Low | Medium | High",
  "summary": "",
  "missing_keywords": [],
  "suggestions": []
}}
"""
    response = model.generate_content(prompt)
    match = re.search(r"\{[\s\S]*\}", response.text)
    if not match:
        raise ValueError("Invalid AI response")
    return json.loads(match.group())

# =========================
# API ROUTE
# =========================
@app.route("/analyze", methods=["POST"])
def analyze():
    resume = request.files.get("resume")
    job_desc = request.form.get("job_description")

    if not resume or not job_desc:
        return jsonify({"error": "Missing data"}), 400

    try:
        text = extract_text_from_pdf(resume)
        result = analyze_resume(text, job_desc)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)
