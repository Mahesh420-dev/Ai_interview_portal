from dotenv import load_dotenv
load_dotenv()

import os
from chatbot.gemini import generate_reply
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from chatbot.gemini import generate_reply
from utils.resume import analyze_resume
from database.models import db, User, Chat, Score, Resume

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "static", "uploads")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info"

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.context_processor
def inject_year():
    return {"current_year": datetime.now().year}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter all details. Password must be at least 8 characters.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "warning")
        else:
            user = User(name=name, email=email, password=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Account created successfully.", "success")
            return redirect(url_for("dashboard"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user, remember=bool(request.form.get("remember")))
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    chats = Chat.query.filter_by(user_id=current_user.id).count()
    scores = Score.query.filter_by(user_id=current_user.id).order_by(Score.created_at.desc()).limit(8).all()
    resume = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.created_at.desc()).first()
    avg = round(sum(s.score for s in scores) / len(scores)) if scores else 0
    return render_template("dashboard.html", chat_count=chats, scores=scores, resume=resume, average=avg)

@app.route("/chat")
@login_required
def chatbot():
    history = Chat.query.filter_by(user_id=current_user.id).order_by(Chat.created_at.asc()).all()
    return render_template("chatbot.html", history=history)

@app.route("/api/chat", methods=["POST"])
@login_required
def chat_api():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Please enter a message."}), 400
    if len(message) > 4000:
        return jsonify({"error": "Message is too long (maximum 4,000 characters)."}), 400
    recent = Chat.query.filter_by(user_id=current_user.id).order_by(Chat.created_at.desc()).limit(6).all()
    context = [{"user": item.message, "assistant": item.response} for item in reversed(recent)]
    reply = generate_reply(message, context)
    record = Chat(user_id=current_user.id, message=message, response=reply)
    db.session.add(record)
    db.session.commit()
    return jsonify({"reply": reply, "timestamp": record.created_at.strftime("%d %b %Y, %I:%M %p")})

@app.route("/chat/clear", methods=["POST"])
@login_required
def clear_chat():
    Chat.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    flash("Chat history cleared.", "success")
    return redirect(url_for("chatbot"))

@app.route("/resume", methods=["GET", "POST"])
@login_required
def resume_page():
    report = None
    if request.method == "POST":
        uploaded = request.files.get("resume")
        if not uploaded or not uploaded.filename:
            flash("Choose a PDF resume to upload.", "danger")
        elif not uploaded.filename.lower().endswith(".pdf"):
            flash("Only PDF files are supported.", "danger")
        else:
            safe_name = secure_filename(uploaded.filename)
            stored_name = f"user_{current_user.id}_{int(datetime.utcnow().timestamp())}_{safe_name}"
            path = os.path.join(app.config["UPLOAD_FOLDER"], stored_name)
            uploaded.save(path)
            try:
                report = analyze_resume(path)
                item = Resume(user_id=current_user.id, filename=stored_name,
                              score=report["score"], skills=", ".join(report["skills"]),
                              missing_skills=", ".join(report["missing_skills"]),
                              recommendations=" | ".join(report["recommendations"]))
                db.session.add(item)
                db.session.commit()
                flash("Resume analyzed successfully.", "success")
            except Exception as exc:
                if os.path.exists(path):
                    os.remove(path)
                flash(f"Could not read this PDF: {exc}", "danger")
    latest = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.created_at.desc()).first()
    if report is None and latest:
        report = {
            "score": latest.score,
            "skills": [x for x in latest.skills.split(", ") if x],
            "missing_skills": [x for x in latest.missing_skills.split(", ") if x],
            "recommendations": [x for x in latest.recommendations.split(" | ") if x]
        }
    return render_template("resume.html", report=report)

@app.route("/mock-interview", methods=["GET", "POST"])
@login_required
def mock_interview():
    questions = {
        "Technical": [
            "Explain the four pillars of object-oriented programming.",
            "What is the difference between a process and a thread?",
            "How would you debug a slow database query?",
            "Explain REST APIs and common HTTP methods.",
            "What is the difference between a list and a tuple in Python?"
        ],
        "HR": [
            "Tell me about yourself.",
            "What is one strength and one area you are improving?",
            "Describe a challenge you faced and how you handled it.",
            "Why should we hire you?",
            "Where do you see yourself in five years?"
        ],
        "Aptitude": [
            "A product costs ₹800 after a 20% discount. What was its original price?",
            "A train travels 120 km in 2 hours. What is its average speed?",
            "If 5 workers finish a task in 12 days, how many days would 10 workers take at the same rate?",
            "Find the next number: 2, 6, 12, 20, 30, __.",
            "A number is increased by 25% and becomes 100. What was the original number?"
        ]
    }
    category = request.args.get("category", "Technical")
    if category not in questions:
        category = "Technical"
    if request.method == "POST":
        category = request.form.get("category", "Technical")
        try:
            score = max(0, min(100, int(request.form.get("score", 0))))
        except ValueError:
            score = 0
        feedback = request.form.get("feedback", "").strip()[:1000]
        db.session.add(Score(user_id=current_user.id, category=category, score=score, feedback=feedback))
        db.session.commit()
        flash("Your mock interview score has been saved.", "success")
        return redirect(url_for("results"))
    return render_template("mock_interview.html", questions=questions[category], category=category)

@app.route("/results")
@login_required
def results():
    scores = Score.query.filter_by(user_id=current_user.id).order_by(Score.created_at.desc()).all()
    categories = ["Technical", "HR", "Aptitude"]
    summary = {}
    for category in categories:
        values = [s.score for s in scores if s.category == category]
        summary[category] = round(sum(values) / len(values)) if values else 0
    return render_template("results.html", scores=scores, summary=summary)

@app.errorhandler(413)
def too_large(_):
    flash("File is too large. Maximum upload size is 5 MB.", "danger")
    return redirect(url_for("resume_page"))

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
