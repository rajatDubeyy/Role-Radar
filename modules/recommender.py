"""Explainable job ranking: skill overlap + TF-IDF text similarity + title relevance.

No black box and no fake accuracy claim - every score can be traced to the matching/missing skills shown in the UI.
"""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from modules.skill_extractor import extract_skills

W_SKILLS, W_TEXT, W_TITLE = 0.60, 0.30, 0.10


def match_label(score):
    if score is None:
        return "Unscored"
    return "Excellent" if score >= 75 else "Strong" if score >= 55 else "Fair" if score >= 35 else "Stretch"


def _job_doc(job):
    return (job.get("title", "") + " ") * 3 + job.get("description", "")


def _title_match(query, title):
    toks = [t for t in re.findall(r"[a-z0-9+#.]+", (query or "").lower()) if len(t) > 1]
    if not toks:
        return 0.0
    t = title.lower()
    return sum(1 for x in toks if x in t) / len(toks)


def rank_jobs(resume_text, jobs, query=""):
    """Return jobs sorted by match_score (None when there is no resume)."""
    has_resume = bool((resume_text or "").strip())
    resume_skills = set(extract_skills(resume_text)) if has_resume else set()

    sims = [0.0] * len(jobs)
    if has_resume and jobs:
        try:
            vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
            m = vec.fit_transform([resume_text] + [_job_doc(j) for j in jobs])
            sims = list(cosine_similarity(m[0], m[1:])[0])
        except ValueError:  # empty vocabulary
            pass
    top = max(sims) if sims and max(sims) > 0 else 1.0

    ranked = []
    for job, sim in zip(jobs, sims):
        job_skills = set(job.get("skills") or extract_skills(job.get("title", "") + " " + job.get("description", "")))
        item = dict(job)
        item["skills"] = sorted(job_skills)
        item["matching_skills"] = sorted(resume_skills & job_skills)
        item["missing_skills"] = sorted(job_skills - resume_skills)
        if has_resume:
            sim_n = sim / top
            title = _title_match(query, job.get("title", ""))
            if job_skills:
                overlap = len(resume_skills & job_skills) / len(job_skills)
                score = W_SKILLS * overlap + W_TEXT * sim_n + W_TITLE * title
            else:  # sparse listing: lean on text similarity
                score = 0.8 * sim_n + 0.2 * title
            item["match_score"] = round(float(min(99.0, 100 * score)), 1)
        else:
            item["match_score"] = None
        item["match_label"] = match_label(item["match_score"])
        ranked.append(item)
    ranked.sort(key=lambda x: (x["match_score"] is None, -(x["match_score"] or 0)))
    return ranked
