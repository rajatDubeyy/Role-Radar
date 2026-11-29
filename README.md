# 📡 RoleRadar — AI Resume Scanner & Job Radar

*Formerly "Read-U-Me".* Scan your resume, see how strong it is, sweep live job boards, and find out exactly which roles fit — and what to learn to land the rest.

## ✨ What it does
| Page | What you get |
|---|---|
| 🏠 **Mission Control** | Animated radar dashboard, your key stats and next moves |
| 📄 **Resume Scanner** | PDF / DOCX / TXT upload (OCR optional) → **Resume Strength score (0-100)**, skill map (radar chart), best-fit roles, concrete tips |
| 🛰️ **Job Radar** | Live jobs from Remotive + Arbeitnow, ranked by match %, with matching ✅ and missing ❌ skills, filters, CSV export |
| 🧩 **Skill Gap Lab** | Paste a JD or pick a job → match ring, **what-if simulator**, learning plan, interview questions |
| 📋 **Pipeline** | Kanban board (Saved → Applied → Interview → Offer / Rejected), notes, response-rate stats |

No resume handy? Click **Try sample resume**. No internet? Job Radar falls back to clearly-labelled **sample jobs** so the app always works.

## 🚀 Run it
**Windows:** double-click `run_windows.bat` — or in PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1      # if blocked: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
pip install -r requirements.txt
streamlit run app.py
```
**Mac/Linux:** `./run_mac_linux.sh`

Run the tests: `python tests/test_core.py`

## 🛠️ What was fixed from the original
- **Job search returned nothing** - the default `India` filter wiped out nearly all Arbeitnow results, multi-word keywords never matched, and the Remotive location check did nothing. Now: smart keyword matching, optional location + remote-only, parallel fetching, and a labelled sample-data fallback.
- **Broken cards** - HTML cards were opened and closed in separate Streamlit calls, which Streamlit can't render. Cards are now single HTML blocks (user/API text is HTML-escaped).
- **Fake ML** - the old Logistic Regression was trained on 64 auto-generated rows. Replaced by an explainable score: `60% skill overlap + 30% TF-IDF text similarity + 10% title relevance`.
- **PDF parsing** relied on one library; now PyMuPDF → pdfplumber → pypdf → OCR.
- **Phone detection** matched year ranges like `2019-2023`; skill detection matched words like "go"; both fixed.
- Skills dictionary grew from ~55 to ~110 skills with aliases (`sklearn`, `k8s`, `nodejs`…).
- DB migrates old databases automatically; duplicate saves are blocked.

## 🔒 Honesty & privacy
- Match and strength scores are transparent, rule-based heuristics - **not** a validated ML benchmark. Don't quote an accuracy figure.
- Resumes are processed locally and not stored in the database (only the jobs you save). Job searches call external APIs.
- Scraping is best-effort on pages you're permitted to access; respect each site's terms. This project doesn't scrape LinkedIn.

## 🗂️ Structure
```
RoleRadar/
├── app.py                # Streamlit UI
├── modules/
│   ├── ui.py             # CSS + HTML components (radar, rings, cards)
│   ├── skills_db.py      # skills, aliases, role profiles, learning tips
│   ├── skill_extractor.py, resume_parser.py, scoring.py
│   ├── job_sources.py, recommender.py, skill_gap.py
│   ├── sample_data.py    # fictional sample resume + demo jobs
│   └── database.py       # SQLite pipeline
├── tests/test_core.py
└── .streamlit/config.toml
```

## 💡 Ideas to take it further
AI cover-letter writer (Claude API), resume-vs-JD keyword highlighter, email reminders for follow-ups, human-labelled dataset to train and honestly evaluate a real ranking model.
