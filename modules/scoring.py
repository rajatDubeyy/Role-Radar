"""Resume analysis: strength score, improvement tips and career-role fit."""
import re
from modules.skill_extractor import extract_skills, extract_contact_info, category_coverage, group_by_category
from modules.skills_db import ROLE_PROFILES, pretty
from modules.utils import clean_text

SECTION_PATTERNS = {
    "Summary": r"^(professional\s+|career\s+)?(summary|objective|profile|about( me)?)\b",
    "Experience": r"^(work\s+|professional\s+)?(experience|history|employment)\b|^internships?\b",
    "Education": r"^(education|academic|qualifications?)\b",
    "Projects": r"^(academic\s+|personal\s+|key\s+)?projects?\b",
    "Skills": r"^(technical\s+|key\s+|core\s+)?(skills|competencies|technologies|tech stack)\b",
    "Certifications": r"^(certifications?|certificates?|courses|achievements|awards)\b",
}

ACTION_VERBS = ["built", "developed", "designed", "led", "implemented", "created", "automated", "optimized",
                "optimised", "deployed", "analyzed", "analysed", "managed", "launched", "improved", "reduced",
                "delivered", "engineered", "collaborated", "migrated", "integrated", "mentored", "architected"]

_QUANT = re.compile(
    r"\b\d+(?:\.\d+)?\s?(?:%|percent\b|x\b|k\b|\+)|[$₹€£]\s?\d|"
    r"\b(?:increased|reduced|improved|boosted|cut|saved|grew|accelerated)\b[^.\n]{0,60}\d")


def detect_sections(text):
    found = set()
    for line in text.splitlines():
        s = line.strip().lower().rstrip(":").strip()
        if not s or len(s) > 45:
            continue
        for name, pat in SECTION_PATTERNS.items():
            if re.search(pat, s):
                found.add(name)
    return found


def role_fit(skills, top=5):
    have = set(skills)
    out = []
    for role, wanted in ROLE_PROFILES.items():
        hit = [s for s in wanted if s in have]
        out.append({
            "role": role,
            "score": round(100 * len(hit) / len(wanted)),
            "have": hit,
            "need": [s for s in wanted if s not in have],
        })
    out.sort(key=lambda r: (-r["score"], r["role"]))
    return out[:top]


def resume_strength(text, skills, contact, sections):
    """Return (score 0-100, breakdown dict, tips list). Transparent rule-based score."""
    words = len(text.split())
    lower = clean_text(text)
    parts, tips = {}, []

    parts["Contact details"] = (10 if contact["email"] else 0) + (5 if contact["phone"] else 0)
    if not contact["email"]:
        tips.append(("Add a professional email address at the top.", 10))
    if not contact["phone"]:
        tips.append(("Add a phone number so recruiters can reach you.", 5))

    links = sum(1 for k in ("linkedin", "github") if contact[k])
    parts["Profile links"] = 10 if links == 2 else 6 if links == 1 else 0
    if links < 2:
        tips.append(("Link your LinkedIn and GitHub (or portfolio) - recruiters click them.", 10 - parts["Profile links"]))

    core = ["Summary", "Experience", "Education", "Projects", "Skills"]
    parts["Structure"] = sum(5 for c in core if c in sections)
    for c in core:
        if c not in sections:
            tips.append((f"Add a clear '{c}' section heading.", 5))

    parts["Skills coverage"] = round(20 * min(len(skills), 12) / 12)
    if len(skills) < 12:
        tips.append((f"Only {len(skills)} recognised skills - list more of the tools you really use (aim for 12+).", 20 - parts["Skills coverage"]))

    q = len(_QUANT.findall(lower))
    parts["Measurable impact"] = round(15 * min(q, 4) / 4)
    if q < 4:
        tips.append(("Quantify results: 'cut load time by 40%', 'served 10k users', 'saved 6 hrs/week'.", 15 - parts["Measurable impact"]))

    verbs = sum(1 for v in ACTION_VERBS if re.search(r"\b" + v + r"\b", lower))
    parts["Action verbs"] = round(10 * min(verbs, 6) / 6)
    if verbs < 6:
        tips.append(("Start bullets with strong verbs: built, led, automated, optimised, deployed.", 10 - parts["Action verbs"]))

    if 250 <= words <= 1000:
        parts["Length"] = 5
    else:
        parts["Length"] = 2 if words >= 120 else 0
        tips.append(("Aim for roughly 250-800 words: one page for students, two for experienced roles.", 5 - parts["Length"]))

    tips.sort(key=lambda t: -t[1])
    return min(100, sum(parts.values())), parts, [t[0] for t in tips]


def analyze_resume(text):
    skills = extract_skills(text)
    contact = extract_contact_info(text)
    sections = detect_sections(text)
    score, parts, tips = resume_strength(text, skills, contact, sections)
    roles = role_fit(skills)
    return {
        "skills": skills,
        "groups": group_by_category(skills),
        "coverage": category_coverage(skills),
        "contact": contact,
        "sections": sorted(sections),
        "words": len(text.split()),
        "strength": score,
        "strength_parts": parts,
        "tips": tips,
        "roles": roles,
        "top_role": roles[0]["role"] if roles and roles[0]["score"] > 0 else None,
    }


def suggested_searches(analysis, n=4):
    """Search keywords based on the best-fitting roles."""
    return [r["role"] for r in analysis["roles"] if r["score"] > 0][:n]
