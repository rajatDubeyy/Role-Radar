import hashlib

import pandas as pd
import streamlit as st

from modules import ui
from modules.ui import H, esc
from modules.database import (STATUSES, add_application, delete_application, get_applications, init_db,
                              is_saved, update_application, update_notes)
from modules.job_sources import fetch_all_jobs, scrape_jobs_from_url
from modules.recommender import rank_jobs
from modules.resume_parser import extract_resume_text
from modules.sample_data import SAMPLE_RESUME
from modules.scoring import analyze_resume, suggested_searches
from modules.skill_gap import get_skill_gap, interview_questions, learning_plan
from modules.skills_db import pretty
from modules.utils import google_search_url

st.set_page_config(page_title=f"{ui.APP_NAME} | AI Job Radar", page_icon="📡", layout="wide")
init_db()
st.markdown(ui.CSS, unsafe_allow_html=True)

NAV = ["🏠 Mission Control", "📄 Resume Scanner", "🛰️ Job Radar", "🧩 Skill Gap Lab", "📋 Pipeline"]
HOME, SCAN, JOBS, GAP, PIPE = NAV

# ---------------------------------------------------------------- state
defaults = {"resume_text": "", "resume_name": "", "analysis": None, "jobs": [], "jobs_demo": False,
            "jobs_warn": [], "last_query": "", "up_n": 0, "last_sig": "", "nav": HOME, "pending_q": ""}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)


def goto(page):
    st.session_state["nav"] = page


def load_resume(text, name):
    st.session_state.resume_text = text
    st.session_state.resume_name = name
    st.session_state.analysis = analyze_resume(text)
    top = suggested_searches(st.session_state.analysis, 1)
    if top:
        st.session_state["pending_q"] = top[0]


def load_sample():
    load_resume(SAMPLE_RESUME, "Sample resume (Aarav Mehta)")


def clear_resume():
    st.session_state.update(resume_text="", resume_name="", analysis=None, last_sig="")
    st.session_state.up_n += 1


def use_search(q):
    st.session_state["pending_q"] = q


@st.cache_data(ttl=900, show_spinner=False)
def cached_fetch(query, location, remote_only):
    return fetch_all_jobs(query, location, remote_only)


A = st.session_state.analysis

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown(f'<div class="brand"><span class="dot"></span>{ui.APP_NAME}</div><div class="tagline">{ui.TAGLINE}</div>',
                unsafe_allow_html=True)
    page = st.radio("Navigate", NAV, key="nav", label_visibility="collapsed")
    st.divider()
    if A:
        st.markdown(f'<span class="pill ok">● Resume locked on</span><br><span class="tagline">{esc(st.session_state.resume_name)}</span>',
                    unsafe_allow_html=True)
        st.progress(A["strength"] / 100, text=f"Resume strength {A['strength']}/100")
    else:
        st.markdown('<span class="pill off">○ No resume yet</span>', unsafe_allow_html=True)
        st.caption("Start in **Resume Scanner**, or try the sample resume.")
    st.caption("Built with Python · Streamlit · scikit-learn")


def need_resume_banner():
    st.markdown('<div class="banner warn">📡 <b>No resume scanned yet.</b> Scores and skill gaps unlock once RoleRadar has your resume.</div>',
                unsafe_allow_html=True)
    c1, c2, _ = st.columns([1, 1, 2])
    c1.button("Scan my resume", on_click=goto, args=(SCAN,), type="primary", key=f"need_scan_{page}")
    c2.button("Use sample resume", on_click=load_sample, key=f"need_sample_{page}")


# ================================================================= HOME
if page == HOME:
    name = (A or {}).get("contact", {}).get("name")
    title = f"Welcome back, <span class='grad'>{esc(name.split()[0])}</span>." if name else "Your resume is a <span class='grad'>signal</span>.<br>Let's find who's listening."
    st.markdown(ui.hero(title, "RoleRadar reads your resume, scores its strength, sweeps live job boards and shows exactly which roles fit — and what to learn to land the rest."),
                unsafe_allow_html=True)
    if not A:
        c1, c2, _ = st.columns([1.2, 1.2, 2])
        c1.button("📄  Scan my resume", type="primary", on_click=goto, args=(SCAN,), use_container_width=True)
        c2.button("✨  Try the sample resume", use_container_width=True,
                  on_click=load_sample)
        st.markdown("### How it works")
        st.markdown('<div class="steps">' + ui.step_card("01", "Scan", "Drop a PDF, DOCX or TXT resume. Scanned PDFs work too with OCR.")
                    + ui.step_card("02", "Score", "Get a resume strength score, skill map and best-fit roles.")
                    + ui.step_card("03", "Sweep", "Live job boards are ranked by how well you match.")
                    + ui.step_card("04", "Close the gap", "See missing skills, a learning plan and interview questions.")
                    + ui.step_card("05", "Track", "Move jobs across a Kanban board from Saved to Offer.") + '</div>', unsafe_allow_html=True)
    else:
        apps = get_applications()
        top = A["roles"][0]
        st.markdown('<div class="stats">'
                    + ui.stat("Resume strength", f"{A['strength']}/100", "rule-based score")
                    + ui.stat("Skills detected", len(A["skills"]), f"{len(A['groups'])} categories")
                    + ui.stat("Best-fit role", top["role"] if top["score"] else "—", f"{top['score']}% skill match" if top["score"] else "")
                    + ui.stat("Jobs on radar", len(st.session_state.jobs), "sample data" if st.session_state.jobs_demo else "live")
                    + ui.stat("In pipeline", len(apps), f"{sum(a['status'] == 'Interview' for a in apps)} interviews") + '</div>',
                    unsafe_allow_html=True)
        st.markdown("### Your next moves")
        c1, c2, c3 = st.columns(3)
        c1.button("🛰️  Sweep for jobs", type="primary", on_click=goto, args=(JOBS,), use_container_width=True)
        c2.button("🧩  Find my skill gaps", on_click=goto, args=(GAP,), use_container_width=True)
        c3.button("📄  Review my resume", on_click=goto, args=(SCAN,), use_container_width=True)
        if A["tips"]:
            st.markdown('<div class="panel"><h3>💡 Quickest way to boost your score</h3><div class="tip"><i>▲</i><span>' + esc(A["tips"][0]) + "</span></div></div>",
                        unsafe_allow_html=True)

# ================================================================= SCAN
elif page == SCAN:
    st.markdown("## 📄 Resume Scanner")
    st.caption("Your file is processed inside this app. Nothing is uploaded anywhere except job searches you start yourself.")

    up_col, sample_col = st.columns([3, 1])
    with up_col:
        file = st.file_uploader("Drop your resume here", type=["pdf", "docx", "txt"], key=f"uploader_{st.session_state.up_n}")
    with sample_col:
        st.write("")
        st.write("")
        st.button("✨ Try sample resume", use_container_width=True,
                  on_click=load_sample)

    if file is not None:
        sig = f"{file.name}:{file.size}"
        if sig != st.session_state.last_sig:
            with st.spinner("Scanning your resume…"):
                try:
                    text = extract_resume_text(file.getvalue(), file.name)
                    if len(text.strip()) < 30:
                        st.error("I couldn't find readable text. If this is a scanned PDF, install Tesseract + Poppler for OCR (see README) or upload a DOCX/TXT.")
                    else:
                        load_resume(text, file.name)
                        st.session_state.last_sig = sig
                        st.toast("Resume scanned ✅")
                        st.rerun()
                except Exception as e:
                    st.error(f"Could not read this file: {e}")

    A = st.session_state.analysis
    if not A:
        st.markdown('<div class="banner">⬆️ Upload a resume (or try the sample) and your radar will light up.</div>', unsafe_allow_html=True)
    else:
        c = A["contact"]
        who = f"**{esc(c['name'])}** · " if c.get("name") else ""
        st.markdown(f'<div class="banner good">✅ Locked on: {who}{esc(st.session_state.resume_name)} · {A["words"]} words</div>', unsafe_allow_html=True)

        left, mid, right = st.columns([1.1, 1.3, 1.3])
        with left:
            st.markdown('<div class="panel"><h3>Resume strength</h3>' + ui.ring(A["strength"], 130, "out of 100") + "</div>", unsafe_allow_html=True)
            st.markdown('<div class="panel"><h3>Contact radar</h3>'
                        + "".join(f'<div class="barrow"><span>{lbl}</span><span>{esc(val) if val else "—"}</span></div>'
                                  for lbl, val in [("Email", c["email"]), ("Phone", c["phone"]), ("LinkedIn", c["linkedin"] and "✓"), ("GitHub", c["github"] and "✓")])
                        + "</div>", unsafe_allow_html=True)
        with mid:
            st.markdown('<div class="panel"><h3>Skill map</h3>' + ui.radar_svg(A["coverage"]) + "</div>", unsafe_allow_html=True)
        with right:
            roles_html = "".join(
                f'<div class="barrow"><span>{esc(r["role"])}</span><span>{r["score"]}%</span></div><div class="bar"><span style="width:{r["score"]}%"></span></div>'
                for r in A["roles"])
            st.markdown('<div class="panel"><h3>Best-fit roles</h3>' + roles_html + "</div>", unsafe_allow_html=True)
            if suggested_searches(A):
                st.button("🛰️ Sweep jobs for my top role", type="primary", use_container_width=True, on_click=goto, args=(JOBS,))

        st.markdown("### Detected skills")
        if A["groups"]:
            cols = st.columns(2)
            for i, (cat, skills) in enumerate(A["groups"].items()):
                with cols[i % 2]:
                    st.markdown(f'<div class="panel"><h3>{esc(cat)} <span class="tag">{len(skills)}</span></h3>{ui.chips(skills, "good")}</div>',
                                unsafe_allow_html=True)
        else:
            st.warning("No known skills detected. Add a Skills section with the tools you use.")

        t1, t2 = st.columns(2)
        with t1:
            st.markdown("### Make it stronger")
            if A["tips"]:
                st.markdown('<div class="panel">' + "".join(f'<div class="tip"><i>▲</i><span>{esc(t)}</span></div>' for t in A["tips"][:6]) + "</div>",
                            unsafe_allow_html=True)
            else:
                st.success("Nothing to fix - this resume covers all the basics. 🎉")
        with t2:
            st.markdown("### Score breakdown")
            maxes = {"Contact details": 15, "Profile links": 10, "Structure": 25, "Skills coverage": 20, "Measurable impact": 15, "Action verbs": 10, "Length": 5}
            st.markdown('<div class="panel">' + "".join(
                f'<div class="barrow"><span>{k}</span><span>{v}/{maxes[k]}</span></div><div class="bar"><span style="width:{100 * v / maxes[k]:.0f}%"></span></div>'
                for k, v in A["strength_parts"].items()) + "</div>", unsafe_allow_html=True)

        with st.expander("View extracted resume text"):
            st.text_area("Extracted text", st.session_state.resume_text, height=260, label_visibility="collapsed")
        st.button("🗑️ Clear resume", on_click=clear_resume)

# ================================================================= JOBS
elif page == JOBS:
    st.markdown("## 🛰️ Job Radar")
    st.caption("Sweeps public job boards (Remotive, Arbeitnow) and ranks every result by how well it fits your resume.")
    if not A:
        need_resume_banner()
    else:
        sugg = suggested_searches(A)
        if sugg:
            st.caption("Suggested sweeps from your skills:")
            cols = st.columns(len(sugg))
            for col, s in zip(cols, sugg):
                col.button(f"🎯 {s}", key=f"sug_{s}", on_click=use_search, args=(s,), use_container_width=True)

    # widget-keyed state is dropped when the widget is off-screen, so suggestions travel via pending_q
    if "q" not in st.session_state:
        st.session_state["q"] = "Python Developer"
    if st.session_state.pending_q:
        st.session_state["q"] = st.session_state.pending_q
        st.session_state.pending_q = ""
    c1, c2, c3 = st.columns([2.2, 1.6, 1])
    query = c1.text_input("Job keyword", key="q", placeholder="e.g. Data Analyst, React, DevOps")
    location = c2.text_input("Location (optional)", value="", placeholder="e.g. India, Berlin - blank = anywhere")
    remote_only = c3.toggle("Remote only", value=False)

    if st.button("📡 Sweep for jobs", type="primary"):
        with st.spinner("Pinging job boards…"):
            res = cached_fetch(query.strip(), location.strip(), remote_only)
        st.session_state.jobs = res["jobs"]
        st.session_state.jobs_demo = res["demo"]
        st.session_state.jobs_warn = res["warnings"]
        st.session_state.last_query = query

    with st.expander("Advanced: collect links from a career page you're allowed to scrape"):
        scrape_url = st.text_input("Career page URL (https://…)")
        if st.button("Collect links"):
            if scrape_url.strip():
                try:
                    found = scrape_jobs_from_url(scrape_url.strip())
                    st.session_state.jobs = st.session_state.jobs + found
                    st.success(f"Collected {len(found)} links. Results depend on the site's HTML and rules - respect its terms.")
                except Exception as e:
                    st.error(f"Could not scrape: {e}")
            else:
                st.warning("Enter a URL first.")

    jobs = st.session_state.jobs
    if st.session_state.jobs_demo:
        st.markdown('<div class="banner warn">🧪 <b>Showing sample listings.</b> The live job boards returned nothing (offline, blocked network, or no matches). '
                    'Sample jobs are fictional and have no real links - they let you explore the app.</div>', unsafe_allow_html=True)
    elif st.session_state.jobs_warn and jobs:
        st.caption("⚠️ " + " · ".join(st.session_state.jobs_warn))

    if not jobs:
        st.markdown('<div class="banner">🛰️ Radar is idle. Type a keyword and hit <b>Sweep for jobs</b>.</div>', unsafe_allow_html=True)
    else:
        ranked = rank_jobs(st.session_state.resume_text, jobs, st.session_state.last_query)
        f1, f2, f3 = st.columns([1.4, 1.2, 1.2])
        min_score = f1.slider("Minimum match", 0, 90, 0, 5, disabled=not A)
        sources = sorted({j["source"] for j in ranked})
        pick = f2.multiselect("Sources", sources, default=sources)
        sort_by = f3.selectbox("Sort by", ["Best match", "Company A-Z"], disabled=not A)
        view = [j for j in ranked if j["source"] in pick and (j["match_score"] or 0) >= min_score]
        if sort_by == "Company A-Z":
            view.sort(key=lambda j: j["company"].lower())

        strong = sum(1 for j in view if (j["match_score"] or 0) >= 55)
        st.markdown(f"### {len(view)} blips on your radar" + (f" · {strong} strong matches" if A else ""))

        for i, job in enumerate(view[:40], 1):
            st.markdown(ui.job_card(job, rank=i if sort_by == "Best match" and A else None), unsafe_allow_html=True)
            jid = hashlib.md5((job["url"] or job["title"] + job["company"]).encode()).hexdigest()[:10]
            b1, b2, b3 = st.columns([1, 1, 4])
            if job["url"]:
                b1.link_button("Open posting ↗", job["url"], use_container_width=True)
            if is_saved(job["url"], job["title"], job["company"]):
                b2.button("✓ Saved", key=f"s_{i}_{jid}", disabled=True, use_container_width=True)
            elif b2.button("＋ Save", key=f"s_{i}_{jid}", use_container_width=True):
                add_application(job["title"], job["company"], job["url"], "Saved", job["match_score"])
                st.toast("Saved to Pipeline 📋")
                st.rerun()

        csv = pd.DataFrame([{k: (", ".join(v) if isinstance(v, list) else v) for k, v in j.items() if k != "description"} for j in view]).to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download results (CSV)", csv, "roleradar_jobs.csv", "text/csv")

# ================================================================= GAP
elif page == GAP:
    st.markdown("## 🧩 Skill Gap Lab")
    st.caption("Pick a target role, see exactly what's missing, and get a plan plus interview questions.")
    if not A:
        need_resume_banner()
    else:
        modes = ["Paste a job description"] + (["Pick from my job results"] if st.session_state.jobs else [])
        mode = st.radio("Source", modes, horizontal=True, label_visibility="collapsed")
        job_text, label = "", ""
        if mode == modes[0]:
            job_text = st.text_area("Job description", height=200, placeholder="Paste the full job description here…")
            label = "this role"
        else:
            options = {f"{j['title']} — {j['company']}": j for j in st.session_state.jobs}
            choice = st.selectbox("Choose a job", list(options))
            job = options[choice]
            job_text, label = job["title"] + " " + job["description"], choice

        if job_text.strip():
            have, miss = get_skill_gap(st.session_state.resume_text, job_text)
            total = len(have) + len(miss)
            if total == 0:
                st.warning("No recognisable skills in that text. Paste more of the job description.")
            else:
                st.markdown("### What-if: add skills you plan to learn")
                learn_now = st.multiselect("Pick skills to 'learn' and watch your match jump", miss, format_func=pretty)
                now = 100 * len(have) / total
                proj = 100 * (len(have) + len(learn_now)) / total
                r1, r2, r3 = st.columns([1, 1, 2.4])
                r1.markdown(ui.ring(now, 120, "match now"), unsafe_allow_html=True)
                r2.markdown(ui.ring(proj, 120, "after learning"), unsafe_allow_html=True)
                with r3:
                    verdict = "🔥 You're a strong fit - apply now." if now >= 70 else "👍 Close - fill a few gaps first." if now >= 40 else "🌱 Stretch role - a learning plan will get you there."
                    st.markdown(f'<div class="panel"><h3>{verdict}</h3><div class="jmeta">{len(have)} of {total} required skills matched for {esc(label)}.</div></div>',
                                unsafe_allow_html=True)
                if proj >= 100 and learn_now:
                    st.balloons()

                g1, g2 = st.columns(2)
                g1.markdown('<div class="panel"><h3>✅ You already have</h3>' + (ui.chips(have, "good") or "<i>No overlap found yet.</i>") + "</div>", unsafe_allow_html=True)
                g2.markdown('<div class="panel"><h3>🎯 To learn</h3>' + (ui.chips([m for m in miss if m not in learn_now], "bad") or "<i>Nothing missing!</i>") + "</div>",
                            unsafe_allow_html=True)

                if miss:
                    st.markdown("### 🗺️ Your learning plan")
                    items = "".join(
                        f'<div class="learn"><div class="n">{i}</div><div><b>{esc(p["label"])}</b><p>{esc(p["tip"])}</p>'
                        f'<a href="{esc(google_search_url("learn " + p["label"] + " tutorial for beginners"))}" target="_blank" rel="noopener">Find tutorials ↗</a></div></div>'
                        for i, p in enumerate(learning_plan(miss), 1))
                    st.markdown('<div class="panel">' + items + "</div>", unsafe_allow_html=True)

                st.markdown("### 🎤 Interview cheat-sheet")
                st.markdown('<div class="panel">' + "".join(f'<div class="tip"><i>Q{i}</i><span>{esc(q)}</span></div>'
                                                             for i, q in enumerate(interview_questions(have, miss), 1)) + "</div>", unsafe_allow_html=True)

# ================================================================= PIPELINE
elif page == PIPE:
    st.markdown("## 📋 Pipeline")
    st.caption("Your job hunt as a Kanban board. Use the arrows to move cards forward.")
    apps = get_applications()
    by = {s: [a for a in apps if a["status"] == s] for s in STATUSES}
    applied_total = sum(len(by[s]) for s in ("Applied", "Interview", "Offer", "Rejected"))
    rate = f"{100 * (len(by['Interview']) + len(by['Offer'])) / applied_total:.0f}%" if applied_total else "—"
    st.markdown('<div class="stats">' + ui.stat("Tracked", len(apps)) + ui.stat("Applied", applied_total)
                + ui.stat("Interviews", len(by["Interview"])) + ui.stat("Offers", len(by["Offer"])) + ui.stat("Response rate", rate) + "</div>",
                unsafe_allow_html=True)

    with st.expander("➕ Add an application manually"):
        with st.form("add_application", clear_on_submit=True):
            f1, f2 = st.columns(2)
            title = f1.text_input("Job title")
            company = f2.text_input("Company")
            f3, f4 = st.columns([3, 1])
            url = f3.text_input("Job URL (optional)")
            status = f4.selectbox("Status", STATUSES)
            if st.form_submit_button("Add", type="primary"):
                if title.strip() and company.strip():
                    if add_application(title.strip(), company.strip(), url.strip(), status):
                        st.toast("Added ✅")
                        st.rerun()
                    else:
                        st.warning("That application is already tracked.")
                else:
                    st.error("Job title and company are required.")

    if not apps:
        st.markdown('<div class="banner">📭 Nothing here yet. Save jobs from <b>Job Radar</b> or add one above.</div>', unsafe_allow_html=True)
    else:
        icons = {"Saved": "📌", "Applied": "📨", "Interview": "🎤", "Offer": "🏆", "Rejected": "💔"}
        cols = st.columns(len(STATUSES))
        for col, status in zip(cols, STATUSES):
            with col:
                st.markdown(f'<div class="kcol-h">{icons[status]} {status}<span>{len(by[status])}</span></div>', unsafe_allow_html=True)
                for a in by[status]:
                    st.markdown(ui.pipeline_card(a), unsafe_allow_html=True)
                    idx = STATUSES.index(status)
                    b1, b2, b3 = st.columns(3)
                    if idx > 0 and b1.button("◀", key=f"l_{a['id']}", help=f"Move to {STATUSES[idx - 1]}", use_container_width=True):
                        update_application(a["id"], STATUSES[idx - 1])
                        st.rerun()
                    if idx < len(STATUSES) - 1 and b2.button("▶", key=f"r_{a['id']}", help=f"Move to {STATUSES[idx + 1]}", use_container_width=True):
                        update_application(a["id"], STATUSES[idx + 1])
                        if STATUSES[idx + 1] == "Offer":
                            st.balloons()
                        st.rerun()
                    if b3.button("🗑", key=f"d_{a['id']}", help="Delete", use_container_width=True):
                        delete_application(a["id"])
                        st.rerun()
                    with st.expander("Notes / link"):
                        if a["url"]:
                            st.markdown(f"[Open posting ↗]({a['url']})")
                        note = st.text_area("Notes", a.get("notes") or "", key=f"n_{a['id']}", label_visibility="collapsed", placeholder="Recruiter name, next step, salary…")
                        if st.button("Save note", key=f"sn_{a['id']}"):
                            update_notes(a["id"], note)
                            st.toast("Note saved")
        export = pd.DataFrame(apps).drop(columns=["id"], errors="ignore").to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Export pipeline (CSV)", export, "roleradar_pipeline.csv", "text/csv")

st.markdown(f'<div class="foot">{ui.APP_NAME} · Educational portfolio project · Always verify job details on the original employer site.</div>', unsafe_allow_html=True)
