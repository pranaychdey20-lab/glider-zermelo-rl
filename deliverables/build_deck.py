"""Build deliverables/Presentation.pptx (python-pptx) from results/*.csv. Native text and tables; figures are images from results/ or assets/.
Run: python deliverables/build_deck.py"""
from __future__ import annotations
from pathlib import Path
import re
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from common import *
import build_report as BR

NAVY, TEAL, ORANGE = RGBColor(0x12, 0x35, 0x5B), RGBColor(0x1B, 0x8A, 0x8F), RGBColor(0xE0, 0x7A, 0x1F)
LIGHT, GREY, WHITE, INK = RGBColor(0xEA, 0xF1, 0xF7), RGBColor(0x5C, 0x66, 0x70), RGBColor(255, 255, 255), RGBColor(0x1E, 0x29, 0x33)
HEAD, BODY = "Cambria", "Calibri"
W, H = Inches(13.333), Inches(7.5)
b = B()
N = BR.numbers()

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
LAY = prs.slide_layouts[5]  # title only


def tb(slide, x, y, w, h, paras, size=18, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space=6):
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = s.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    first = True
    for p in paras if isinstance(paras, list) else [paras]:
        para = tf.paragraphs[0] if first else tf.add_paragraph(); first = False
        runs = p if isinstance(p, list) else [(p, {})]
        for r in runs:
            text, o = (r, {}) if isinstance(r, str) else r
            run = para.add_run(); run.text = text
            run.font.size = Pt(o.get("size", size)); run.font.bold = o.get("bold", bold); run.font.name = o.get("font", font)
            run.font.color.rgb = o.get("color", color); run.font.italic = o.get("italic", False)
        para.alignment = align; para.space_after = Pt(space)
    return s


def card(slide, x, y, w, h, title, body, fill=LIGHT, tcolor=NAVY, size=16, bsize=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.06
    sh.fill.solid(); sh.fill.fore_color.rgb = fill; sh.line.fill.background(); sh.shadow.inherit = False
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(0.18); tf.margin_top = Inches(0.12)
    p = tf.paragraphs[0]; r = p.add_run(); r.text = title; r.font.size = Pt(size + 2); r.font.bold = True; r.font.name = HEAD; r.font.color.rgb = tcolor
    p.alignment = PP_ALIGN.LEFT
    p.space_after = Pt(4)
    for line in body if isinstance(body, list) else [body]:
        q = tf.add_paragraph(); rr = q.add_run(); rr.text = line; rr.font.size = Pt(bsize or size); rr.font.name = BODY
        rr.font.color.rgb = INK; q.space_after = Pt(4)
    return sh


SECS = [6, 16, 18, 24, 24, 16, 16, 16, 24, 26, 16, 12, 30, 14, 12, 16, 6, 8]   # seconds per main slide, total 300
CLOCK = [0, 0]


def stamp(sec):
    a, b = CLOCK[0], CLOCK[0] + sec
    CLOCK[0] = b
    return f"[{a // 60}:{a % 60:02d}-{b // 60}:{b % 60:02d}] "


def new(title, dark=False, notes="", section=None):
    s = prs.slides.add_slide(LAY)
    if dark:
        s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.35), Inches(12.1), Inches(1.0)
    t.text_frame.word_wrap = True
    t.text_frame.text = title
    for p in t.text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT
        for r in p.runs:
            r.font.size = Pt(30); r.font.bold = True; r.font.name = HEAD; r.font.color.rgb = WHITE if dark else NAVY
    t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    notes = re.sub(r"^\[\d+:\d+-\d+:\d+\]\s*", "", notes)
    if not title.startswith("Appendix") and CLOCK[1] < len(SECS):
        notes = stamp(SECS[CLOCK[1]]) + notes
        CLOCK[1] += 1
    s.notes_slide.notes_text_frame.text = notes
    return s


def pic(slide, path, x, y, w=None, h=None):
    kw = {}
    if w: kw["width"] = Inches(w)
    if h: kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)


def source(slide, text):
    tb(slide, 0.6, 7.0, 12.1, 0.35, text, size=11, color=GREY)


def table(slide, rows, x, y, w, colw, size=14, rowh=0.42, hl=None, left_cols=1):
    nr, nc = len(rows), len(rows[0])
    gs = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(rowh * nr))
    tbl = gs.table
    for j, cw in enumerate(colw):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(rowh)
        for j, v in enumerate(row):
            c = tbl.cell(i, j); c.text = ""
            p = c.text_frame.paragraphs[0]; r = p.add_run(); r.text = v
            r.font.size = Pt(size); r.font.name = BODY; r.font.bold = (i == 0 or (hl is not None and i == hl))
            r.font.color.rgb = WHITE if i == 0 else INK
            p.alignment = PP_ALIGN.LEFT if j < left_cols else PP_ALIGN.RIGHT
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid(); c.fill.fore_color.rgb = NAVY if i == 0 else (RGBColor(0xDC, 0xEE, 0xEE) if hl == i else (LIGHT if i % 2 else WHITE))
    return gs


pct_ = BR.pct
rl, st, co, pl = (bs_ for bs_ in (b.row("b_main", "rl"), b.row("b_main", "straight"), b.row("b_main", "compensated"), b.row("b_main", "planner_energy")))
FIG = RES / "figures"

# 1 ---------------------------------------------------------------- title
s = new("", dark=True, notes="[0:00-0:08] Title. I studied whether a learned policy can steer an underwater glider through ocean currents better than simple and classical methods. This is a simulation study.")
tb(s, 0.8, 1.6, 11.7, 2.2, "Can a learned policy steer an underwater glider through ocean currents?", size=44, color=WHITE, bold=True, font=HEAD)
tb(s, 0.8, 4.1, 11.7, 1.0, "Energy-aware reinforcement learning versus classical planning in a simulated ocean", size=24, color=RGBColor(0xCA, 0xDC, 0xFC))
tb(s, 0.8, 5.6, 11.7, 0.9, ["Presented by: ____________________   Course / supervisor: ____________________",
                            "Simulation study; nothing here is validated against a real glider"], size=16, color=RGBColor(0xCA, 0xDC, 0xFC))

# 2 ---------------------------------------------------------------- problem
s = new("The problem: slow robot, fast currents, small battery", notes="[0:08-0:28] Plain words: an underwater glider moves at about a quarter of a metre per second. Ocean currents can be as fast. The battery is limited. So the route matters, and the question is whether a computer can learn a good route by trial and error, compared with a simple rule or a classical route planner.")
card(s, 0.6, 1.7, 3.9, 3.6, "Slow", ["Glider speed is about 0.25 to 0.3 m/s.", "A 30 km trip takes more than a day."], size=20)
card(s, 4.7, 1.7, 3.9, 3.6, "Pushed around", ["Eddies and jets move the water at up to 0.5 m/s.", "Pointing at the goal can carry the glider away."], size=20)
card(s, 8.8, 1.7, 3.9, 3.6, "Energy-limited", ["Buoyancy pump and electronics run on a battery.", "A faster glide costs more energy per kilometre."], size=20)
tb(s, 0.6, 5.6, 12.1, 1.2, "Question: can reinforcement learning (RL) beat a straight heading and a classical planner on time and energy?", size=24, color=NAVY, bold=True, font=HEAD)

# 3 ---------------------------------------------------------------- glider and currents
s = new("What a glider is, and why currents decide the route", notes="[0:28-0:50] A glider has no propeller. It changes its buoyancy and glides in a saw-tooth path. Its steady speed is set by the glide angle. I generate currents from a stream function, which makes them divergence-free, and I use eddies, jets and a double gyre that is only used for testing.")
pic(s, ASSETS / "fig_fields.png", 0.6, 1.5, w=7.6)
tb(s, 8.5, 1.6, 4.3, 4.8, [[("No propeller", {"bold": True, "color": NAVY})], "Buoyancy changes make it dive and climb; wings turn that into forward motion.",
                           [("Currents from a stream function", {"bold": True, "color": NAVY})], "u = ∂ψ/∂y, v = −∂ψ/∂x, so the flow is divergence-free (checked numerically).",
                           [("Three field types", {"bold": True, "color": NAVY})], "Eddies, a meandering jet, and a double gyre held out for testing."], size=17)
source(s, "Figure: deliverables/assets/fig_fields.png (generated by deliverables/diagrams/make_diagrams.py)")

# 4 ---------------------------------------------------------------- literature
s = new("Literature gap: what four papers did", notes="[0:50-1:18] Four papers I read in full. I implemented three of them: Leonard and Graver, Gunnarson and Mecanna, with Yang as support. Leonard and Graver give the glider physics. Gunnarson showed that sensing the local current is what lets RL navigate, and that RL stayed slower than a planner that knows the whole flow. Mecanna showed PPO works only with a careful recipe and should be compared with a strong local heuristic. Braghin found the same observation ordering in a double gyre. The gap: no open, energy-aware glider benchmark with classical planners on paired maps.")
rows = [["Paper", "What it did, in plain words", "What I took"],
        ["Leonard & Graver 2001", "Worked out how a glider's speed follows from its glide angle", "Speed vs angle; energy model"],
        ["Gunnarson et al. 2021", "RL swimmer in a wake; knowing the local flow made the difference (39% blind vs 99.9%)", "Observation study; planner gap"],
        ["Mecanna et al. 2025", "Tuned PPO matches a smart local heuristic; weaker RL does not", "PPO recipe; local baseline"],
        ["Braghin et al. 2026", "RL in a double gyre; short flow memory helped most (~49% to ~71%)", "Same ordering; held-out gyre"]]
table(s, rows, 0.6, 1.6, 12.1, [2.9, 6.1, 3.1], size=15, rowh=0.8, left_cols=3)
tb(s, 0.6, 5.85, 12.1, 1.1, ["Implemented: Leonard & Graver, Gunnarson, Mecanna (Yang 2022 supporting). Gap: no open, CPU-reproducible glider benchmark with classical planners and confidence intervals on paired maps; I do not claim a first RL glider planner."], size=16, color=NAVY, bold=True)
source(s, "Read in full: these four plus Yang et al. 2022 (parts). All other papers: abstracts only. See report Section 1.")

# 5 ---------------------------------------------------------------- model
s = new("The model: currents, glide and energy", notes="[1:18-1:46] The glider is a point moving at its through-water speed plus the current, integrated with a second-order Runge-Kutta rule every ten minutes. Its steady-glide speed comes from the Leonard and Graver polar, calibrated to a real dive: one thousand metres and back in 5.3 kilometres. Energy per cycle is hotel power times time plus pump energy. A steeper glide is faster but costs more energy per kilometre, which is the time-energy trade-off.")
pic(s, ASSETS / "fig_glide_polar.png", 0.6, 1.6, w=6.6)
card(s, 7.5, 1.6, 5.3, 1.45, "Motion", ["ẋ = V cos h + u,  ẏ = V sin h + v  (RK2, 10-min steps)"], size=17)
card(s, 7.5, 3.2, 5.3, 1.45, "Glide (Leonard & Graver)", ["Glide angle 18.9° to 27.2° sets speed " + f"{N['VH_LO']} to {N['VH_HI']} m/s"], size=17)
card(s, 7.5, 4.8, 5.3, 1.45, "Energy", [f"E = hotel power × time + pump; {N['KJKM_LO']} to {N['KJKM_HI']} kJ/km"], size=17)
tb(s, 0.6, 5.2, 6.6, 1.5, "Steeper glide: faster, but more energy per km.", size=22, color=ORANGE, bold=True, font=HEAD)
source(s, "Partly assumed parameters (hotel load, pump share, buoyancy) are listed in report Table 2. Not validated against a real glider.")

# 5b --------------------------------------------------------------- two kinds of RL
s = new("Two kinds of RL in this work", notes="I use two kinds of RL and name them everywhere. Plain RL, trained with PPO: the network outputs the heading change and the glide angle itself and learns everything from scratch. It has a glide action and is trained on it, but it ignores it; its glide stays near 23 degrees. Residual RL, a hybrid: the compensated rule proposes the action and a small learned correction is added.")
rows = [["", "Plain RL (PPO)", "Residual RL (hybrid)"],
        ["Network outputs", "heading change and glide angle itself", "a small correction added to the compensated rule"],
        ["Starts from", "random policy (glide at 23° midpoint)", "the rule itself (correction starts at zero)"],
        ["Seeds, steps", "5 seeds, 2M steps", "preliminary: 1 seed, 1M; rerun: 3 seeds, 2M"],
        ["Glide", "has a glide action, trained on it, ignores it (about 23°)", "rule's glide plus a bounded correction (±4°)"],
        ["Strength", "learns from scratch; higher success than the rule", "starts sensible; small gain over the rule on the weighted cost"],
        ["Weakness", "ignores the glide; far below the planner", "limited by the rule; far below the planner"]]
table(s, rows, 0.6, 1.6, 12.1, [2.2, 4.9, 5.0], size=15, rowh=0.7, left_cols=3)
source(s, "Report Section 3.5 (comparison table).")

# 6 ---------------------------------------------------------------- controllers
s = new("Three controllers, plus the learner, on the same maps", notes="[1:46-2:08] The straight-line controller points at the goal. The current-compensated heuristic uses only the local current. The Dijkstra planner plans on the same coarse map the learner sees and can also choose its glide. The plain RL (PPO) policy is trained with PPO. All four run in the same environment on the same maps.")
pic(s, ASSETS / "diag_control_loop.png", 0.6, 1.5, w=7.4)
card(s, 8.3, 1.5, 4.5, 1.45, "Straight line", ["Nose at the goal; no flow knowledge"], size=17)
card(s, 8.3, 3.05, 4.5, 1.45, "Compensated", ["Cancels the local cross-current; picks a glide"], size=17)
card(s, 8.3, 4.6, 4.5, 1.45, "Planner (Dijkstra)", ["Plans on the 11×11 coarse map; same glide options"], size=17)
tb(s, 0.6, 5.3, 7.4, 1.4, "Same map for the learner and the planner: a fair comparison.", size=20, color=NAVY, bold=True, font=HEAD)

# 7 ---------------------------------------------------------------- plain RL (PPO) method
s = new("The plain RL (PPO) method, and what each paper taught", notes="[2:08-2:30] PPO with a 128 by 128 network, 2 million steps, 8 parallel environments. From Mecanna: normalise observations, decay the learning rate, cap the KL step, select the best checkpoint on validation maps, use several seeds. From Gunnarson: reward is minus time plus progress shaping plus a goal bonus, and the observation study. The reward adds an energy term.")
card(s, 0.6, 1.6, 5.9, 2.4, "From Mecanna et al.", ["Observation normalisation, LR decay, target KL 0.02", "Best checkpoint on validation maps; 5 seeds", "Compare with a local heuristic"], size=19)
card(s, 6.8, 1.6, 5.9, 2.4, "From Gunnarson et al.", ["Reward: −time + progress shaping + goal bonus", "Observation study: blind vs local current vs full", "Expect a gap to the global planner"], size=19)
card(s, 0.6, 4.2, 5.9, 2.4, "Observation and action", ["305 numbers: goal frame, local current, 5×5 patch, 11×11 coarse map", "Action: heading change and glide angle"], size=19)
card(s, 6.8, 4.2, 5.9, 2.4, "Training", ["PPO, 128×128, 2 M steps, 8 environments, CPU", "5 seeds at the main weight, 3 at others"], size=19)

# 8 ---------------------------------------------------------------- DEMO
s = new("Demo: straight line, planner and tuned plain RL (PPO) on one map", notes="[2:30-2:58] Press play. This is the buoyancy model, map 10006, with the best tuned plain RL (PPO) agent. Red is the straight line, purple the energy-aware planner, green the learned policy. If the video does not play, open the file in results/figures or run the command in HOWTOUSE.")
mp4 = ASSETS / "demos" / "demo_plain_rl_val10006.mp4"
poster = ASSETS / "frames" / "demo_plain_rl_val10006_poster.png"
s.shapes.add_movie(str(mp4), Inches(0.6), Inches(1.5), Inches(7.8), Inches(5.2), poster_frame_image=str(poster), mime_type="video/mp4")
tb(s, 8.7, 1.5, 4.1, 5.2, [[("Red", {"bold": True, "color": RGBColor(0xC0, 0x30, 0x30)}), " straight line"],
                           [("Purple", {"bold": True, "color": RGBColor(0x8E, 0x44, 0xAD)}), " energy-aware planner"],
                           [("Green", {"bold": True, "color": RGBColor(0x2E, 0x8B, 0x4B)}), " plain RL (PPO), best tuned"],
                           "Buoyancy model; map 10006 (validation); plain RL (PPO) model results/models/e_best_tune_std_s0.zip.",
                           [("Fallback file:", {"bold": True}), " deliverables/assets/demos/demo_plain_rl_val10006.mp4 (and .gif)"],
                           [("Live:", {"bold": True}), " see HOWTOUSE.md"]], size=16)

# 9 ---------------------------------------------------------------- results table
s = new("Results: the planner wins; tuned plain RL (PPO) beats only the naive heading", notes="[2:58-3:26] Final test on 200 fresh maps, seeds 500000 to 500199, evaluated once. Planner with the same information 87.5 percent success. Tuned plain RL (PPO) 67.5 percent with 5 seeds, straight 57.5, compensated 54.5. On the pre-registered objective plain RL (PPO) is level with straight and compensated and clearly worse than the planner. A negative result, reported as such.")
rows = [["Method", "Success [95% CI]", "Time [h]", "Energy [kJ]", "Energy / straight"]]
for m, lab in (("straight", "Straight line"), ("compensated", "Current-compensated"), ("planner_energy", "Planner, energy-aware"), ("planner_time", "Planner, time only"), ("rl_best", "Plain RL (PPO), best tuned (5 seeds)")):
    r_ = BR.e.row(m)
    if r_ is None:
        rows.append([lab] + [TBD] * 4); continue
    sd = f" ± {f(r_.success_std*100,1)}" if r_.n_seeds > 1 else ""
    rows.append([lab, pct_(r_.success_mean) + sd + " " + ci(r_.success_ci_lo, r_.success_ci_hi, 1, True), f(r_.time_h_mean, 1), f(r_.energy_kJ_mean, 1), f(r_.energy_ratio_mean, 2)])
table(s, rows, 0.6, 1.6, 12.1, [3.7, 3.2, 1.4, 1.8, 2.0], size=16, rowh=0.65, hl=5)
tb(s, 0.6, 5.7, 12.1, 1.1, f"Planner vs tuned plain RL (PPO): success {N['E_PL_DS']} points higher; objective ratio {N['E_PL_J']}. Plain RL (PPO) vs straight and vs compensated: no significant difference on the objective.", size=18, color=NAVY, bold=True)
source(s, "Source: results/e_summary.csv, e_paired.csv. Fresh maps 500000-500199, buoyancy model, main weight. Time and energy on maps all methods solve.")

# 9b --------------------------------------------------------------- observation study
s = new("Observation study (Gunnarson): more flow information helps a little", notes="[3:26-3:48] Following Gunnarson, I trained agents that see only the goal, goal plus local current, or everything. Success rises 56, 61, 65 percent, the same direction as the paper but a small effect, nothing like 39 to 100 percent. Adding the current also raised energy use, so on the objective the gain is not significant.")
rows = [["Plain RL (PPO), observation", "Success [95% CI]", "Energy / straight"]]
for m, lab in (("obs_a_goal", "(a) flow-blind: goal only"), ("obs_b_goalcur", "(b) + local current"), ("obs_c_full", "(c) full: patch, map, position"), ("rl_best", "(c) + tuned, 5 seeds")):
    r_ = BR.e.row(m)
    rows.append([lab, (pct_(r_.success_mean) + f" ± {f(r_.success_std*100,1)} " + ci(r_.success_ci_lo, r_.success_ci_hi, 1, True)) if r_ is not None else TBD, f(r_.energy_ratio_mean, 2) if r_ is not None else TBD])
table(s, rows, 0.6, 1.7, 7.4, [3.4, 2.7, 1.3], size=16, rowh=0.7)
tb(s, 8.4, 1.7, 4.4, 4.5, [[("Same direction as the paper", {"bold": True, "color": NAVY}), ", much smaller steps."],
                           [("(b) vs (a): ", {"bold": True, "color": NAVY}), f"success {N['E_BA']} points"],
                           [("(c) vs (b): ", {"bold": True, "color": NAVY}), f"success {N['E_CB']} points; no significant gain on the objective"],
                           "Reasons not tested: currents exceed glider speed only in parts of the maps; 10-minute steps."], size=16)
source(s, "Source: results/e_summary.csv, e_paired.csv. 3 seeds each for (a), (b), (c). Gunnarson et al. 2021: 39% blind vs 99.9% with velocity.")

# 10 --------------------------------------------------------------- trade-off figure
s = new("Time-energy trade-off: real for the planner, absent for plain RL (PPO)", notes="[3:48-4:06] Each line is a method swept over the weight on energy. The planner moves along a clear curve by gliding shallower: slower but much cheaper. Plain RL (PPO) does not move along a curve: all plain RL (PPO) points cluster and are dominated by the planner.")
pic(s, FIG / "b_pareto.png", 0.6, 1.4, h=5.5)
tb(s, 8.6, 1.6, 4.2, 4.8, [[("Planner: ", {"bold": True, "color": NAVY}), "shallower glide when energy is weighted: " + N["TR_SUMMARY"].split("; paired")[0] + "."],
                           [("plain RL (PPO): ", {"bold": True, "color": NAVY}), f"glide stays near {N['GL_RL_MIN']} to {N['GL_RL_MAX']}° at every weight, so no trade-off."],
                           [("Trade-off test: ", {"bold": True, "color": NAVY}), "passed by planner and compensated; failed by every plain RL (PPO) weight pair."]], size=16)
source(s, "Figure: results/figures/b_pareto.png. Common maps only; plain RL (PPO) = 3 seeds per weight.")

# 11 --------------------------------------------------------------- diagnosis
s = new("The glide is hard to learn, and matters little at the main weight", notes="The planner changes its glide by about eight degrees with the energy weight; my plain RL (PPO) policy stays at the middle of the range, about 23 degrees. My six tuning configurations did not move it. So I looked closer, on validation maps only. I found no bug in the action path. At the main weight a perfect glide is worth only about 1 to 3 percent of the objective, and the planner's lead is mostly route choice. The glide's learning signal is noise-dominated, and fixing the discount factor alone did not help. The multi-objective method of Hayes was not applied because my pre-registered glide-learned criterion failed.")
g = [["Method", "Mean glide [deg]"]]
for m, lab in (("planner_energy_r0", "Planner, weight ratio 0"), ("planner_energy_r4", "Planner, weight ratio 4"), ("rl_r0", "plain RL (PPO), weight ratio 0"), ("rl_r4", "plain RL (PPO), weight ratio 4"), ("rl_r16", "plain RL (PPO), weight ratio 16")):
    gg = b.glide(m); g.append([lab, f(gg.glide_mean_deg, 1) if gg is not None else TBD])
table(s, g, 0.6, 1.6, 5.6, [3.8, 1.8], size=16, rowh=0.5)
tb(s, 0.6, 4.8, 5.6, 0.6, "Midpoint of the glide range: 23.0°", size=20, color=ORANGE, bold=True, font=HEAD)
tb(s, 0.6, 5.5, 5.6, 1.3, f"Six tuning configurations: mean glide {N['E_GL_MIN']} to {N['E_GL_MAX']}° in every one. Glide changed {N['E_D_SPLIT']}° and {N['E_D_DISC']}° between weights 0 and 4 (needs 3°); so I did not apply Hayes et al.", size=15)
if BR.gtext("docs/GLIDE_IDEAS.md") is not None:
    card(s, 6.6, 1.6, 6.2, 5.1, "A closer look (validation maps only)", [
        "• No bug in the action path",
        "• Perfect glide is worth only about 1-3% of the objective at the main weight",
        "• The planner's lead is mostly route choice, not glide",
        "• The glide's learning signal is noise-dominated (about 200,000+ steps for one reliable gradient)",
        "• Fixing the discount alone did not help (0.18° vs 3° needed)"], size=16)
else:
    card(s, 6.6, 1.6, 6.2, 5.1, "A closer look", ["TBD: docs/GLIDE_IDEAS.md not available"], size=16)
source(s, "Source: results/b_glide.csv, e_val_configs.csv, e_glide_criterion.csv, docs/GLIDE_IDEAS.md, results/h_*.csv. Longer training and other algorithms were not tried.")

# 11b -------------------------------------------------------------- residual RL
s = new("Preliminary: residual RL (hybrid), 1 seed, 1M steps", notes="My follow-up follows Johannink 2019: the compensated rule proposes the action and the policy learns only a bounded correction. At the main weight the hybrid beats the rule slightly on the weighted cost, with equal success, but it still loses clearly to the planner. The glide-learned test is met on its letter, but the rule alone already moves the glide, so I do not claim plain RL (PPO) learned it. One seed, 1M steps, because a restart killed the other seeds.")
tb(s, 0.6, 1.3, 12.1, 0.5, "Hybrid: the rule proposes, the policy corrects (Johannink et al. 2019).", size=18, color=TEAL, bold=True, font=HEAD)
ii = BR.iq
if ii.s is None or ii.c is None:
    card(s, 0.6, 2.0, 12.1, 3.0, "TBD", ["Results from results/i_*.csv are not available yet.", "The outcome is read from those files when the deck is regenerated."], fill=RGBColor(0xFD, 0xEF, 0xE3), size=22)
else:
    rows = [["Main weight", "Success", "Glide [deg]", "J vs compensated", "J vs planner"]]
    for m, lab in (("compensated", "Compensated rule"), ("residual_rl_hybrid", "Residual hybrid"), ("planner_energy", "Planner"), ("e_best_plain_rl", "Plain RL (PPO) (earlier)")):
        r_ = ii.row(1.0, m); pc = ii.pair(1.0, m, "compensated"); pp = ii.pair(1.0, m, "planner_energy")
        rows.append([lab, pct_(r_.success_mean) if r_ is not None else TBD, f(r_.glide_mean_deg, 1) if r_ is not None else TBD,
                     "1" if m == "compensated" else (f"{f(pc.J_ratio_mean,3)} {ci(pc.J_ratio_ci_lo, pc.J_ratio_ci_hi, 3)}" if pc is not None else "-"),
                     "1" if m == "planner_energy" else (f"{f(pp.J_ratio_mean,3)} {ci(pp.J_ratio_ci_lo, pp.J_ratio_ci_hi, 3)}" if pp is not None else "-")])
    table(s, rows, 0.6, 1.9, 7.6, [2.0, 1.0, 1.1, 1.8, 1.7], size=13, rowh=0.55, hl=2)
    h_ = ii.crit("residual_rl_hybrid")
    card(s, 8.5, 1.9, 4.3, 4.9, "Honest reading", [
        "Beats the rule a little at the main weight; loses clearly to the planner; no win at any weight.",
        f"Glide differs {f(h_.glide_diff_deg,1)}° between weights 0 and 4 (test met), but the rule alone moves {f(h_.compensated_glide_diff_deg,1)}°; learned shift {f(h_.residual_glide_shift_r0_deg,1)}° / {f(h_.residual_glide_shift_r4_deg,1)}°. Not learned.",
        "One seed, 1M steps (a restart killed the other seeds)."], size=14)
    tb(s, 0.6, 5.2, 7.6, 1.5, "Fresh maps 700000-700199, evaluated once. Hayes 2022 still not applied.", size=16, color=NAVY, bold=True)
source(s, "Source: results/i_summary.csv, i_paired.csv, i_criteria.csv, docs/WHAT_EACH_PAPER_DID.md.")

# 11c -------------------------------------------------------------- residual RL rerun
s = new("Residual RL (hybrid) rerun: 3 seeds, 2M steps", notes="I reran the residual RL hybrid with three seeds and 2 million steps at weights 0, 1 and 4. The slide shows one row per run with a plain-language note, read from the result files; the earlier one-seed result stays as preliminary. I claim glide learning only if the criteria file says so and the learned shift of the glide is not negligible.")
pr_ = csv("i2_per_run.csv")
if pr_ is None:
    card(s, 0.6, 1.8, 12.1, 3.0, "TBD", ["Results from results/i2_per_run.csv are not available yet.", "The earlier one-seed result is kept as preliminary (previous slide)."], fill=RGBColor(0xFD, 0xEF, 0xE3), size=22)
else:
    doc_ = BR.gtext("docs/RESIDUAL_RUNS.md")
    cols = list(pr_.columns)[:5]
    rows = [[str(c) for c in cols] + ["Note"]] + [[f(v, 2) if isinstance(v, float) else str(v) for v in [r_[c] for c in cols]] + [BR.note_for(doc_, r_[cols[0]])[:90]] for _, r_ in pr_.head(10).iterrows()]
    cw = [1.9, 1.1, 1.1, 1.1, 1.1, 5.8]
    table(s, rows, 0.6, 1.6, 12.1, cw, size=11, rowh=0.42, left_cols=1)
    cr_ = csv("i2_criteria.csv")
    tb(s, 0.6, 6.3, 12.1, 0.6, "Glide learned? Read the criteria file and the learned-shift caveat (report Section 5.10).", size=14, color=NAVY, bold=True)
source(s, "Source: results/i2_per_run.csv, i2_summary.csv, i2_criteria.csv, docs/RESIDUAL_RUNS.md.")

# 12 --------------------------------------------------------------- conclusion
s = new("Honest conclusion and limitations", notes="Tuned plain RL (PPO) reaches 67.5 percent against 87.5 for the planner with the same information. It beats the naive heading on success, but on the energy-weighted objective it is level with straight and compensated. It never learned the glide, and a closer look shows the glide is worth little at the main weight. The simulation is 2-D with synthetic currents and a partly assumed energy model, with no real-glider validation.")
card(s, 0.6, 1.6, 6.0, 4.9, "What I found", [f"Tuned plain RL (PPO) {N['E_BEST']} vs planner {N['E_PL_S']}, straight {N['E_ST_S']}, compensated {N['E_CO_S']}", "Level with straight and compensated on the weighted objective", "Observation study: same direction as Gunnarson, small effect", "Glide never learned; little to gain at the main weight; planner's lead is mostly route choice", "Residual hybrid: a little better than the rule, still far below the planner; weight-dependent glide comes from the rule", "Hayes not applied"], size=17)
card(s, 6.9, 1.6, 5.9, 4.9, "Limits", ["2-D reduced model", "Synthetic currents", "Energy model partly assumed", "No real-glider validation", "No mission range (no battery source read)"], fill=RGBColor(0xFD, 0xEF, 0xE3), size=17)

# 13 --------------------------------------------------------------- next
s = new("What I would do next", notes="[4:50-4:56] Fix the glide signal, then combine the planner and residual RL (hybrid), and only then the multi-objective method.")
card(s, 0.6, 1.7, 3.9, 4.4, "Fix the glide signal", ["Longer training, CNN on the map", "Hayes et al.: one policy for all weights (not done)"], size=20)
card(s, 4.7, 1.7, 3.9, 4.4, "Combine", ["More residual-RL variants (hybrid)", "Look-ahead idea of Zhang 2025: found with its code, not read in full, not implemented"], size=20)
card(s, 8.8, 1.7, 3.9, 4.4, "Make it real", ["Calibrate with sea-trial data", "Mission range from battery data"], size=22)

# 14 --------------------------------------------------------------- references
s = new("References", notes="[4:56-5:00] Thank you. Questions.")
refs = ["[1] Leonard & Graver (2001). Model-based feedback control of autonomous underwater gliders. IEEE J. Oceanic Eng. 26(4).",
        "[2] Yang, Liang, Wang, Yang (2022). Optimal matching analysis of net buoyancy and pitching angle. China Ocean Eng. 36(5).",
        "[3] Gunnarson et al. (2021). Learning efficient navigation in vortical flow fields. Nat. Commun. 12:7143.",
        "[4] Mecanna, Loisy, Eloy (2025). A critical assessment of RL methods for microswimmer navigation. Eur. Phys. J. E 48:58.",
        "[5] Braghin et al. (2026). arXiv:2607.13553.",
        "[6] Rudnick & Cole (2011). On sampling the ocean using underwater gliders. JGR 116:C08010 (abstract only).",
        "[7] Schulman et al. (2017) PPO, arXiv:1707.06347; Raffin et al. (2021) Stable-Baselines3, JMLR 22(268)."]
tb(s, 0.6, 1.5, 12.1, 5.2, refs, size=16, space=10)

# appendix ---------------------------------------------------------
s = new("Appendix A1: evaluation protocol", notes="Appendix. Splits and statistics.")
pic(s, ASSETS / "diag_eval_protocol.png", 0.6, 1.6, w=12.1)
tb(s, 0.6, 5.7, 12.1, 1.0, "Paired maps; 95% bootstrap CIs over maps; plain RL (PPO) as mean ± std over training seeds; test maps used once.", size=18)

s = new("Appendix A1b: buoyancy-model headline (first fresh split)", notes="Appendix.")
mt = main_table(b); table(s, [mt[0]] + [r for r in mt[1:] if not r[0].startswith("Random")], 0.6, 1.6, 12.1, [3.7, 2.9, 1.4, 1.9, 2.2], size=15, rowh=0.62, hl=5)
source(s, "Source: results/b_summary.csv. Fresh maps 400000-400199, buoyancy model, plain RL (PPO) = untuned-recipe full observation, 5 seeds.")

s = new("Appendix A2: held-out double gyre", notes="Appendix.")
mt = main_table(b, "b_gyre"); table(s, mt, 0.6, 1.6, 12.1, [3.7, 2.9, 1.4, 1.9, 2.2], size=15, rowh=0.62, hl=5)
source(s, "Source: results/b_summary.csv, condition b_gyre. Field never seen in training.")

s = new("Appendix A3: my first (legacy) energy model", notes="Appendix.")
lt = BR.t_legacy().split("\n\n")[0].splitlines()
rows = [[c.strip() for c in l.strip("|").split("|")] for i, l in enumerate(lt) if i != 1]
table(s, rows, 0.6, 1.6, 12.1, [2.8, 3.3, 1.2, 1.5, 1.6, 1.7], size=13, rowh=0.62)
source(s, "Source: results/summary.csv, summary_all.csv. The simpler legacy energy model was replaced because energy tracked time.")

s = new("Appendix A4: sanity checks of the energy model", notes="Appendix.")
tb(s, 0.6, 1.6, 12.1, 4.8, ["• Leonard & Graver Table II reproduced within 1.6% (code check).", "• Rudnick & Cole reference cycle matched by calibration (5.66 h vs 5.6 h).",
                            "• Independent Petrel-L cycle within about 4 to 9%.", "• Energy per km 10.7% below Yang Fig. 10a at nominal glide (fitted, not independent).",
                            "• Trade-off survives polar, depth and pump-share changes; vanishes at a 3.5 W hotel load.", "• This is a check against numbers in two papers, not a validation against a real glider."], size=20, space=12)
source(s, "Source: results/buoyancy_sanity.csv, buoyancy_sensitivity.csv.")

s = new("Appendix A5: residual-hybrid demo", notes="Appendix.")
s.shapes.add_movie(str(ASSETS / "demos" / "demo_residual_rl_val10006.mp4"), Inches(0.6), Inches(1.5), Inches(7.8), Inches(5.2), poster_frame_image=str(ASSETS / "frames" / "demo_residual_rl_val10006_poster.png"), mime_type="video/mp4")
tb(s, 8.7, 1.5, 4.1, 5.2, ["Compensated rule, energy-aware planner and residual RL (hybrid) on map 10006.", "File: deliverables/assets/demos/demo_residual_rl_val10006.mp4 (and .gif).", "Live: python deliverables/make_demo.py --kind residual --map 10006"], size=14)

out = DEL / "Presentation.pptx"
prs.save(out)
print("wrote", out)
