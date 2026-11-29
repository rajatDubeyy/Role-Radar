"""HTML/CSS building blocks for the RoleRadar interface (no dependencies besides the stdlib)."""
import html as _html
import math

from modules.skills_db import pretty

APP_NAME = "RoleRadar"
TAGLINE = "Scan your resume. Spot the roles that fit."


def esc(x):
    """Escape for HTML and neutralise '$' so Streamlit doesn't treat it as LaTeX."""
    return _html.escape(str(x if x is not None else ""), quote=True).replace("$", "&#36;")


def H(s):
    """Collapse an HTML snippet: no blank lines / indentation (Markdown would break the block)."""
    return "\n".join(line.strip() for line in s.strip().splitlines() if line.strip())


def ring_color(pct):
    return "#2ef2c1" if pct >= 70 else "#ffb547" if pct >= 40 else "#ff6b8a"


def ring(pct, size=84, caption=""):
    pct = max(0.0, min(100.0, float(pct)))
    cap = f'<div class="ring-cap">{esc(caption)}</div>' if caption else ""
    return H(f'<div class="ring-wrap"><div class="ring" style="--p:{pct:.0f};--c:{ring_color(pct)};width:{size}px;height:{size}px">'
             f'<div class="ring-in"><b style="font-size:{size * 0.27:.0f}px">{pct:.0f}</b></div></div>{cap}</div>')


def chips(skills, kind="neutral", limit=None):
    items = list(skills)
    extra = 0
    if limit and len(items) > limit:
        extra, items = len(items) - limit, items[:limit]
    out = "".join(f'<span class="chip {kind}">{esc(pretty(s))}</span>' for s in items)
    if extra:
        out += f'<span class="chip neutral">+{extra}</span>'
    return f'<div class="chips">{out}</div>' if out else ""


def radar_svg(values, size=340):  # viewBox is padded sideways so long labels never clip
    """values: {label: 0..1}. Returns an inline SVG radar (spider) chart."""
    labels = list(values)
    n = len(labels)
    if n < 3:
        return ""
    cx = cy = size / 2
    r = size / 2 - 58

    def pt(i, frac):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        return cx + r * frac * math.cos(ang), cy + r * frac * math.sin(ang)

    parts = [f'<svg viewBox="-75 0 {size + 150} {size}" class="radar-svg" xmlns="http://www.w3.org/2000/svg">']
    for lvl in (0.25, 0.5, 0.75, 1.0):
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, lvl) for i in range(n)))
        parts.append(f'<polygon points="{pts}" fill="none" stroke="#2ef2c1" stroke-opacity="{0.10 + lvl * 0.12:.2f}" />')
    for i in range(n):
        x, y = pt(i, 1)
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#2ef2c1" stroke-opacity="0.15" />')
    data = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, max(0.04, values[l])) for i, l in enumerate(labels)))
    parts.append(f'<polygon points="{data}" fill="#2ef2c1" fill-opacity="0.22" stroke="#2ef2c1" stroke-width="2.2" stroke-linejoin="round" />')
    for i, l in enumerate(labels):
        x, y = pt(i, max(0.04, values[l]))
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#07101f" stroke="#2ef2c1" stroke-width="2" />')
        lx, ly = pt(i, 1.2)
        anchor = "middle" if abs(lx - cx) < 12 else ("start" if lx > cx else "end")
        parts.append(f'<text x="{lx:.1f}" y="{ly + 4:.1f}" text-anchor="{anchor}" fill="#b9c4e0" font-size="12.5" font-weight="600">{esc(l)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def hero(title_html, subtitle, eyebrow="AI CAREER RADAR"):
    return H(f"""
    <div class="hero"><div class="hero-l">
      <div class="eyebrow"><span class="live"></span>{esc(eyebrow)}</div>
      <h1>{title_html}</h1><p>{subtitle}</p>
    </div>
    <div class="hero-r"><div class="radar"><div class="sweep"></div>
      <i class="blip b1"></i><i class="blip b2"></i><i class="blip b3"></i><i class="blip b4"></i><i class="blip b5"></i>
    </div></div></div>""")


def stat(label, value, sub=""):
    sub_html = f'<div class="stat-sub">{esc(sub)}</div>' if sub else ""
    return H(f'<div class="stat"><div class="stat-l">{esc(label)}</div><div class="stat-v">{esc(value)}</div>{sub_html}</div>')


def step_card(num, title, desc):
    return H(f'<div class="step"><div class="step-n">{num}</div><b>{esc(title)}</b><p>{esc(desc)}</p></div>')


def job_card(job, rank=None):
    score = job.get("match_score")
    right = ring(score, 78, job.get("match_label", "")) if score is not None else '<div class="noscore">Scan a resume<br>to see a score</div>'
    badge = f'<span class="rank">#{rank}</span>' if rank else ""
    demo = " demo" if "Sample" in job.get("source", "") else ""
    remote = '<span class="tag remote">Remote</span>' if job.get("remote") else ""
    mine = chips(job.get("matching_skills", []), "good", 8)
    miss = chips(job.get("missing_skills", []), "bad", 6)
    if not mine and not miss:
        mine = chips(job.get("skills", []), "neutral", 10)
    return H(f"""
    <div class="jcard{demo}"><div class="jmain">
      <div class="jtitle">{badge}{esc(job.get('title'))}</div>
      <div class="jmeta"><b>{esc(job.get('company'))}</b> &middot; {esc(job.get('location'))} {remote}
        <span class="tag">{esc(job.get('source'))}</span></div>
      {mine}{miss}
    </div><div class="jscore">{right}</div></div>""")


def pipeline_card(app):
    score = app.get("match_score")
    sc = f'<span class="tag">{score:.0f}% match</span>' if score else ""
    return H(f'<div class="kcard"><div class="ktitle">{esc(app["title"])}</div><div class="kco">{esc(app["company"])} {sc}</div></div>')


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&display=swap');
:root{--bg:#070b14;--panel:#0e1526;--panel2:#131d33;--line:#1f2c47;--txt:#e8eefc;--mut:#8f9cbd;--acc:#2ef2c1;--acc2:#7c5cff;--warn:#ffb547;--bad:#ff6b8a}
.stApp{background:radial-gradient(1200px 600px at 85% -10%,rgba(124,92,255,.18),transparent 60%),radial-gradient(900px 500px at -10% 10%,rgba(46,242,193,.10),transparent 55%),var(--bg);color:var(--txt);font-family:'Inter',sans-serif}
#MainMenu,footer{visibility:hidden}
header[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:1.6rem;max-width:1180px}
h1,h2,h3{font-family:'Space Grotesk',sans-serif!important;letter-spacing:-.01em}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0b1222,#080d19);border-right:1px solid var(--line)}
.brand{display:flex;align-items:center;gap:10px;font-family:'Space Grotesk',sans-serif;font-size:24px;font-weight:700;color:#fff;margin:4px 0 2px}
.brand .dot{width:26px;height:26px;border-radius:50%;background:conic-gradient(from 0deg,transparent 0 250deg,var(--acc) 360deg),#0c2a2a;border:2px solid var(--acc);box-shadow:0 0 14px rgba(46,242,193,.6);animation:spin 3s linear infinite}
.tagline{color:var(--mut);font-size:12.5px;margin-bottom:14px}
[data-testid="stSidebar"] [role="radiogroup"]{gap:4px}
[data-testid="stSidebar"] [role="radiogroup"] label{background:transparent;border:1px solid transparent;border-radius:12px;padding:9px 12px;transition:.15s;width:100%}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:var(--panel2);border-color:var(--line)}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:linear-gradient(90deg,rgba(46,242,193,.16),rgba(124,92,255,.14));border-color:rgba(46,242,193,.45)}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child{display:none}
.pill{display:inline-block;padding:4px 10px;border-radius:999px;font-size:12px;border:1px solid var(--line);background:var(--panel)}
.pill.ok{color:var(--acc);border-color:rgba(46,242,193,.4)}
.pill.off{color:var(--mut)}

/* hero */
.hero{display:flex;gap:24px;align-items:center;justify-content:space-between;flex-wrap:wrap;padding:34px 38px;border-radius:26px;border:1px solid var(--line);background:linear-gradient(120deg,rgba(19,29,51,.92),rgba(30,22,64,.85));box-shadow:0 20px 60px rgba(0,0,0,.45),inset 0 0 0 1px rgba(255,255,255,.03);margin-bottom:22px;position:relative;overflow:hidden}
.hero-l{flex:1 1 380px;min-width:260px}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:12px;letter-spacing:.18em;color:var(--acc);font-weight:600;margin-bottom:10px}
.live{width:8px;height:8px;border-radius:50%;background:var(--acc);box-shadow:0 0 0 0 rgba(46,242,193,.7);animation:pulse 1.8s infinite}
.hero h1{font-size:44px;line-height:1.08;margin:0 0 12px;color:#fff}
.hero p{color:#c3cde8;font-size:17px;margin:0;max-width:560px}
.grad{background:linear-gradient(90deg,var(--acc),#8b7bff);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero-r{flex:0 0 auto;display:grid;place-items:center;width:100%;max-width:270px;margin:auto}
.radar{position:relative;width:250px;height:250px;border-radius:50%;border:2px solid rgba(46,242,193,.55);overflow:hidden;background:
 linear-gradient(rgba(46,242,193,.18),rgba(46,242,193,.18)) center/1px 100% no-repeat,
 linear-gradient(rgba(46,242,193,.18),rgba(46,242,193,.18)) center/100% 1px no-repeat,
 repeating-radial-gradient(circle at center,transparent 0 40px,rgba(46,242,193,.22) 41px 42px),
 radial-gradient(circle,rgba(46,242,193,.14),rgba(7,16,31,.9) 70%);box-shadow:0 0 40px rgba(46,242,193,.28),inset 0 0 40px rgba(46,242,193,.12)}
.sweep{position:absolute;inset:0;border-radius:50%;background:conic-gradient(from 0deg,rgba(46,242,193,0) 0 270deg,rgba(46,242,193,.55) 358deg,rgba(46,242,193,0) 360deg);animation:spin 4s linear infinite}
.blip{position:absolute;width:10px;height:10px;border-radius:50%;background:#fff;box-shadow:0 0 12px 3px var(--acc);opacity:0;animation:blip 4s infinite}
.b1{top:30%;left:62%;animation-delay:.2s}.b2{top:62%;left:28%;animation-delay:1.2s}.b3{top:44%;left:74%;animation-delay:2s;background:var(--warn);box-shadow:0 0 12px 3px var(--warn)}
.b4{top:20%;left:34%;animation-delay:2.8s}.b5{top:72%;left:60%;animation-delay:3.4s;background:var(--acc2);box-shadow:0 0 12px 3px var(--acc2)}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(46,242,193,.6)}70%{box-shadow:0 0 0 10px rgba(46,242,193,0)}100%{box-shadow:0 0 0 0 rgba(46,242,193,0)}}
@keyframes blip{0%{opacity:0;transform:scale(.4)}8%{opacity:1;transform:scale(1.2)}30%{opacity:.85;transform:scale(1)}60%,100%{opacity:0;transform:scale(.6)}}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}

/* stats + steps */
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:6px 0 18px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px 16px;animation:rise .5s both}
.stat-l{color:var(--mut);font-size:12.5px;text-transform:uppercase;letter-spacing:.08em}
.stat-v{font-family:'Space Grotesk',sans-serif;font-size:30px;font-weight:700;color:#fff;line-height:1.2}
.stat-sub{color:var(--acc);font-size:12.5px}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.step{background:linear-gradient(160deg,var(--panel),var(--panel2));border:1px solid var(--line);border-radius:18px;padding:18px;transition:.2s;animation:rise .5s both}
.step:hover{transform:translateY(-3px);border-color:rgba(46,242,193,.5);box-shadow:0 10px 30px rgba(46,242,193,.08)}
.step-n{font-family:'Space Grotesk',sans-serif;font-size:30px;color:var(--acc);font-weight:700}
.step p{color:var(--mut);margin:4px 0 0;font-size:14px}

/* rings */
.ring-wrap{display:flex;flex-direction:column;align-items:center;gap:4px}
.ring{border-radius:50%;background:conic-gradient(var(--c) calc(var(--p)*1%),#1b2742 0);display:grid;place-items:center;filter:drop-shadow(0 0 8px color-mix(in srgb,var(--c) 40%,transparent))}
.ring-in{width:calc(100% - 14px);height:calc(100% - 14px);border-radius:50%;background:var(--panel);display:grid;place-items:center;color:#fff}
.ring-cap{font-size:11.5px;color:var(--mut);text-transform:uppercase;letter-spacing:.08em}

/* chips */
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.chip{padding:3px 10px;border-radius:999px;font-size:12.5px;border:1px solid var(--line);background:#12203a;color:#cdd7f0}
.chip.good{background:rgba(46,242,193,.12);border-color:rgba(46,242,193,.45);color:#8ff7dc}
.chip.bad{background:rgba(255,107,138,.10);border-color:rgba(255,107,138,.4);color:#ff9db3}
.chip.warn{background:rgba(255,181,71,.10);border-color:rgba(255,181,71,.4);color:#ffd08a}
.tag{display:inline-block;padding:1px 8px;border-radius:7px;font-size:11.5px;background:#17233d;color:var(--mut);margin-left:4px}
.tag.remote{background:rgba(124,92,255,.2);color:#b9a9ff}

/* job + panel cards */
.panel{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:18px 20px;margin-bottom:12px}
.panel h3{margin:0 0 6px;font-size:18px;color:#fff}
.jcard{display:flex;gap:16px;align-items:center;justify-content:space-between;background:linear-gradient(160deg,var(--panel),var(--panel2));border:1px solid var(--line);border-radius:18px;padding:16px 20px;margin:12px 0 6px;transition:.2s;animation:rise .45s both}
.jcard:hover{border-color:rgba(46,242,193,.55);box-shadow:0 8px 30px rgba(46,242,193,.08);transform:translateY(-1px)}
.jcard.demo{border-style:dashed}
.jmain{flex:1;min-width:0}
.jtitle{font-family:'Space Grotesk',sans-serif;font-size:19px;font-weight:700;color:#fff}
.rank{display:inline-block;margin-right:8px;font-size:12px;padding:2px 8px;border-radius:8px;background:rgba(46,242,193,.15);color:var(--acc);vertical-align:middle}
.jmeta{color:var(--mut);font-size:14px;margin-top:2px}
.jmeta b{color:#cfd9f3}
.jscore{flex:0 0 auto}
.noscore{font-size:12px;color:var(--mut);text-align:center}
.banner{border-radius:16px;padding:12px 16px;margin:8px 0 14px;border:1px solid var(--line);background:var(--panel)}
.banner.warn{border-color:rgba(255,181,71,.5);background:rgba(255,181,71,.07)}
.banner.good{border-color:rgba(46,242,193,.5);background:rgba(46,242,193,.07)}
.tip{display:flex;gap:10px;padding:8px 0;border-bottom:1px dashed var(--line);color:#d5def5;font-size:14.5px}
.tip:last-child{border:0}
.tip i{font-style:normal;color:var(--warn)}
.bar{height:9px;border-radius:99px;background:#1a2540;overflow:hidden;margin:4px 0 10px}
.bar>span{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--acc2),var(--acc))}
.barrow{display:flex;justify-content:space-between;font-size:14px;color:#d5def5}
.radar-svg{width:100%;max-width:460px;display:block;margin:0 auto}
.learn{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-bottom:1px dashed var(--line)}
.learn:last-child{border:0}
.learn .n{flex:0 0 28px;height:28px;border-radius:50%;display:grid;place-items:center;background:rgba(124,92,255,.25);color:#cbbfff;font-weight:700;font-size:13px}
.learn p{margin:2px 0 0;color:var(--mut);font-size:13.5px}

/* kanban */
.kcol-h{display:flex;justify-content:space-between;align-items:center;padding:8px 12px;border-radius:12px;font-weight:700;margin-bottom:8px;background:var(--panel2);border:1px solid var(--line);font-family:'Space Grotesk',sans-serif}
.kcol-h span{font-size:12px;background:#0a1020;border-radius:99px;padding:1px 9px;color:var(--mut)}
.kcard{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--acc);border-radius:12px;padding:10px 12px;margin-top:8px}
.ktitle{font-weight:600;color:#fff;font-size:14px;line-height:1.25}
.kco{color:var(--mut);font-size:12.5px;margin-top:2px}

/* streamlit widgets */
div.stButton>button,[data-testid="stBaseButton-secondary"],[data-testid="stLinkButton"] a{border-radius:12px!important;border:1px solid var(--line)!important;background:var(--panel2)!important;color:var(--txt)!important;transition:.15s}
div.stButton>button:hover,[data-testid="stLinkButton"] a:hover{border-color:var(--acc)!important;color:var(--acc)!important;transform:translateY(-1px)}
[data-testid="stBaseButton-primary"],button[kind="primary"]{background:linear-gradient(90deg,#1fd9ae,#6f5cff)!important;color:#04101a!important;border:0!important;font-weight:700!important;border-radius:12px!important;box-shadow:0 6px 22px rgba(46,242,193,.25)}
[data-testid="stFileUploader"] section{background:var(--panel);border:2px dashed rgba(46,242,193,.45);border-radius:18px;padding:22px}
[data-testid="stFileUploader"] section:hover{border-color:var(--acc);background:var(--panel2)}
.stTextInput input,.stTextArea textarea,[data-baseweb="select"]>div{background:var(--panel)!important;border-radius:12px!important;border-color:var(--line)!important}
[data-testid="stExpander"]{background:var(--panel);border:1px solid var(--line);border-radius:14px}
hr{border-color:var(--line)!important}
.foot{color:var(--mut);font-size:12.5px;text-align:center;margin-top:30px}
@media(max-width:700px){.hero{padding:22px}.hero h1{font-size:32px}.jcard{flex-direction:column;align-items:flex-start}}
</style>
"""
