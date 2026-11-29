from modules.skill_extractor import extract_skills
from modules.skills_db import LEARN_TIPS, pretty

_GENERIC = "Build a small project with it, then add it to your resume and GitHub."

_QUESTIONS = {
    "python": "Explain the difference between a list, tuple, set and dict - and when you'd pick each.",
    "sql": "Write a query to find the second highest salary per department. What would you index?",
    "pandas": "How would you clean a 5 GB CSV that does not fit in memory?",
    "machine learning": "How do you detect and handle overfitting? Walk through a real example.",
    "react": "What causes unnecessary re-renders and how do you prevent them?",
    "javascript": "Explain the event loop, promises and async/await in your own words.",
    "docker": "What is the difference between an image and a container? How do you keep images small?",
    "aws": "Which AWS services would you use to host a small web app and why?",
    "git": "How do you resolve a merge conflict? When would you rebase instead of merge?",
    "rest api": "How do you design versioning, pagination and error handling for an API?",
    "statistics": "Explain p-values and confidence intervals to a non-technical manager.",
    "excel": "How would you combine two sheets with VLOOKUP/XLOOKUP and summarise with a pivot table?",
    "power bi": "How do you model data for a dashboard that must refresh daily?",
    "linux": "How would you find which process is using port 8080 and stop it safely?",
}


def get_skill_gap(resume_text, job_description):
    resume = set(extract_skills(resume_text))
    required = set(extract_skills(job_description))
    return sorted(resume & required), sorted(required - resume)


def learning_plan(missing):
    return [{"skill": s, "label": pretty(s), "tip": LEARN_TIPS.get(s, _GENERIC)} for s in missing]


def interview_questions(present, missing, limit=8):
    qs = []
    for s in present:
        qs.append(_QUESTIONS.get(s) or f"Walk me through a real project where you used {pretty(s)}. What was your role and the result?")
    for s in missing:
        qs.append(f"This role uses {pretty(s)} and it isn't on your resume. How would you get productive with it in your first 30 days?")
    qs.append("Tell me about a time you had to learn something new quickly under a deadline.")
    qs.append("Why this role, and why this company?")
    return qs[:limit]
