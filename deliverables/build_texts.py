"""SUPERSEDED: this used to write talk_60s.md, QA_prep.md and STUDY_GUIDE.md. Those were merged into READABLE/ (TALK_SCRIPT.md,
QA_AND_VIVA_PREP.md, LEARN_THE_PROJECT.md), which are maintained by hand. Kept for reference; it exits unless run with --force."""
import sys
if "--force" not in sys.argv:
    sys.exit("build_texts.py is superseded by READABLE/; nothing written (use --force to run the old generator)")
from common import *
import build_report as BR
b = B(); N = BR.numbers(); pct = BR.pct
GD = BR.gtext("docs/GLIDE_IDEAS.md") is not None
ires = sorted(RES.glob("i_*.csv"))
hh = BR.iq.crit("residual_rl_hybrid")
_I2 = BR.i2_numbers()
RESID = (f"I trained the residual hybrid (rule plus learned correction) in {_I2['R2_N']} runs of 2M steps (five seeds at the main weight) and evaluated each once on fresh maps 800000 to 800199. At the main weight its weighted cost is slightly below the compensated rule's (J ratio {_I2['R2_J']}; {_I2['R2_BELOW']} of {_I2['R2_N']} runs below 1; success {_I2['R2_S']} higher). My earlier one-seed result (J ratio 0.970) was the lucky end of this spread and stays preliminary. "
         f"The hybrid does not beat the planner at any weight (J ratio {_I2['R2_PLJ']}; success {_I2['R2_PLS']} points lower) and reaches the goal less often than plain RL (PPO) at the main weight ({_I2['R2_HS']} against {_I2['R2_PS']}). "
         f"Glide learned: {_I2['R2_GL']}. The glide gap of {_I2['R2_GAP']} degrees between weights 0 and 4 is the rule's own ({_I2['R2_CGAP']} degrees) and the learned correction changes it by {_I2['R2_RC']} degrees, so I do not claim that either kind of RL learned the glide control. "
         "Not done: a residual on the planner, a per-step glide reward, plain RL retrained with the consistency fix, Hayes.")
pj = lambda ref: b.pair("b_main", "rl", ref)
J = lambda ref: (f"{f(pj(ref).J_ratio_mean,2)} (CI {f(pj(ref).J_ratio_ci_lo,2)} to {f(pj(ref).J_ratio_ci_hi,2)})" if pj(ref) is not None else TBD)
gy = b.row("b_gyre", "rl"); gp = b.row("b_gyre", "planner_energy")
GLIDE_NUANCE = ("I found no bug in the action path; at the main weight a perfect glide is worth only about 1 to 3% of the objective; the planner's lead over plain RL (PPO) is mostly route choice, not glide; "
                "the glide's learning signal is noise-dominated (roughly 189,000 to 356,000 steps for one reliable gradient, while PPO updates on 2,048); and fixing the discount factor alone did not help "
                "(the glide moved 0.18 degrees between energy weights 0 and 4; I needed 3).") if GD else TBD

talk = f"""# 60-second version

(About 150 words, roughly 60 seconds at a calm pace.)

An underwater glider moves at about a quarter of a metre per second, and ocean currents can be just as fast, so the route matters. I built a simulator with synthetic currents and a physics-based energy model, and compared four controllers on 200 fresh maps: a straight line, a local current-compensated heuristic, a classical Dijkstra planner, and two kinds of reinforcement learning: plain RL (PPO), where the network outputs heading and glide itself and learns from scratch, and residual RL (hybrid), where the compensated rule proposes the action and a small learned correction is added.

On the final fresh maps the planner, with the same information as the learner, reached {N['E_PL_S']} success. My tuned plain RL (PPO) reached {N['E_BEST']}, better than the straight line at {N['E_ST_S']}, but it uses more energy and is level with the straight line on the weighted objective. It never learned to control the glide angle; a closer look shows the glide is worth little at the main weight and the planner's lead is mostly route choice. I therefore did not apply a multi-objective method.

This is an honest negative result in a 2-D simulation with synthetic currents and a partly assumed energy model, with no real-glider validation. As a follow-up I tried residual RL, a hybrid of a rule and a learned correction: over 11 runs it beats the rule by about 1 to 2 percent on the weighted cost at the main weight, but still loses clearly to the planner and to plain RL on success, and the glide dependence on the energy weight comes from the rule, not from learning.
"""
(DEL / "talk_60s.md").write_text(talk)

QA = [
("What is the project in one sentence?", "I studied, in simulation, whether a learned (PPO) policy can steer an underwater glider through synthetic ocean currents faster and with less energy than straight-line steering and classical planners. It is not validated against a real glider."),
("Why a glider and why currents?", "A glider is slow (about 0.25 to 0.3 m/s) and energy-limited, and currents can be as fast as the glider, so routing through or around them changes both time and energy."),
("How do you make the currents?", "From a stream function psi, with u = dpsi/dy and v = -dpsi/dx, so the flow is divergence-free. I checked this numerically (largest divergence about 1e-9 per second, which is finite-difference round-off). Families: Gaussian eddies, a meandering jet, and a double gyre used only for testing."),
("What is the energy model, and is it real?", "A cycle-averaged buoyancy-pump model: steady-glide speed from Leonard and Graver, cycle energy as hotel power times time plus fixed plus pump energy (structure from Yang et al.). Parts are sourced, parts are assumed (pump share, net buoyancy, turning cost). I checked it against numbers in two papers, not against a real glider."),
("Why did you replace your first energy model?", "My first (legacy) model had energy about equal to hotel power times time, so energy tracked time and there was no real trade-off. The buoyancy model makes a steeper glide faster but costlier per kilometre."),
("Did plain RL (PPO) beat the planner?", f"No. On the final fresh maps (500000 to 500199) with the same information (the 11x11 coarse map), the energy-aware planner had {N['E_PL_S']} success vs {N['E_BEST']} for my best tuned plain RL (PPO) (5 seeds); success difference -{N['E_PL_DS']} points; objective ratio plain RL (PPO)/planner {N['E_PL_J']}. On my earlier split: planner {N['PL_SUCC']} vs plain RL (PPO) {N['RL_SUCC']}."),
("Did plain RL (PPO) beat anything?", f"My tuned plain RL (PPO) beat straight-line ({N['E_ST_S']}) and the compensated heuristic ({N['E_CO_S']}) on success ({N['E_BEST']}), but it uses more energy, so on the weighted objective it is not significantly different from either (see the report table of pre-registered comparisons). On my earlier split straight-line was better on the objective (ratio {J('straight')})."),
("Is the comparison fair?", "plain RL (PPO) and the planner see the same 11x11 coarse map and local current, the planner chooses glide from the same five levels with the same energy model, all on the same maps with the same dynamics. A separate, labelled experiment lets the planner use the true field."),
("Why did plain RL (PPO) fail?", f"Its mean glide stayed {N['GL_RL_MIN']} to {N['GL_RL_MAX']} degrees at every weight (the action-range midpoint is 23.0) and validation success plateaued at once. Six tuning configurations (weak glide signal, action scaling, untuned PPO) did not move the glide (mean glide {N['E_GL_MIN']} to {N['E_GL_MAX']} degrees), and two diagnostics failed my glide-learned criterion (glide changed {N['E_D_SPLIT']} and {N['E_D_DISC']} degrees between weights 0 and 4, needs 3). A closer look: {GLIDE_NUANCE}"),
("Is more training the answer?", "Not by itself: with my first model a 6M-step run did worse than 2M steps because PPO became unstable; learning-rate decay and a KL limit helped modestly. Longer training in the buoyancy model was not tried."),
("How do you know the results are not luck?", "Test maps were pre-registered and used once; methods run on identical (paired) maps; 95% bootstrap confidence intervals over maps; plain RL (PPO) has 5 training seeds at the main weight (3 elsewhere). Decisions follow a pre-registered rule."),
("What did you take from Gunnarson and Mecanna?", f"From Gunnarson: the reward form with progress shaping, the observation study (flow-blind {N['E_A']}, plus local current {N['E_B']}, full {N['E_C']}; same direction as the paper, much smaller effect) and the expectation that RL stays behind a planner that knows the flow. From Mecanna: the PPO recipe (observation normalisation, learning-rate decay, target KL 0.02, best checkpoint on validation maps), six tuning configurations (none moved the glide) and a strong local-information baseline."),
("Which papers did you read in full, and which did you implement?", "Read in full: Leonard and Graver, Gunnarson et al., Mecanna et al., Braghin et al.; Yang et al. only in the parts used. Every other paper only through its abstract or record page. Implemented: Leonard and Graver (glide physics), Gunnarson (observation study), Mecanna (PPO recipe) and, as the follow-up, Johannink (residual RL, as a hybrid of a rule and a learned correction), with Yang supporting the energy model. I did not apply Hayes (my criterion failed) and did not implement Zhang (I only found the paper and its code)."),
("What is novel?", "Not the idea of RL for gliders (several papers exist). What I can claim is an open, CPU-reproducible benchmark combining glider-scale energy, classical planner baselines on paired maps and confidence intervals, with an honest negative result. I did not find a repository that does exactly that, but my search was limited."),
("What would you do next, and what are the limits?", f"A residual on the planner (where the gap is: route choice), plain RL retrained with the consistency fix, longer training or a CNN on the map, a per-step glide reward, a forecast-error test, and, only once a glide that depends on the weight is really learned, the multi-objective method of Hayes et al. Calibrate against sea-trial data. My residual-RL result so far: {RESID} Limits: 2-D reduced model, synthetic currents, partly assumed energy model, no real-glider validation, no mission range in km."),
]
md = "# Q&A preparation: 15 likely questions\n\nAnswers are short, written in my own voice, and grounded in the results files; numbers are generated.\n\n"
for i, (q, a) in enumerate(QA, 1):
    md += f"**{i}. {q}**\n\n{a}\n\n"
md += f"Held-out double gyre (extra): Plain RL (PPO) {pct(gy.success_mean) if gy is not None else TBD} vs planner {pct(gp.success_mean) if gp is not None else TBD}; the double gyre is easier for every method.\n"
_mref, _mchk = matlab_results()
MQA = [
("Why is there a MATLAB/Octave version when the project is in Python?", "It is a small, independent re-implementation of the same field and kinematics equations in a second language (about 150 lines, folder `matlab/`). If two separate codes give the same numbers, a mistake in either is unlikely. It is a check and an illustration, not the project's main simulator, and it contains no RL, no planner and no buoyancy energy model."),
("How do you know the MATLAB code is right, and was it run in MATLAB?", f"The same hand-set field, start and goal flown through the real Python code give identical results: straight line {_mref['straight']['time_h']} h, {_mref['straight']['path_km']} km, {_mref['straight']['energy_kJ']} kJ; current-compensated {_mref['compensated']['time_h']} h, {_mref['compensated']['path_km']} km, {_mref['compensated']['energy_kJ']} kJ, and the trajectories agree to 0.0005 m. I ran it with GNU Octave 8.4.0. I did not run it in MATLAB (no licence); it uses only core functions, so it should work, but I have not tested that."),
("How did you check that the MATLAB current field is divergence-free?", "Central differences with a 1 m step: u and v match the derivatives of the stream function to about 3e-9 m/s and the divergence is about 2e-13 per second on a 51 x 51 grid (3.6e-10 relative to speed per kilometre; the Python test requires 1e-6). It is exact in theory because u = dpsi/dy and v = -dpsi/dx."),
("The compensated heading wins in your MATLAB figure. Does that show it is better?", "No. The eddy layout was hand-chosen so that both heading laws reach the goal and the effect is visible, and the compensated law uses only the local current and does not always reach the goal (in several other layouts I tried it did not). The valid comparison is the 200-map Python evaluation with confidence intervals."),
]
md += "\n## Supplementary MATLAB/Octave simulation: 4 extra questions\n\nThe small add-on in `matlab/` (see `matlab/README.md`; 14 more questions in `matlab/VIVA_NOTES.md`) is supplementary and not the project's core method.\n\n"
for i, (q, a) in enumerate(MQA, 1):
    md += f"**M{i}. {q}**\n\n{a}\n\n"
(DEL / "QA_prep.md").write_text(md)

QA_EXTRA = [
("What is a Zermelo problem?", "Finding the fastest route for a vehicle that moves at a given speed through a flow (here ocean currents). Zermelo posed it for an airship in wind."),
("What is the difference between plain RL and residual RL?", "Plain RL (PPO): the network outputs the heading change and the glide angle itself and learns everything from scratch; it has a glide action and is trained on it, but ignores it (glide about 23 degrees). Residual RL (hybrid): the compensated rule proposes the action and a small learned correction is added, so the agent starts as the rule."),
("What does 'same information' mean?", "plain RL (PPO) and the planner both see an 11x11 map of the currents over the whole area plus the current at the glider; the planner on the true field is a separate labelled extra."),
("What is the weighted objective J?", "A single score combining time and energy with weights (1 and 1 in the main case), normalised by a still-water trip so both are of order 1. Lower is better."),
("Why did you use pre-registration?", "To avoid tuning on the test maps: I wrote the protocol and decision rules before looking at results on the fresh maps, and used each fresh split once."),
]
guide = f"""# Study guide

Plain-language guide to my project for someone who has not followed the work. Numbers are generated from the result files; "TBD" means not available yet.

## 1. The project in 10 lines
1. An underwater glider is slow (about 0.25 to 0.3 m/s) and ocean currents can be as fast, so the route matters.
2. I built a simulator: synthetic currents from a stream function (eddies, a jet, a held-out double gyre), a glider that moves with its own speed plus the current, and an energy model.
3. First I used a simple energy model (hotel power times time plus a turning cost).
4. It gave no real time-energy trade-off, so I replaced it by a physics-informed buoyancy-pump model where a second action, the glide angle, trades speed against energy per kilometre.
5. I compared four controllers on identical held-out maps: a straight line, a local current-compensated rule, a Dijkstra planner and a reinforcement-learning (PPO) policy.
6. With the same information, the energy-aware planner wins: {N['E_PL_S']} success against {N['E_BEST']} for my best tuned plain RL (PPO), {N['E_ST_S']} for the straight line and {N['E_CO_S']} for the compensated rule.
7. Plain RL (PPO) beats the straight line on success but, on the energy-weighted objective, it is level with the straight line and the local rule.
8. Plain RL (PPO) never learned to use the glide angle; I tested six tuning ideas and two diagnostics, then looked closer at why.
9. The closer look: {GLIDE_NUANCE}
10. As a follow-up I tried residual RL (a hybrid of a rule plus a learned correction): {RESID}

## 2. The papers: what each did and how I used it
| Paper | What it did, in plain words | How I used it |
|---|---|---|
| Leonard & Graver 2001 | Worked out how fast a glider moves forward for a given glide angle (a lift/drag "polar") | The speed-versus-glide-angle curve in my energy model; I reproduced their Table II within 1.6% as a code check |
| Gunnarson et al. 2021 | Trained RL swimmers to cross a vortex wake; the agent that senses the local flow does far better than a flow-blind one (39% vs 99.9%) | My observation study: flow-blind, plus local current, full observation. Same direction, much smaller effect ({N['E_A']}, {N['E_B']}, {N['E_C']}) |
| Mecanna et al. 2025 | Showed PPO matches a smart local heuristic only after careful tuning | My PPO recipe (observation normalisation, learning-rate decay, target KL 0.02, best checkpoint on validation maps), six tuning configurations and the local compensated rule as a fair baseline |
| Johannink et al. 2019 | Residual RL: a hand-made controller plus a learned correction | My follow-up experiment: a hybrid (rule plus learned correction). {RESID} |
| Yang et al. 2022 (supporting) | Net buoyancy, pitch and energy of a glider | Cycle-energy structure, glide-angle limits and a calibration figure |
| **Not applied:** Hayes et al. 2022 | One policy for all energy weights (multi-objective RL) | I set a test first (does the glide change by at least 3 degrees between weights 0 and 4?). It failed ({N['E_D_SPLIT']} and {N['E_D_DISC']} degrees), so I did not apply it; it is a next step |
| **Not implemented:** Zhang et al. 2025 | PPO with a look-ahead state | I found the paper and its public code; I did not read the full text and did not implement it |

## 3. Key numbers and what they mean
- Final fresh maps (500000 to 500199, evaluated once): planner {N['E_PL_S']}, tuned plain RL (PPO) {N['E_BEST']} (5 seeds), straight {N['E_ST_S']}, compensated {N['E_CO_S']}. Success is the share of maps where the glider reaches the goal within 1 km.
- Objective ratio plain RL (PPO)/planner {N['E_PL_J']}: above 1 means plain RL (PPO) is worse; the confidence interval excludes 1, so the difference is real on these maps.
- My earlier buoyancy study (maps 400000 to 400199): planner {N['PL_SUCC']}, plain RL (PPO) {N['RL_SUCC']}, straight {N['ST_SUCC']}.
- Time-energy trade-off: real for the planner (a shallower glide saves energy and costs time; {N['TR_SUMMARY']}), absent for plain RL (PPO).
- Observation study: flow-blind {N['E_A']}; plus local current {N['E_B']}; full {N['E_C']}.

## 4. The main plots (in results/figures/)
- `e_fresh2.png`: final comparison on the second fresh split; the planner bars are highest; plain RL (PPO) is level with the straight line on the objective.
- `b_results_main.png`: the same kind of comparison on my first buoyancy-model split.
- `b_pareto.png`: time (x) against energy (y); lower left is better; the planner traces a curve, plain RL (PPO) points cluster.
- `b_training_curves.png`: training progress; flat curves mean learning stalled.
- `deliverables/assets/demos/demo_*` (GIF/MP4; legends say plain RL (PPO) or residual RL (hybrid)): one map, each controller's track; a track that circles an eddy is a failure.

## 5. The glide-control story
My plain RL (PPO) policy's glide angle stayed near the middle of the allowed range (23 degrees) at every energy weight, while the planner moved its glide by about 8 degrees. I tried six tuning ideas (clip range, entropy, initial noise, small networks, reward scale, action gain): none moved it. Then I looked closer on validation maps only: {GLIDE_NUANCE} I therefore did not apply the multi-objective method of Hayes. My follow-up was residual RL: {RESID}

## 6. Honest limitations
2-D reduced model; synthetic currents; partly assumed energy model (pump share, net buoyancy, turning cost); no real-glider validation; no mission range in km; several papers read only through their abstracts; longer training and other algorithms not tried; the results are simulation results and nothing more.

## 7. Twenty likely questions
"""
for i, (q, a) in enumerate(QA + QA_EXTRA, 1):
    guide += f"**{i}. {q}**\n\n{a}\n\n"
guide += """## 8. Glossary
- **Stream function:** a scalar field whose derivatives give the current velocity; it makes the flow divergence-free.
- **Divergence-free (incompressible):** water is neither created nor destroyed; the divergence of the velocity is zero.
- **Eddy, jet, double gyre:** a rotating patch of water; a narrow fast stream; a pair of large counter-rotating cells (held out for testing).
- **Zermelo problem:** fastest route of a vehicle through a flow.
- **Underwater glider:** a vehicle without a propeller that changes its buoyancy to dive and climb and uses wings to move forward.
- **Glide angle:** angle of the glide path below the horizontal; steeper means faster over the ground here but more energy per kilometre.
- **Buoyancy pump:** the device that changes the glider's buoyancy; it uses most of the energy besides electronics.
- **Hotel load:** the constant power of the electronics and sensors.
- **Dive cycle:** one dive and climb; its average speed and energy are used per control step.
- **Control step:** 10 simulated minutes between decisions.
- **RK2 (midpoint rule):** a second-order numerical method to integrate the motion.
- **Observation / action:** what the controller sees / what it decides (heading change and glide angle).
- **Reward, shaping, objective J:** the score the learner maximises (minus time, minus energy, progress bonus, goal bonus); J is the weighted time-plus-energy cost I report.
- **Weight ratio:** how much energy is weighted relative to time.
- **Plain RL (PPO):** the network outputs heading change and glide angle itself and learns everything from scratch.
- **Residual RL (hybrid):** the compensated rule proposes the action and a small learned correction is added.
- **Reinforcement learning (RL), policy, PPO:** learning a policy by trial and error; PPO is a standard algorithm that updates the policy in small, clipped steps.
- **Seed:** a number that fixes randomness; I train with several seeds and report mean and spread.
- **Learning-rate decay, target KL, clip range, entropy bonus, discount factor (gamma):** PPO settings: the update size shrinking over time, a limit on how much the policy may change per update, a clip on the update ratio, a bonus that encourages randomness, and how strongly future rewards count.
- **Observation normalisation (VecNormalize):** rescaling inputs to similar sizes.
- **Checkpoint selection:** keeping the model that scores best on validation maps.
- **Validation maps / test maps / fresh split:** maps used for design decisions / used once for the final numbers / a set of map seeds never used before.
- **Pre-registration:** writing the protocol and decision rules before seeing the test results.
- **Paired maps:** every method runs the same maps so differences are not due to map luck.
- **Bootstrap confidence interval:** a range obtained by resampling maps; if it excludes 1 (for a ratio) or 0 (for a difference), the effect is called significant here.
- **Dijkstra planner:** a shortest-path algorithm on a grid; mine chooses the glide per edge.
- **Current-compensated rule:** a local rule that steers against the cross-current and picks a glide.
- **Privileged information:** information the learner does not have (the true current field).
- **Time-energy trade-off, Pareto curve:** saving energy costs time; the curve shows the best combinations.
- **Flow-blind observation:** an observation with no information about the current.
- **Residual RL, hybrid controller:** a rule proposes an action and a learned policy adds a bounded correction.
- **Noise-dominated gradient:** the learning signal is much smaller than the random variation in the return, so many samples are needed to see its sign.
- **Success rate:** share of maps where the glider reaches the goal without leaving the area or timing out.
"""
(DEL / "STUDY_GUIDE.md").write_text(guide)
print("wrote talk_60s.md, QA_prep.md, STUDY_GUIDE.md")

# ------------------------------------------------------------------ COVERAGE.md: report section -> slides
from pptx import Presentation as _P
import re as _re
_pp = _P(str(DEL / "Presentation.pptx"))
_slides = [(i + 1, s.shapes.title.text_frame.text) for i, s in enumerate(_pp.slides)]
COV = [  # (report section, keywords in slide titles)
    ("1.1 Project objectives", ["Project objectives", "Scope and evaluation", "The problem in numbers"]),
    ("1.2 Literature review (papers, what each contributed, gap)", ["Literature review", "Paper 1", "Paper 2", "Paper 3", "Paper 4", "did not apply", "did differently"]),
    ("1.3 Theoretical background", ["Theoretical background"]),
    ("2.1-2.2 Domain, stream-function currents, divergence check", ["whole system", "Currents: stream", "Current families"]),
    ("2.3 Glider kinematics and RK2, crab heading", ["kinematics"]),
    ("2.4 Energy model (legacy, glide polar, cycle energy, trade-off)", ["Energy model 1", "Energy model 2", "Energy model 3"]),
    ("2.5 Sourced and assumed parameters, sanity checks", ["parameters and sanity"]),
    ("2.6-2.9 Reward, observation, action, environment step", ["observation and action", "reward, shaping"]),
    ("3 Control strategy: straight line, compensated rule, planner", ["Control loop", "Controllers 1 and 2", "Controller 3"]),
    ("3.4-3.6 PPO, two kinds of RL, residual composition, observation study", ["PPO: objective", "Two kinds of RL", "Residual RL: how", "Training recipe"]),
    ("4.1-4.2 Implementation and evaluation protocol", ["Evaluation protocol"]),
    ("4.3-4.5 Statistics, experiments, parameters", ["Statistics", "Every experiment"]),
    ("4.6 Supplementary MATLAB/Octave verification (appendix slide, not part of the core talk)", ["Supplementary: MATLAB"]),
    ("5.1 Headline comparison; 5.2 held-out double gyre (first split)", ["Results: the planner", "Appendix A1", "Appendix A2"]),
    ("5.3 Time-energy trade-off", ["Time-energy trade-off: real"]),
    ("5.4 Glide-control diagnosis", ["never used the glide"]),
    ("5.5 First model (legacy) results", ["Appendix A3", "Energy model 1"]),
    ("5.6 Sanity checks of the buoyancy model", ["Appendix A4", "parameters and sanity"]),
    ("5.7 Observation study and tuning", ["Observation study:", "never used the glide", "Training recipe"]),
    ("5.8 Results of every training run", ["Results: the planner", "Observation study:", "Every experiment"]),
    ("5.9 A closer look at why the glide is not learned", ["closer look"]),
    ("5.10-5.11 Residual RL (preliminary, rerun)", ["Preliminary: residual", "rerun"]),
    ("5.12 Demonstrations", ["Demo: plain", "Demo: residual"]),
    ("5.13 Discussion", ["Conclusion"]),
    ("6 Conclusion, 6.1 Limitations, 6.2 Future work", ["Conclusion", "Limitations", "Future work"]),
    ("7 References", ["References"]),
]
lines = ["# Coverage: report sections and the slides that cover them", "", "Generated by build_texts.py from the slide titles. Each slide carries a section tag in its top-right corner; the sections follow the report's seven sections.", "",
         "| Report section | Slides |", "| --- | --- |"]
missing = []
for sec, keys in COV:
    hit = [f"{n} ({t})" for n, t in _slides if any(k.lower() in t.lower() for k in keys)]
    if not hit: missing.append(sec)
    lines.append(f"| {sec} | {'; '.join(hit) if hit else 'NO SLIDE'} |")
lines += ["", "Report content with no slide: " + ("; ".join(missing) if missing else "none."), "", "Slides per section tag:", ""]
for tag in ["1 Introduction", "2 Mathematical", "3 Control", "4 Methodology", "5 Results", "6 Conclusion", "7 References"]:
    ns = [str(i + 1) for i, s in enumerate(_pp.slides) if any(sh.has_text_frame and sh.text_frame.text.startswith(tag) for sh in s.shapes)]
    lines.append(f"- {tag}: slides {', '.join(ns)}")
(DEL / "COVERAGE.md").write_text("\n".join(lines) + "\n")
print("wrote COVERAGE.md; missing:", missing)
