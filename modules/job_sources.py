import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from modules.skill_extractor import extract_skills
from modules.sample_data import demo_jobs

HEADERS = {"User-Agent": "RoleRadar/1.0 (educational job discovery)"}
GENERIC = {"developer", "engineer", "job", "jobs", "senior", "junior", "intern", "associate", "remote", "software", "the", "and", "for"}
ANYWHERE = {"", "any", "all", "remote", "worldwide", "anywhere", "global", "everywhere"}


def _normalize(title, company, location, description, url, source, remote=False):
    description = description or ""
    return {
        "title": (title or "Untitled role").strip(),
        "company": (company or "Company not listed").strip(),
        "location": (location or "Not specified").strip(),
        "remote": bool(remote) or "remote" in (location or "").lower(),
        "description": description[:12000],
        "url": url or "",
        "source": source,
        "skills": extract_skills((title or "") + " " + description),
    }


def _tokens(query):
    toks = [t for t in re.findall(r"[a-z0-9+#.]+", (query or "").lower()) if len(t) > 1]
    strong = [t for t in toks if t not in GENERIC]
    return strong or toks


def _query_hits(query, title, description):
    toks = _tokens(query)
    if not toks:
        return 1
    t, d = title.lower(), description.lower()
    return sum(2 if tok in t else 1 for tok in toks if tok in t or tok in d)


def _html_text(html):
    return BeautifulSoup(html or "", "html.parser").get_text(" ", strip=True)


def _loc_ok(location, loc_text):
    want = (location or "").strip().lower()
    if want in ANYWHERE:
        return True
    return want in (loc_text or "").lower()


def fetch_remotive(query, location="", remote_only=False):
    r = requests.get("https://remotive.com/api/remote-jobs", params={"search": query, "limit": 60}, headers=HEADERS, timeout=12)
    r.raise_for_status()
    out = []
    for it in r.json().get("jobs", []):
        loc = it.get("candidate_required_location") or "Remote"
        # Remote jobs open "worldwide" count as a match for any location.
        if not (_loc_ok(location, loc) or loc.strip().lower() in ANYWHERE):
            continue
        out.append(_normalize(it.get("title"), it.get("company_name"), loc, _html_text(it.get("description")),
                              it.get("url"), "Remotive", remote=True))
    return out


def fetch_arbeitnow(query, location="", remote_only=False):
    out = []
    for page in (1, 2):
        r = requests.get("https://www.arbeitnow.com/api/job-board-api", params={"page": page}, headers=HEADERS, timeout=12)
        r.raise_for_status()
        for it in r.json().get("data", []):
            title = it.get("title", "")
            desc = _html_text(it.get("description"))
            if _query_hits(query, title, desc) == 0:
                continue
            is_remote = bool(it.get("remote"))
            loc = it.get("location") or ("Remote" if is_remote else "Not specified")
            if remote_only and not is_remote:
                continue
            if not (_loc_ok(location, loc) or is_remote):
                continue
            out.append(_normalize(title, it.get("company_name"), loc, desc, it.get("url"), "Arbeitnow", remote=is_remote))
    return out


def fetch_all_jobs(query, location="", remote_only=False, allow_demo=True):
    """Fetch from public APIs in parallel. Never raises; returns a result dict.

    {"jobs": [...], "warnings": [...], "demo": bool}
    """
    sources = (fetch_remotive, fetch_arbeitnow)
    jobs, warnings = [], []
    with ThreadPoolExecutor(max_workers=len(sources)) as pool:
        futures = {pool.submit(fn, query, location, remote_only): fn.__name__.replace("fetch_", "").title() for fn in sources}
        for fut, name in futures.items():
            try:
                jobs.extend(fut.result())
            except Exception as exc:  # network blocked, API changed, timeout...
                warnings.append(f"{name} unavailable ({type(exc).__name__})")

    unique = {}
    for j in jobs:
        key = j["url"] or (j["title"] + j["company"])
        unique.setdefault(key, j)
    jobs = [j for j in unique.values() if _query_hits(query, j["title"], j["description"]) > 0]
    jobs.sort(key=lambda j: -_query_hits(query, j["title"], j["description"]))
    jobs = jobs[:60]

    if jobs:
        return {"jobs": jobs, "warnings": warnings, "demo": False}
    if not allow_demo:
        return {"jobs": [], "warnings": warnings, "demo": False}

    sample = [_normalize(**{
        "title": d["title"], "company": d["company"], "location": d["location"], "description": d["description"],
        "url": d["url"], "source": d["source"], "remote": d["remote"]}) for d in demo_jobs()]
    matched = [j for j in sample if _query_hits(query, j["title"], j["description"]) > 0]
    if remote_only:
        matched = [j for j in matched if j["remote"]]
    return {"jobs": matched or sample, "warnings": warnings, "demo": True}


def scrape_jobs_from_url(url):
    """Generic link collector for permitted public pages. Site markup varies."""
    if not url.startswith("https://"):
        raise ValueError("For safety, enter an HTTPS URL.")
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    results, seen = [], set()
    words = ["job", "career", "engineer", "developer", "analyst", "intern", "vacancy", "position", "opening"]
    for a in soup.select("a[href]"):
        title = a.get_text(" ", strip=True)
        href = urljoin(url, a.get("href", ""))
        if len(title) < 8 or href in seen or not href.startswith("https://"):
            continue
        if any(w in (title + " " + href).lower() for w in words):
            seen.add(href)
            results.append(_normalize(title, "See original listing", "See listing", title, href, "Page scrape"))
        if len(results) >= 25:
            break
    return results
