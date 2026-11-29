# 📡 Role Radar — AI-Powered Resume Intelligence & Job Discovery

<p align="center">

  **Know Your Strength. Discover Your Role. Bridge Your Skill Gaps.**

  An intelligent career companion that analyzes your resume, discovers relevant job opportunities, evaluates your skill compatibility, and helps you build a roadmap toward your dream role.

</p>

---

## 🚀 Overview

**Role Radar** is an AI-powered career intelligence platform designed to simplify the job-hunting process.

Instead of manually checking job portals, comparing job descriptions, and identifying missing skills, Role Radar brings everything together in one interactive dashboard.

Upload your resume, explore live job opportunities, understand your strengths and weaknesses, and track your entire job application journey.

Whether you're a student, fresher, or experienced professional, Role Radar helps you make smarter career decisions.

> Formerly known as **Read-U-Me**.

## ✨ Key Features

### 📄 1. Resume Intelligence
- Upload resumes in PDF, DOCX, and TXT formats.
- Extract relevant information and technical skills.
- Generate a Resume Strength Score (0–100).
- Visualize your technical skill distribution using radar charts.
- Discover suitable job roles based on your resume.
- Receive actionable resume improvement suggestions.
- Optional OCR support for scanned documents.

### 🛰️ 2. Live Job Radar
- Discover real-time job opportunities through Remotive and Arbeitnow APIs.
- Rank opportunities based on resume compatibility.
- Identify matching and missing skills for every job.
- Filter opportunities using keywords, location, and remote preferences.
- Export job listings to CSV.
- Sample job fallback when external APIs are unavailable.

### 🧩 3. Skill Gap Analysis Lab
- Compare your resume against any job description.
- Identify your matching and missing skills.
- Visualize your job compatibility.
- Experiment with a What-If skill simulator.
- Generate personalized learning recommendations.
- Explore relevant interview questions.

### 📋 4. Application Pipeline
Manage your job search using an interactive Kanban board.

Track applications across:
- Saved
- Applied
- Interview
- Offer
- Rejected

Additional capabilities:
- Add application notes.
- Prevent duplicate saved applications.
- Monitor application progress.
- View response-rate statistics.

### 🎯 5. Interactive Mission Control
- Animated radar-inspired dashboard.
- Resume and career statistics.
- Personalized next-step recommendations.
- Visual representation of your job-search progress.

---

## 🧠 How the Matching Engine Works

Role Radar uses an explainable, multi-signal scoring approach to estimate compatibility between a resume and a job opportunity.

| Component | Weight |
|---|---:|
| Skill Overlap | 60% |
| TF-IDF Text Similarity | 30% |
| Job Title Relevance | 10% |

**Matching Formula:**

`Match Score = (0.60 × Skill Overlap) + (0.30 × TF-IDF Similarity) + (0.10 × Title Relevance)`

The scoring system combines:
- Skill extraction and comparison.
- TF-IDF-based text similarity.
- Job title relevance analysis.

This makes the matching process interpretable and helps users understand why a particular opportunity may be suitable.

**Note:** These are heuristic scores, not accuracy measurements from a validated machine learning model.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / UI | Streamlit |
| Data Processing | Pandas |
| NLP | TF-IDF, Text Similarity |
| Machine Learning Concepts | Skill Matching, Similarity Scoring |
| Resume Processing | PyMuPDF, pdfplumber, pypdf |
| Database | SQLite |
| External APIs | Remotive, Arbeitnow |
| Data Visualization | Interactive Radar Charts |
| Testing | Python unittest |

---

## ⚙️ Project Architecture

```text
RoleRadar/
│
├── app.py
│
├── modules/
│   ├── ui.py
│   ├── skills_db.py
│   ├── skill_extractor.py
│   ├── resume_parser.py
│   ├── scoring.py
│   ├── job_sources.py
│   ├── recommender.py
│   ├── skill_gap.py
│   ├── sample_data.py
│   └── database.py
│
├── tests/
│   └── test_core.py
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
├── run_windows.bat
└── run_mac_linux.sh
```

## 🔄 Application Workflow

```mermaid
flowchart TD
    A[Upload Resume] --> B[Resume Parsing]
    B --> C[Skill Extraction]
    C --> D[Resume Strength Analysis]
    D --> E[Skill & Role Profiling]
    E --> F[Live Job Discovery]
    F --> G[Job Matching Engine]
    G --> H[Matching & Missing Skills]
    H --> I[Skill Gap Analysis]
    I --> J[Learning Recommendations]
    G --> K[Application Pipeline]
```

---

## 💻 Installation & Setup

### Prerequisites
- Python 3.10+
- pip
- Git

### 1. Clone the repository

```bash
git clone https://github.com/rajatDubeyy/Role-Radar.git
```

### 2. Navigate to the project

```bash
cd Role-Radar
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

If execution is blocked:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to access Role Radar.

**Alternative:** Windows users can simply double-click `run_windows.bat`. macOS/Linux users can execute `./run_mac_linux.sh`.

---

## 🧪 Testing

Run the project's core tests using:

```bash
python tests/test_core.py
```

---

## 🔐 Privacy & Transparency

- Resume processing happens locally.
- Uploaded resumes are not stored in the application database.
- SQLite stores saved job applications.
- External job APIs are used to discover opportunities.
- Job matching scores are explainable heuristic estimates.
- The project does not scrape LinkedIn.

---

## 🔮 Future Enhancements

- [ ] LLM-powered resume improvement suggestions.
- [ ] AI-generated cover letters tailored to job descriptions.
- [ ] Advanced semantic job matching.
- [ ] Automated interview preparation.
- [ ] Personalized career roadmap generation.
- [ ] Resume-to-job comparison highlighting.
- [ ] Advanced job market analytics.
- [ ] Personalized application follow-up reminders.

---

## 🎯 Project Objective

The goal of Role Radar is to transform traditional job searching into a more structured, data-driven, and personalized experience.

It demonstrates the practical application of Python, NLP, text similarity, data processing, API integration, and interactive application development in solving a real-world career problem.

---

## 👨‍💻 Developer

**Rajat Dubey**

PGCP – Artificial Intelligence | C-DAC Mumbai

Interested in Artificial Intelligence, Machine Learning, Data Science, and building practical intelligent applications.

- GitHub: [@rajatDubeyy](https://github.com/rajatDubeyy)
- Project: [Role Radar](https://github.com/rajatDubeyy/Role-Radar)

---

<p align="center">

  **📡 Role Radar — Your Career, In Focus.**

  *Discover opportunities. Understand your potential. Take the next step.*

</p>
