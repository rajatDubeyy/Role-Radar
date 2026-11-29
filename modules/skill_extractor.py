import re
from modules.skills_db import SKILL_ALIASES, SKILL_CATEGORY, CATEGORIES, AMBIGUOUS
from modules.utils import clean_text

# One compiled regex per skill (all aliases). Boundaries stop "java" matching "javascript".
_PATTERNS = {}
for _skill, _aliases in SKILL_ALIASES.items():
    _alt = "|".join(re.escape(a) for a in sorted(set(_aliases if _skill in AMBIGUOUS else _aliases + [_skill]), key=len, reverse=True))
    _PATTERNS[_skill] = re.compile(r"(?<![a-z0-9+#])(?:" + _alt + r")(?![a-z0-9+#])")


def extract_skills(text):
    """Return a sorted list of canonical skill names found in the text."""
    source = clean_text(text)
    return sorted(s for s, p in _PATTERNS.items() if p.search(source))


def group_by_category(skills):
    out = {}
    for s in skills:
        out.setdefault(SKILL_CATEGORY.get(s, "Other"), []).append(s)
    return {c: sorted(v) for c, v in out.items()}


def category_coverage(skills, full_at=4):
    """0..1 coverage per category (used for the radar chart); soft skills excluded."""
    groups = group_by_category(skills)
    return {c: min(1.0, len(groups.get(c, [])) / full_at) for c in CATEGORIES if c != "Soft Skills"}


_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"(?<![\w])\+?\d[\d\s().-]{8,17}\d(?![\w])")
_YEAR_RANGE = re.compile(r"(19|20)\d{2}\s*[-–—/]\s*((19|20)\d{2}|present|current)", re.I)
_LINKEDIN = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/[^\s,;)]+", re.I)
_GITHUB = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[^\s,;)]+", re.I)


def _find_phone(text):
    for m in _PHONE.finditer(text):
        raw = m.group(0).strip()
        digits = re.sub(r"\D", "", raw)
        if not 10 <= len(digits) <= 13:
            continue
        if _YEAR_RANGE.search(raw):
            continue
        if re.fullmatch(r"(?:19|20)\d{2}\D+(?:19|20)\d{2}", raw):
            continue
        return raw
    return None


def _guess_name(text):
    for line in text.splitlines()[:6]:
        line = line.strip()
        if 3 <= len(line) <= 40 and re.fullmatch(r"[A-Za-z][A-Za-z .'-]+", line) and len(line.split()) <= 4:
            if line.lower() not in {"resume", "curriculum vitae", "cv"}:
                return line.title() if line.isupper() else line
    return None


def extract_contact_info(text):
    email = _EMAIL.search(text or "")
    linkedin = _LINKEDIN.search(text or "")
    github = _GITHUB.search(text or "")
    return {
        "name": _guess_name(text or ""),
        "email": email.group(0) if email else None,
        "phone": _find_phone(text or ""),
        "linkedin": linkedin.group(0) if linkedin else None,
        "github": github.group(0) if github else None,
    }
