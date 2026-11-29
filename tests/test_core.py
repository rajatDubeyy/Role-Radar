"""Run with:  python tests/test_core.py   (or: pytest)"""
import os, sys, tempfile, io

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["ROLERADAR_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

from modules.skill_extractor import extract_skills, extract_contact_info
from modules.scoring import analyze_resume
from modules.recommender import rank_jobs
from modules.job_sources import fetch_all_jobs, _normalize
from modules.sample_data import SAMPLE_RESUME, demo_jobs
from modules.skill_gap import get_skill_gap, interview_questions, learning_plan
from modules.resume_parser import extract_resume_text
from modules import database as db


def test_skill_boundaries():
    s = extract_skills("Experienced in JavaScript, C++, C#, Node.js and Python3. Also Java.")
    assert {"javascript", "c++", "c#", "node.js", "python", "java"} <= set(s)
    assert "java" not in extract_skills("Only JavaScript here")
    assert "go" not in extract_skills("go to the market")
    assert "sklearn" not in extract_skills("sklearn") and "scikit-learn" in extract_skills("sklearn")


def test_contact():
    c = extract_contact_info("Jane Doe\njane@x.com\n2019 - 2023\n+91 98765 43210\ngithub.com/jane")
    assert c["email"] == "jane@x.com" and c["phone"] == "+91 98765 43210" and c["github"]
    assert c["name"] == "Jane Doe"
    assert extract_contact_info("worked 2019-2023 on things")["phone"] is None


def test_analysis():
    a = analyze_resume(SAMPLE_RESUME)
    assert len(a["skills"]) >= 15 and a["strength"] >= 80, a["strength"]
    assert a["top_role"] in {"Data Analyst", "Data Scientist", "Python Developer"}
    weak = analyze_resume("hello")
    assert weak["strength"] < 25 and weak["tips"]


def test_ranking():
    jobs = [_normalize(d["title"], d["company"], d["location"], d["description"], "", "t", d["remote"]) for d in demo_jobs()]
    ranked = rank_jobs(SAMPLE_RESUME, jobs, "data")
    scores = [j["match_score"] for j in ranked]
    assert scores == sorted(scores, reverse=True) and all(0 <= s <= 99 for s in scores)
    assert ranked[0]["title"] in {"Data Scientist", "Junior Data Analyst", "Streamlit / Data App Developer", "Analytics Engineer", "Python Automation Intern"}
    assert ranked[0]["match_score"] > ranked[-1]["match_score"] + 20
    assert rank_jobs("", jobs)[0]["match_score"] is None


def test_fetch_never_crashes_and_falls_back():
    r = fetch_all_jobs("Python Developer", "India")
    assert r["jobs"], "must always return something (live or demo)"
    assert isinstance(r["warnings"], list)


def test_gap():
    have, miss = get_skill_gap(SAMPLE_RESUME, "Need Python, SQL, Kubernetes and Terraform")
    assert have == ["python", "sql"] and miss == ["kubernetes", "terraform"]
    assert learning_plan(miss)[0]["tip"] and len(interview_questions(have, miss)) >= 4


def test_parsers():
    from docx import Document
    d = Document(); d.add_paragraph("Skills: Python, SQL"); b = io.BytesIO(); d.save(b)
    assert "Python" in extract_resume_text(b.getvalue(), "a.docx")
    from reportlab.pdfgen import canvas
    buf = io.BytesIO(); c = canvas.Canvas(buf); y = 800
    for line in SAMPLE_RESUME.splitlines()[:25]:
        c.drawString(40, y, line[:100]); y -= 14
    c.save()
    text = extract_resume_text(buf.getvalue(), "r.pdf")
    assert "python" in extract_skills(text)


def test_db():
    db.init_db()
    assert db.add_application("Dev", "Acme", "https://a.b/1", "Saved", 72.5)
    assert not db.add_application("Dev", "Acme", "https://a.b/1")  # duplicate
    app = db.get_applications()[0]
    db.update_application(app["id"], "Interview"); db.update_notes(app["id"], "call Monday")
    app = db.get_applications()[0]
    assert app["status"] == "Interview" and app["notes"] == "call Monday"
    db.delete_application(app["id"]); assert db.get_applications() == []


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn(); print("PASS", name)
            except Exception as e:
                fails += 1; print("FAIL", name, "->", repr(e))
    sys.exit(1 if fails else 0)
