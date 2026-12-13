import re
from PyPDF2 import PdfReader

SKILLS = [
    "Python", "Java", "C++", "JavaScript", "HTML", "CSS", "SQL", "Flask",
    "Django", "React", "Node.js", "Machine Learning", "Deep Learning",
    "Pandas", "NumPy", "TensorFlow", "PyTorch", "Git", "Docker", "AWS",
    "Azure", "Power BI", "Excel", "Data Analysis", "REST API", "MongoDB",
    "MySQL", "PostgreSQL", "Linux", "Bootstrap"
]

def analyze_resume(path):
    reader = PdfReader(path)
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    if not text.strip():
        raise ValueError("No selectable text found. Please upload a text-based PDF.")
    lower = text.lower()
    found = [skill for skill in SKILLS if skill.lower() in lower]
    missing = [skill for skill in ["Git", "SQL", "Python", "Docker", "AWS"] if skill not in found]
    word_count = len(re.findall(r"\b[\w+#.]+\b", text))
    score = min(100, 35 + min(len(found) * 5, 40) + (15 if word_count >= 180 else 5) + (10 if any(k in lower for k in ["project", "experience", "education"]) else 0))
    recommendations = []
    if word_count < 180:
        recommendations.append("Add concise detail about projects, responsibilities and achievements.")
    if not any(k in lower for k in ["project", "projects"]):
        recommendations.append("Add 2–3 relevant projects with your contribution and measurable outcomes.")
    if not any(k in lower for k in ["experience", "internship"]):
        recommendations.append("Include internships, work experience, volunteering or practical experience.")
    if not any(k in lower for k in ["certification", "certifications", "certificate"]):
        recommendations.append("Add relevant certifications or completed courses if available.")
    if len(found) < 5:
        recommendations.append("Include role-relevant technical skills and tools that you can confidently discuss.")
    if not recommendations:
        recommendations.append("Good coverage. Tailor keywords and achievements to each job description.")
    return {"score": score, "skills": found, "missing_skills": missing, "recommendations": recommendations}
