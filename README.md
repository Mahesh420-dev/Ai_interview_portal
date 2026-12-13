# AI Interview Preparation Portal

A Flask + SQLite interview preparation web app with registration/login, a Gemini-powered mentor chatbot (optional API key), PDF resume analysis, mock interview practice, score tracking and chat history.

## 1. Requirements
- Python 3.10+
- pip
- Optional: Google Gemini API key

## 2. Install and run

### Windows (PowerShell)
```powershell
cd AI_Interview_Portal
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:SECRET_KEY="use-a-long-random-secret"
$env:GEMINI_API_KEY="your-gemini-api-key" # optional
python app.py
```

### macOS / Linux
```bash
cd AI_Interview_Portal
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY="use-a-long-random-secret"
export GEMINI_API_KEY="your-gemini-api-key" # optional
python app.py
```

Open http://127.0.0.1:5000

The database `database.db` is created automatically on first run. Register an account to start.

## 3. Gemini setup
Create an API key in Google AI Studio and set `GEMINI_API_KEY` in your environment. If no key is configured, the chatbot uses a small local demo fallback so the rest of the project can be tested. Do not commit API keys or `.env` files.

## 4. Features
- Secure password hashing and Flask-Login sessions
- Per-user dashboard, chat history and scores
- Gemini chat endpoint with local fallback
- PDF text extraction and heuristic resume feedback
- Technical, HR and aptitude mock question sets
- Score history and category averages

## 5. Notes / limitations
- Resume score is a transparent heuristic, not a validated ATS score or hiring prediction.
- Resume analysis requires a text-based PDF; scanned PDFs need OCR, which is not included.
- Mock interview scores are self-assessed by the user; automated speech/video evaluation is not included.
- For production deployment, set a strong secret key, use HTTPS, add CSRF protection and rate limiting, validate uploads more strictly, and configure a production WSGI server.

## 6. Project structure
```text
AI_Interview_Portal/
├── app.py
├── chatbot/
│   └── gemini.py
├── database/
│   └── models.py
├── utils/
│   └── resume.py
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── uploads/
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── chatbot.html
│   ├── resume.html
│   ├── mock_interview.html
│   └── results.html
├── requirements.txt
└── README.md
```
