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
FIG, DEMOS = RES / "figures", ASSETS / "demos"
WARN = []

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
LAY = prs.slide_layouts[5]
SECS = [6, 14, 16, 20, 10, 16, 16, 14, 14, 12, 12, 20, 20, 14, 10, 14, 16, 12, 10, 8, 14, 6, 6]   # core slides, total 300 s
CLOCK = [0, 0]


def stamp(sec):
    a, b_ = CLOCK[0], CLOCK[0] + sec
    CLOCK[0] = b_
    return f"[{a // 60}:{a % 60:02d}-{b_ // 60}:{b_ % 60:02d}] "


def new(title, spoken="", files="", dark=False, core=True):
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
        note = stamp(SECS[CLOCK[1]]) + note; CLOCK[1] += 1
    if files:
        note += "\n\nFiles and commands: " + files
    s.notes_slide.notes_text_frame.text = note
    s._title = title
    return s


def _bullet(p, level):
    pPr = p._p.get_or_add_pPr()
    marL = 0.28 + 0.3 * level
    pPr.set("marL", str(int(Inches(marL)))); pPr.set("indent", str(int(-Inches(0.22))))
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
            p.space_after = Pt(gap); _bullet(p, lvl)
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
rl = er("rl_best"); st = er("straight"); co = er("compensated"); pl = er("planner_energy"); pt = er("planner_time")
fail_st = f(100 - st.success_mean * 100, 1) + "%" if st is not None else TBD

# 1 title
s = new("Can a learned policy steer an underwater glider through ocean currents?", "I studied, in simulation, whether a learned policy can steer an underwater glider through ocean currents better than simple and classical methods.", dark=True)
s.shapes.title.top = Inches(0.4); s.shapes.title.height = Inches(1.6)
for p in s.shapes.title.text_frame.paragraphs:
    for r in p.runs: r.font.size = Pt(38)
tb(s, 0.7, 2.1, 12, 0.6, "Energy-aware reinforcement learning versus classical planning in a simulated ocean", size=20, color=RGBColor(0xCA, 0xDC, 0xFC))
bullets(s, 0.7, 3.0, 11.9, 3.0, ["The problem: a slow glider, fast currents, a limited battery", "My simulator: synthetic currents and a physics-informed energy model",
        "Four controllers on identical held-out maps: straight line, local rule, Dijkstra planner, learned policies",
        "Two kinds of RL: plain RL (PPO) and residual RL (hybrid)", "An honest result, its diagnosis, and the limits of a simulation study"], size=18, color=WHITE)
tb(s, 0.7, 6.4, 12, 0.5, "Presented by: ____________________    Course / supervisor: ____________________", size=14, color=RGBColor(0xCA, 0xDC, 0xFC))

# 2 problem
s = new("The problem: slow robot, fast currents, small battery",
        "An underwater glider moves at about a quarter of a metre per second. Ocean currents can be as fast, and the battery is limited, so the route matters. The question is whether learning can find better routes than a simple rule or a classical planner. Everything here is a simulation.",
        "Figure: deliverables/assets/fig_fields.png, made by deliverables/diagrams/make_diagrams.py.")
bullets(s, 0.6, 1.4, 7.3, 5.4, [
    "A glider is a slow underwater robot: about 0.25 to 0.3 m/s, no propeller; a 20 to 35 km trip takes more than a day",
    ("Ocean currents (eddies, jets) reach 0.5 m/s in my maps, as fast as the glider", [f"Pointing at the goal can carry it away: a straight heading fails on {fail_st} of my final test maps (success {N['E_ST_S']})"]),
    "Energy is limited: a buoyancy pump and electronics run on a battery, and a faster glide costs more energy per kilometre",
    "This is the Zermelo problem (fastest route through a flow) with energy as a second objective",
    "Question: can learning, plain RL (PPO) or residual RL (hybrid), beat a straight heading and a classical planner on time and energy?",
    "This is a simulation study on synthetic currents; nothing is validated on a real glider"], size=16)
pic(s, ASSETS / "fig_fields.png", 8.1, 2.6, w=4.8)
tb(s, 8.1, 4.5, 4.8, 1.0, "Example maps: eddies, a meandering jet, and the double gyre used only for testing. Dot = start, star = goal.", size=14, color=GREY)

# 3 simulator
s = new("The simulator: currents and glider motion",
        "The currents come from a stream function, so they are divergence-free. The glider moves with its own velocity plus the current, integrated with a second-order Runge-Kutta rule every ten minutes. Each map is fixed by a seed, so every result is reproducible.",
        "Code: src/glider_rl/fields.py, dynamics.py. Divergence check: deliverables/assets/div_check.txt. Divergence values: eddies " + N["DIV_EDDY"] + ", jet " + N["DIV_JET"] + ", double gyre " + N["DIV_GYRE"] + " per second.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "Domain: a 50 km square; start and goal 20 to 35 km apart; success means ending a step within 1 km of the goal; leaving the area or 400 steps of 10 minutes is a failure",
    ("Currents come from a stream function psi: u = d psi/dy and v = -d psi/dx, so water is neither created nor destroyed (divergence-free)", ["I checked this numerically: the largest divergence is about 1e-9 per second, which is round-off"]),
    ("Three field types: Gaussian eddies (3 to 6, radius 5 to 12 km, peak 0.1 to 0.5 m/s), a meandering jet (0.2 to 0.5 m/s), and a double gyre", ["Training, validation and test maps mix 70% eddies and 30% jets; the double gyre is held out for testing only"]),
    "Motion: ground velocity = the glider's own velocity through the water + the current; the heading can change by up to 30 degrees per 10-minute step",
    "Integration: second-order Runge-Kutta (midpoint) with two sub-steps; a unit test shows its error is below 10% of Euler's in a strong eddy",
    "Every map is fixed by an integer seed, so each result can be regenerated exactly"], size=16)

# 4 papers 1
s = new("Four papers I used and what I took from each",
        "I read Leonard and Graver, Gunnarson and Mecanna in full. Leonard and Graver give the glider physics. Gunnarson shows that sensing the local current is what lets RL navigate, and that RL stayed slower than a planner that knows the whole flow. Mecanna shows PPO needs a careful recipe and a strong local baseline. Johannink gives residual RL, which I used as my follow-up.",
        "Read in full: Leonard and Graver 2001, Gunnarson 2021, Mecanna 2025 (and Braghin 2026). See report Section 1.2 and docs/WHAT_EACH_PAPER_DID.md.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    ("Leonard & Graver 2001 (read in full): glider physics", ["Worked out how fast a glider moves forward for a given glide angle (a lift and drag polar)", "I used the polar shape in my energy model and reproduced their Table II within 1.6% as a code check"]),
    ("Gunnarson et al. 2021 (read in full): RL swimmer in a vortex wake", ["Sensing the local flow lifted success from 39.4% (blind) to 99.9% (local velocity); RL stayed 15 to 23% slower than a planner that knows the flow", "I used their observation study design and their reward form (time + progress shaping + goal bonus)"]),
    ("Mecanna et al. 2025 (read in full): making PPO work in flows", ["PPO matches a smart local heuristic only after careful tuning (observation normalisation, learning-rate decay, target KL 0.02)", "I used that recipe, validation-based checkpoints, and a local compensated rule as the fair baseline"]),
    ("Johannink et al. 2019: residual RL", ["Keep a hand-written controller and learn only a small correction added to it", "I implemented this as my follow-up: residual RL (hybrid)"])], size=15, gap=4)

# 5 papers 2
s = new("What I did not apply, and the gap in the literature",
        "Yang 2022 supports the energy model. Braghin 2026 shows the same observation ordering in a double gyre. I did not apply Hayes, because my own pre-registered test failed, and I did not implement Zhang; I only found the paper and its code. The gap is an open CPU-reproducible glider benchmark with planners and confidence intervals; I do not claim a first RL glider planner.",
        "docs/WHAT_EACH_PAPER_DID.md; literature/novelty_check.md; results/e_glide_criterion.csv.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "Yang et al. 2022 (parts read): supporting source for the energy model: cycle-energy structure, pitch limits (6 to 20 degrees, giving glide angles 18.9 to 27.2), a calibration curve",
    "Braghin et al. 2026 (read in full): same observation ordering in a double gyre (about 49% naive to 71% with velocity history); context for my held-out double gyre",
    f"Hayes et al. 2022 (multi-objective RL): NOT applied. My pre-registered test (does the glide change by 3 degrees between energy weights 0 and 4?) failed: {N['E_D_SPLIT']} and {N['E_D_DISC']} degrees. It is a next step",
    "Zhang et al. 2025 (PPO with a look-ahead state): related work only. I found the paper and its public code; I did not read the full text and did not implement it",
    "All other papers in my list were read through abstracts or record pages only; I say so in the report",
    "The gap: no open, CPU-reproducible glider benchmark that combines an energy model, classical planners and confidence intervals on paired maps. I do not claim a first RL glider planner; several exist"], size=16)

# 6 energy model
s = new("Energy model: why the glide angle matters",
        "A glider has no propeller. It changes its buoyancy and glides along a saw-tooth path, and the glide angle sets its speed. I calibrated the speed to a real dive and took the energy structure from Yang. A steeper glide is faster over the ground but needs more pump strokes per kilometre, so it creates a time-energy trade-off. My first model had no such trade-off, so I replaced it. Parameters are sourced or assumed, as listed in the report; none of this is validated against a real glider.",
        "Code: src/glider_rl/energy.py, configs/buoyancy.yaml. Checks: results/buoyancy_sanity.csv, buoyancy_sensitivity.csv. Figure: deliverables/assets/fig_glide_polar.png.")
bullets(s, 0.6, 1.4, 7.0, 5.5, [
    "No propeller: buoyancy changes make the glider dive and climb; wings turn that into forward motion at a glide angle",
    "Speed comes from the Leonard & Graver force balance, calibrated to a real dive (1000 m and back over 5.3 km at 0.26 m/s)",
    f"Allowed glide angles 18.9 to 27.2 degrees: horizontal speed {N['VH_LO']} to {N['VH_HI']} m/s, energy {N['KJKM_LO']} to {N['KJKM_HI']} kJ/km",
    "Cycle energy = hotel power (0.5 W) x time + a fixed part + pump work 2Bd/efficiency (structure from Yang et al.)",
    "Steeper glide: faster, but more energy per kilometre; this is the time-energy trade-off",
    "Assumed, not sourced: pump share 0.7, net buoyancy 4 N, turning cost 0; checked against two papers' numbers, not a real glider",
    "My first (legacy) model made energy track time, so it gave no trade-off and was replaced"], size=15, gap=4)
pic(s, ASSETS / "fig_glide_polar.png", 7.8, 1.7, w=5.1)
tb(s, 7.8, 3.9, 5.1, 1.5, "Left: horizontal speed versus glide angle. Right: energy per kilometre. The dot marks the nominal glide (20.7 degrees).", size=14, color=GREY)

# 7 learning problem
s = new("The learning problem: observation, action, reward",
        "The agent sees the goal direction and distance, the local current, a small patch of currents, and a coarse map of the whole area. It chooses the heading change and the glide angle. The reward is minus time, minus energy, a progress bonus toward the goal, and a goal bonus. I report one weighted objective J so every method can be ranked on a single number.",
        "Code: src/glider_rl/env.py (docstring lists the observation entries and reward terms). Config: configs/default.yaml, configs/buoyancy.yaml.")
bullets(s, 0.6, 1.4, 7.4, 5.5, [
    "Observation (305 numbers): goal distance and bearing, heading, local current, a 5x5 patch of currents, time, energy used, last glide, position, and an 11x11 coarse current map of the whole area",
    "Action: a heading change (up to 30 degrees per step) and the glide angle (18.9 to 27.2 degrees)",
    "Reward per step: minus time, minus energy, plus progress toward the goal; goal bonus 5; penalties 5 for leaving the area or timing out",
    "Objective J = weighted time plus energy, each scaled to be about 1; lower is better; main weights 1 and 1",
    "I also swept the energy weight (ratios 0, 0.25, 1, 4, 16) to look for a time-energy trade-off",
    "A goal-aligned frame made learning work: a world-frame observation reached about 5% success, the goal frame about 75%"], size=15, gap=5)
nbox(s, 8.3, 1.5, 2.35, 1.1, "Controller\nstraight, rule, planner, RL", MINT, 14)
nbox(s, 10.8, 1.5, 2.35, 1.1, "Glider motion\nin the hidden current", LIGHT, 14)
nbox(s, 8.3, 3.0, 2.35, 1.1, "Observation\ngoal, current, map", LIGHT, 14)
nbox(s, 10.8, 3.0, 2.35, 1.1, "State\nposition, time, energy", LIGHT, 14)
nbox(s, 8.3, 4.5, 2.35, 1.1, "Reward (RL only)\n-time -energy +progress", LIGHT, 14)
narrow(s, 10.65, 2.05, 10.8, 2.05); narrow(s, 11.97, 2.6, 11.97, 3.0); narrow(s, 10.8, 3.55, 10.65, 3.55); narrow(s, 9.47, 3.0, 9.47, 2.6); narrow(s, 11.0, 4.1, 9.9, 4.5, ORANGE)
tb(s, 10.8, 4.6, 2.3, 1.2, "Only the RL controllers learn from the reward.", size=14, color=GREY)

# 8 two kinds of RL
s = new("Two kinds of RL in this work",
        "I use two kinds of RL and name them everywhere. Plain RL, trained with PPO: the network outputs the heading change and the glide angle itself and learns everything from scratch. It has a glide action and is trained on it, but it ignores it; its glide stays near 23 degrees. Residual RL, a hybrid: the compensated rule proposes the action and a small learned correction is added.",
        "Report Section 3.5 and its comparison table. Models: results/models/e_best_tune_std_s*.zip (plain), results/models/i_res_r*_s0.zip (residual).")
rows = [["", "Plain RL (PPO)", "Residual RL (hybrid)"],
        ["Network outputs", "heading change and glide angle itself", "a small correction added to the compensated rule"],
        ["Starts from", "random policy; glide at the 23-degree midpoint", "the rule itself (correction starts at zero)"],
        ["Seeds and steps", "5 seeds, 2M steps (main weight)", "preliminary 1 seed, 1M steps; rerun 3 seeds, 2M"],
        ["Glide", "has a glide action, trained on it, ignores it", "rule's glide plus a bounded correction (+-4 degrees)"],
        ["Strength", "learns from scratch; beats the rule on success", "starts sensible; small gain over the rule on cost"],
        ["Weakness", "ignores the glide; far below the planner", "limited by the rule; far below the planner"]]
table(s, rows, 0.6, 1.4, [2.1, 4.9, 5.1], size=15, rowh=0.58, left_cols=3)
bullets(s, 0.6, 5.6, 12.1, 1.4, ["Plain RL (PPO) has a glide action and is trained on it, but it ignores it: its mean glide stays near 23 degrees at every energy weight",
        "Residual RL (hybrid) is not RL from scratch: the weight dependence of its glide comes from the rule", "Both are compared with the same baselines on the same held-out maps"], size=15, gap=3)

# 9 controllers
s = new("The controllers: baselines and learners",
        "The straight line uses no flow information. The compensated rule uses only the local current. The Dijkstra planner plans on the same coarse map that plain RL sees, so the comparison is fair, and it also chooses the glide. A separate, labelled extra gives the planner the true field. The two RL kinds are described on the previous slide.",
        "Code: src/glider_rl/baselines.py, planner.py. Privileged planner results: results/b_summary.csv (condition b_privileged).")
priv = b.row("b_privileged", "planner_energy_full")
tb(s, 0.6, 1.3, 5.9, 0.5, "Baselines", size=20, color=NAVY, bold=True, font=HEAD)
LEFT = [
    "Straight line: nose at the goal at every step, nominal glide (20.7 degrees); uses no flow information",
    "Compensated rule: steers against the local cross-current toward the goal and picks the glide from 5 levels; local information only",
    "Dijkstra planner: 1 km grid, 16 directions, chooses the glide per edge from 5 levels with the same energy model; follows its path with a 2 km look-ahead",
    "Fairness: the planner plans on the same 11x11 coarse map that RL observes",
    f"Extra, labelled privileged: the planner on the true 1 km field reaches {pct_(priv.success_mean) if priv is not None else TBD} on my first buoyancy split"]
RIGHT = [
    "Plain RL (PPO): the network outputs heading change and glide angle itself; best tuned configuration, 5 seeds",
    "Residual RL (hybrid): the compensated rule plus a bounded learned correction (heading +-15 degrees, glide +-4 degrees); the untrained agent is the rule",
    "Same environment, dynamics, turn limit and energy model for all methods; all start pointing at the goal",
    "A random policy serves as a sanity check (it succeeds on a few percent of maps)"]
SZ = min(fit_size(LEFT, 5.9, 5.0), fit_size(RIGHT, 5.9, 5.0))
bullets(s, 0.6, 1.85, 5.9, 5.0, LEFT, size=SZ, lock=True)
tb(s, 6.9, 1.3, 5.9, 0.5, "Learners", size=20, color=NAVY, bold=True, font=HEAD)
bullets(s, 6.9, 1.85, 5.9, 5.0, RIGHT, size=SZ, lock=True)

# 10 training recipe
s = new("Training recipe: what I took from Mecanna and Gunnarson",
        "I trained PPO with a 128 by 128 network for two million steps. From Mecanna I took observation normalisation, learning-rate decay, a KL limit and best-checkpoint selection on validation maps. From Gunnarson I took the reward form and the observation study. I tried six tuning variants chosen on validation maps only.",
        "Code: src/glider_rl/train.py, experiments.py; configs/default.yaml (ppo section). Tuning table: results/e_val_configs.csv.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "PPO with a 128x128 network; 8 parallel environments, 256 steps each per update, 10 epochs, discount 0.99, GAE 0.95",
    "2 million steps per run; 5 training seeds at the main weight, 3 at each other weight",
    "From Mecanna: observation normalisation, learning rate decaying to 0, target KL 0.02, and the best checkpoint chosen on validation maps every 200k steps",
    "From Gunnarson: reward = minus time + scaled progress shaping + goal bonus; the observation study (flow-blind, plus local current, full)",
    "Six tuning variants, chosen on validation maps only: clip 0.1, entropy bonus, initial noise, small networks, shaping x10, glide-action gain",
    "A 6M-step run with my first model was worse than 2M (training became unstable), which led me to learning-rate decay and the KL limit"], size=16, gap=6)

# 11 evaluation protocol
s = new("Evaluation protocol: fresh maps, paired, pre-registered",
        "Every design decision used validation maps only. Each fresh test split was evaluated once. All methods run the same maps, and time and energy are compared only on maps every method solves. Uncertainty comes from a bootstrap over maps. The decision rules were written before I looked at the fresh results.",
        "docs/EVAL_PROTOCOL.md has the protocol and every pre-registration. Diagram source: deliverables/diagrams/make_diagrams.py (eval_protocol).")
spl = [("Train", "map seeds 0-9999", MINT), ("Validation", "seeds 10000-10099", PEACH), ("Fresh test 1", "400000-400199 (buoyancy study)", LIGHT),
       ("Fresh test 2", "500000-500199 (observation study)", LIGHT), ("Fresh test 3", "700000-700199 (first residual run)", LIGHT),
       ("Fresh test 4", "800000-800199 (repeated residual runs)", LIGHT), ("Held-out field", "double gyre, never trained on", RGBColor(0xF3, 0xE8, 0xF6))]
for i_, (t_, d_, c_) in enumerate(spl):
    nbox(s, 0.6 + (i_ % 2) * 3.45, 1.4 + (i_ // 2) * 1.4, 3.3, 1.2, f"{t_}\n{d_}", c_, 14)
nbox(s, 4.05, 5.6, 3.3, 1.2, "Each fresh split is\nevaluated once", WHITE, 14, True)
bullets(s, 7.6, 1.4, 5.3, 5.5, [
    "Design choices and checkpoint selection use validation maps only",
    "Paired maps: all methods run the same 200 maps; time and energy are compared on maps all methods solve",
    "Success: 95% bootstrap interval over maps (2000 resamples); RL also as mean and spread over training seeds",
    "Pre-registered rule: RL beats X only if the success difference is not negative and the objective ratio J has an interval entirely below 1",
    "A real trade-off needs two weights with time ratio below 1 and energy ratio above 1",
    "Test maps are never used for training or tuning"], size=15, gap=5)

# 12 demo plain
dp = demo_rows("demo_plain_rl_val10006")
s = new("Demo: plain RL (PPO) against the straight line and the planner",
        "Press play. This is map 10006, a validation map I picked with a fixed rule: the straight line fails while the planner and plain RL succeed. It is one hand-picked case, not the average. Red is the straight line, purple the energy-aware planner, green plain RL (PPO).",
        "File: deliverables/assets/demos/demo_plain_rl_val10006.mp4 (and .gif). Live: python deliverables/make_demo.py --kind plain --map 10006. Model: results/models/e_best_tune_std_s0.zip with e_best_tune_std_config.yaml.")
movie(s, DEMOS / "demo_plain_rl_val10006.mp4", ASSETS / "frames" / "demo_plain_rl_val10006_poster.png", 0.6, 1.4, 7.4, 4.93)
bullets(s, 8.2, 1.4, 4.7, 5.5, [
    "One hand-picked validation map (10006), not the average",
    f"Red, straight line: trapped by the eddy; timeout after {sv(dp.get('straight'), 'time_h')} h, {sv(dp.get('straight'), 'energy_kJ')} kJ",
    f"Purple, energy-aware planner: goes around the eddy; {sv(dp.get('planner_energy'), 'time_h')} h, {sv(dp.get('planner_energy'), 'energy_kJ')} kJ",
    f"Green, plain RL (PPO): reaches the goal in {sv(dp.get('rl'), 'time_h')} h with {sv(dp.get('rl'), 'energy_kJ')} kJ",
    "Watch where the red track loops and how the green track detours",
    "Here plain RL beats the straight line but is slower and costlier than the planner"], size=14, gap=4)
tb(s, 0.6, 6.4, 7.4, 0.5, "Times and energies are printed in the side panel of the animation.", size=14, color=GREY)

# 13 results
s = new("Results: the planner wins by about 20 points",
        f"On 200 fresh maps, evaluated once, the planner with the same information reaches {N['E_PL_S']}; plain RL {N['E_BEST']} with 5 seeds; straight {N['E_ST_S']}; compensated {N['E_CO_S']}. On the weighted objective plain RL is level with straight and compensated and clearly worse than the planner. This is a negative result.",
        "results/e_summary.csv, e_paired.csv. Fresh maps 500000-500199.")
rows = [["Method", "Success [95% CI]", "Time [h]", "Energy [kJ]", "Energy / straight"]]
for m, lab in (("straight", "Straight line"), ("compensated", "Current-compensated rule"), ("planner_energy", "Planner, energy-aware"), ("planner_time", "Planner, time only"), ("rl_best", "Plain RL (PPO), 5 seeds")):
    r_ = er(m)
    sd = f" ± {f(r_.success_std*100,1)}" if r_ is not None and r_.n_seeds > 1 else ""
    rows.append([lab, (pct_(r_.success_mean) + sd + " " + ci_(r_)) if r_ is not None else TBD, f(r_.time_h_mean, 1) if r_ is not None else TBD, f(r_.energy_kJ_mean, 1) if r_ is not None else TBD, f(r_.energy_ratio_mean, 2) if r_ is not None else TBD])
table(s, rows, 0.6, 1.35, [3.6, 3.4, 1.4, 1.8, 1.9], size=16, rowh=0.52, hl=5)
pj = e.pair("rl_best", "planner_energy"); ps_ = e.pair("rl_best", "straight"); pc_ = e.pair("rl_best", "compensated")
bullets(s, 0.6, 4.6, 12.1, 2.4, [
    "200 fresh maps (seeds 500000-500199), each method run once; plain RL averaged over 5 training seeds; time and energy on the 64 maps every method solves",
    f"The planner, with the same information, leads by {N['E_PL_DS']} points of success; plain RL needs {f(pj.time_s_ratio_mean,2)}x the time and {f(pj.energy_J_ratio_mean,2)}x the energy on maps both solve; objective ratio {N['E_PL_J']}" if pj is not None else TBD,
    f"Plain RL beats the straight line (+{f(ps_.success_diff*100,1)} points) and the rule (+{f(pc_.success_diff*100,1)} points) on success, but on the weighted objective it is level with both (J ratios {f(ps_.J_ratio_mean,3)} and {f(pc_.J_ratio_mean,3)}, intervals include 1)" if ps_ is not None and pc_ is not None else TBD,
    "In words: with 200 maps each success rate is known to about plus or minus 6 points, so the 20-point planner lead is real and the gaps between plain RL, straight and rule are modest",
    "This is a negative result for plain RL; it is a simulation, not a real glider"], size=14, gap=4)

# 14 observation study
s = new("Observation study: flow information helps a little",
        "Following Gunnarson, I trained plain RL agents that see only the goal, goal plus the local current, or everything. Success rises 56, 61, 65 percent: the same direction as the paper, but a small effect, nothing like 39 to 99.9 percent. Seeing the current also raised energy use, so on the objective the gain is not significant.",
        "results/e_summary.csv, e_paired.csv. 3 seeds each for (a), (b), (c); fresh maps 500000-500199.")
rows = [["Plain RL (PPO), observation", "Success [95% CI]", "Energy / straight"]]
for m, lab in (("obs_a_goal", "(a) flow-blind: goal only"), ("obs_b_goalcur", "(b) + local current"), ("obs_c_full", "(c) full: patch, map, position"), ("rl_best", "(c) + tuned, 5 seeds")):
    r_ = er(m); rows.append([lab, (pct_(r_.success_mean) + f" ± {f(r_.success_std*100,1)} " + ci_(r_)) if r_ is not None else TBD, f(r_.energy_ratio_mean, 2) if r_ is not None else TBD])
table(s, rows, 0.6, 1.4, [3.6, 3.3, 1.5], size=15, rowh=0.55)
bullets(s, 0.6, 4.4, 8.4, 2.6, [f"Same direction as Gunnarson (blind {N['E_A']}, local current {N['E_B']}, full {N['E_C']}), but a much smaller effect than their 39% to 99.9%",
        f"(b) vs (a): success +{N['E_BA']} points; the objective is slightly worse ({N['E_BA_J']}) because (b) uses more energy",
        f"(c) vs (b): success +{N['E_CB']} points; no significant gain on the objective", "Three seeds each; 200 fresh maps; (c) adds patch, position and map at once, so it is not a one-factor test"], size=14, gap=4)
bullets(s, 9.2, 1.4, 3.7, 5.2, ["Possible reasons (not tested): currents exceed the glider speed only in parts of my maps", "My steps last 10 minutes and walls end episodes",
        "Local current is the main signal; the patch and map add little here"], size=14, gap=5)

# 15 trade-off
s = new("Time-energy trade-off: real for the planner, absent for plain RL",
        "Each line is a method swept over the weight on energy. The planner moves along a clear curve by gliding shallower: slower but much cheaper. Plain RL does not move along a curve: all plain RL points cluster and are dominated by the planner.",
        "Figure: results/figures/b_pareto.png (from results/b_summary.csv, b_tradeoff.csv, b_glide.csv). First buoyancy split 400000-400199; plain RL 3 seeds per weight.")
pic(s, FIG / "b_pareto.png", 0.6, 1.35, h=5.4)
bullets(s, 7.6, 1.4, 5.3, 5.5, [
    "Each line sweeps the energy weight (0, 0.25, 1, 4, 16); lower left is better",
    f"Planner: a shallower glide when energy is weighted: {N['TR_SUMMARY'].split('; paired')[0]}",
    f"Plain RL (PPO): mean glide {N['GL_RL_MIN']} to {N['GL_RL_MAX']} degrees at every weight, so no trade-off",
    "Pre-registered trade-off test: passed by the planner and the compensated rule; no pair of plain RL weights passes",
    "Every plain RL point is slower than planner ratio 1 and uses more energy than planner ratio 0.25",
    "82 common maps, 3 plain RL seeds per weight"], size=14, gap=5)

# 16 glide evidence
s = new("Plain RL (PPO) never used the glide control",
        "The planner changes its glide by about eight degrees with the energy weight; plain RL stays at the middle of the range, about 23 degrees. My six tuning configurations did not move it, and my glide-only diagnostics did not either. So I did not apply the multi-objective method of Hayes.",
        "results/b_glide.csv, e_val_configs.csv, e_glide_criterion.csv.")
g = [["Method", "Mean glide [deg]"]]
for m, lab in (("planner_energy_r0", "Planner, weight ratio 0"), ("planner_energy_r4", "Planner, weight ratio 4"), ("rl_r0", "Plain RL (PPO), ratio 0"), ("rl_r4", "Plain RL (PPO), ratio 4"), ("rl_r16", "Plain RL (PPO), ratio 16")):
    gg = b.glide(m); g.append([lab, f(gg.glide_mean_deg, 1) if gg is not None else TBD])
table(s, g, 0.6, 1.4, [3.8, 1.9], size=14, rowh=0.5)
tb(s, 0.6, 4.55, 5.7, 0.9, "The middle of the glide range is 23.0 degrees, where an untrained policy starts.", size=14, color=ORANGE, bold=True)
bullets(s, 6.7, 1.4, 6.2, 5.5, [
    "Plain RL has a glide action and is trained on it, but its glide stays near 23 degrees at every energy weight",
    f"Six tuning variants (clip, entropy, initial noise, small networks, shaping x10, glide gain): mean glide {N['E_GL_MIN']} to {N['E_GL_MAX']} degrees in every one",
    f"The best variant gained {N['E_STD_GAIN']} validation return, less than the seed spread ({N['E_REF_STD']})",
    f"Glide-only diagnostics: the glide changed only {N['E_D_SPLIT']} and {N['E_D_DISC']} degrees between weights 0 and 4; I needed 3",
    f"The glide-only agent was worse than the rule it copies (success {N['E_SPLIT_DS']} points)",
    "So the multi-objective method of Hayes et al. was not applied; it is a next step"], size=14, gap=5)

# 17 closer look
s = new("A closer look: why the glide is hard to learn",
        "After the tuning study I looked closer, on validation maps only. I found no bug in the action path. At the main weight the glide is worth only about one to three percent of the objective, and the planner's lead is mostly route choice. The glide's learning signal is noise-dominated, and fixing the discount factor alone did not help.",
        "docs/GLIDE_IDEAS.md; results/h_*.csv (h_action_map, h_stillwater, h_fixed_glide_summary, h_glide_snr, h_discount, h_poc_val).")
if BR.gtext("docs/GLIDE_IDEAS.md") is not None:
    bullets(s, 0.6, 1.4, 12.1, 5.5, [
        "No bug in the action path: the glide action maps smoothly to speed and power, and the policy keeps exploring the glide",
        "Little to gain at the main weight: every glide between 18.9 and 23 degrees is within 0.9% of the best in still water; a perfect glide is worth about 1 to 3% of the objective on the validation maps",
        "The planner's lead is mostly route choice: the planner forced to fly 23 degrees even scores better (return 6.57, success 92%) than with a free glide (6.03, 88%)",
        "Noise: one reliable glide gradient needs roughly 189,000 to 356,000 steps at weight 1, while a PPO update uses 2,048",
        "Discount mismatch: PPO's discounted return (0.99) prefers the fastest glide (27.2 degrees) at weight 1, but I evaluate the undiscounted objective",
        "Proof of concept: discount 0.999 did not help; the glide changed 0.18 degrees between weights 0 and 4 (3 needed); one seed, 1M steps, validation maps"], size=15, gap=6)
else:
    bullets(s, 0.6, 1.4, 12.1, 3, ["TBD: the closer-look write-up was not available"], size=16)

# 18 residual prelim
s = new("Preliminary: residual RL (hybrid), one seed, 1M steps",
        "My follow-up follows Johannink: the compensated rule proposes the action and the policy learns only a bounded correction. At the main weight the hybrid beats the rule slightly on the weighted cost with equal success, but it still loses clearly to the planner. The glide-learned test is met on its letter, but the rule alone already moves the glide, so I do not claim that RL learned it. One seed and 1M steps because a restart killed the other seeds.",
        "results/i_summary.csv, i_paired.csv, i_glide.csv, i_criteria.csv; fresh maps 700000-700199; docs/WHAT_EACH_PAPER_DID.md.")
if iq.s is None or iq.c is None:
    bullets(s, 0.6, 1.4, 12.1, 3, ["TBD: results/i_*.csv not available"], size=16)
else:
    rows = [["Main weight", "Success", "Glide [deg]", "J vs compensated", "J vs planner"]]
    for m, lab in (("compensated", "Compensated rule"), ("residual_rl_hybrid", "Residual RL (hybrid)"), ("planner_energy", "Planner"), ("e_best_plain_rl", "Plain RL (PPO), earlier")):
        r_ = iq.row(1.0, m); pc = iq.pair(1.0, m, "compensated"); pp = iq.pair(1.0, m, "planner_energy")
        rows.append([lab, pct_(r_.success_mean) if r_ is not None else TBD, f(r_.glide_mean_deg, 1) if r_ is not None else TBD,
                     "1" if m == "compensated" else (f"{f(pc.J_ratio_mean,3)} {ci(pc.J_ratio_ci_lo, pc.J_ratio_ci_hi, 3)}" if pc is not None else "-"),
                     "1" if m == "planner_energy" else (f"{f(pp.J_ratio_mean,3)} {ci(pp.J_ratio_ci_lo, pp.J_ratio_ci_hi, 3)}" if pp is not None else "-")])
    table(s, rows, 0.6, 1.4, [3.1, 1.2, 1.4, 3.0, 3.0], size=14, rowh=0.5, hl=2)
    h_ = iq.crit("residual_rl_hybrid"); hc = iq.pair(1.0, "residual_rl_hybrid", "compensated"); hp = iq.pair(1.0, "residual_rl_hybrid", "planner_energy")
    bullets(s, 0.6, 4.1, 12.1, 2.9, [
        "Hybrid: the compensated rule proposes the action and a learned policy adds a bounded correction (heading +-15 degrees, glide +-4 degrees); fresh maps 700000-700199, evaluated once",
        f"At the main weight it beats the rule slightly on the weighted cost (J ratio {f(hc.J_ratio_mean,3)}) with equal success; it still loses clearly to the planner (J ratio {f(hp.J_ratio_mean,3)}, success {f(hp.success_diff*100,1)} points)" if hc is not None and hp is not None else TBD,
        f"The glide-learned test is met on its letter ({f(h_.glide_diff_deg,1)} degrees between weights 0 and 4), but the rule alone moves {f(h_.compensated_glide_diff_deg,1)} degrees; the learned shift is only {f(h_.residual_glide_shift_r0_deg,1)} and {f(h_.residual_glide_shift_r4_deg,1)} degrees: not learned",
        "Caveat: one seed and 1M steps, because a restart killed the other seeds; Hayes 2022 still not applied"], size=14, gap=4)

# 19 demo residual
dr = demo_rows("demo_residual_rl_val10006")
s = new("Demo: residual RL (hybrid) against the rule and the planner",
        "Same validation map 10006. Blue is the compensated rule, purple the energy-aware planner, green residual RL (hybrid). The hybrid starts as the rule and adds a small correction. It is one hand-picked map, not the average.",
        "File: deliverables/assets/demos/demo_residual_rl_val10006.mp4 (and .gif). Live: python deliverables/make_demo.py --kind residual --map 10006. Model: results/models/i_res_r1_s0.zip.")
movie(s, DEMOS / "demo_residual_rl_val10006.mp4", ASSETS / "frames" / "demo_residual_rl_val10006_poster.png", 0.6, 1.4, 7.4, 4.93)
bullets(s, 8.2, 1.4, 4.7, 5.5, [
    "The same hand-picked validation map (10006), not the average",
    f"Blue, compensated rule: {sv(dr.get('compensated'), 'time_h')} h, {sv(dr.get('compensated'), 'energy_kJ')} kJ",
    f"Purple, energy-aware planner: {sv(dr.get('planner_energy'), 'time_h')} h, {sv(dr.get('planner_energy'), 'energy_kJ')} kJ",
    f"Green, residual RL (hybrid): {sv(dr.get('rl'), 'time_h')} h, {sv(dr.get('rl'), 'energy_kJ')} kJ",
    "The hybrid follows the rule closely: it starts as the rule and only adds a small correction",
    "On this map it is not better than the rule; the average result is on the preliminary-result slide"], size=14, gap=4)

# 20 rerun
s = new("Residual RL (hybrid) rerun: three seeds, 2M steps",
        "I reran the residual RL hybrid with three seeds and 2 million steps at weights 0, 1 and 4. The slide shows one row per run with a plain-language note, read from the result files; the earlier one-seed result stays as preliminary. I claim glide learning only if the criteria file says so and the learned shift of the glide is not negligible.",
        "results/i2_per_run.csv, i2_summary.csv, i2_criteria.csv, docs/RESIDUAL_RUNS.md. Report Section 5.10.")
pr_ = csv("i2_per_run.csv")
if pr_ is None:
    bullets(s, 0.6, 1.4, 12.1, 5.0, ["TBD: the rerun results are not available yet", "Plan: 3 training seeds and 2M steps at energy weights 0, 1 and 4, evaluated once on fresh maps 800000-800199",
            "The result will be a table with one row per run and a one-line plain-language note for each", "I will claim glide learning only if the criteria say so and the learned shift of the glide is not negligible",
            "The earlier one-seed, 1M-step result stays as preliminary"], size=16)
else:
    doc_ = BR.gtext("docs/RESIDUAL_RUNS.md")
    cols = list(pr_.columns)[:4]
    rows = [[str(c) for c in cols] + ["Note"]] + [[f(v, 2) if isinstance(v, float) else str(v) for v in [r_[c] for c in cols]] + [BR.note_for(doc_, r_[cols[0]])[:75]] for _, r_ in pr_.head(9).iterrows()]
    table(s, rows, 0.6, 1.4, [2.6, 1.1, 1.1, 1.3, 6.0], size=14, rowh=0.42, left_cols=1)
    bullets(s, 0.6, 5.9, 12.1, 1.1, ["Glide learned? Read the criteria file and the learned-shift caveat in the report (Section 5.10)"], size=14)

# 21 conclusion
s = new("Honest conclusion and limitations",
        "Plain RL reaches 67.5 percent against 87.5 for the planner with the same information. It beats the naive heading on success, but on the energy-weighted objective it is level with straight and compensated. It never learned the glide, and the glide is worth little at the main weight. The hybrid helps slightly and is still far below the planner. The simulation is 2-D with synthetic currents and a partly assumed energy model, with no real-glider validation.",
        "Report Sections 5 and 6; docs/HANDOFF.md.")
tb(s, 0.6, 1.3, 6.0, 0.5, "What I found", size=20, color=NAVY, bold=True, font=HEAD)
FOUND = [
    f"Plain RL (PPO) {N['E_BEST']} vs planner {N['E_PL_S']}, straight {N['E_ST_S']}, compensated {N['E_CO_S']}",
    "On the weighted objective plain RL is level with straight and compensated, and clearly worse than the planner",
    "Observation study: same direction as Gunnarson, small effect",
    "The glide was never learned; at the main weight it is worth about 1 to 3%; the planner's lead is mostly route choice",
    "Residual RL (hybrid): slightly better than the rule, far below the planner; the glide dependence comes from the rule",
    "Hayes 2022 not applied because my own test failed"]
tb(s, 6.9, 1.3, 6.0, 0.5, "Limits", size=20, color=NAVY, bold=True, font=HEAD)
LIMS = ["2-D reduced model: no dive-by-dive simulation, depth-averaged currents", "Synthetic currents, not ocean-model data", "Energy model partly assumed (pump share, buoyancy, turning cost)",
        "No real-glider validation", "No mission range in km (no battery source read)", "Residual RL so far: one seed and 1M steps; longer training and other algorithms not tried"]
SZ2 = min(fit_size(FOUND, 6.0, 5.1), fit_size(LIMS, 5.9, 5.1))
bullets(s, 0.6, 1.85, 6.0, 5.1, FOUND, size=SZ2, lock=True)
bullets(s, 6.9, 1.85, 5.9, 5.1, LIMS, size=SZ2, lock=True)

# 22 next
s = new("What I would do next",
        "Fix the glide signal, test the diagnosis, then combine planner and RL. Only after a weight-dependent glide is really learned would I apply the multi-objective method of Hayes. I found the look-ahead idea of Zhang and its code but did not read or implement it.",
        "Report Section 6.")
bullets(s, 0.6, 1.4, 12.1, 5.4, [
    "Residual RL with more seeds and 2M steps, and a residual on the planner (where the gap is: route choice)",
    "A low-noise glide signal: a per-step glide reward as a labelled ablation, and judging the glide at weights 0 and 4",
    "Longer training or a convolutional network on the coarse current map",
    "Only once a weight-dependent glide is learned: the multi-objective method of Hayes et al. (one policy for all weights)",
    "A forecast-error test, and the look-ahead idea of Zhang et al. 2025 (I found the paper and its code; not read in full, not implemented)",
    "Calibration against sea-trial data and a mission range from battery data"], size=17, gap=8)

# 23 references
s = new("References",
        "Thank you. Questions.", "Full reference list with DOIs: report Section 7.")
bullets(s, 0.6, 1.4, 12.1, 5.5, [
    "Leonard & Graver (2001). Model-based feedback control of autonomous underwater gliders. IEEE J. Oceanic Eng. 26(4).",
    "Yang, Liang, Wang, Yang (2022). Optimal matching analysis of net buoyancy and pitching angle. China Ocean Eng. 36(5).",
    "Gunnarson et al. (2021). Learning efficient navigation in vortical flow fields. Nat. Commun. 12:7143.",
    "Mecanna, Loisy, Eloy (2025). A critical assessment of RL methods for microswimmer navigation. Eur. Phys. J. E 48:58.",
    "Johannink et al. (2019). Residual reinforcement learning for robot control. ICRA 2019.",
    "Braghin et al. (2026), arXiv:2607.13553; Rudnick & Cole (2011), JGR 116:C08010 (abstract only).",
    "Schulman et al. (2017) PPO, arXiv:1707.06347; Raffin et al. (2021) Stable-Baselines3, JMLR 22(268)."], size=15, gap=8)

# ------------------------------------------------------------- appendix
s = new("Appendix A1: first buoyancy-model split", "Appendix.", "results/b_summary.csv (condition b_main).", core=False)
mt = main_table(b)
rows = [mt[0]] + [r for r in mt[1:] if not r[0].startswith("Random")]
rows = [[r[0].replace("RL (PPO)", "Plain RL (PPO)") if r[0] == "RL (PPO)" else r[0]] + r[1:] for r in rows]
table(s, rows, 0.6, 1.35, [3.7, 3.2, 1.4, 1.9, 1.9], size=14, rowh=0.46, hl=5)
bullets(s, 0.6, 4.2, 12.1, 2.8, ["Fresh maps 400000-400199 (200 maps), buoyancy model, main weight; time and energy on the 91 maps every method solves",
        f"Plain RL (PPO) here is the full-observation agent with 5 seeds; success {N['RL_SUCC']} against the planner's {N['PL_SUCC']}", f"The planner on the true field reaches {pct_(priv.success_mean) if priv is not None else TBD} (labelled privileged extra)",
        "Straight line beats plain RL on the weighted objective here (ratio of plain RL to straight above 1)", "This split came first; the later split on the previous slides holds the final numbers for tuned plain RL"], size=14, gap=4)

s = new("Appendix A2: held-out double gyre", "Appendix.", "results/b_summary.csv (condition b_gyre).", core=False)
mt = main_table(b, "b_gyre")
rows = [[("Plain RL (PPO)" if r[0] == "RL (PPO)" else r[0])] + r[1:] for r in mt]
table(s, rows, 0.6, 1.35, [3.7, 3.2, 1.4, 1.9, 1.9], size=14, rowh=0.46, hl=5)
bullets(s, 0.6, 4.5, 12.1, 2.4, ["A field never seen in training: a time-varying double gyre with 2-day period", "Easier for every method; the ordering is the same: planner best, plain RL (PPO) in between, plain RL better than the compensated rule",
        "Success rates: straight 88%, compensated 87%, planner 98%, plain RL 91.9%", "Same 200 seeds as the first buoyancy split; descriptive only, no decision rule applied"], size=14, gap=4)

s = new("Appendix A3: my first (legacy) energy model", "Appendix.", "results/summary.csv, summary_all.csv.", core=False)
lt = BR.t_legacy().split("\n\n")[0].splitlines()
rows = [[c.strip() for c in l.strip("|").split("|")] for i_, l in enumerate(lt) if i_ != 1]
rows = [[("Plain RL (PPO), main" if r[0].startswith("Plain RL (PPO), main") else r[0])] + r[1:] for r in rows]
table(s, rows, 0.6, 1.35, [3.3, 3.2, 1.2, 1.4, 1.5, 1.5], size=13, rowh=0.55)
bullets(s, 0.6, 4.7, 12.1, 2.3, ["Constant speed 0.3 m/s; energy = hotel power x time + a turning term; 200 test maps and 200 confirmatory maps",
        "Plain RL (PPO) beat the straight line on success but not the planner; the ordering is the same as in the later buoyancy model", "Energy simply tracked time, so there was no real trade-off; this is why I replaced the model",
        "The stable variant (learning-rate decay and KL limit) was designed after the test result, so its first number is exploratory"], size=14, gap=4)

s = new("Appendix A4: sanity checks of the energy model", "Appendix.", "results/buoyancy_sanity.csv, buoyancy_sensitivity.csv.", core=False)
bullets(s, 0.6, 1.4, 12.1, 5.5, ["Leonard & Graver Table II reproduced within 1.6% (a code check)", "The real reference dive (1000 m and back, 5.3 km, 5.6 h) is matched by calibration; the model gives 5.66 h",
        "An independent glider (Petrel-L) cycle agrees within about 4 to 9%", "Energy per kilometre is 10.7% below the calibration figure at the nominal glide (that figure was fitted, so it is not independent)",
        "The trade-off between steep and shallow glide survives changes of the polar, depth and pump share; it shrinks with hotel load and vanishes at 3.5 W", "This checks my model against numbers in two papers; it is not a validation against a real glider"], size=16, gap=7)

out = DEL / "Presentation.pptx"
prs.save(out)
print("wrote", out)
for w_ in WARN:
    print("WARNING:", w_)
