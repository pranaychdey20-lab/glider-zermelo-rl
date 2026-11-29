---
title: "PREP NOTES: private preparation file for the presentation"
subtitle: "Energy-aware RL navigation of an underwater glider (glider-zermelo-rl)"
---

# Table of contents {-}

- **Read this first** and the numbers to remember
- **Part 1. What happened** (the full story, stage by stage; honest statement on AI tools; what failed; what was dropped)
- **Part 2. The technologies in easy words**
- **Part 3. How the simulator was built** (currents, kinematics, energy models, environment, controllers, training, evaluation, code map, how to run)
- *Parts 4 to 6 (papers implemented, the 30 papers, teacher questions) follow in the next version of this file.*



# Read this first {-}

**What this file is.** A private study file for you (the student who presents). It is not a deliverable for the teacher. It tells the full story of the project, explains every technology and every equation in easy words, says exactly which parts of the four implemented papers to read, explains all 30 papers from the literature list, and gives 60+ likely teacher questions with answers.

**How to use it in the time you have.**

- **Night before, 45 minutes:** read Part 1 (the story) and the "numbers to remember" box below. Then read the answers to questions 1 to 12 in Part 6.
- **If you have 2 hours:** add Part 3 (how the simulator works) and the four paper sections in Part 4 (just the "10 sentences you can say" boxes).
- **If you have all night:** read the pointed sections of the four papers (Part 4 tells you which pages), then skim Part 5 (30 papers) and the rest of Part 6.
- **Golden rule:** if you do not know something, say what the files show and say "I did not test that". The honest answers in this file are written so you can say them without risk.

**Conventions in this file.**

- *Plain RL (PPO)* = the neural network outputs the heading change and the glide angle itself and learns from scratch.
- *Residual RL (hybrid)* = a hand-written rule (the "compensated rule") proposes the action and a small learned correction is added on top. It is not RL from scratch.
- "J" = the weighted time + energy cost per trip (lower is better). "J ratio" = A divided by B on the maps both solve; above 1 means A is worse.
- "CI" = 95% bootstrap confidence interval over maps.
- Every number comes from a file in `results/` or `docs/` (the file is named in brackets). If a number is not in a file it says **TBD**.
- This is a **simulation study**. Nothing was validated on a real glider. Say so early in the talk.

## Numbers to remember (all from files) {-}

| What | Number | File |
|---|---|---|
| Final test maps (Track E, evaluated once) | seeds 500000-500199 (200 maps) | `docs/HANDOFF.md`, `results/e_summary.csv` |
| Success: energy-aware planner (same information) | 87.5% | `results/e_summary.csv` |
| Success: Plain RL (PPO), best tuned, 5 seeds | 67.5 +/- 2.9% | `results/e_summary.csv` |
| Success: straight line / compensated rule | 57.5% / 54.5% | `results/e_summary.csv` |
| Plain RL (PPO) vs planner, success difference | -20.0 points (CI -26.4 to -13.7) | `docs/HANDOFF.md` (Track E), `results/e_paired.csv` |
| J ratio Plain RL (PPO) / planner | 1.171 (CI 1.164 to 1.240) | `results/e_paired.csv` |
| Glide angle flown by Plain RL (PPO) | 23.0 to 23.3 deg at every setting (action midpoint 23.0) | `results/e_glide.csv`, `results/b_glide.csv` |
| Glide change between energy weight 0 and 4: `split`, `discrete` diagnostics | 0.24 and 0.30 deg (needed 3) | `results/e_glide_criterion.csv` |
| Planner glide change between weight 0 and 4 | 27.0 to 19.4 deg (about 8 deg) | `results/b_glide.csv` |
| Residual RL (hybrid), main weight, 5 seeds, 2M steps, maps 800000-800199 | J ratio vs rule 0.987 (CI 0.972 to 1.001), success +2.3 points | `results/i2_criteria.csv`, `docs/RESIDUAL_RUNS.md` |
| Residual RL (hybrid) vs planner | J ratio 1.14 to 1.23, success 32 to 36 points lower | `docs/RESIDUAL_RUNS.md` |
| "Glide learned" (residual) | NO | `results/i2_criteria.csv` |
| Zhang 2025 trial | started, never evaluated (branch `zhang-lass`) | `docs/ZHANG_TRIAL_HANDOVER.md` on branch `zhang-lass` |
| Hayes 2022 | not applied (the gate test failed) | `results/e_glide_criterion.csv` |



# Part 1. WHAT HAPPENED: the full story of the project

Sources for this whole part: `docs/STATUS.md` (the dated build log), `docs/HANDOFF.md`, `docs/PROJECT_CONTEXT.md`, `docs/EVAL_PROTOCOL.md`, `docs/ASSUMPTIONS.md`, `docs/GLIDE_IDEAS.md`, `docs/RESIDUAL_RUNS.md`, `literature/*`. Times in the log are mixed: some entries are in IST and some in UTC (IST = UTC + 5:30). I keep the unit the log uses.

## 1.0 Honest statement about AI tools (say this clearly if asked)

- **AI coding assistants (Claude Code sessions) wrote most of the code, ran and automated the experiments, and drafted most documents and the report and slides.** They worked under your direction: you chose the topic, the question, and asked for specific extensions.
- What the repository itself shows about your direction:
  - The topic (underwater glider, RL, energy-aware routing, benchmark against straight-line and planners) and the 30-paper plan come from your chat (`docs/PROJECT_CONTEXT.md`).
  - Extensions recorded as "requested by the student through the orchestrating session": the glide-control diagnostics and the Hayes gate (`docs/ASSUMPTIONS.md`, Track E, 23:30 UTC 28 Nov), the residual-RL experiment, and the larger rerun with 3 to 5 seeds and 2M steps (Track I2, `docs/EVAL_PROTOCOL.md`).
  - Several design decisions were taken by the assistant without you ("decisions taken without the student", `docs/ASSUMPTIONS.md`, Track E and Track I headings).
- What I cannot tell from the files: which lines you wrote yourself. **Do not claim more than you did.** Say what you decided, what you checked, and what you can explain. This file is meant to make you able to explain all of it.
- The report ends with an editable paragraph "Acknowledgements and use of AI tools" (`deliverables/NOTES.md`). Check your course's AI policy and keep that paragraph if the policy requires disclosure.

## 1.1 The assignment and the plan (before any code)

- Assignment (`docs/PROJECT_CONTEXT.md`): choose ONE of 10 robotics topics. You chose **underwater glider**.
- Required deliverables: read 30 papers and collect their abstracts, read 3 of them thoroughly, give a 5-minute presentation with a simulation demo.
- Candidate project (from your earlier chat): RL, energy-aware navigation of an underwater glider through synthetic ocean currents (a Zermelo navigation problem), compared with a straight-line heading and Dijkstra / A* planner baselines.
- Constraints you set: laptop only, CPU training, Python, gymnasium, stable-baselines3 (PPO), about 2 days, publish on GitHub.
- Rule you set for the assistants: never invent citations or results; mark anything unverified.

## 1.2 Stage A: the first simulator and the "legacy" energy model (17-18 Nov 2026)

- **Build spec** (`docs/BUILD_SPEC.md`): 50 x 50 km domain, glider speed 0.3 m/s, 10-minute control step, at most 400 steps, start and goal 20 to 35 km apart, goal radius 1 km, leaving the domain = failure.
- **Currents** from a stream function (so the water is divergence-free): random Gaussian eddies plus weak drift, a meandering jet, and a time-varying double gyre kept for testing only. Tests check the divergence is about zero.
- **Legacy energy model (an assumption):** energy per step = (hotel power 0.5 W + turning power 5 W x |heading change| / pi) x 600 s. So energy is about hotel power times time plus a little for turning. Consequence you must remember: **energy tracked time, so there was no real time-versus-energy trade-off** (this is why the model was replaced later).
- **Dates and steps** (`docs/STATUS.md`, IST):
  - 2026-11-18 04:35: stage 0 (setup, Python 3.13, config file, package skeleton).
  - 04:40: stage 1 (fields, RK2 dynamics, straight-line baseline, first animation; 27 tests pass). On map 10006 the straight-line glider is captured by an eddy.
  - 04:45: stage 2, the classical planner (Dijkstra, 16-connected grid, 1 km spacing). On 100 validation maps: success straight 65%, planner 96%. The planner is not always better: slower than straight on 15 of 65 shared maps and uses more energy on 44 of 65, because its path follower turns about 5 times more.
  - 05:00: stage 3, the Gymnasium environment passes `check_env`. **First failure:** the world-frame observation reached only about 5% training success in 300k steps, so the observation was changed to a goal-aligned frame, which gave about 77% success on validation maps. Lesson: representation matters more than the algorithm.

## 1.3 Stage B: plain RL, the evaluation protocol and the legacy results (18 Nov)

- **Protocol fixed before looking at test results** (`docs/EVAL_PROTOCOL.md`): train maps 0-9999, validation 10000-10099, test 100000-100199, paired comparison on identical maps, 5 training seeds, bootstrap CIs over maps (2000 resamples).
- **Training:** PPO, 5 seeds, 2M steps each, 8 parallel environments, CPU, about 19 minutes per run with 5 in parallel.
- **Results on the 200 test maps** (`results/summary.csv`): success straight 65.5%, planner (time) 95.0%, planner (energy) 94.5%, random 2.5%, Plain RL (PPO) 80.4 +/- 2.7% (CI 75.5 to 84.9). Energy ratio vs straight for RL 0.994 (CI 0.975 to 1.013, no saving). So: RL beats the naive heading, loses to the full-knowledge planner.
- **Held-out double gyre:** straight 96.0%, planner 99.5 to 100%, RL 98.8 +/- 0.6%.
- **Experiments (stage 5):**
  - Pareto sweep (energy weight / time weight in 0, 0.25, 1, 4, 16): planner dominates RL; little real trade-off under the legacy model.
  - Ablations (3 seeds): no current observation 66.8% (straight-line level), no energy term 78.5% but energy ratio 1.72, one fixed training map 50.3 +/- 15.0%.
  - Noise robustness: success unchanged (about 81%) up to 0.3 m/s noise, energy ratio up to 1.64.
- **What failed here and why:**
  - **6M-step run was worse** (75.0 +/- 3.2%): PPO became unstable (policy std collapsed 0.77 to 0.04, clip fraction 0.2 to 0.29, KL spikes up to 0.57).
  - **"Stable" variant** (linear learning-rate decay + target KL 0.02), designed after seeing test results, so exploratory: 85.0 +/- 2.6% on test; re-checked once on fresh maps 200000-200199: stable 85.6 +/- 2.4% vs main 82.4 +/- 1.8%. A modest, consistent gain; ordering unchanged (planner still better).
- **Stage 6 (demos) and 7 (handoff):** `run_all.py` rebuilds every table, figure and GIF from raw results in about a minute; `docs/HANDOFF.md`, `LEARN.md`, `ASSUMPTIONS.md` written. 45 tests pass at that time.
- 2026-11-18 11:26 IST: `docs/IMPROVE_PLAN.md` written under a 6-minute deadline: ideas to beat the planner (global observation, residual RL on the planner, stable PPO, forecast-error test). Plan only, nothing run.

## 1.4 Stage C: the literature work (17-18 Nov, redone 28 Nov)

- **17 Nov (22:58 UTC):** first pass: 30 papers verified by live search, `papers_table.md`, `papers.csv`. Honest note in `docs/PAPER_NOTES.md`: this first pass only checked record pages; no full text was read.
- **Deep reads on 18 Nov** (`docs/PAPER_NOTES.md`, "read in full from the arXiv PDFs"): R1 Gunnarson 2021, R6 Mecanna 2025, R10 Braghin 2026 (arXiv 2607.13553). The planned survey (Panda 2020) was paywalled and replaced by R10. Zhang 2025 (R7) was paywalled and not read.
- **28 Nov (20:26 UTC):** literature v5: a new list of 30 papers (3 glider basics + 27 goal-focused, including four glider energy-model papers), `suggestion.md`, `revised_objective.md`, `glider_list_review.md`, `novelty_check.md`. Abstracts were fetched from OpenAlex, Semantic Scholar, arXiv, Springer, JMLR. For 3 Elsevier papers (#4, #8, #17) no abstract could be retrieved.
- **Novelty check** (`literature/novelty_check.md`): "first RL glider" is false; the claim you can make is a benchmark-level one (open, CPU-reproducible, glider-scale energy, planner baselines on paired maps, CIs, honest negative result). GitHub searches were done on 17-18 Nov and not repeated.
- **Reading status, honestly:** four papers were read in the parts used (Leonard & Graver, Gunnarson, Mecanna, and Braghin in full on 18 Nov), Yang 2022 only in the parts used for the energy model, Johannink 2019 as the idea; all the others only as abstracts or record pages.

## 1.5 Stage D: the buoyancy-pump energy redesign (28 Nov, Track D)

- **Why:** the legacy model had no genuine time-versus-energy trade-off. A real glider spends energy mostly on the buoyancy pump and the electronics ("hotel" load), and how it is flown (glide angle) changes energy per kilometre.
- **What was built** (21:20 UTC, `src/glider_rl/energy.py`, `configs/buoyancy.yaml`):
  - Steady-glide polar from Leonard & Graver 2001 (lab glider ROGUE coefficients, shape only).
  - Cycle energy = hotel power x cycle time + fixed energy + pump energy (structure from Yang et al. 2022).
  - Calibrated so the nominal glide gives 0.26 m/s and 5.3 km per 1000 m dive cycle (Rudnick & Cole 2011 abstract).
  - Second action: **glide angle in 18.9 to 27.2 deg** (speed 0.243 to 0.297 m/s; energy 7.1 to 9.2 kJ per km).
  - The planner now chooses the glide per edge from 5 levels and plans on the same coarse 11 x 11 map the RL agent sees (fairness). New local baseline `compensated`.
  - Legacy behaviour unchanged (a parity test); 61 tests pass.
- **Sanity check** (21:50 UTC, `results/buoyancy_sanity.csv`): L&G Table II reproduced within 1.6%; Petrel-L (other glider, independent) cycle time +9.1% / -4.0% and speed -8.3% / +4.1% off; range per energy 10.7% below Yang's Fig. 10a (but that was fitted, so not independent). The trade-off survives most parameter changes but vanishes at hotel load 3.5 W (`results/buoyancy_sensitivity.csv`).
- **Results on fresh split 400000-400199** (23:10 UTC, pre-registered, evaluated once, `results/b_summary.csv`): success straight 63.0%, compensated 58.5%, planner (time) 91.5%, planner (energy) 90.0%, Plain RL (PPO) 69.4 +/- 3.0% (5 seeds), privileged planner on true field 94.0%.
  - Planner beats RL: success -20.6 points (CI -27.1 to -14.3), J ratio 1.15 (CI 1.15 to 1.26).
  - Straight beats RL on J (1.04, CI 1.02 to 1.06) although RL succeeds more often.
  - **Trade-off is real for the planner and absent for RL.** Planner, energy weight ratio 0 versus 4, on the 82 maps both solve: 21.0 h and 206.9 kJ at ratio 0 versus 25.3 h and 157.8 kJ at ratio 4 (glide 27.0 deg versus 19.4 deg), `docs/HANDOFF.md` Track D. The paired ratios (ratio 0 over ratio 4) are 0.844 for time and 1.315 for energy; HANDOFF phrases them as "15.6% slower, 31.5% less energy", which describes the ratios, so quote the absolute numbers instead (`deliverables/NOTES.md` flags this wording). RL stays at about 23 deg at every weight.

## 1.6 Stage E: observation study and tuning study (28-29 Nov, Track E)

- **Pre-registered 28 Nov 23:10 UTC**, before training. 27 runs (observation study 3 variants x 3 seeds; 6 tuning configs x 3 seeds), 2M steps each, 4 in parallel (about 20 minutes per run).
- **Observation study (Gunnarson's idea)**, final test on fresh2 (500000-500199), `results/e_summary.csv`:
  - (a) flow-blind 56.3 +/- 2.8%
  - (b) + local current 60.8 +/- 4.6%
  - (c) full observation 64.8 +/- 2.3%
  - Same direction as the paper (39% to 100%) but far smaller steps.
- **Tuning study (Mecanna's idea)**, six configs chosen on validation maps only: clip 0.1, entropy bonus, smaller initial std (`tune_std`, the best), Mecanna-style small networks, reward shaping x10, glide-action gain x3. Best validation return 3.063 (`tune_std`) vs reference 2.886 +/- 0.255 seed std: the gain is smaller than the seed noise.
- **Final numbers on fresh2:** best tuned Plain RL (PPO) 67.5 +/- 2.9% (5 seeds) vs planner 87.5%, straight 57.5%, compensated 54.5%.
- **Failure to learn the glide:** every configuration flies 22.8 to 23.3 deg on average.
- **Diagnostics added at your request (23:35 UTC):** `split` (RL controls only the glide, heading from the rule) and `discrete` (13 x 5 levels). Both fail the pre-registered "glide learned" test (changes of 0.24 and 0.30 deg between energy weights 0 and 4; 3 needed). `split` was even worse than the rule it borrows its heading from.
- **Hayes 2022 was therefore NOT applied** (it was gated on this test).

## 1.7 Stage F: the glide diagnosis (29 Nov, Track H)

- Document `docs/GLIDE_IDEAS.md` (diagnosis on validation maps only, no test seeds). Plain-language findings:
  - **No bug** in the action path; the policy keeps exploring the glide.
  - **At the main weight there is almost nothing to learn from the glide:** a perfect glide is worth about 1 to 3% of J. The planner's lead over RL comes from route choice, not glide.
  - **Gradient signal is noise-dominated:** one reliable gradient sign needs about 189,000 to 356,000 steps while PPO updates on 2,048.
  - **Discount mismatch:** PPO uses gamma 0.99 but episodes are 150 to 400 steps; at weight 1 PPO's optimum points to the fastest glide (27 deg), but evaluation prefers about 20.7 deg.
  - **Proof of concept (gamma 0.999 alone, 1 seed, 1M steps):** glide moved only 0.18 deg between weights 0 and 4 (needed 3). So the discount alone is not the cause.
  - Recommendation: residual RL on the compensated rule + gamma-correct shaping.

## 1.8 Stage G: residual RL, preliminary run then the final rerun (29 Nov, Tracks I and I2)

- **Track I (preliminary):** pre-registered 10:05 UTC; residual RL (hybrid) following Johannink 2019: rule + learned correction (heading +/-15 deg per step, glide +/-4 deg), zero-initialised so the untrained agent IS the rule, gamma 0.999 and gamma-correct shaping. 1 seed, 1M steps (cut for time). The container restarted at about 10:20 UTC and killed seeds 1 and 2; one run was evaluated from a 400k-step checkpoint. Result on fresh3 (700000-700199): J ratio vs rule 0.970 (CI 0.949 to 0.991), success 57.5% vs 57.0%. The "glide learned" test passed on its letter but the rule alone already moves the glide 4.2 deg and the residual shifted it -1.0 / -0.0 deg, so that was not learning.
- **Track I2 (final rerun, 11 runs):** pre-registered 12:20 UTC, amended 12:38 UTC (full 2M steps, seeds 3 and 4 at the main weight). 11 runs finished 12:38 to 14:01 UTC (25 to 29 minutes each): weights 0, 1, 4 with seeds 0-2 each plus seeds 3-4 at weight 1. Evaluated once on fresh4 (800000-800199).
  - Main weight: J ratio vs rule **0.987 (CI 0.972 to 1.001)**, success +2.3 points (CI +0.2 to +4.6); fails the pre-registered 0.98 bar. The preliminary 0.970 was at the lucky end of the spread (single runs 0.971 to 1.002).
  - Planner still better at every weight (J ratio 1.14 to 1.23; success 32 to 36 points lower for the hybrid).
  - Plain RL (PPO), 5 seeds, main weight: 70.8 +/- 3.5% vs hybrid 56.8 +/- 0.4%: 14 points higher success.
  - "Glide learned": NO (the 3.6 deg gap is the rule's 4.1 deg minus 0.5 deg).
  - Per-run notes: `docs/RESIDUAL_RUNS.md`.

## 1.9 What failed, and why (summary list to learn)

- **World-frame observation:** about 5% success (fixed by a goal-frame observation).
- **6M-step training:** worse than 2M (PPO instability); fixed by LR decay and KL limit (exploratory).
- **Legacy energy model:** no real trade-off, so it was replaced.
- **Plain RL (PPO) lost to the planner** at every stage and with every setting tried.
- **Plain RL (PPO) never learned the glide**; six tuning configs and two diagnostics changed nothing.
- **Hayes 2022 not applied**, because the glide-learned gate failed.
- **Residual RL (hybrid):** small, consistent improvement on the rule (1 to 2% on J), far from the planner; glide dependence on the weight is the rule's.
- **Container restart** killed runs in Track I.
- **Track I ablation (consistency fix on Plain RL, 1 seed):** glide moved 0.19 deg; no effect on the glide.

## 1.10 What was dropped or not done (say these plainly)

- **Hayes et al. 2022:** not applied (gate test failed, `results/e_glide_criterion.csv`).
- **Zhang et al. 2025 (look-ahead "LASS" idea) trial: not completed.**
  - Branch `zhang-lass`: a look-ahead observation option was implemented (own code, not copied; the public repo `piao233/FieldNav-LASS` has no LICENSE file), 9 tests, pre-registration, and 9 training runs were started at 23:37 UTC on 28 Nov. The container ended; no run finished, nothing was evaluated, no results. The paper itself was never read (paywalled). Handover note: `docs/ZHANG_TRIAL_HANDOVER.md` on that branch.
  - What to say: "I found the paper and its code; I started an implementation of its look-ahead idea but the trial was not completed, so I report no result."
- **Not done at all:** real-glider data or validation; mission range in km (no battery source read); turning cost (set to 0); forecast-error experiment; CNN on the coarse map; residual on the planner; per-step glide reward; vorticity and short-history observations; separate actor/critic learning rates; longer training in the buoyancy model; a Colab notebook.
- **Paywalled energy papers** (Song 2019/2021, Asakawa 2016) were not read; values in `docs/NEEDS_FROM_USER.md` remain assumptions.
- **Seeds:** the weights 0 and 4 for residual RL have 3 seeds only; Plain RL at weights other than the main one have 3 seeds.



# Part 2. THE TECHNOLOGIES IN EASY WORDS

How to read each entry: **what it is**, **why we used it here**, **analogy**. Versions are from `requirements.txt` (Python 3.13, CPU only).

## 2.1 Language and numerical libraries

- **Python (3.13)**
  - What: a general-purpose programming language, easy to read.
  - Why here: all of the simulator, planner, training and plotting code is Python (package `glider_rl` in `src/glider_rl/`).
  - Analogy: the common language that every tool in the project speaks.
- **NumPy (2.5.5)**
  - What: fast arrays and maths (vectors, matrices, `exp`, `arctan2`).
  - Why: current fields, positions and headings are arrays; the whole simulator is NumPy maths.
  - Analogy: a calculator that works on a whole spreadsheet column at once.
- **SciPy (1.18.1)**
  - What: scientific routines. We use only its sparse graph shortest-path function (`scipy.sparse.csgraph.dijkstra`) in `planner.py`.
  - Why: the planner is a graph with hundreds of thousands of nodes (cell x arrival direction); SciPy's Dijkstra is fast.
  - Analogy: a ready-made GPS routing engine we feed with road lengths.
- **pandas (3.1.1)**
  - What: tables (data frames) with sorting, grouping, averaging, and CSV reading and writing.
  - Why: every episode result is a row in a CSV (`results/eval/*.csv`); the summaries in `results/*.csv` are computed with pandas.
  - Analogy: Excel that you can script.
- **matplotlib (3.11.2)**
  - What: plotting library.
  - Why: all figures (`results/figures/*.png`) and the frames of the animations.
  - Analogy: a drawing machine that follows a script.
- **imageio + imageio-ffmpeg**
  - What: writes GIF and MP4 files from a list of image frames.
  - Why: the demo animations (`results/figures/*.gif`, `.mp4`).
  - Analogy: a flip-book binder.

## 2.2 Reinforcement-learning stack

- **Reinforcement learning (RL)**
  - What: a way to learn a controller by trial and error: try an action, get a reward, adjust so that rewards are higher next time.
  - Why: the project asks whether a learned policy can steer the glider as well as a planner.
  - Analogy: learning to ride a bike by falling and adjusting, not by reading a manual.
- **Gymnasium (1.4.0)**
  - What: the standard Python interface for RL environments (`reset()`, `step(action)` returns observation, reward, done).
  - Why: `GliderEnv` in `env.py` is a Gymnasium environment; it passes Gymnasium's `check_env`. Any RL library can plug into it.
  - Analogy: a universal plug socket for RL.
- **Stable-Baselines3 (SB3, 2.9.2)**
  - What: a library of well-tested RL algorithms (PPO, A2C, SAC...).
  - Why: we use its PPO instead of writing our own (paper #30 in the list is the SB3 paper).
  - Analogy: buying a certified engine instead of building one.
- **PyTorch (2.15.0)**
  - What: a library for neural networks and automatic gradients. SB3 uses it under the hood.
  - Why: the policy network is a small PyTorch network (two hidden layers of 128 neurons). We run it on the CPU.
  - Analogy: the machine shop that SB3 uses; we rarely touch it directly (only to zero-initialise the last layer in residual RL, `train.py`).
- **PPO (Proximal Policy Optimization)**
  - What: a policy-gradient algorithm. It collects a batch of experience, then makes several small, clipped updates to the policy so it never changes too much in one go.
  - Why: stable, simple and the algorithm that Mecanna et al. 2025 found works in flows once tuned.
  - Analogy: a driver who corrects the steering in small safe amounts rather than wrenching the wheel.
  - Key knobs we used: clip range 0.2 (0.1 in some tuning), 8 parallel environments, 256 steps per environment per update, batch 256, 10 epochs, learning rate 3e-4, gamma 0.99, GAE lambda 0.95 (`configs/default.yaml`).
- **Actor-critic, policy, value function**
  - What: the "actor" network outputs the action (here the mean of a Gaussian over heading change and glide); the "critic" network estimates how good a state is, to reduce noise in learning.
  - Analogy: a player and a coach.
- **Gaussian policy and its "std"**
  - What: the policy outputs a mean action and a spread (std). During training it samples around the mean to explore; in evaluation we use the mean (deterministic).
  - Why it matters here: "initial std 0.37" was the best tuning; the untrained mean action is 0, which is the glide midpoint 23.0 deg.
- **GAE (generalised advantage estimation), lambda 0.95**
  - What: a way to compute "how much better was this action than usual" that trades bias for variance.
  - Analogy: grading a move by looking a few moves ahead instead of only at the final score.
- **VecNormalize**
  - What: an SB3 wrapper that rescales observations to roughly mean 0, std 1 using running statistics.
  - Why: used from Track D on; Mecanna's recipe. Statistics are saved next to the model (`*_vecnorm.npz`).
- **Reward shaping and potential-based shaping**
  - What: extra reward hints that speed up learning; "potential-based" ones do not change which policy is best.
  - Why: progress reward k x (distance decrease) / d0, k = 5.
  - Analogy: "warmer, colder" hints in a treasure hunt.
- **Learning-rate decay, target KL, entropy bonus, clip range, discount gamma**
  - Learning-rate decay: the step size shrinks to 0 over training (used from the "stable" variant on).
  - Target KL 0.02: stop an update early if the policy changed too much.
  - Entropy bonus: a reward for staying random, to keep exploring (tested at 0.005).
  - Clip range: how far one update may change action probabilities.
  - Discount gamma: how much future reward counts (0.99 normally, 0.999 in residual RL).
- **TensorBoard (2.21.0)**
  - What: a dashboard that plots training curves from log files.
  - Why: SB3 writes its logs (CSV and TensorBoard event files) into `results/runs/<run>/`; the repo figures read the CSVs.
- **Seeds**
  - What: a number that fixes the random generator so a run can be repeated.
  - Why: every map comes from an integer map seed; every training run from a training seed; we train 3 to 5 seeds and report mean +/- std.

## 2.3 Planning and classical methods

- **Dijkstra's algorithm**
  - What: finds the cheapest path in a graph with non-negative costs, by always expanding the cheapest unexplored node.
  - Why: the classical baseline. Nodes = grid cell + arrival direction; edge cost = travel time or weighted time+energy given the current. Implemented via SciPy.
  - Analogy: Google Maps with traffic = the ocean current.
- **A\***
  - What: Dijkstra plus a guess (heuristic) of the remaining distance so it explores fewer nodes. Same answer, less work.
  - Why mentioned: the build spec and papers say "Dijkstra / A*". **The code implements Dijkstra**, not A*. Say so if asked.
- **Zermelo problem**
  - What: the fastest route for a vehicle with fixed speed through a known flow.
  - Analogy: a swimmer crossing a river that drifts them sideways.
- **Compensated rule** (local baseline): steer the crab heading that makes the ground track point at the goal, using only the current under the glider, and pick the best glide from 5 levels. See Part 3.

## 2.4 Configuration, testing and statistics

- **YAML config files** (`configs/default.yaml`, `configs/buoyancy.yaml`)
  - What: human-readable text files that hold every number (domain size, speeds, reward weights, PPO settings).
  - Why: nothing is hard-coded; change a number, rerun, same pipeline. `buoyancy.yaml` inherits `default.yaml` and overrides a few keys. Any value can be overridden on the command line with `--set a.b=value`.
  - Analogy: the settings menu of a game.
- **pytest (9.2.0)**
  - What: a test runner. Tests are small functions that check a fact (e.g. "divergence of every field is about 0").
  - Why: 72 tests were reported passing at the last full count in `docs/STATUS.md` (Track I); they pin the physics, the planner and the legacy numbers (a parity test).
  - Analogy: smoke alarms in the code.
- **Bootstrap confidence interval**
  - What: resample the test maps with replacement 2000 times, recompute the statistic each time, take the 2.5% and 97.5% quantiles.
  - Why: says how much the result would change with a different sample of maps.
  - Analogy: asking "if I had drawn another 200 maps, how different might the average be?"
- **Paired comparison**
  - What: all methods run on the same maps and the per-map difference is analysed.
  - Why: map difficulty varies enormously; pairing removes that noise.
- **Pre-registration**
  - What: writing the test plan and decision rules in `docs/EVAL_PROTOCOL.md` before looking at test results.
  - Why: prevents tuning on the test data and quietly choosing the good-looking result.
- **Success rate, J, energy ratio**: share of maps reaching the goal; the weighted time+energy cost; energy relative to the straight line on maps both solve.

## 2.5 Tooling for code and documents

- **venv and pip**: an isolated Python environment and the package installer (`requirements.txt`; `pip install -e . --no-deps` installs the package from `src/`). Analogy: a clean toolbox per project.
- **git and GitHub**
  - What: git records every change as a commit; GitHub hosts the repository and branches.
  - Why: the repo `pranaychdey20-lab/glider-zermelo-rl`; work was done in tracks and some on branches (`glide-ideas`, `zhang-lass`).
  - Analogy: a time machine with a shared drive.
- **CSV files**: plain tables; every episode of every evaluation is one row, so any number can be re-derived.
- **pandoc, python-docx, python-pptx** (plus optional LibreOffice)
  - pandoc: converts Markdown to Word (and other formats); used for this file and the report template.
  - python-docx: builds Word documents from Python; python-pptx: builds PowerPoint slides from Python (`deliverables/build_report.py`, `build_deck.py`).
  - LibreOffice: renders .docx/.pptx to PDF and images for visual checks.
  - Analogy: a printing press that takes the numbers straight from the result files so they cannot be mistyped.
- **Claude Code / AI assistants**: tools that wrote and ran much of the code under your direction (see 1.0).

## 2.6 Maths and modelling words you will meet

- **Stream function (psi)**: one scalar map from which both current components are computed; guarantees no water appears or disappears.
- **Divergence-free**: du/dx + dv/dy = 0.
- **RK2 (midpoint method)**: a more accurate way to step the position forward in time than plain Euler.
- **Hotel load**: constant electric power of electronics and sensors.
- **Glide angle, pitch, angle of attack**: the angle of the path, the body tilt and the wing's angle to the flow.
- **Dive cycle**: one dive to depth and climb back (hours long); we use its average speed and power.
- **Pareto front**: the set of results where improving one goal (time) worsens the other (energy).
- **Ablation**: remove one ingredient, retrain, see what changes.



# Part 3. HOW THE SIMULATOR WAS BUILT, step by step

Sources: `src/glider_rl/*.py` (docstrings), `configs/*.yaml`, `docs/ASSUMPTIONS.md`, `docs/LEARN.md`. Worked numbers below were computed by running the repo's own formulas (stream-function eddy, crab heading, glide model) or are taken from the files; each says which.

## 3.0 The whole system in one picture (words)

1. A **map seed** (an integer) fixes a current field, a start point and a goal (`fields.make_task`).
2. A **controller** (straight line, compensated rule, planner, Plain RL, Residual RL) looks at what it is allowed to see and chooses an action every 10 minutes: a heading change and (buoyancy model) a glide angle.
3. The **dynamics** move the glider: ground velocity = its own velocity through the water + the current. The **energy model** counts the energy of that step.
4. The **environment** turns that into an observation and a reward, and ends the episode on success, leaving the domain, or timeout (400 steps = 66.7 h).
5. **Evaluation** runs every controller on the same fixed maps and writes one CSV row per episode; scripts turn the rows into tables and figures.

## 3.1 Ocean currents from a stream function

**Idea.** Instead of storing a velocity map, we store one smooth scalar map psi (the stream function), and compute the current from its slopes: u = d(psi)/dy, v = -d(psi)/dx. `fields.py`.

**Why divergence-free.** Divergence = du/dx + dv/dy = psi_yx - psi_xy = 0 because mixed second derivatives are equal. Physically: water is neither created nor destroyed; currents swirl and flow but never pile up or drain from nothing. This makes the field look like a real incompressible ocean layer.

**Gaussian eddy.** psi = s A exp(-r^2 / (2 R^2)), with A = peak x R x sqrt(e) so that the swirl speed peaks at radius r = R with value `peak`. s = +1 counter-clockwise, -1 clockwise.

- **Worked example (computed with the repo's formulas).** peak 0.4 m/s, R = 8 km. A = 0.4 x 8000 x 1.6487 = 5276 m^2/s.
  - At r = R (8 km east of the centre): speed 0.400 m/s, pointing north-south (tangential).
  - At r = 2R (16 km): 0.179 m/s. At the centre: 0.
  - Numerical divergence at (3 km, 2 km) by finite differences: 1.4e-15 s^-1 (zero up to round-off).

**The three families** (`docs/ASSUMPTIONS.md`):

- **Eddies:** 3 to 6 Gaussian eddies, radius 5 to 12 km, peak 0.1 to 0.5 m/s, random spin and centre (centres may lie slightly outside the domain) + a weak uniform drift of 0 to 0.05 m/s. 70% of maps.
- **Meandering jet:** psi = U W tanh((eta - eta_c(xi)) / W): a narrow fast stream, core speed 0.2 to 0.5 m/s, width 3 to 6 km, random direction, meander amplitude up to 6 km, wavelength 20 to 50 km. 30% of maps.
- **Double gyre:** two counter-rotating cells whose dividing line sloshes (Shadden-type; period 2 days, peak 0.2 to 0.4 m/s). **Held-out test field only; never used for training.** It is easier for every method.
- Every field comes from `numpy.random.default_rng([seed, stream])`, so the same seed always gives the same map.

**Start and goal:** start inside a 3 km margin; goal 20 to 35 km away; goal radius 1 km; leaving the 50 x 50 km box = failure.

## 3.2 Glider motion and RK2

**Equation.** ground velocity = V (cos h, sin h) + current(x, y, t), where V is the speed through the water and h is the heading. The heading is held fixed over one 600 s step.

- **Worked example (numbers by hand).** V = 0.26 m/s heading east, current (0, 0.2) m/s north. Ground velocity (0.26, 0.20), speed 0.328 m/s, track 37.6 deg north of east. In 600 s the glider moves (156 m, 120 m).

**Why RK2 (midpoint method).** Euler uses the velocity at the start of the step for the whole step; RK2 takes a half step first, evaluates the velocity there, and uses that. Much more accurate in a curving eddy. We use 2 sub-steps per 600 s step.

- **Worked example (computed).** Start 8 km west of a 0.4 m/s eddy centre, heading east, one 600 s step with one sub-step: Euler is off by 3.6 m from a fine reference; RK2 is off by 0.02 m. (`tests/test_fields_dynamics.py` checks RK2 error < 10% of Euler's.)

**Turn limit.** Heading change at most 30 deg per step (action +/-1 times `max_turn_deg`).

## 3.3 Energy: the legacy model, then the buoyancy-pump model

### Legacy model (Track A; assumption)

- e_step = (e_hotel + e_turn |dh| / pi) x dt, with e_hotel = 0.5 W, e_turn = 5 W, dt = 600 s.
- **Worked example.** Straight step: 0.5 x 600 = 300 J. A 30 deg turn: |dh|/pi = 1/6, extra power 5/6 = 0.83 W, total 1.33 W x 600 = 800 J (2.7 times the hotel power for that step).
- **Limit:** energy about hotel x time, so saving time saves energy. No trade-off. That is why it was replaced.

### Buoyancy-pump model (Track D; `energy.py`, `configs/buoyancy.yaml`)

**Physics in four lines.**

1. A glider has no propeller. It pumps oil to be slightly lighter or heavier than water (net buoyancy B). It then sinks or rises, and its wings turn that vertical motion into forward motion along a slanted path of **glide angle gamma**.
2. In a steady glide three forces balance. Leonard & Graver (2001) eq. 39 gives, for glide angle gamma, the angle of attack alpha from the quadratic **K_D alpha^2 - K_L tan(gamma) alpha + K_D0 = 0** (take the smaller root), and the speed from B = C_R(gamma) V^2.
3. Glide is only possible if tan(gamma) >= 2 sqrt(K_D K_D0) / K_L (L&G eq. 41). With ROGUE's K_D0 = 18, K_D = 109, K_L = 306 that minimum is 16.15 deg (computed).
4. Horizontal speed v_h = V cos(gamma), vertical speed w = V sin(gamma).

**Worked example at the nominal glide gamma = 20.67 deg (computed from the repo).**

- tan(gamma) = 0.3774, K_L tan(gamma) = 115.5; discriminant = 115.5^2 - 4 x 109 x 18 = 5492, sqrt = 74.1; alpha = (115.5 - 74.1) / (2 x 109) = 0.190 rad = 10.9 deg (the repo gives 10.89 deg).
- Speed along the path V = 0.2778 m/s, horizontal speed v_h = 0.2600 m/s, vertical speed w = 0.0981 m/s.
- One 1000 m dive-and-climb cycle: time = 2 x 1000 / 0.0981 = 20,390 s = 5.66 h; range = 2000 / tan(gamma) = 5.30 km. (Rudnick & Cole 2011 report 5.6 h and 5.3 km for a Spray glider.)
- **Energy per cycle** = hotel power x time + fixed + pump = 0.5 x 20,390 + 8.8 + 20.6 kJ = 10.2 + 8.8 + 20.6 = **39.6 kJ**. Per km: 39.6 / 5.30 = **7.47 kJ/km**. Average power 1.94 W.
  - Pump energy = 2 B d / eta = 2 x 4 N x 1000 m / 0.389 = 20.6 kJ (B = 4 N is ASSUMED; eta is implied).
  - Fixed 8.8 kJ and the pump share 0.7 are ASSUMED / fitted (see below).

**The glide table (computed; this is the trade-off in numbers):**

| glide angle | speed v_h [m/s] | cycle time [h] | range per cycle [km] | power [W] | energy [kJ per km] |
|---|---|---|---|---|---|
| 18.87 deg (shallowest allowed) | 0.2431 | 6.69 | 5.85 | 1.72 | 7.08 |
| 20.67 deg (nominal) | 0.2600 | 5.66 | 5.30 | 1.94 | 7.47 |
| 23.03 deg (action midpoint) | 0.2766 | 4.73 | 4.70 | 2.23 | 8.05 |
| 27.19 deg (steepest allowed) | 0.2966 | 3.65 | 3.89 | 2.74 | 9.23 |

- **Reading it:** steeper = faster horizontally (+22% from 18.9 to 27.2 deg) but more pump strokes per km (+30% energy per km). Fast and frugal now pull in different directions. That is the trade-off.
- **Where the range 18.9 to 27.2 deg comes from:** pitch limits 6 deg < |pitch| < 20 deg (Yang et al. 2022 eqs. 25-26) mapped through the polar (pitch = gamma - alpha).
- **Above about 35 deg v_h falls again**, so steeper glides would be dominated anyway.
- **Calibration:** the drag scale is chosen so that the horizontal speed at the reference glide is 0.26 m/s (Rudnick & Cole abstract). Non-hotel energy per cycle E0 = 29.4 kJ comes from a least-squares fit to four points read off Yang et al. 2022 Fig. 10a (reading error about +/-0.005 m/J).
- **Sourced vs assumed:** sourced: polar shape, glide limits, hotel range, depth, calibration targets. **Assumed:** net buoyancy B = 4 N, pump share 0.7, fixed surface energy, turning cost 0 W, depth-averaged 2-D currents. Full table: `docs/ASSUMPTIONS.md`.
- **Cycle averaging:** a real cycle takes hours but our step is 10 minutes, so each step uses the cycle-averaged speed v_h(gamma) and power P(gamma). Changing the glide mid-cycle is idealised.
- **Sanity check** (`results/buoyancy_sanity.csv`): L&G Table II reproduced within 1.6%; Petrel-L sea-trial cycle time -4.0% and speed +4.1% (independent); Yang's model cycle time +9.1% and speed -8.3%; range per energy about 10.7% below Fig. 10a at 0.5 W (fitted, so not independent). The trade-off vanishes at a hotel load of 3.5 W (`results/buoyancy_sensitivity.csv`).

## 3.4 The environment (observation, action, reward, termination)

`src/glider_rl/env.py` (class `GliderEnv`, Gymnasium interface).

**Action (buoyancy mode, 2 numbers in [-1, 1]).**

- a[0]: heading change = a[0] x 30 deg.
- a[1]: glide angle mapped linearly onto 18.87 to 27.19 deg. **a[1] = 0 means 23.03 deg.** (A Gaussian policy starts with mean 0, so an untrained policy starts at 23 deg. This is the "stuck at 23 deg" story.)

**Observation (all roughly of order 1; goal frame).**

- 62 legacy entries: distance to goal (two normalisations), sin and cos of heading relative to the goal direction, local current (along, across the goal direction) / V, a 5 x 5 patch of currents with 2 km spacing (8 x 8 km), elapsed time, energy used, position / domain size, sin and cos of goal bearing.
- Buoyancy adds: last glide setting (1) and an 11 x 11 coarse map of the whole domain (5 km spacing, u and v = 242 entries). Total **305**.
- **Why goal frame.** The first version used world-frame vectors and learned only about 5% success; re-expressing the same information relative to the goal direction gave about 75% success. Representation mattered more than the algorithm.
- Observation variants for the study: `goal` (9 entries, flow-blind), `goal_current` (11 entries), `full` (305).

**Reward per step (each term is logged).**

- r = - w_time dt / T_scale - w_energy e_step / E_scale + k (d_prev - d_now) / d0, plus a terminal term: +5 on reaching the goal, -5 on leaving the domain, -5 on timeout.
- T_scale = d0 / V (still-water straight-line time); E_scale = P_nominal x T_scale. k = 5.
- **Worked example (computed).** d0 = 27 km, V = 0.26 m/s: T_scale = 103,846 s = 28.8 h; E_scale = 201.6 kJ. One 600 s step at the nominal glide closing 150 m: time term -0.00578, energy term -0.00578 (they are equal at weight 1 because E_scale = P_nominal x T_scale), progress +5 x 150 / 27,000 = +0.0278. So r = +0.0162.
- **Shaping telescopes.** Summed over an episode, the progress terms equal k (1 - d_final/d0), so circling can never farm reward; leaving or timing out costs 5.
- **No "stay still" loophole:** the glider always moves at speed V through the water; time and energy cost accrue every step.
- Optional switches: `dense_scale` (x10 shaping test), `potential_gamma` (gamma-correct shaping, residual RL).

**The objective J used to compare methods.** J = w_time T / T_scale + w_energy E / E_scale for an episode (= -(time + energy parts of the return)). Main weight: w_time = w_energy = 1. **Illustrative arithmetic** (not a file number): a 27 km trip taking 24.6 h and 193.2 kJ gives J = 24.6/28.8 + 193.2/201.6 = 0.85 + 0.96 = 1.81. J is only compared on maps both methods solve, as a per-map ratio.

**Weights for the Pareto sweep:** w_energy / w_time in {0, 0.25, 1, 4, 16} with w_time + w_energy = 2.

## 3.5 The controllers

### 3.5.1 Straight line (`straight`)

- Point the nose at the goal every step (up to the turn limit), nominal glide 20.67 deg. No current compensation.
- **Fails** when currents are comparable to V: it is swept around eddies.

### 3.5.2 Compensated rule (`compensated`, local information only)

- **Idea (Zermelo "crab heading").** To move along direction d, the glider must cancel the cross-current. Ground speed s = c.d + sqrt(V^2 - (c x d)^2), valid only if |c x d| <= V.
- **Worked example (computed).** V = 0.26 m/s, goal due east, current 0.2 m/s from the south pushing north (all cross): heading 50.3 deg south of east (it aims into the current), ground speed 0.166 m/s. A 1 km edge takes 6020 s instead of 3846 s. If the current were 0.2 m/s straight along the track: ground speed 0.46 m/s, 2170 s. If the cross-current were 0.3 > 0.26: cannot hold the track (edge removed / fight at the fastest glide).
- **Glide choice** (buoyancy model): from 5 levels, pick the glide that minimises (w_time + w_energy P / P_nominal) / ground speed towards the goal. Uses only the current at the glider's position, which Plain RL also observes. **It is the fair local counterpart to RL.**
- **Observed side effect:** it is not better than straight on success (58.5% vs 63.0% on fresh split 400000-400199; 54.5% vs 57.5% on fresh2).

### 3.5.3 Dijkstra planner (`planner_time`, `planner_energy`)

- **Graph:** grid with 1 km spacing, nodes at least 1 km from the walls, **16 moves** per cell. Node = (cell, arrival direction), so a heading change between consecutive edges can be charged.
- **Edge cost:** travel time T = length / ground speed (crab heading from the current at the edge midpoint). Energy-aware cost per glide level g: (w_time + w_energy P(g) / P_nominal) x T_g; the cheapest of 5 glide levels is kept (exact, because edges are independent when turning is free).
- **Time-optimal planner** is w_energy = 0.
- **Fair information:** in the main comparison the planner plans on the same **11 x 11 coarse map** (bilinear interpolation) that the RL agent observes; the **privileged** planner (`*_full`) plans on the true 1 km field and is reported separately (94.0% on fresh split 400000-400199).
- **Execution:** a path follower with a 2 km look-ahead point, computing the crab heading from the true local current at the glider, flying each segment at the glide chosen for it. For time-varying fields (double gyre) it re-plans every 36 steps.
- **Why it wins** (answer in Part 6): it searches the whole map for the cheapest route and has the glide per edge as a free choice; RL has to learn an approximation of that search.

### 3.5.4 Plain RL (PPO)

- PPO outputs both actions (heading change and glide). Observation `full` (305 entries) unless a variant is stated. MLP 128 x 128. Deterministic (mean) action at test time.
- Best configuration (`tune_std`): initial action std 0.37 (log_std_init -1), 5 seeds.
- Behaviour: reaches the goal more often than the straight line, flies about 23 deg at every weight.

### 3.5.5 Residual RL (hybrid)

- The environment first computes the compensated rule's action, then adds the learned residual: heading change + a[0] x 15 deg (clipped to 30 deg), glide + a[1] x 4 deg (clipped to 18.9 to 27.2 deg).
- **Zero-initialised last layer:** the policy's mean action starts exactly at 0, so the untrained agent IS the rule. Initial std 0.37.
- Extras: gamma 0.999 and gamma-correct shaping k(gamma Phi(s') - Phi(s)), Phi = -d/d0; terminal state keeps its true potential so leaving the domain is never rewarded.
- **Worked example.** Rule says turn +10 deg, glide 24.1 deg. Network outputs (0.4, -0.5): heading change = 10 + 0.4 x 15 = 16 deg; glide = 24.1 - 0.5 x 4 = 22.1 deg.
- It is a hybrid. Say "hybrid" every time.

## 3.6 The training recipe

(`configs/default.yaml`, `configs/buoyancy.yaml`, `src/glider_rl/train.py`)

1. Sample a random training map seed from 0-9999 at every reset (8 parallel environments, 256 steps each per update).
2. PPO updates: batch 256, 10 epochs, learning rate 3e-4 decaying linearly to 0, target KL 0.02, clip 0.2, gamma 0.99 (0.999 residual), GAE 0.95, net 128 x 128, 2M steps.
3. **VecNormalize** on observations.
4. Every 200k steps run the deterministic policy on the 100 validation maps (10000-10099); keep the checkpoint with the best mean return (`val_model.zip`). The final model is also a candidate.
5. Evaluate that checkpoint once on the fresh test split.
6. About 20 to 30 minutes per 2M-step run on one CPU core (4 runs in parallel).
7. Logs: `results/runs/<run>/episodes.csv`, `progress.csv`, `val_log.csv` (models are git-ignored except a few in `results/models/`).

## 3.7 The evaluation protocol

(`docs/EVAL_PROTOCOL.md`; written before looking at test results; deviations dated in `docs/ASSUMPTIONS.md`)

| split | seeds | use |
|---|---|---|
| train | 0-9999 | sampled during training |
| validation | 10000-10099 | all design decisions and checkpoint selection |
| test (legacy) | 100000-100199 | Track A final numbers |
| confirm | 200000-200199 | the `stable` variant check |
| fresh | 400000-400199 | Track D (buoyancy) |
| fresh2 | 500000-500199 | Track E (final numbers of the observation and tuning study) |
| fresh3 | 700000-700199 | Track I (preliminary residual, 1 seed) |
| fresh4 | 800000-800199 | Track I2 (residual rerun, 11 runs) |
| held-out | same seeds with the double gyre field forced | never trained on |

- **Each fresh split is evaluated once per final model**; a new split was opened for each new question.
- **Paired maps:** all methods on identical maps. Time and energy are computed only on maps every method in the comparison solves (otherwise survivorship bias).
- **Bootstrap:** resample the 200 maps 2000 times, recompute the mean, take the 2.5% and 97.5% quantiles. **Worked example:** per-map times 20, 22, 30 h, mean 24; one resample picking maps (1, 1, 3) gives 23.3, another (3, 3, 2) gives 27.3; the spread of thousands of such means is the uncertainty from the choice of maps. Std over training seeds is a different uncertainty (which training run we got).
- **Pre-registered decision rule:** "A beats B" only if (a) A's success is not lower (CI of the success difference does not lie entirely below 0) and (b) the paired J-ratio CI lies entirely below 1. "B beats A" if the success-difference CI lies entirely below 0 or the J-ratio CI lies entirely above 1. Otherwise "no significant difference".
- **Reporting:** mean +/- std over training seeds; CI over maps.

## 3.8 Code structure in plain words

| file | what it does |
|---|---|
| `src/glider_rl/fields.py` | builds current fields (eddies, jet, double gyre) from a seed; makes a `Task` (field + start + goal); `CoarseSnapshot` = the 11 x 11 map view |
| `src/glider_rl/dynamics.py` | moves the glider one step (RK2), counts the step energy (legacy or buoyancy) |
| `src/glider_rl/energy.py` | the buoyancy-pump model: glide polar, cycle energy, speed and power vs glide angle (`GlideModel`) |
| `src/glider_rl/env.py` | the Gymnasium environment: observation, action modes (continuous, split, discrete, residual), reward, termination, episode metrics |
| `src/glider_rl/baselines.py` | straight-line, random, and the compensated rule; the generic `run_episode` |
| `src/glider_rl/planner.py` | the Dijkstra planner (graph building, glide choice per edge) and the path follower |
| `src/glider_rl/train.py` | PPO training with SB3: normalisation, LR decay, validation checkpoint selection, loggers |
| `src/glider_rl/experiments.py` | the list of every experiment group (main, Pareto, ablations, tuning, residual) and a parallel launcher |
| `src/glider_rl/evaluate.py` | runs methods on fixed splits, writes per-episode CSVs, computes paired summaries and bootstrap CIs |
| `src/glider_rl/plots.py`, `animate.py` | figures and the GIF / MP4 animations |
| `src/glider_rl/utils.py` | config loading with inheritance and overrides, angle wrap, seed splits, bootstrap |
| `run_all.py` | rebuilds all summaries, figures and animations from the saved raw results in about a minute (no model needed) |
| `scripts/` | analysis scripts per track (`track_e_*.py`, `i_*.py`, `i2_*.py`, `h_*.py`, `buoyancy_sanity.py`, `record_demos.py`) |
| `tests/` | pytest tests: fields, dynamics, planner, env, energy (including a parity test for the legacy numbers), residual mode |
| `configs/` | `default.yaml` (all numbers; legacy default), `buoyancy.yaml` (inherits and overrides) |
| `docs/` | spec, protocol, assumptions, learning notes, handoff, status, paper notes |
| `deliverables/` | report (docx/pdf), slides, study guide, Q&A, demo scripts and the generators |

## 3.9 How to run and demo

(from `HOWTOUSE.md`; run from the repository root with the virtual environment active)

```
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && pip install -e . --no-deps
pytest -q                          # tests, about 10 seconds
python run_all.py                  # rebuild every table, figure, GIF from saved results, about 1 minute
python deliverables/make_demo.py --kind plain --map 10006      # Plain RL (PPO) vs straight vs planner
python deliverables/make_demo.py --kind residual --map 10006   # Residual RL (hybrid) vs rule vs planner
python deliverables/make_demo.py --kind plain --map 100000 --field double_gyre --seed 1   # held-out gyre
```

- Output: `results/figures/my_demo.gif` and `.mp4`. Colours: red = straight, blue = compensated, purple = energy-aware planner, orange = time-optimal planner, green = the RL agent.
- Pre-made clips need no command: `deliverables/assets/demos/demo_plain_rl_val10006.mp4`, `demo_residual_rl_val10006.mp4`, and the older legacy-model clips.
- Seeds 10000 to 10099 are validation maps; use them for the demo (not the test seeds).
- **Do not run `--evaluate` or `--full` in a demo** (hours).
- **A 2-minute demo script** is in `HOWTOUSE.md` section 7.
- **If the demo fails on the day:** open the GIF or MP4 and say what it shows; mention that `python run_all.py` rebuilds everything.
- A model only works with the config it was trained with; use `make_demo.py`, which pairs them.


