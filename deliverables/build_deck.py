"""Build deliverables/Presentation.pptx (python-pptx). Every slide carries 4-7 substantive bullets (native, editable text);
file paths and commands live in the speaker notes. Numbers come from results/ via common/build_report.
Run: python deliverables/build_deck.py"""
from __future__ import annotations
import json
import re
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from common import *
import build_report as BR

NAVY, TEAL, ORANGE = RGBColor(0x12, 0x35, 0x5B), RGBColor(0x1B, 0x8A, 0x8F), RGBColor(0xE0, 0x7A, 0x1F)
LIGHT, GREY, WHITE, INK = RGBColor(0xEA, 0xF1, 0xF7), RGBColor(0x5C, 0x66, 0x70), RGBColor(255, 255, 255), RGBColor(0x1E, 0x29, 0x33)
PEACH, MINT = RGBColor(0xFD, 0xEF, 0xE3), RGBColor(0xE3, 0xF4, 0xF4)
HEAD, BODY = "Cambria", "Calibri"
b, N, e, iq = BR.B() if False else B(), BR.numbers(), BR.e, BR.iq
pct_ = BR.pct
Nn = BR.i2_numbers()
FIG, DEMOS = RES / "figures", ASSETS / "demos"
WARN = []

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
LAY = prs.slide_layouts[5]
SECS = [6, 26, 30, 26, 22, 34, 30, 34, 26, 32, 34]   # core slides (11), total 300 s
CLOCK = [0, 0]


def stamp(sec):
    a, b_ = CLOCK[0], CLOCK[0] + sec
    CLOCK[0] = b_
    return f"[{a // 60}:{a % 60:02d}-{b_ // 60}:{b_ % 60:02d}] "


def new(title, spoken="", files="", dark=False, core=False, sec=None):
    s = prs.slides.add_slide(LAY)
    if dark:
        s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.3), Inches(12.1), Inches(0.9)
    t.text_frame.word_wrap = True; t.text_frame.text = title; t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    for p in t.text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT
        for r in p.runs:
            r.font.size = Pt(30); r.font.bold = True; r.font.name = HEAD; r.font.color.rgb = WHITE if dark else NAVY
    if len(title) > 62:
        WARN.append(f"long title: {title}")
    note = spoken
    if core and CLOCK[1] < len(SECS):
        note = "[CORE for the 5-minute talk] " + stamp(SECS[CLOCK[1]]) + note; CLOCK[1] += 1
    elif not title.startswith("Appendix"):
        note = "[Reading / Q&A slide, not part of the 5-minute core] " + note
    if files:
        note += "\n\nFiles and commands: " + files
    s.notes_slide.notes_text_frame.text = note
    if sec:
        tg = s.shapes.add_textbox(Inches(6.7), Inches(0.03), Inches(6.2), Inches(0.3))
        p = tg.text_frame.paragraphs[0]; r = p.add_run(); r.text = sec; r.font.size = Pt(14); r.font.name = BODY; r.font.color.rgb = RGBColor(0xCA, 0xDC, 0xFC) if dark else GREY
        p.alignment = PP_ALIGN.RIGHT
    s._title = title
    return s


def _bullet(p, level, numbered=False):
    pPr = p._p.get_or_add_pPr()
    marL = 0.28 + 0.3 * level
    pPr.set("marL", str(int(Inches(marL)))); pPr.set("indent", str(int(-Inches(0.22))))
    if numbered:
        etree.SubElement(pPr, qn("a:buNone")); pPr.set("indent", "0"); pPr.set("marL", "0")
        return
    bu = etree.SubElement(pPr, qn("a:buChar")); bu.set("char", "•" if level == 0 else "–")


def _est(items, w, size, gap):
    cw = 0.088 * size / 14.0
    lines = 0.0
    for it in items:
        txt, subs = (it, []) if isinstance(it, str) else it
        for lvl, t_ in [(0, txt)] + [(1, s_) for s_ in subs]:
            width = w - 0.1 - (0.28 + 0.3 * lvl)
            sz = size if lvl == 0 else max(14, size - 1)
            nl = max(1, -(-len(t_) * (0.088 * sz / 14.0) // width))
            lines += nl * sz / size + gap / 72.0 / (size * 1.22 / 72.0)
    return lines * size * 1.22 / 72.0


def fit_size(items, w, h, size=20, gap=5):
    while size > 14 and _est(items, w, size, gap) > h:
        size -= 1
    return size


def bullets(slide, x, y, w, h, items, size=15, color=INK, gap=5, lock=False):
    """items: list of str or (str, [sub str, ...]). Real bullets (editable). `size` is the largest size tried; shrinks to fit, never below 14."""
    if not lock:
        while size > 14 and _est(items, w, size, gap) > h:
            size -= 1
        while size < 20 and _est(items, w, size + 1, gap) <= h * 0.92:
            size += 1
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.03)
    first = True
    for it in items:
        txt, subs = (it, []) if isinstance(it, str) else it
        for lvl, t_ in [(0, txt)] + [(1, s_) for s_ in subs]:
            p = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
            r = p.add_run(); r.text = t_; r.font.size = Pt(size if lvl == 0 else max(14, size - 1)); r.font.name = BODY; r.font.color.rgb = color
            p.space_after = Pt(gap); _bullet(p, lvl, numbered=bool(re.match(r"^\d+\. ", t_)))
    if _est(items, w, size, gap) > h + 0.05:
        WARN.append(f"possible overflow ({_est(items, w, size, gap):.1f}in > {h:.1f}in) on slide '{getattr(slide, '_title', '?')}'")
    return box


def tb(slide, x, y, w, h, text, size=16, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = s.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    p = tf.paragraphs[0]; r = p.add_run(); r.text = text; r.font.size = Pt(size); r.font.bold = bold; r.font.name = font; r.font.color.rgb = color
    p.alignment = align
    return s


def nbox(slide, x, y, w, h, text, fill=LIGHT, size=14, bold=False, color=INK, line=NAVY):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.1
    sh.fill.solid(); sh.fill.fore_color.rgb = fill; sh.line.color.rgb = line; sh.line.width = Pt(1.5); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.08); tf.margin_top = tf.margin_bottom = Inches(0.04)
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = ln; r.font.size = Pt(size); r.font.name = BODY; r.font.bold = bold or (i == 0 and len(lines) > 1); r.font.color.rgb = color
    cwid = 0.088 * size / 14.0
    need = sum(max(1, -(-len(l) * cwid // (w - 0.2))) for l in lines) * size * 1.22 / 72.0
    if need > h:
        WARN.append(f"box text overflow on '{getattr(slide, '_title', '?')}': {text[:40]}")
    return sh


def narrow(slide, x1, y1, x2, y2, color=GREY):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color; c.line.width = Pt(2)
    ln = c.line._get_or_add_ln(); te = etree.SubElement(ln, qn("a:tailEnd")); te.set("type", "triangle")
    return c


def table(slide, rows, x, y, colw, size=14, rowh=0.45, hl=None, left_cols=1):
    nr, nc = len(rows), len(rows[0])
    gs = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(sum(colw)), Inches(rowh * nr))
    tbl = gs.table
    for j, cw in enumerate(colw):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(rowh)
        for j, v in enumerate(row):
            c = tbl.cell(i, j); c.text = ""
            c.margin_left = c.margin_right = Inches(0.06); c.margin_top = c.margin_bottom = Inches(0.03)
            p = c.text_frame.paragraphs[0]; r = p.add_run(); r.text = v
            r.font.size = Pt(size); r.font.name = BODY; r.font.bold = (i == 0 or (hl is not None and i == hl))
            r.font.color.rgb = WHITE if i == 0 else INK
            p.alignment = PP_ALIGN.LEFT if j < left_cols else PP_ALIGN.RIGHT
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (RGBColor(0xDC, 0xEE, 0xEE) if hl == i else (LIGHT if i % 2 else WHITE))
            need = -(-len(v) * (0.088 * size / 14.0) // max(0.3, colw[j] - 0.15))
            if need * size * 1.22 / 72.0 > rowh + 0.02 and i > 0:
                WARN.append(f"table cell may wrap beyond row height on '{getattr(slide, '_title', '?')}': {v[:30]}")
    return gs


def pic(slide, path, x, y, w=None, h=None):
    kw = {}
    if w: kw["width"] = Inches(w)
    if h: kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)


def movie(slide, mp4, poster, x, y, w, h):
    return slide.shapes.add_movie(str(mp4), Inches(x), Inches(y), Inches(w), Inches(h), poster_frame_image=str(poster), mime_type="video/mp4")


def ci_(r, pc=True):
    return ci(r.success_ci_lo, r.success_ci_hi, 1, True)


def er(m):
    return e.row(m)


def demo_rows(name):
    p = DEMOS / f"{name}.json"
    return {r["method"]: r for r in json.loads(p.read_text())} if p.exists() else {}


def sv(rr, key):
    return f(rr[key], 1) if rr else TBD


# =============================================================== slides
import shared_text as ST
rl = er("rl_best"); st = er("straight"); co = er("compensated"); pl = er("planner_energy"); pt = er("planner_time")
fail_st = f(100 - st.success_mean * 100, 1) + "%" if st is not None else TBD
S1, S2, S3, S4, S5, S6, S7 = ("1 Introduction and Literature Review", "2 Mathematical Modelling", "3 Control Strategy", "4 Methodology", "5 Results and Discussion", "6 Conclusion", "7 References")


def para_slide(slide, text, y, size=20, h=1.6, bold=False, color=INK):
    return tb(slide, 0.6, y, 12.1, h, text, size=size, color=color, bold=bold)


# ---- 1 title
s = new("Can a learned policy steer an underwater glider through ocean currents?", "I studied, in simulation, whether a learned policy can steer an underwater glider through ocean currents better than simple and classical methods.", dark=True, core=True)
s.shapes.title.top = Inches(0.4); s.shapes.title.height = Inches(1.6)
for p in s.shapes.title.text_frame.paragraphs:
    for r in p.runs: r.font.size = Pt(38)
tb(s, 0.7, 2.1, 12, 0.6, "Energy-aware reinforcement learning versus classical planning in a simulated ocean", size=20, color=RGBColor(0xCA, 0xDC, 0xFC))
bullets(s, 0.7, 3.0, 11.9, 3.2, ["Section 1: objectives, literature and theory", "Section 2: mathematical model of currents, glider and energy", "Section 3: the controllers, plain RL (PPO) and residual RL (hybrid)",
        "Section 4: the evaluation protocol and statistics", "Section 5: results and discussion", "Sections 6 and 7: conclusion, limitations, references"], size=18, color=WHITE)
tb(s, 0.7, 6.5, 12, 0.5, "Presented by: ____________________    Course / supervisor: ____________________", size=14, color=RGBColor(0xCA, 0xDC, 0xFC))

# ---- objectives (3 slides, same wording as the report, Section 1.1)
s = new("Project objectives: problem statement and research question", "The problem and the question, word for word as in the report.", sec=S1)
tb(s, 0.6, 1.4, 12.1, 0.5, "Problem statement", size=22, color=NAVY, bold=True, font=HEAD)
tb(s, 0.6, 1.95, 12.1, 2.0, ST.PROBLEM, size=18)
tb(s, 0.6, 4.1, 12.1, 0.5, "Research question", size=22, color=NAVY, bold=True, font=HEAD)
tb(s, 0.6, 4.65, 12.1, 2.2, ST.QUESTION, size=18, color=NAVY)

s = new("Project objectives", "The six objectives of the project, as in the report. Build the simulator, replace the first energy model by a buoyancy-pump model, implement four families of controllers, compare them on paired held-out maps with a pre-registered protocol, apply published ideas, and diagnose the glide.", sec=S1, core=True)
bullets(s, 0.6, 1.4, 12.1, 5.5, [f"{i}. {t}" for i, t in enumerate(ST.OBJECTIVES, 1)], size=16, gap=7)

s = new("Scope and evaluation questions", "In scope, out of scope and the six evaluation questions, as in the report.", sec=S1)
tb(s, 0.6, 1.3, 6.0, 0.4, "In scope", size=18, color=NAVY, bold=True, font=HEAD)
bullets(s, 0.6, 1.75, 6.0, 1.9, ST.IN_SCOPE, size=15, gap=3, lock=True)
tb(s, 0.6, 3.75, 6.0, 0.4, "Out of scope", size=18, color=NAVY, bold=True, font=HEAD)
bullets(s, 0.6, 4.2, 6.0, 2.7, ST.OUT_SCOPE, size=15, gap=3, lock=True)
tb(s, 6.9, 1.3, 6.0, 0.4, "Evaluation questions", size=18, color=NAVY, bold=True, font=HEAD)
bullets(s, 6.9, 1.75, 6.0, 5.1, [f"{i}. {t}" for i, t in enumerate(ST.EVAL_QUESTIONS, 1)], size=15, gap=6, lock=True)

# ---- problem in numbers
s = new("The problem in numbers", "Why the route matters: currents as fast as the glider, and a straight heading fails on many maps.", sec=S1,
        files="Figure: deliverables/assets/fig_fields.png, made by deliverables/diagrams/make_diagrams.py.")
bullets(s, 0.6, 1.4, 7.3, 5.4, [
    "A glider moves at about 0.25 to 0.3 m/s with no propeller; a 20 to 35 km trip takes more than a day",
    ("Currents (eddies, jets) reach 0.5 m/s in my maps, as fast as the glider", [f"A straight heading fails on {fail_st} of my final test maps (success {N['E_ST_S']})"]),
    "A faster glide costs more energy per kilometre, so time and energy pull in opposite directions",
    "Zermelo problem: fastest route through a flow, here with energy as a second objective",
    "Simulation on synthetic currents; nothing is validated on a real glider"], size=16)
pic(s, ASSETS / "fig_fields.png", 8.1, 2.6, w=4.8)
tb(s, 8.1, 4.5, 4.8, 1.0, "Eddies, a meandering jet, and the double gyre used only for testing. Dot = start, star = goal.", size=14, color=GREY)

# ---- literature overview
s = new("Literature review: papers and how I read them", "I read four papers in full and used abstracts only for the others. This is stated in the report.", sec=S1,
        files="Report Section 1.2 (tables); literature/papers_table.md; docs/WHAT_EACH_PAPER_DID.md.")
rows = [["Paper", "What it did, in plain words", "Read"],
        ["Leonard & Graver 2001", "speed of a glider from its glide angle (lift and drag polar)", "full text"],
        ["Gunnarson et al. 2021", "RL swimmer in a wake; sensing local flow: 39.4% blind to 99.9%", "full text"],
        ["Mecanna et al. 2025", "PPO matches a local heuristic only with careful tuning", "full text"],
        ["Braghin et al. 2026", "RL in a double gyre; velocity history helps (about 49% to 71%)", "full text"],
        ["Yang et al. 2022", "net buoyancy, pitch and cycle energy of a glider", "parts used"],
        ["Johannink et al. 2019", "residual RL: a rule plus a learned correction", "implemented"],
        ["Hayes 2022, Zhang 2025", "multi-objective RL; PPO with look-ahead", "not applied"]]
table(s, rows, 0.6, 1.4, [3.2, 7.2, 1.7], size=15, rowh=0.55, left_cols=3)
bullets(s, 0.6, 5.95, 12.1, 1.0, ["All other papers in my list were read through abstracts or record pages only; the report says which"], size=15)

# ---- per paper slides
s = new("Paper 1: Leonard & Graver 2001 (glide physics)", "How I used the glide physics.", sec=S1,
        files="Code: src/glider_rl/energy.py, configs/buoyancy.yaml. Checks: results/buoyancy_sanity.csv.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "What the paper did: derives the steady glide of an underwater glider from a force balance with a lift and drag polar, and its feasibility condition",
    "What I took: the polar shape (drag coefficients 18, 109, 306 in the paper's units) and the speed-versus-glide-angle relation",
    "How I implemented it: solve K_D a^2 - K_L tan(g) a + K_D0 = 0 for the angle of attack a, B = C_R V^2, V = sqrt(B / C_R); one drag scale k = 0.83 calibrated so that the horizontal speed is 0.26 m/s at 20.7 degrees",
    "Result: the paper's Table II is reproduced within 1.6%; glide angles 18.9 to 27.2 degrees give 0.243 to 0.297 m/s",
    "What did not work or was not done: the coefficients belong to an 11 kg lab vehicle, so I use only the shape; turning cost is 0; no real-glider validation"], size=16, gap=7)

s = new("Paper 2: Gunnarson et al. 2021 (what to observe)", "The observation study and the reward form.", sec=S1,
        files="Code: src/glider_rl/env.py (obs_variant, dense_scale). Results: results/e_summary.csv, e_paired.csv.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "What the paper did: trained RL swimmers to cross a vortex wake; knowing only the target position gave 39.4% success, local velocity 99.9%; RL stayed 15 to 23% slower than a planner that knows the flow",
    "What I took: the observation study design (flow-blind, plus local current, full), the reward form (minus time + progress shaping + goal bonus), and the shaping scale x10",
    f"How I implemented it: three observation variants, 3 seeds each, 2M steps, fresh maps 500000-500199; results {N['E_A']}, {N['E_B']}, {N['E_C']}",
    "Result: same direction, a much smaller effect; local current raises success but also energy use, so the objective gain is not significant",
    "What did not work or was not done: shaping x10 had no effect on the glide; vorticity variants were not run"], size=16, gap=7)

s = new("Paper 3: Mecanna et al. 2025 (making PPO work)", "The PPO recipe and the local baseline.", sec=S1,
        files="Code: src/glider_rl/train.py, experiments.py (E_TUNE). Results: results/e_val_configs.csv.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "What the paper did: showed PPO matches a smart local heuristic only after careful tuning; compared with a strong baseline using the same information",
    "What I took: observation normalisation, learning-rate decay to 0, target KL 0.02, best checkpoint on validation maps, several seeds, and the local compensated rule as the fair baseline",
    "How I implemented it: PPO 128x128, 2M steps; six tuning variants (clip 0.1, entropy 0.005, initial std 0.37, small separate networks, shaping x10, glide gain x3) chosen on validation maps only",
    f"Result: tuned plain RL (PPO) reaches {N['E_BEST']}; no variant moved the glide (mean glide {N['E_GL_MIN']} to {N['E_GL_MAX']} degrees)",
    "What did not work or was not done: separate actor and critic learning rates were not tried; I used 5 seeds at the main weight and 3 elsewhere, fewer than the paper's 10"], size=16, gap=7)

s = new("Paper 4: Johannink et al. 2019 (residual RL)", "The hybrid follow-up.", sec=S1,
        files="Code: src/glider_rl/env.py (action_mode residual). Results: results/i_summary.csv, i_criteria.csv; rerun results/i2_*.csv.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "What the paper did: keep a hand-written controller and let RL learn only a small correction added to its action",
    "What I took: the idea, applied to the current-compensated rule: residual RL (hybrid)",
    "How I implemented it: action = rule action + learned correction (heading up to 15 degrees, glide up to 4 degrees); the untrained agent is the rule; discount 0.999 with discount-consistent shaping; weights 0, 1, 4",
    f"Result (11 runs, 2M steps): J ratio {Nn['R2_J']} against the rule, far below the planner; the glide's weight dependence is the rule's; the earlier one-seed result was preliminary",
    "What was not done: a residual on the planner, a per-step glide reward, plain RL retrained with the consistency fix"], size=16, gap=7)

s = new("Papers I looked at but did not apply", "What I did not apply and why.", sec=S1, files="docs/WHAT_EACH_PAPER_DID.md; results/e_glide_criterion.csv.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "Yang et al. 2022 (parts read, supporting): cycle-energy structure, pitch limits 6 to 20 degrees (glide 18.9 to 27.2), a calibration curve for the non-hotel energy",
    "Braghin et al. 2026 (read in full): same observation ordering in a double gyre (about 49% naive to 71% velocity history); context for my held-out double gyre",
    f"Hayes et al. 2022 (multi-objective RL): NOT applied. Gate: the glide must change by 3 degrees between weights 0 and 4; it changed {N['E_D_SPLIT']} and {N['E_D_DISC']} degrees",
    "Zhang et al. 2025 (PPO with a look-ahead state): I found the paper and its public code; I did not read the full text and did not implement it",
    "Other papers: abstracts or record pages only; several relevant papers are paywalled"], size=16, gap=7)

s = new("What I did differently, and what is not new", "Only claims the literature files support.", sec=S1, files="literature/novelty_check.md; literature/papers_table.md.")
tb(s, 0.6, 1.3, 6.0, 0.4, "What is different in my work", size=18, color=NAVY, bold=True, font=HEAD)
DIFF = ["Glider-scale parameters and a physics-informed buoyancy-pump energy model with a glide-angle action, not a fixed-speed swimmer",
        "An energy-aware planner that has the same glide options and the same coarse map as the learner",
        "A fair local-information baseline (the compensated rule)",
        "Pre-registered evaluation on fresh map splits used once, paired maps, bootstrap intervals, several seeds",
        "Honest negative results, and a diagnosis of why the glide was not learned"]
NOTNEW = ["RL for glider planning already exists (for example Jing 2025, Zhou 2026); so does energy-aware glider planning",
          "RL for the Zermelo problem and PPO in a double gyre already exist",
          "I did not read all of these papers in full; some may overlap more than their abstracts suggest",
          "The new part is the combination and the evaluation rigour, not a new algorithm; the energy model is partly assumed"]
SZ = min(fit_size(DIFF, 6.0, 5.1), fit_size(NOTNEW, 5.9, 5.1))
bullets(s, 0.6, 1.75, 6.0, 5.2, DIFF, size=SZ, lock=True)
tb(s, 6.9, 1.3, 6.0, 0.4, "What is not new", size=18, color=NAVY, bold=True, font=HEAD)
bullets(s, 6.9, 1.75, 5.9, 5.2, NOTNEW, size=SZ, lock=True)

# ---- theory
s = new("Theoretical background: Zermelo problem and the return", "Zermelo, the Markov decision process, and policy gradients.", sec=S1, files="Report Section 1.3.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    ("Zermelo's problem: ground velocity = own velocity + current:  dx/dt = V (cos h, sin h) + c(x, t)", ["V: speed through the water; h: heading; c: current; find h(t) that reaches the goal fastest"]),
    ("Markov decision process: at each 10-minute step observe o, choose action a, get reward r; maximise the return  E[ sum gamma^n r_n ]", ["gamma: discount factor; with my reward the undiscounted return is minus the weighted time-and-energy cost J"]),
    ("Policy gradient:  grad E[R] = E[ grad log pi(a | o) A ]", ["pi: Gaussian policy whose mean is a neural network; A: advantage (how much better than average the action was)"]),
    "PPO limits each update by clipping the probability ratio; its success depends on normalisation, learning-rate schedule and a KL limit",
    "Classical planning: Dijkstra's algorithm finds the cheapest path when the edge costs (time, energy) are known from the current field",
    "Statistics: methods are compared on the same maps (paired) with bootstrap intervals over maps"], size=15, gap=6)

# ================= Section 2
s = new("Block diagram of the whole system", "How the parts fit together: map generator, simulator, environment, controllers, evaluation, results.", sec=S2,
        files="Diagram source: deliverables/diagrams/make_diagrams.py (system_overview); the slide uses native shapes.")
def nb(x, y, w, h, t, fill=LIGHT): return nbox(s, x, y, w, h, t, fill, 14)
nb(0.6, 1.5, 2.9, 1.1, "Map generator\nseed gives currents, start, goal", PEACH); nb(4.0, 1.5, 2.9, 1.1, "Simulator\nRK2 motion, buoyancy energy")
nb(4.0, 3.1, 2.9, 1.1, "Environment\nobservation, action, reward"); nb(0.6, 3.1, 2.9, 1.1, "Controllers\nstraight, rule, planner, plain RL, residual RL", MINT)
nb(0.6, 4.7, 2.9, 1.1, "Evaluation\npaired maps, fresh splits, bootstrap"); nb(4.0, 4.7, 2.9, 1.1, "Results\ntables, figures, report, slides")
narrow(s, 3.5, 2.05, 4.0, 2.05); narrow(s, 5.45, 2.6, 5.45, 3.1); narrow(s, 4.0, 3.65, 3.5, 3.65); narrow(s, 2.05, 4.2, 2.05, 4.7); narrow(s, 3.5, 5.25, 4.0, 5.25)
bullets(s, 7.3, 1.4, 5.6, 5.5, ["Section 2 models the map generator, the simulator and the environment", "Section 3 describes the five controllers; only the two RL kinds learn",
        "Section 4 describes the evaluation: validation maps for design choices, fresh maps evaluated once", "Section 5 reports the results and the diagnosis",
        "Everything is regenerated from saved result files by one command"], size=15, gap=6)

s = new("Currents: stream function and the divergence-free check", "Currents from a stream function.", sec=S2, files="Code: src/glider_rl/fields.py. Check: deliverables/assets/div_check.txt.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    ("Domain: 50 km square; start and goal 20 to 35 km apart; success within 1 km of the goal; failure at the walls or after 400 steps", []),
    ("Stream function psi(x, y, t):  u = d psi/dy,  v = - d psi/dx", ["u, v: eastward and northward current components"]),
    ("Divergence-free:  du/dx + dv/dy = psi_yx - psi_xy = 0, so water is neither created nor destroyed", [f"Checked numerically on 400 random points per field: largest divergence {N['DIV_EDDY']}, {N['DIV_JET']}, {N['DIV_GYRE']} per second (round-off)"]),
    "Analytic stream functions are evaluated exactly everywhere, including outside the domain (needed for the observation patch near walls)",
    "A sum of stream functions is a stream function, so eddies plus drift stay divergence-free",
    "Every map is fixed by an integer seed: 70% eddy maps and 30% jet maps for training, validation and test"], size=16, gap=6)

s = new("Current families: eddies, jet, double gyre", "The three field families and their parameters.", sec=S2, files="Code: src/glider_rl/fields.py (GaussianEddies, MeanderingJet, DoubleGyre).")
bullets(s, 0.6, 1.4, 7.4, 5.5, [
    ("Eddies: psi = sum s A exp(-r^2 / 2R^2), A = p R sqrt(e)", ["swirl speed peaks at r = R with value p (0.1 to 0.5 m/s); radius R 5 to 12 km; 3 to 6 eddies; s = +-1 sets the spin", "plus a weak uniform drift up to 0.05 m/s"]),
    ("Jet: psi = U W tanh((eta - eta_c(xi)) / W),  eta_c = eta_0 + a sin(k xi + phi)", ["core speed U 0.2 to 0.5 m/s, width W 3 to 6 km, meander amplitude up to 6 km"]),
    ("Double gyre (held out, time-varying, period 2 days): psi = +-A sin(pi f(X, t)) sin(pi Y)", ["f = e sin(w t) X^2 + (1 - 2 e sin(w t)) X; peak speed 0.2 to 0.4 m/s; never seen in training"])], size=15, gap=6)
pic(s, ASSETS / "fig_fields.png", 8.1, 2.3, w=4.8)
tb(s, 8.1, 4.2, 4.8, 1.2, "Left to right: eddies, jet, double gyre (colour = speed, lines = streamlines).", size=14, color=GREY)

s = new("Glider kinematics and RK2 integration", "Motion and the crab heading.", sec=S2, files="Code: src/glider_rl/dynamics.py, planner.py (crab_heading).")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    ("Motion:  dx/dt = V cos h + u(x, y, t),  dy/dt = V sin h + v(x, y, t)", ["V: speed through the water (v_h in the buoyancy model); h: heading"]),
    "Each 10-minute step: heading change up to 30 degrees, then the position is advanced with two sub-steps of 300 s",
    ("Midpoint (RK2) rule:  p_next = p + tau g(p + tau/2 g(p, t), t + tau/2),  tau = 300 s", ["local error O(tau^3), global O(tau^2); a unit test shows the error below 10% of Euler's in a strong eddy"]),
    ("Crab heading: to move over the ground along direction d with speed s need V h = s d - c", ["s = c.d + sqrt(V^2 - (c x d)^2), valid when |c x d| <= V and s > 0; used by the rule and the planner"]),
    "Initial heading points at the goal for every method"], size=16, gap=6)

s = new("Energy model 1 (legacy) and why I replaced it", "My first model and its flaw.", sec=S2, files="Code: src/glider_rl/dynamics.py (step_energy); docs/ASSUMPTIONS.md.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    ("Legacy model: speed 0.3 m/s constant; energy per step  e = (P_h + P_turn |dh| / pi) dt", ["P_h = 0.5 W hotel power; P_turn = 5 W extra power for a 180-degree turn; dt = 600 s; both are assumptions with no source"]),
    "Energy was almost hotel power times time, so it tracked time: any energy weight only discouraged turning",
    "Pareto sweep with this model: the planner used 44.4 to 44.5 kJ at every weight, so there was no real time-energy trade-off",
    "It was replaced because a trade-off study needs a model where flying differently costs energy differently",
    "It remains in the code as energy_model: legacy (the default), pinned by a parity test, so my first results stay reproducible"], size=16, gap=7)

s = new("Energy model 2: steady glide and the glide polar", "The Leonard and Graver force balance, the polar, the calibration.", sec=S2, files="Code: src/glider_rl/energy.py.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    ("Forces: drag D = (K_D0 + K_D a^2) V^2, lift L = K_L a V^2; steady glide at angle g needs D = L tan g", ["a: angle of attack; K_D0, K_D, K_L: drag and lift coefficients (18, 109, 306 N s^2/m^2, ROGUE)"]),
    ("Quadratic:  K_D a^2 - K_L tan g a + K_D0 = 0;  smaller root a; feasible only if tan g >= 2 sqrt(K_D K_D0) / K_L", [f"minimum glide angle {N['GMIN']} degrees with these coefficients"]),
    ("Net buoyancy B = C_R(g) V^2,  C_R = sqrt((K_D0 + K_D a^2)^2 + (K_L a)^2),  V(g) = sqrt(B / C_R)", []),
    "Speeds: v_h = V cos g (horizontal), w = V sin g (vertical)",
    "Calibration: drag scale k = 0.83 gives v_h = 0.26 m/s at the reference glide 20.7 degrees (1000 m and back over 5.3 km, abstract of Rudnick & Cole)",
    "Allowed glide angles 18.9 to 27.2 degrees from the pitch limits of Yang et al.; v_h is %s to %s m/s" % (N['VH_LO'], N['VH_HI'])], size=15, gap=5)

s = new("Energy model 3: cycle energy and the time-energy trade-off", "A steeper glide is faster over the ground but costs more energy per kilometre. That creates the trade-off that my first model lacked.", sec=S2, core=True,
        files="Code: src/glider_rl/energy.py; figure deliverables/assets/fig_glide_polar.png; results/buoyancy_sensitivity.csv.")
bullets(s, 0.6, 1.4, 7.0, 5.5, [
    ("Cycle energy:  E = P_h t + E_fix + 2 B d / eta", ["P_h = 0.5 W hotel power; E_fix fixed part; 2Bd/eta pump work against the pressure at depth d = 1000 m; non-hotel energy E_0 = 29.4 kJ"]),
    ("Energy per metre:  E/R = P_h / v_h + (E_0 / 2d) tan g", ["first term falls as speed rises; second rises as the glide steepens"]),
    f"Over 18.9 to 27.2 degrees: speed {N['VH_LO']} to {N['VH_HI']} m/s, energy {N['KJKM_LO']} to {N['KJKM_HI']} kJ/km",
    "Steeper glide: about 22% faster but about 30% more kJ/km; the trade-off weakens with hotel load and vanishes at 3.5 W",
    "Cycle-averaged: each step uses the average speed and power of a whole dive cycle (a simplification)"], size=14, gap=5)
pic(s, ASSETS / "fig_glide_polar.png", 7.8, 1.7, w=5.1)
tb(s, 7.8, 3.9, 5.1, 1.5, "Left: horizontal speed versus glide angle. Right: energy per kilometre. The dot is the nominal glide (20.7 degrees).", size=14, color=GREY)

s = new("Energy model: parameters and sanity checks", "Which parameters are sourced and which are assumed, and how the model agrees with two papers.", sec=S2, files="docs/ASSUMPTIONS.md; results/buoyancy_sanity.csv, buoyancy_sensitivity.csv; report Table 3.")
bullets(s, 0.6, 1.4, 6.4, 5.5, [
    ("Sourced: glide polar shape (Leonard & Graver), pitch limits (Yang), hotel load range 0.5 to 3.5 W (Yang), reference dive (Rudnick & Cole abstract)", []),
    "Derived: E_0 = 29.4 kJ per cycle from a calibration curve read off a figure in Yang et al. (reading error about 0.005 m/J)",
    "Assumed: pump share 0.7, net buoyancy 4 N, turning cost 0, surface time inside E_fix, depth-averaged currents",
    "Checks: Leonard & Graver Table II within 1.6%; reference cycle 5.66 h vs 5.6 h; Petrel-L cycle within about 4 to 9%",
    "Energy per km is 10.7% below the calibration figure at the nominal glide (that figure was fitted, so not independent)"], size=17, gap=7, lock=True)
bullets(s, 7.2, 1.4, 5.7, 5.5, ["Sensitivity: the steep-versus-shallow trade-off survives changes of the polar, calibration speed, depth and pump share", "It shrinks with hotel load (about +20% at 1 W, +8% at 2 W) and vanishes at 3.5 W",
        "So the hotel load of 0.5 W is an assumption that matters", "This is a check against numbers in two papers, not a validation against a real glider"], size=17, gap=8, lock=True)

s = new("Environment: observation and action", "What the controller sees and what it chooses.", sec=S2, files="Code: src/glider_rl/env.py (docstring). Report Table of the observation vector.")
rows = [["Entries", "Content", "Size"], ["0-1", "distance to goal / domain size and / initial distance", "2"], ["2-3", "sin and cos of heading relative to the goal direction", "2"], ["4-5", "local current (along, across goal direction) / V", "2"],
        ["6-55", "5x5 patch of currents, 2 km spacing, goal-aligned", "50"], ["56-57", "elapsed time, energy used (normalised)", "2"], ["58-61", "position / domain size; sin, cos of goal bearing", "4"],
        ["62", "last glide setting (buoyancy model)", "1"], ["63-304", "11x11 coarse current map (u, v), 5 km spacing", "242"]]
table(s, rows, 0.6, 1.4, [1.4, 5.6, 0.9], size=14, rowh=0.5, left_cols=2)
bullets(s, 8.7, 1.4, 4.2, 5.5, ["62 entries for the first model, 305 for the buoyancy model", "Goal-aligned frame: world frame learned ~5% success, goal frame ~75%", "Action: heading change (30 degrees x a1) and glide angle from a2 in [18.9, 27.2] degrees",
        "Plain RL (PPO) outputs both; residual RL (hybrid) outputs corrections"], size=14, gap=6)

s = new("Environment: reward, shaping and termination", "The reward terms and the objective J.", sec=S2, files="Code: src/glider_rl/env.py. Report Section 2.6.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    ("Reward per step:  r = - w_t dt / T_s - w_e e / E_s + k_p (d_prev - d_now) / d_0 + bonus or penalties", ["T_s = d_0 / V: still-water straight-line time; E_s: energy of that trip at the nominal glide; d: distance to the goal; k_p = 5; w_t = w_e = 1 in the main case"]),
    "Goal bonus 5 when a step ends within 1 km of the goal; penalty 5 for leaving the domain; penalty 5 at the 400-step limit",
    ("Progress shaping telescopes: sum k_p (d_prev - d_now) / d_0 = k_p (d_0 - d_N) / d_0, so it hints without changing what is best", ["discount-consistent variant for the residual study: k_p (d_prev - gamma d_now) / d_0 with gamma = 0.999"]),
    "Objective J = w_t T / T_s + w_e E / E_s: the cost terms with the sign changed; lower is better; all methods are ranked on J",
    "Energy-weight sweep: w_e / w_t in 0, 0.25, 1, 4, 16 (with w_t + w_e = 2)"], size=15, gap=6)

# ================= Section 3
s = new("Control loop block diagram", "The control loop shared by all five controllers.", sec=S3, files="Diagram source: deliverables/diagrams/make_diagrams.py (control_loop).")
nbox(s, 0.6, 1.5, 3.3, 1.2, "Controller\nstraight, rule, planner,\nplain RL, residual RL", MINT, 14); nbox(s, 4.4, 1.5, 3.3, 1.2, "Glider motion\nheading, glide angle,\nRK2, hidden current", LIGHT, 14)
nbox(s, 0.6, 3.2, 3.3, 1.2, "Observation\ngoal frame, current,\npatch, coarse map", LIGHT, 14); nbox(s, 4.4, 3.2, 3.3, 1.2, "State\nposition, time,\nenergy used", LIGHT, 14)
nbox(s, 0.6, 4.9, 3.3, 1.2, "Reward (RL only)\n-time -energy\n+ progress + goal bonus", LIGHT, 14)
narrow(s, 3.9, 2.1, 4.4, 2.1); narrow(s, 6.05, 2.7, 6.05, 3.2); narrow(s, 4.4, 3.8, 3.9, 3.8); narrow(s, 2.25, 3.2, 2.25, 2.7); narrow(s, 5.0, 4.4, 3.6, 4.9, ORANGE)
bullets(s, 8.0, 1.4, 4.9, 5.5, ["Every controller is a feedback law: observation in, action (heading change, glide angle) out", "Straight line: goal direction only; rule: adds the local current; planner: a map of the whole area",
        "Plain RL (PPO) learns the mapping; residual RL (hybrid) adds a correction to the rule", "Only the RL controllers learn from the reward"], size=14, gap=6)

s = new("Controllers 1 and 2: straight line and compensated rule", "The two local baselines.", sec=S3, files="Code: src/glider_rl/baselines.py.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "Straight line: nose at the goal at every step, nominal glide 20.7 degrees; no flow information; the paired reference for energy ratios",
    ("Compensated rule: for each of 5 glide levels g_j compute the crab ground speed s_j = c.d + sqrt(v_j^2 - (c x d)^2)", ["v_j, P_j: horizontal speed and power at g_j; c: local current; d: unit direction to the goal"]),
    ("Local cost per metre of progress:  kappa_j = (w_t + w_e P_j / P_nom) / s_j;  fly the glide with the smallest kappa and its crab heading", ["subject to the 30-degree turn limit; if every glide is blocked by the cross-current, fight it at the steepest glide"]),
    "It uses the same local current that the RL agents observe, and no map: a fair local-information baseline in the spirit of Mecanna's 'surfing' policy"], size=16, gap=7)

s = new("Controller 3: the Dijkstra planner with glide choice", "The classical planner.", sec=S3, files="Code: src/glider_rl/planner.py.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "Graph: 1 km cells, 16 moves per node, node state = (cell, arrival direction); Dijkstra from the start to the cell nearest the goal",
    ("Edge cost for glide level g:  C_g = (w_t + w_e P(g) / P_nom) T_g,  T_g = length / s_g;  cost = min over g of C_g", ["s_g: crab ground speed with the edge-midpoint current; 5 evenly spaced glide levels; per-edge minimum is exact because edges are independent"]),
    "Path follower: aims at the point 2 km ahead, flies each segment at its chosen glide, steers with the local crab heading",
    "w_e = 0 gives the time-optimal planner; turning cost is 0 in the buoyancy model",
    "Fairness: the planner builds edge currents from the same 11x11 coarse map that plain RL (PPO) observes; the planner on the true 1 km field is a labelled privileged extra"], size=16, gap=6)

s = new("PPO: objective, advantage, KL limit", "The PPO objective with clipping, GAE and the KL limit.", sec=S3, files="Code: src/glider_rl/train.py. Report Section 3.4.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    ("Clipped objective:  L = E[ min( r_t A_t, clip(r_t, 1 - e, 1 + e) A_t ) ],  r_t = pi_new(a | o) / pi_old(a | o)", ["clip range e = 0.2 (0.1 in one tuning variant); A_t: advantage"]),
    ("Advantage (GAE):  A_t = sum_l (gamma lambda)^l delta_(t+l),  delta_t = r_t + gamma V(o_(t+1)) - V(o_t)", ["gamma = 0.99, lambda = 0.95; V: a second network (128x128) trained by squared error; entropy bonus 0"]),
    "Each update: 8 environments x 256 steps = 2048 samples, minibatches of 256, up to 10 epochs; learning rate 3e-4 decaying linearly to 0",
    "Target KL 0.02: stop an update early when the policy changes too much (stable-baselines3 stops at 1.5 x the target)",
    "Observations normalised by a running mean and variance; every 200k steps evaluate on the 100 validation maps and keep the best checkpoint"], size=15, gap=6)

s = new("Two kinds of RL in this work", "I use two kinds of RL and name them everywhere. Plain RL, trained with PPO: the network outputs the heading change and the glide angle itself and learns everything from scratch. It has a glide action and is trained on it, but it ignores it; its glide stays near 23 degrees. Residual RL, a hybrid: the compensated rule proposes the action and a small learned correction is added.", sec=S3, core=True,
        files="Report Section 3.5 and its comparison table. Models: results/models/e_best_tune_std_s*.zip (plain), results/models/i_res_r*_s0.zip (residual).")
rows = [["", "Plain RL (PPO)", "Residual RL (hybrid)"],
        ["Network outputs", "heading change and glide angle itself", "a small correction added to the compensated rule"],
        ["Starts from", "random policy; glide at the 23-degree midpoint", "the rule itself (correction starts at zero)"],
        ["Seeds and steps", "5 seeds, 2M steps (main weight)", "preliminary 1 seed, 1M steps; rerun 11 runs, 2M"],
        ["Glide", "has a glide action, trained on it, ignores it", "rule's glide plus a bounded correction (+-4 degrees)"],
        ["Strength", "learns from scratch; beats the rule on success", "starts sensible; small gain over the rule on cost"],
        ["Weakness", "ignores the glide; far below the planner", "limited by the rule; far below the planner"]]
table(s, rows, 0.6, 1.4, [2.1, 4.9, 5.1], size=15, rowh=0.58, left_cols=3)
bullets(s, 0.6, 5.6, 12.1, 1.4, ["Plain RL (PPO) has a glide action and is trained on it, but it ignores it: its mean glide stays near 23 degrees at every energy weight",
        "Residual RL (hybrid) is not RL from scratch: the weight dependence of its glide comes from the rule", "Both are compared with the same baselines on the same held-out maps"], size=15, gap=3)

s = new("Residual RL: how the correction is composed", "The residual composition.", sec=S3, files="Code: src/glider_rl/env.py (_residual_action). Config: results/models/i_res_r1_s0_config.yaml.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    ("The environment first computes the rule's action (heading change dh_rule, glide g_rule), then adds the scaled network output a = (a1, a2) in [-1, 1]^2:", []),
    ("dh = clip( dh_rule + 15 deg x a1,  +-30 deg )", ["heading correction up to 15 degrees, then the usual 30-degree turn limit"]),
    ("g = clip( g_rule + 4 deg x a2,  [18.9, 27.2] deg )", ["glide correction up to 4 degrees, then the allowed glide range"]),
    "The policy mean is initialised to zero, so the untrained agent is the rule; learning can only add a bounded correction",
    "Reward, observation and energy model are unchanged; combined with discount 0.999 and discount-consistent shaping; weights 0, 1 and 4"], size=16, gap=7)

s = new("Training recipe, observation variants and tuning variants", "How I trained and what I varied.", sec=S3, files="Code: src/glider_rl/train.py, experiments.py; configs/default.yaml; results/e_val_configs.csv.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "PPO 128x128 network; 8 environments; 2 million steps per run; 5 seeds at the main weight, 3 at each other weight",
    "From Mecanna: observation normalisation, learning rate decaying to 0, target KL 0.02, best checkpoint on validation maps; clip 0.1 and small separate networks tested, not adopted",
    "From Gunnarson: reward with progress shaping; observation variants (a) goal only, (b) + local current, (c) full (patch, position, 11x11 map)",
    "Six tuning variants chosen on validation maps only: clip 0.1, entropy 0.005, initial noise 0.37, small networks, shaping x10, glide-action gain x3",
    "A 6M-step run with my first model was worse than 2M (training became unstable), which led to learning-rate decay and the KL limit"], size=15, gap=6)

# ================= Section 4
s = new("Evaluation protocol: fresh maps, paired, pre-registered", "Every design decision used validation maps only. Each fresh test split was evaluated once. All methods run the same maps, and time and energy are compared only on maps every method solves. Uncertainty comes from a bootstrap over maps. The decision rules were written before I looked at the fresh results.", sec=S4, core=True,
        files="docs/EVAL_PROTOCOL.md has the protocol and every pre-registration. Report Section 4.2.")
spl = [("Train", "map seeds 0-9999", MINT), ("Validation", "seeds 10000-10099", PEACH), ("Fresh test 1", "400000-400199 (buoyancy study)", LIGHT),
       ("Fresh test 2", "500000-500199 (observation study)", LIGHT), ("Fresh test 3", "700000-700199 (first residual run)", LIGHT),
       ("Fresh test 4", "800000-800199 (repeated residual runs)", LIGHT), ("Held-out field", "double gyre, never trained on", RGBColor(0xF3, 0xE8, 0xF6))]
for i_, (t_, d_, c_) in enumerate(spl):
    nbox(s, 0.6 + (i_ % 2) * 3.45, 1.4 + (i_ // 2) * 1.4, 3.3, 1.2, f"{t_}\n{d_}", c_, 14)
nbox(s, 4.05, 5.6, 3.3, 1.2, "Each fresh split is\nevaluated once", WHITE, 14, True)
bullets(s, 7.6, 1.4, 5.3, 5.5, ["Design choices and checkpoint selection use validation maps only", "Paired maps: all methods run the same 200 maps; time and energy are compared on maps all methods solve",
        "Success: 95% bootstrap interval over maps; RL also as mean and spread over training seeds", "Pre-registered rules decide who beats whom", "Test maps are never used for training or tuning"], size=15, gap=6)

s = new("Statistics: bootstrap, pairing and the decision rule", "The statistical methods.", sec=S4, files="Code: src/glider_rl/evaluate.py, utils.py (bootstrap_ci). Report Section 4.3.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "Success rate = share of the 200 maps where the glider reaches the goal; for RL first per training seed, then mean and standard deviation over seeds",
    ("Percentile bootstrap over maps: resample the 200 maps with replacement 2000 times, compute the statistic, take the 2.5th and 97.5th percentiles as the 95% interval", ["maps, not episodes, are resampled because all methods share the same maps"]),
    ("Paired comparison: per-map success difference, and per-map ratios of time, energy and J on the maps that both methods solve", ["a failed episode has no time; absolute tables use only maps every compared method solves"]),
    "Objective J = w_t T / T_s + w_e E / E_s; 'A beats B' needs the success-difference interval not below 0 and the J-ratio interval entirely below 1",
    "Trade-off test: two weights with time ratio interval below 1 and energy ratio interval above 1",
    "Intervals describe variation between maps; with one training seed (residual studies) training variation is not captured"], size=15, gap=6)

s = new("Every experiment and its configuration", "The nine studies.", sec=S4, files="Report Section 4.4 (full table); docs/EVAL_PROTOCOL.md.")
rows = [["Study", "Variants", "Seeds, steps", "Maps"],
        ["1 First model: baselines", "straight, planner, plain RL (PPO)", "5 seeds, 2M", "test 100000-100199"],
        ["2 First model: Pareto, ablations", "weights, ablations, noise", "3 seeds, 2M", "test 100000-100199"],
        ["3 First model: extra", "6M steps; stable variant", "5 seeds", "confirm 200000-200199"],
        ["4 Buoyancy study", "all controllers, weights 0-16", "17 runs, 2M", "fresh 400000-400199"],
        ["5 Observation study", "(a) goal, (b) + current, (c) full", "3 seeds, 2M", "fresh 500000-500199"],
        ["6 Tuning study", "6 PPO variants; diagnostics", "3 seeds, 2M; best 5", "validation; fresh 500000-500199"],
        ["7 Glide analysis", "action path, noise, discount", "1 seed, 1M", "validation only"],
        ["8 Residual RL, preliminary", "weights 0, 1, 4; ablation", "1 seed, 1M", "fresh 700000-700199"],
        ["9 Residual RL, rerun", "weights 0, 1, 4", "11 runs (5 seeds at weight 1), 2M", "fresh 800000-800199"]]
table(s, rows, 0.4, 1.4, [3.0, 3.8, 2.3, 3.4], size=14, rowh=0.52, left_cols=4)

# ================= Section 5
s = new("Results: the planner wins by about 20 points", f"On 200 fresh maps, evaluated once, the planner with the same information reaches {N['E_PL_S']}; plain RL {N['E_BEST']} with 5 seeds; straight {N['E_ST_S']}; compensated {N['E_CO_S']}. On the weighted objective plain RL is level with straight and compensated and clearly worse than the planner. This is a negative result.", sec=S5, core=True,
        files="results/e_summary.csv, e_paired.csv. Fresh maps 500000-500199.")
rows = [["Method", "Success [95% CI]", "Time [h]", "Energy [kJ]", "Energy / straight"]]
for m, lab in (("straight", "Straight line"), ("compensated", "Current-compensated rule"), ("planner_energy", "Planner, energy-aware"), ("planner_time", "Planner, time only"), ("rl_best", "Plain RL (PPO), 5 seeds")):
    r_ = er(m)
    sd = f" ± {f(r_.success_std*100,1)}" if r_ is not None and r_.n_seeds > 1 else ""
    rows.append([lab, (pct_(r_.success_mean) + sd + " " + ci_(r_)) if r_ is not None else TBD, f(r_.time_h_mean, 1) if r_ is not None else TBD, f(r_.energy_kJ_mean, 1) if r_ is not None else TBD, f(r_.energy_ratio_mean, 2) if r_ is not None else TBD])
table(s, rows, 0.6, 1.35, [3.6, 3.4, 1.4, 1.8, 1.9], size=16, rowh=0.52, hl=5)
pj = e.pair("rl_best", "planner_energy"); ps_ = e.pair("rl_best", "straight"); pc_ = e.pair("rl_best", "compensated")
bullets(s, 0.6, 4.6, 12.1, 2.4, [
    "200 fresh maps (seeds 500000-500199), each method run once; plain RL averaged over 5 training seeds; time and energy on the 64 maps every method solves",
    f"The planner leads by {N['E_PL_DS']} points of success; plain RL needs {f(pj.time_s_ratio_mean,2)}x the time and {f(pj.energy_J_ratio_mean,2)}x the energy on maps both solve; objective ratio {N['E_PL_J']}" if pj is not None else TBD,
    f"Plain RL beats the straight line (+{f(ps_.success_diff*100,1)} points) and the rule (+{f(pc_.success_diff*100,1)} points) on success, but on the weighted objective it is level with both (J ratios {f(ps_.J_ratio_mean,3)} and {f(pc_.J_ratio_mean,3)}, intervals include 1)" if ps_ is not None and pc_ is not None else TBD,
    "With 200 maps each success rate is known to about plus or minus 6 points, so the 20-point planner lead is real and the other gaps are modest",
    "A negative result for plain RL; a simulation, not a real glider"], size=14, gap=4)

s = new("Observation study: flow information helps a little", "Observation study results.", sec=S5, files="results/e_summary.csv, e_paired.csv. 3 seeds each for (a), (b), (c); fresh maps 500000-500199.")
rows = [["Plain RL (PPO), observation", "Success [95% CI]", "Energy / straight"]]
for m, lab in (("obs_a_goal", "(a) flow-blind: goal only"), ("obs_b_goalcur", "(b) + local current"), ("obs_c_full", "(c) full: patch, map, position"), ("rl_best", "(c) + tuned, 5 seeds")):
    r_ = er(m); rows.append([lab, (pct_(r_.success_mean) + f" ± {f(r_.success_std*100,1)} " + ci_(r_)) if r_ is not None else TBD, f(r_.energy_ratio_mean, 2) if r_ is not None else TBD])
table(s, rows, 0.6, 1.4, [3.6, 3.3, 1.5], size=15, rowh=0.55)
bullets(s, 0.6, 4.4, 8.4, 2.6, [f"Same direction as Gunnarson (blind {N['E_A']}, local current {N['E_B']}, full {N['E_C']}), but a much smaller effect than their 39% to 99.9%",
        f"(b) vs (a): success +{N['E_BA']} points; the objective is slightly worse ({N['E_BA_J']}); it also uses more energy (energy/straight {N['E_B_ER']} vs {N['E_A_ER']})",
        f"(c) vs (b): success +{N['E_CB']} points; no significant gain on the objective", "Three seeds each; 200 fresh maps; (c) adds patch, position and map at once, so it is not a one-factor test"], size=14, gap=4)
bullets(s, 9.2, 1.4, 3.7, 5.2, ["Possible reasons (not tested): currents exceed the glider speed only in parts of my maps", "My steps last 10 minutes and walls end episodes", "Local current is the main signal; the patch and map add little here"], size=14, gap=5)

s = new("Time-energy trade-off: real for the planner, absent for plain RL", "Each line is a method swept over the weight on energy. The planner moves along a clear curve by gliding shallower; plain RL does not.", sec=S5,
        files="Figure: results/figures/b_pareto.png (from results/b_summary.csv, b_tradeoff.csv, b_glide.csv). First buoyancy split 400000-400199; plain RL 3 seeds per weight.")
pic(s, FIG / "b_pareto.png", 0.6, 1.35, h=5.4)
bullets(s, 7.6, 1.4, 5.3, 5.5, ["Each line sweeps the energy weight (0, 0.25, 1, 4, 16); lower left is better", f"Planner: a shallower glide when energy is weighted: {N['TR_SUMMARY'].split('; paired')[0]}",
        f"Plain RL (PPO): mean glide {N['GL_RL_MIN']} to {N['GL_RL_MAX']} degrees at every weight, so no trade-off", "Pre-registered trade-off test: passed by the planner and the compensated rule; no pair of plain RL weights passes",
        "82 common maps, 3 plain RL seeds per weight"], size=14, gap=5)

s = new("Plain RL (PPO) never used the glide control", "The planner changes its glide by about eight degrees with the energy weight; plain RL stays at the middle of the range, about 23 degrees. My six tuning configurations did not move it, and my glide-only diagnostics did not either. So I did not apply the multi-objective method of Hayes.", sec=S5, core=True,
        files="results/b_glide.csv, e_val_configs.csv, e_glide_criterion.csv.")
g = [["Method", "Mean glide [deg]"]]
for m, lab in (("planner_energy_r0", "Planner, weight ratio 0"), ("planner_energy_r4", "Planner, weight ratio 4"), ("rl_r0", "Plain RL (PPO), ratio 0"), ("rl_r4", "Plain RL (PPO), ratio 4"), ("rl_r16", "Plain RL (PPO), ratio 16")):
    gg = b.glide(m); g.append([lab, f(gg.glide_mean_deg, 1) if gg is not None else TBD])
table(s, g, 0.6, 1.4, [3.8, 1.9], size=14, rowh=0.5)
tb(s, 0.6, 4.55, 5.7, 0.9, "The middle of the glide range is 23.0 degrees, where an untrained policy starts.", size=14, color=ORANGE, bold=True)
bullets(s, 6.7, 1.4, 6.2, 5.5, ["Plain RL has a glide action and is trained on it, but its glide stays near 23 degrees at every energy weight",
        f"Six tuning variants: mean glide {N['E_GL_MIN']} to {N['E_GL_MAX']} degrees in every one", f"The best variant gained {N['E_STD_GAIN']} validation return, less than the seed spread ({N['E_REF_STD']})",
        f"Glide-only diagnostics: the glide changed only {N['E_D_SPLIT']} and {N['E_D_DISC']} degrees between weights 0 and 4; I needed 3", f"The glide-only agent was worse than the rule it copies (success {N['E_SPLIT_DS']} points)",
        "So the multi-objective method of Hayes et al. was not applied; it is a next step"], size=14, gap=5)

s = new("A closer look: why the glide is hard to learn", "After the tuning study I looked closer, on validation maps only.", sec=S5, files="docs/GLIDE_IDEAS.md; results/h_*.csv.")
if BR.gtext("docs/GLIDE_IDEAS.md") is not None:
    bullets(s, 0.6, 1.4, 12.1, 5.5, ["No bug in the action path: the glide action maps smoothly to speed and power, and the policy keeps exploring the glide",
        "Little to gain at the main weight: every glide between 18.9 and 23 degrees is within 0.9% of the best in still water; a perfect glide is worth about 1 to 3% of the objective",
        "The planner's lead is mostly route choice: the planner forced to fly 23 degrees even scores better (return 6.57, success 92%) than with a free glide (6.03, 88%)",
        "Noise: one reliable glide gradient needs roughly 189,000 to 356,000 steps at weight 1, while a PPO update uses 2,048",
        "Discount mismatch: PPO's discounted return (0.99) prefers the fastest glide (27.2 degrees) at weight 1, but I evaluate the undiscounted objective",
        "Proof of concept: discount 0.999 did not help; the glide changed 0.18 degrees between weights 0 and 4 (3 needed); one seed, 1M steps, validation maps"], size=15, gap=6)
else:
    bullets(s, 0.6, 1.4, 12.1, 3, ["TBD: the closer-look write-up was not available"], size=16)

# residual preliminary
s = new("Earlier, preliminary: residual RL (hybrid), 1 seed", "This is my first residual result, superseded by the 11-run rerun on the next slides, where the main-weight J ratio is 0.987 instead of 0.970: the one-seed number was the lucky end of the spread. My follow-up follows Johannink: the compensated rule proposes the action and the policy learns only a bounded correction. At the main weight the hybrid beats the rule slightly on the weighted cost with equal success, but it still loses clearly to the planner. The glide-learned test is met on its letter, but the rule alone already moves the glide, so I do not claim that RL learned it. One seed and 1M steps because a restart killed the other seeds.", sec=S5,
        files="results/i_summary.csv, i_paired.csv, i_glide.csv, i_criteria.csv; fresh maps 700000-700199; docs/WHAT_EACH_PAPER_DID.md.")
if iq.s is None or iq.c is None:
    bullets(s, 0.6, 1.4, 12.1, 3, ["TBD: residual results not available"], size=16)
else:
    rows = [["Main weight", "Success", "Glide [deg]", "J vs compensated", "J vs planner"]]
    for m, lab in (("compensated", "Compensated rule"), ("residual_rl_hybrid", "Residual RL (hybrid)"), ("planner_energy", "Planner"), ("e_best_plain_rl", "Plain RL (PPO), earlier")):
        r_ = iq.row(1.0, m); pc = iq.pair(1.0, m, "compensated"); pp = iq.pair(1.0, m, "planner_energy")
        rows.append([lab, pct_(r_.success_mean) if r_ is not None else TBD, f(r_.glide_mean_deg, 1) if r_ is not None else TBD,
                     "1" if m == "compensated" else (f"{f(pc.J_ratio_mean,3)} {ci(pc.J_ratio_ci_lo, pc.J_ratio_ci_hi, 3)}" if pc is not None else "-"),
                     "1" if m == "planner_energy" else (f"{f(pp.J_ratio_mean,3)} {ci(pp.J_ratio_ci_lo, pp.J_ratio_ci_hi, 3)}" if pp is not None else "-")])
    table(s, rows, 0.6, 1.4, [3.1, 1.2, 1.4, 3.0, 3.0], size=14, rowh=0.5, hl=2)
    h_ = iq.crit("residual_rl_hybrid"); hc = iq.pair(1.0, "residual_rl_hybrid", "compensated"); hp = iq.pair(1.0, "residual_rl_hybrid", "planner_energy")
    bullets(s, 0.6, 4.1, 12.1, 2.9, ["Hybrid: the compensated rule proposes the action and a learned policy adds a bounded correction (heading +-15 degrees, glide +-4 degrees); fresh maps 700000-700199, evaluated once",
        f"At the main weight it beats the rule slightly on the weighted cost (J ratio {f(hc.J_ratio_mean,3)}) with equal success; it still loses clearly to the planner (J ratio {f(hp.J_ratio_mean,3)}, success {f(hp.success_diff*100,1)} points)" if hc is not None and hp is not None else TBD,
        f"The glide-learned test is met on its letter ({f(h_.glide_diff_deg,1)} degrees between weights 0 and 4), but the rule alone moves {f(h_.compensated_glide_diff_deg,1)} degrees; the learned shift is only {f(h_.residual_glide_shift_r0_deg,1)} and {f(h_.residual_glide_shift_r4_deg,1)} degrees: not learned",
        "Caveat: one seed and 1M steps, because a restart killed the other seeds. The 11-run rerun on the next slides replaces this result: its J ratio of 0.970 was the lucky end of the spread"], size=14, gap=4)

# residual rerun
X2 = BR.I2()
s = new("Residual RL (hybrid) rerun: every run", "Eleven runs of 2 million steps: seeds 0 to 2 at weights 0, 1 and 4, plus seeds 3 and 4 at the main weight. Each was evaluated once on 200 fresh maps. Every run is at or very near the rule: J ratio against the rule from 0.971 to 1.002. The glide of the hybrid follows the rule's glide in every run.", sec=S5,
        files="results/i2_per_run.csv, i2_summary.csv, i2_criteria.csv, docs/RESIDUAL_RUNS.md. Report Section 5.11. Notes per run (from RESIDUAL_RUNS.md): see below.")
if not X2.ok:
    bullets(s, 0.6, 1.4, 12.1, 5.0, ["TBD: the rerun results are not available yet", "Plan: 11 runs of 2M steps (seeds 0-2 at weights 0, 1 and 4; seeds 3-4 at weight 1), evaluated once on fresh maps 800000-800199", "I will claim glide learning only if the criteria say so and the learned shift of the glide is not negligible"], size=16)
else:
    means = BR.run_means(BR.gtext("docs/RESIDUAL_RUNS.md"))
    rows = [["Run", "Success", "Glide [deg]", "Rule glide", "Learned shift", "J vs rule", "Success vs rule", "J vs planner"]]
    for _, r_ in X2.pr.sort_values(["weight_ratio", "seed"]).iterrows():
        rows.append([f"weight {r_.weight_ratio:g}, seed {int(r_.seed)}", pct_(r_.test_success), f(r_.glide_mean_deg, 1), f(r_.compensated_glide_deg, 1), f(r_.residual_glide_shift_deg, 2), f(r_.J_ratio_vs_compensated, 3), f"{r_.success_diff_vs_compensated*100:+.1f}", f(r_.J_ratio_vs_planner_energy, 3)])
    table(s, rows, 0.6, 1.3, [2.6, 1.2, 1.4, 1.4, 1.5, 1.2, 1.6, 1.4], size=14, rowh=0.385, left_cols=1)
    bullets(s, 0.6, 6.0, 12.1, 1.2, [f"Each run evaluated once on fresh maps 800000-800199; J ratios on maps both methods solve; success vs rule in points. Seeds: weights 0 and 4 have 3, the main weight 5"], size=14)
    s.notes_slide.notes_text_frame.text += "\n\nPer-run notes (from RESIDUAL_RUNS.md):\n" + "\n".join(f"{k}: {v}" for k, v in means.items())

s = new("Residual RL (hybrid) rerun: result", f"The hybrid is a little cheaper than the rule, about {f((1-X2.c.J_ratio_vs_comp_r1)*100,1) if X2.ok else TBD} percent at the main weight, with five seeds. My earlier one-seed 0.970 was the lucky end. The glide-learned test is not met: the gap between weights 0 and 4 is the rule's own, and the learned correction even reduces it. The hybrid does not beat the planner, and at the main weight it reaches the goal less often than plain RL.", sec=S5, core=True,
        files="results/i2_summary.csv, i2_criteria.csv, docs/RESIDUAL_RUNS.md. Report Section 5.11.")
if not X2.ok:
    bullets(s, 0.6, 1.4, 12.1, 5.0, ["TBD: the rerun results are not available yet"], size=16)
else:
    rows = [["Residual RL (hybrid)", "Seeds", "Success", "Glide [deg]", "J vs rule [95% CI]", "J vs planner"]]
    for w in (0.0, 1.0, 4.0):
        r_ = X2.row(w, "residual_rl_hybrid")
        rows.append([f"weight {w:g}", str(int(r_.n_seeds)), pct_(r_.success_mean), f(r_.glide_mean_deg, 1), f"{f(r_.vs_compensated_J_ratio,3)} {r_.vs_compensated_J_ratio_ci}", f(r_.vs_planner_energy_J_ratio, 2)])
    table(s, rows, 0.6, 1.3, [3.0, 1.0, 1.3, 1.5, 3.2, 2.1], size=14, rowh=0.42, hl=2)
    bullets(s, 0.6, 3.2, 12.1, 3.9, [
        f"Slightly better than the rule: main-weight J ratio {Nn['R2_J']}, {Nn['R2_BELOW']} of {Nn['R2_N']} runs below 1; success {Nn['R2_S']} higher",
        "The one-seed 0.970 of the preliminary result was the lucky end of this spread",
        f"Glide learned: {Nn['R2_GL']}. The glide gap of {Nn['R2_GAP']} degrees is the rule's own ({Nn['R2_CGAP']} degrees); the learned correction changes it by {Nn['R2_RC']} degrees, and the main J ratio is above the 0.98 bar",
        f"Beats the planner: NO at any weight (J ratio {Nn['R2_PLJ']}; success {Nn['R2_PLS']} points lower)",
        f"Plain RL (PPO), not retrained, at the main weight: success {Nn['R2_PS']} against {Nn['R2_HS']} for the hybrid ({Nn['R2_DPL']} more); J on shared maps equal"], size=16, gap=6)

s = new("Residual RL (hybrid) rerun: the glide is the rule's", "The three panels show every run. The hybrid's mean glide sits on the rule's glide at every weight; success and cost move only slightly.", sec=S5, files="Figure: deliverables/assets/fig_resid_rerun.png, drawn from results/i2_per_run.csv.")
pic(s, ASSETS / "fig_resid_rerun.png", 0.5, 1.3, w=12.3)
bullets(s, 0.6, 5.4, 12.1, 1.6, ["Left: the hybrid's glide follows the rule at every weight", "Middle: success stays just above the rule and far below the planner and plain RL (PPO)", "Right: the weighted cost against the rule: most runs 1 to 3 percent cheaper; the dashed line is the 0.98 bar"], size=14, gap=4)

# demos
dp = demo_rows("demo_plain_rl_val10006")
s = new("Demo: plain RL (PPO) against the straight line and the planner", "Press play. This is map 10006, a validation map I picked with a fixed rule: the straight line fails while the planner and plain RL succeed. It is one hand-picked case, not the average. Red is the straight line, purple the energy-aware planner, green plain RL (PPO).", sec=S5, core=True,
        files="File: deliverables/assets/demos/demo_plain_rl_val10006.mp4 (and .gif). Live: python deliverables/make_demo.py --kind plain --map 10006. Model: results/models/e_best_tune_std_s0.zip with e_best_tune_std_config.yaml.")
movie(s, DEMOS / "demo_plain_rl_val10006.mp4", ASSETS / "frames" / "demo_plain_rl_val10006_poster.png", 0.6, 1.4, 7.4, 4.93)
bullets(s, 8.2, 1.4, 4.7, 5.5, ["One hand-picked validation map (10006), not the average", f"Red, straight line: trapped by the eddy; timeout after {sv(dp.get('straight'), 'time_h')} h, {sv(dp.get('straight'), 'energy_kJ')} kJ",
        f"Purple, energy-aware planner: goes around the eddy; {sv(dp.get('planner_energy'), 'time_h')} h, {sv(dp.get('planner_energy'), 'energy_kJ')} kJ", f"Green, plain RL (PPO): reaches the goal in {sv(dp.get('rl'), 'time_h')} h with {sv(dp.get('rl'), 'energy_kJ')} kJ",
        "Watch where the red track loops and how the green track detours", "Here plain RL beats the straight line but is slower and costlier than the planner"], size=14, gap=4)
tb(s, 0.6, 6.4, 7.4, 0.5, "Times and energies are printed in the side panel of the animation.", size=14, color=GREY)

dr = demo_rows("demo_residual_rl_val10006")
s = new("Demo: residual RL (hybrid) against the rule and the planner", "Same validation map 10006. Blue is the compensated rule, purple the energy-aware planner, green residual RL (hybrid). The hybrid starts as the rule and adds a small correction. It is one hand-picked map, not the average.", sec=S5,
        files="File: deliverables/assets/demos/demo_residual_rl_val10006.mp4 (and .gif). Live: python deliverables/make_demo.py --kind residual --map 10006. Model: results/models/i2_res_r1_s0.zip.")
movie(s, DEMOS / "demo_residual_rl_val10006.mp4", ASSETS / "frames" / "demo_residual_rl_val10006_poster.png", 0.6, 1.4, 7.4, 4.93)
bullets(s, 8.2, 1.4, 4.7, 5.5, ["The same hand-picked validation map (10006), not the average", f"Blue, compensated rule: {sv(dr.get('compensated'), 'time_h')} h, {sv(dr.get('compensated'), 'energy_kJ')} kJ",
        f"Purple, energy-aware planner: {sv(dr.get('planner_energy'), 'time_h')} h, {sv(dr.get('planner_energy'), 'energy_kJ')} kJ", f"Green, residual RL (hybrid): {sv(dr.get('rl'), 'time_h')} h, {sv(dr.get('rl'), 'energy_kJ')} kJ",
        "The hybrid follows the rule closely: it starts as the rule and only adds a small correction", "On this map it is not better than the rule; the average result is on the rerun-result slide"], size=14, gap=4)

# ================= Section 6
s = new("Conclusion", "Plain RL reaches 67.5 percent against 87.5 for the planner with the same information. It beats the naive heading on success, but on the energy-weighted objective it is level with straight and compensated. It never learned the glide, and the glide is worth little at the main weight. The hybrid helps slightly and is still far below the planner.", sec=S6, core=True, files="Report Section 6.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [f"Plain RL (PPO) {N['E_BEST']} vs planner {N['E_PL_S']}, straight {N['E_ST_S']}, compensated {N['E_CO_S']} (fresh maps 500000-500199)",
        "On the weighted objective plain RL is level with straight and compensated, and clearly worse than the planner", "Observation study: same direction as Gunnarson, small effect",
        "The glide was never learned; at the main weight it is worth about 1 to 3%; the planner's lead is mostly route choice", f"Residual RL (hybrid), 11 runs: J ratio {Nn['R2_J']} against the rule, far below the planner, below plain RL on success ({Nn['R2_HS']} against {Nn['R2_PS']}); glide learned: {Nn['R2_GL']}, the glide dependence is the rule's",
        "A real time-energy trade-off exists for the planner and the rule through the glide angle, not for plain RL", "Hayes 2022 not applied because my own test failed"], size=17, gap=7)

s = new("Limitations", "The limits of this study.", sec=S6, files="Report Section 6.1.")
bullets(s, 0.6, 1.4, 12.1, 5.5, ["2-D reduced model: no dive-by-dive simulation, cycle-averaged speed and power, depth-averaged currents", "Synthetic currents, not ocean-model or forecast data",
        "Energy model partly assumed (pump share, buoyancy, turning cost); the trade-off weakens at high hotel load", "No real-glider validation; no mission range in km (no battery source read)",
        "Intervals describe variation between maps; the preliminary residual study used one seed; more seeds or longer training could change the ordering", "Only four papers read in full; the negative result concerns PPO as I trained it, not all learning methods"], size=17, gap=7)

s = new("Future work", "What I would do next.", sec=S6, core=True, files="Report Section 6.2.")
bullets(s, 0.6, 1.4, 12.1, 5.5, ["A residual on top of the planner (where the gap is: route choice), and plain RL (PPO) retrained with the discount-consistency fix", "A low-noise glide signal: a per-step glide reward as a labelled ablation, and judging the glide at weights 0 and 4",
        "Longer training or a convolutional network on the coarse current map", "Only once a weight-dependent glide is learned: the multi-objective method of Hayes et al.",
        "A forecast-error test, and the look-ahead idea of Zhang et al. 2025 (found with its code; not read in full, not implemented)", "Calibration against sea-trial data and a mission range from battery data"], size=17, gap=8)

# ================= Section 7
s = new("References", "Thank you. Questions.", sec=S7, files="Full reference list with DOIs: report Section 7.")
bullets(s, 0.6, 1.4, 12.1, 5.5, ["Leonard & Graver (2001). Model-based feedback control of autonomous underwater gliders. IEEE J. Oceanic Eng. 26(4).", "Yang, Liang, Wang, Yang (2022). Optimal matching analysis of net buoyancy and pitching angle. China Ocean Eng. 36(5).",
        "Gunnarson et al. (2021). Learning efficient navigation in vortical flow fields. Nat. Commun. 12:7143.", "Mecanna, Loisy, Eloy (2025). A critical assessment of RL methods for microswimmer navigation. Eur. Phys. J. E 48:58.",
        "Johannink et al. (2019). Residual reinforcement learning for robot control. ICRA 2019.", "Braghin et al. (2026), arXiv:2607.13553; Rudnick & Cole (2011), JGR 116:C08010 (abstract only).",
        "Schulman et al. (2017) PPO, arXiv:1707.06347; Raffin et al. (2021) Stable-Baselines3, JMLR 22(268)."], size=15, gap=8)

# ------------------------------------------------------------- appendix
s = new("Appendix A1: first buoyancy-model split", "Appendix.", "results/b_summary.csv (condition b_main).")
mt = main_table(b)
rows = [mt[0]] + [r for r in mt[1:] if not r[0].startswith("Random")]
priv = b.row("b_privileged", "planner_energy_full")
table(s, rows, 0.6, 1.35, [3.7, 3.2, 1.4, 1.9, 1.9], size=14, rowh=0.46, hl=5)
bullets(s, 0.6, 4.2, 12.1, 2.8, ["Fresh maps 400000-400199 (200 maps), buoyancy model, main weight; time and energy on the 91 maps every method solves", f"Plain RL (PPO) here is the full-observation agent with 5 seeds; success {N['RL_SUCC']} against the planner's {N['PL_SUCC']}",
        f"The planner on the true field reaches {pct_(priv.success_mean) if priv is not None else TBD} (labelled privileged extra)", "Straight line beats plain RL on the weighted objective here", "This split came first; the later split holds the final numbers for tuned plain RL"], size=14, gap=4)

s = new("Appendix A2: held-out double gyre", "Appendix.", "results/b_summary.csv (condition b_gyre).")
mt = main_table(b, "b_gyre")
table(s, mt, 0.6, 1.35, [3.7, 3.2, 1.4, 1.9, 1.9], size=14, rowh=0.46, hl=5)
bullets(s, 0.6, 4.5, 12.1, 2.4, ["A field never seen in training: a time-varying double gyre with 2-day period", "Easier for every method; the ordering is the same: planner best, plain RL (PPO) in between, plain RL better than the compensated rule",
        "Success rates: straight 88%, compensated 87%, planner 98%, plain RL 91.9%", "Same 200 seeds as the first buoyancy split; descriptive only, no decision rule applied"], size=14, gap=4)

s = new("Appendix A3: my first (legacy) energy model", "Appendix.", "results/summary.csv, summary_all.csv.")
lt = BR.t_legacy().split("\n\n")[0].splitlines()
rows = [[c.strip() for c in l.strip("|").split("|")] for i_, l in enumerate(lt) if i_ != 1]
table(s, rows, 0.6, 1.35, [3.3, 3.2, 1.2, 1.4, 1.5, 1.5], size=14, rowh=0.55)
bullets(s, 0.6, 4.7, 12.1, 2.3, ["Constant speed 0.3 m/s; energy = hotel power x time + a turning term; 200 test maps and 200 confirmatory maps", "Plain RL (PPO) beat the straight line on success but not the planner; the same ordering as in the later model",
        "Energy simply tracked time, so there was no real trade-off; this is why I replaced the model", "The stable variant (learning-rate decay and KL limit) was designed after the test result, so its first number is exploratory"], size=14, gap=4)

s = new("Appendix A4: sanity checks of the energy model", "Appendix.", "results/buoyancy_sanity.csv, buoyancy_sensitivity.csv.")
bullets(s, 0.6, 1.4, 12.1, 5.5, ["Leonard & Graver Table II reproduced within 1.6% (a code check)", "The real reference dive (1000 m and back, 5.3 km, 5.6 h) is matched by calibration; the model gives 5.66 h", "An independent glider (Petrel-L) cycle agrees within about 4 to 9%",
        "Energy per kilometre is 10.7% below the calibration figure at the nominal glide (that figure was fitted, so it is not independent)", "The trade-off between steep and shallow glide survives changes of the polar, depth and pump share; it shrinks with hotel load and vanishes at 3.5 W",
        "This checks my model against numbers in two papers; it is not a validation against a real glider"], size=16, gap=7)

# supplementary (appendix) slide: the MATLAB/Octave check; numbers read from matlab/results/python_reference.csv
_ref, _chk = matlab_results()   # numbers written by matlab/glider_sim.m; also refreshes the figure copy
_st, _co = _ref["straight"], _ref["compensated"]
s = new("Supplementary: MATLAB/Octave check", "Appendix, supplementary. A small second-language re-implementation of the same physics, used as an independent check; not the core method and not a result.",
        "matlab/README.md, matlab/glider_sim.m, matlab/compare_with_python.py, matlab/results/.")
bullets(s, 0.6, 1.4, 6.9, 5.5, [
    "What it is: about 150 lines of MATLAB/Octave, one glider in a hand-set field of four eddies; a supplementary check, not the core method",
    f"What it reproduces: a divergence-free field (largest divergence {float(_chk['max_div_per_s']):.0e} per second) and, on the same inputs, the same time, path and energy as the Python code: straight line {_st['time_h']} h, compensated {_co['time_h']} h",
    "Parameters come from configs/default.yaml and fields.py; the mapping is in matlab/README.md",
    "Limits: no RL, no planner, no buoyancy energy model, no evaluation; the field was hand-picked, so this illustrates the physics and is not a result",
    "Run with GNU Octave 8.4.0; not run in MATLAB (no licence)"], size=16, gap=8)
pic(s, ASSETS / "fig_matlab_trajectory.png", 7.7, 1.5, w=5.2)
tb(s, 7.7, 5.7, 5.2, 0.9, "Red: straight-line heading. Blue: current-compensated heading. Figure: matlab/glider_sim.m", size=14, color=GREY)

out = DEL / "Presentation.pptx"
prs.save(out)
print("wrote", out)
for w_ in WARN:
    print("WARNING:", w_)
