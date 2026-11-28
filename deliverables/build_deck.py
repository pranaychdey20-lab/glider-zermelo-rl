"""Build deliverables/Presentation.pptx (python-pptx) from results/*.csv. Native text and tables; figures are images from results/ or assets/.
Run: python deliverables/build_deck.py"""
from __future__ import annotations
from pathlib import Path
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


rl, st, co, pl = (bs_ for bs_ in (b.row("b_main", "rl"), b.row("b_main", "straight"), b.row("b_main", "compensated"), b.row("b_main", "planner_energy")))
FIG = RES / "figures"

# 1 ---------------------------------------------------------------- title
s = new("", dark=True, notes="[0:00-0:10] Title. I studied whether a learned policy can steer an underwater glider through ocean currents better than simple and classical methods. This is a simulation study.")
tb(s, 0.8, 1.6, 11.7, 2.2, "Can a learned policy steer an underwater glider through ocean currents?", size=44, color=WHITE, bold=True, font=HEAD)
tb(s, 0.8, 4.1, 11.7, 1.0, "Energy-aware reinforcement learning versus classical planning in a simulated ocean", size=24, color=RGBColor(0xCA, 0xDC, 0xFC))
tb(s, 0.8, 5.6, 11.7, 0.9, ["Presented by: ____________________   Course / supervisor: ____________________",
                            "Simulation study; nothing here is validated against a real glider"], size=16, color=RGBColor(0xCA, 0xDC, 0xFC))

# 2 ---------------------------------------------------------------- problem
s = new("The problem: slow robot, fast currents, small battery", notes="[0:10-0:35] Plain words: an underwater glider moves at about a quarter of a metre per second. Ocean currents can be as fast. The battery is limited. So the route matters, and the question is whether a computer can learn a good route by trial and error, compared with a simple rule or a classical route planner.")
card(s, 0.6, 1.7, 3.9, 3.6, "Slow", ["Glider speed is about 0.25 to 0.3 m/s.", "A 30 km trip takes more than a day."], size=20)
card(s, 4.7, 1.7, 3.9, 3.6, "Pushed around", ["Eddies and jets move the water at up to 0.5 m/s.", "Pointing at the goal can carry the glider away."], size=20)
card(s, 8.8, 1.7, 3.9, 3.6, "Energy-limited", ["Buoyancy pump and electronics run on a battery.", "A faster glide costs more energy per kilometre."], size=20)
tb(s, 0.6, 5.6, 12.1, 1.2, "Question: can reinforcement learning (RL) beat a straight heading and a classical planner on time and energy?", size=24, color=NAVY, bold=True, font=HEAD)

# 3 ---------------------------------------------------------------- glider and currents
s = new("What a glider is, and why currents decide the route", notes="[0:35-1:00] A glider has no propeller. It changes its buoyancy and glides in a saw-tooth path. Its steady speed is set by the glide angle. I generate currents from a stream function, which makes them divergence-free, and I use eddies, jets and a double gyre that is only used for testing.")
pic(s, ASSETS / "fig_fields.png", 0.6, 1.5, w=7.6)
tb(s, 8.5, 1.6, 4.3, 4.8, [[("No propeller", {"bold": True, "color": NAVY})], "Buoyancy changes make it dive and climb; wings turn that into forward motion.",
                           [("Currents from a stream function", {"bold": True, "color": NAVY})], "u = ∂ψ/∂y, v = −∂ψ/∂x, so the flow is divergence-free (checked numerically).",
                           [("Three field types", {"bold": True, "color": NAVY})], "Eddies, a meandering jet, and a double gyre held out for testing."], size=17)
source(s, "Figure: deliverables/assets/fig_fields.png (generated by deliverables/diagrams/make_diagrams.py)")

# 4 ---------------------------------------------------------------- literature
s = new("Literature gap: what four papers did", notes="[1:00-1:30] Four papers I read in full. Leonard and Graver give the glider physics. Gunnarson showed that sensing the local current is what lets RL navigate, and that RL stayed slower than a planner that knows the whole flow. Mecanna showed PPO works only with a careful recipe and should be compared with a strong local heuristic. Braghin found the same observation ordering in a double gyre. The gap: no open, energy-aware glider benchmark with classical planners on paired maps.")
rows = [["Paper", "What it did, in plain words", "What I took"],
        ["Leonard & Graver 2001", "Worked out how a glider's speed follows from its glide angle", "Speed vs angle; energy model"],
        ["Gunnarson et al. 2021", "RL swimmer in a wake; knowing the local flow made the difference (39% blind vs 99.9%)", "Observation study; planner gap"],
        ["Mecanna et al. 2025", "Tuned PPO matches a smart local heuristic; weaker RL does not", "PPO recipe; local baseline"],
        ["Braghin et al. 2026", "RL in a double gyre; short flow memory helped most (~49% to ~71%)", "Same ordering; held-out gyre"]]
table(s, rows, 0.6, 1.6, 12.1, [2.9, 6.1, 3.1], size=15, rowh=0.8, left_cols=3)
tb(s, 0.6, 5.9, 12.1, 1.0, "Gap: no open, CPU-reproducible benchmark with glider-scale energy, classical planners and confidence intervals on paired maps. I do not claim a first RL glider planner; others exist.", size=17, color=NAVY, bold=True)
source(s, "Read in full: these four plus Yang et al. 2022 (parts). All other papers: abstracts only. See report Section 1.")

# 5 ---------------------------------------------------------------- model
s = new("The model: currents, glide and energy", notes="[1:30-2:00] The glider is a point moving at its through-water speed plus the current, integrated with a second-order Runge-Kutta rule every ten minutes. Its steady-glide speed comes from the Leonard and Graver polar, calibrated to a real dive: one thousand metres and back in 5.3 kilometres. Energy per cycle is hotel power times time plus pump energy. A steeper glide is faster but costs more energy per kilometre, which is the time-energy trade-off.")
pic(s, ASSETS / "fig_glide_polar.png", 0.6, 1.6, w=6.6)
card(s, 7.5, 1.6, 5.3, 1.45, "Motion", ["ẋ = V cos h + u,  ẏ = V sin h + v  (RK2, 10-min steps)"], size=17)
card(s, 7.5, 3.2, 5.3, 1.45, "Glide (Leonard & Graver)", ["Glide angle 18.9° to 27.2° sets speed " + f"{N['VH_LO']} to {N['VH_HI']} m/s"], size=17)
card(s, 7.5, 4.8, 5.3, 1.45, "Energy", [f"E = hotel power × time + pump; {N['KJKM_LO']} to {N['KJKM_HI']} kJ/km"], size=17)
tb(s, 0.6, 5.2, 6.6, 1.5, "Steeper glide: faster, but more energy per km.", size=22, color=ORANGE, bold=True, font=HEAD)
source(s, "Partly assumed parameters (hotel load, pump share, buoyancy) are listed in report Table 2. Not validated against a real glider.")

# 6 ---------------------------------------------------------------- controllers
s = new("Three controllers, plus the learner, on the same maps", notes="[2:00-2:25] The straight-line controller points at the goal. The current-compensated heuristic uses only the local current. The Dijkstra planner plans on the same coarse map the learner sees and can also choose its glide. The RL policy is PPO. All four run in the same environment on the same maps.")
pic(s, ASSETS / "diag_control_loop.png", 0.6, 1.5, w=7.4)
card(s, 8.3, 1.5, 4.5, 1.45, "Straight line", ["Nose at the goal; no flow knowledge"], size=17)
card(s, 8.3, 3.05, 4.5, 1.45, "Compensated", ["Cancels the local cross-current; picks a glide"], size=17)
card(s, 8.3, 4.6, 4.5, 1.45, "Planner (Dijkstra)", ["Plans on the 11×11 coarse map; same glide options"], size=17)
tb(s, 0.6, 5.3, 7.4, 1.4, "Same map for the learner and the planner: a fair comparison.", size=20, color=NAVY, bold=True, font=HEAD)

# 7 ---------------------------------------------------------------- RL method
s = new("The RL method, and what each paper taught", notes="[2:25-2:50] PPO with a 128 by 128 network, 2 million steps, 8 parallel environments. From Mecanna: normalise observations, decay the learning rate, cap the KL step, select the best checkpoint on validation maps, use several seeds. From Gunnarson: reward is minus time plus progress shaping plus a goal bonus, and the observation study. The reward adds an energy term.")
card(s, 0.6, 1.6, 5.9, 2.4, "From Mecanna et al.", ["Observation normalisation, LR decay, target KL 0.02", "Best checkpoint on validation maps; 5 seeds", "Compare with a local heuristic"], size=19)
card(s, 6.8, 1.6, 5.9, 2.4, "From Gunnarson et al.", ["Reward: −time + progress shaping + goal bonus", "Observation study: blind vs local current vs full", "Expect a gap to the global planner"], size=19)
card(s, 0.6, 4.2, 5.9, 2.4, "Observation and action", ["305 numbers: goal frame, local current, 5×5 patch, 11×11 coarse map", "Action: heading change and glide angle"], size=19)
card(s, 6.8, 4.2, 5.9, 2.4, "Training", ["PPO, 128×128, 2 M steps, 8 environments, CPU", "5 seeds at the main weight, 3 at others"], size=19)

# 8 ---------------------------------------------------------------- DEMO
s = new("Demo: three controllers on one map", notes="[2:50-3:20] Press play. Red is the straight line, captured by an eddy. Orange is the planner. Green is the learned policy. Note this clip was recorded with the earlier energy model and the small committed model; the buoyancy-model models are not committed. If the video does not play, open the file in results/figures or run the command in HOWTOUSE.")
mp4 = FIG / "demo_3way_val10006.mp4"
poster = ASSETS / "frames" / "demo_3way_val10006_poster.png"
s.shapes.add_movie(str(mp4), Inches(0.6), Inches(1.5), Inches(7.8), Inches(5.2), poster_frame_image=str(poster), mime_type="video/mp4")
tb(s, 8.7, 1.5, 4.1, 5.2, [[("Red", {"bold": True, "color": RGBColor(0xC0, 0x30, 0x30)}), " straight line: captured by an eddy"],
                           [("Orange", {"bold": True, "color": ORANGE}), " planner: reaches the goal"],
                           [("Green", {"bold": True, "color": RGBColor(0x2E, 0x8B, 0x4B)}), " PPO policy"],
                           "Recorded with the earlier (legacy) energy model and the committed small model.",
                           [("Fallback file:", {"bold": True}), " results/figures/demo_3way_val10006.mp4 (and .gif)"],
                           [("Live:", {"bold": True}), " see HOWTOUSE.md"]], size=16)

# 9 ---------------------------------------------------------------- results table
s = new("Results: planner wins; RL beats only the naive heading", notes="[3:20-3:50] On 200 fresh maps. The planner with the same information reaches 90 percent success; RL 69; straight line 63; the local heuristic 58. RL needs more energy than straight line. On the pre-registered objective the planner beats RL and straight line beats RL. This is a negative result and I report it as such.")
mt = main_table(b)[:-0 or None]
rows = [mt[0]] + [r for r in mt[1:] if not r[0].startswith("Random")]
table(s, rows, 0.6, 1.6, 12.1, [3.7, 2.9, 1.4, 1.9, 2.2], size=15, rowh=0.62, hl=5)
tb(s, 0.6, 5.9, 12.1, 0.9, f"Planner vs RL: success {N['RL_PL_DS']} points higher (CI {N['RL_PL_DS_CI']}), objective ratio {N['RL_PL_J']}.", size=18, color=NAVY, bold=True)
source(s, "Source: results/b_summary.csv, b_paired.csv. Fresh split 400000-400199 (200 maps), main weight. RL: mean ± std over 5 seeds; CI = map bootstrap.")

# 10 --------------------------------------------------------------- trade-off figure
s = new("Time-energy trade-off: real for the planner, absent for RL", notes="[3:50-4:10] Each line is a method swept over the weight on energy. The planner moves along a clear curve by gliding shallower: slower but much cheaper. RL does not move along a curve: all RL points cluster and are dominated by the planner.")
pic(s, FIG / "b_pareto.png", 0.6, 1.4, h=5.5)
tb(s, 8.6, 1.6, 4.2, 4.8, [[("Planner: ", {"bold": True, "color": NAVY}), "shallower glide when energy is weighted: " + N["TR_SUMMARY"].split("; paired")[0] + "."],
                           [("RL: ", {"bold": True, "color": NAVY}), f"glide stays near {N['GL_RL_MIN']} to {N['GL_RL_MAX']}° at every weight, so no trade-off."],
                           [("Trade-off test: ", {"bold": True, "color": NAVY}), "passed by planner and compensated; failed by every RL weight pair."]], size=16)
source(s, "Figure: results/figures/b_pareto.png. Common maps only; RL = 3 seeds per weight.")

# 11 --------------------------------------------------------------- diagnosis
s = new("Why RL lost: it never learned the glide control", notes="[4:10-4:35] The planner changes its glide by about eight degrees with the energy weight. RL sits at the middle of the action range, about 23 degrees, at every weight. Validation success plateaued at the first check. The planner with the same information reaches 90 percent, so information is not the bottleneck. These causes were not tested separately; Track E tried six tuning variants and an observation study, and its results are marked TBD until finished.")
g = [["Method", "Mean glide [deg]"]]
for m, lab in (("planner_energy_r0", "Planner, weight ratio 0"), ("planner_energy_r4", "Planner, weight ratio 4"), ("rl_r0", "RL, weight ratio 0"), ("rl_r4", "RL, weight ratio 4"), ("rl_r16", "RL, weight ratio 16")):
    gg = b.glide(m); g.append([lab, f(gg.glide_mean_deg, 1) if gg is not None else TBD])
table(s, g, 0.6, 1.7, 5.6, [3.8, 1.8], size=16, rowh=0.55)
tb(s, 0.6, 5.2, 5.6, 1.4, "Midpoint of the glide range: 23.0°", size=20, color=ORANGE, bold=True, font=HEAD)
tb(s, 6.6, 1.6, 6.2, 3.3, [[("Findings", {"bold": True, "color": NAVY, "size": 20})],
                           f"• Validation success stayed {N['VAL_MIN']} to {N['VAL_MAX']} at every check",
                           f"• Planner with the same map: {N['PL_SUCC']}; RL: {N['RL_SUCC']}",
                           "• Likely causes (untested): weak glide signal in the reward, small PPO steps, 242-number map input"], size=16)
tracke = "TBD (Track E not finished)" if csv("e_summary.csv") is None else "see report Section 5.7"
card(s, 6.6, 4.9, 6.2, 1.8, "What was tried (Track E)", ["Observation study + six PPO variants: clip, entropy, initial std, small nets, shaping ×10, glide gain", f"Result: {tracke}"], size=15)
source(s, "Source: results/b_glide.csv, runs/b_*/val_log.csv. Causes were not tested by a new experiment in Track D.")

# 12 --------------------------------------------------------------- conclusion
s = new("Honest conclusion and limitations", notes="[4:35-4:50] RL beats the naive heading on success but not the energy-weighted objective, and loses to a planner with the same information. The simulation is a 2-D reduction with synthetic currents and a partly assumed energy model, with no real-glider validation.")
card(s, 0.6, 1.6, 6.0, 4.9, "What I found", [f"RL {N['RL_SUCC']} vs straight {N['ST_SUCC']} success", "…but more energy, so the straight line wins on the weighted objective", f"Planner with the same map: {N['PL_SUCC']}", "RL did not learn the glide control", "Earlier legacy model: same ordering"], size=17)
card(s, 6.9, 1.6, 5.9, 4.9, "Limits", ["2-D reduced model", "Synthetic currents", "Energy model partly assumed", "No real-glider validation", "No mission range (no battery source read)"], fill=RGBColor(0xFD, 0xEF, 0xE3), size=17)

# 13 --------------------------------------------------------------- next
s = new("What I would do next", notes="[4:50-4:55] Test the diagnosis directly, then combine planner and RL.")
card(s, 0.6, 1.7, 3.9, 4.4, "Fix the glide signal", ["Rescale the glide reward", "Larger KL step, CNN on the map"], size=22)
card(s, 4.7, 1.7, 3.9, 4.4, "Combine", ["Residual RL on top of the planner", "Forecast-error test"], size=22)
card(s, 8.8, 1.7, 3.9, 4.4, "Make it real", ["Calibrate with sea-trial data", "Mission range from battery data"], size=22)

# 14 --------------------------------------------------------------- references
s = new("References", notes="[4:55-5:00] Thank you. Questions.")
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
tb(s, 0.6, 5.7, 12.1, 1.0, "Paired maps; 95% bootstrap CIs over maps; RL as mean ± std over training seeds; test maps used once.", size=18)

s = new("Appendix A2: held-out double gyre", notes="Appendix.")
mt = main_table(b, "b_gyre"); table(s, mt, 0.6, 1.6, 12.1, [3.7, 2.9, 1.4, 1.9, 2.2], size=15, rowh=0.62, hl=5)
source(s, "Source: results/b_summary.csv, condition b_gyre. Field never seen in training.")

s = new("Appendix A3: legacy energy model (Track A)", notes="Appendix.")
lt = BR.t_legacy().split("\n\n")[0].splitlines()
rows = [[c.strip() for c in l.strip("|").split("|")] for i, l in enumerate(lt) if i != 1]
table(s, rows, 0.6, 1.6, 12.1, [2.8, 3.3, 1.2, 1.5, 1.6, 1.7], size=13, rowh=0.62)
source(s, "Source: results/summary.csv, summary_all.csv. The simpler legacy energy model was replaced because energy tracked time.")

s = new("Appendix A4: sanity checks of the energy model", notes="Appendix.")
tb(s, 0.6, 1.6, 12.1, 4.8, ["• Leonard & Graver Table II reproduced within 1.6% (code check).", "• Rudnick & Cole reference cycle matched by calibration (5.66 h vs 5.6 h).",
                            "• Independent Petrel-L cycle within about 4 to 9%.", "• Energy per km 10.7% below Yang Fig. 10a at nominal glide (fitted, not independent).",
                            "• Trade-off survives polar, depth and pump-share changes; vanishes at a 3.5 W hotel load.", "• This is a check against numbers in two papers, not a validation against a real glider."], size=20, space=12)
source(s, "Source: results/buoyancy_sanity.csv, buoyancy_sensitivity.csv.")

out = DEL / "Presentation.pptx"
prs.save(out)
print("wrote", out)
