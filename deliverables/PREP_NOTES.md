---
title: "PREP NOTES: private preparation file for the presentation"
subtitle: "Energy-aware RL navigation of an underwater glider (glider-zermelo-rl)"
---

# Table of contents {-}

- **Read this first** and the numbers to remember
- **Part 1. What happened** (the full story, stage by stage)
  - 1.0 Honest statement about AI tools; 1.1 The assignment; 1.2 Stage A first simulator and legacy energy model; 1.3 Stage B plain RL, protocol, legacy results; 1.4 Stage C literature work; 1.5 Stage D buoyancy-pump redesign; 1.6 Stage E observation and tuning study; 1.7 Stage F glide diagnosis; 1.8 Stage G residual RL (preliminary and final); 1.9 What failed and why; 1.10 What was dropped or not done (Hayes, Zhang)
- **Part 2. The technologies in easy words** (Python, NumPy, SciPy, pandas, matplotlib, imageio, Gymnasium, Stable-Baselines3, PyTorch, PPO, Dijkstra / A*, YAML, pytest, bootstrap, git/GitHub, pandoc / python-docx / python-pptx, TensorBoard, ...)
- **Part 3. How the simulator was built**
  - 3.1 Currents from a stream function; 3.2 Glider motion and RK2; 3.3 Energy models (legacy and buoyancy); 3.4 Environment (observation, action, reward); 3.5 Controllers (straight, compensated, planner, Plain RL, Residual RL); 3.6 Training recipe; 3.7 Evaluation protocol; 3.8 Code structure; 3.9 How to run and demo; 3.10 Supplementary MATLAB/Octave simulation (small add-on)
- **Part 4. How each paper was implemented**
  - 4.1 Leonard & Graver 2001; 4.2 Gunnarson 2021; 4.3 Mecanna 2025; 4.4 Johannink 2019; 4.5 Supporting papers not implemented (Yang, Rudnick & Cole, Hayes, Zhang, Braghin, Jing, Zhou)
- **Part 5. The 30 papers** (citation, link, group, access, explanation, contribution, abstract)
- **Part 6. Teacher questions** (78 questions)
  - 6.1 Objective and motivation (Q1-5); 6.2 Glider physics (Q6-10); 6.3 Mathematics (Q11-17); 6.4 Energy model (Q18-23); 6.5 RL and PPO (Q24-29); 6.6 Reward design (Q30-33); 6.7 Planner (Q34-38); 6.8 Evaluation and statistics (Q39-44); 6.9 Results and negative results (Q45-50); 6.10 The glide diagnosis (Q51-54); 6.11 Residual RL (Q55-58); 6.12 Papers and literature (Q59-63); 6.13 Novelty (Q64-65); 6.14 Limitations (Q66-68); 6.15 Reproducibility and code (Q69-72); 6.16 AI-tool use and academic integrity (Q73-75); 6.17 What next (Q76-78)



# Read this first {-}

**What this file is.** A private study file for you (the student who presents). It is not a deliverable for the teacher. It tells the full story of the project, explains every technology and every equation in easy words, says exactly which parts of the four implemented papers to read, explains all 30 papers from the literature list, and gives 60+ likely teacher questions with answers.

**How to use it in the time you have.**

- **Night before, 45 minutes:** read Part 1 (the story) and the "numbers to remember" box below. Then read the answers to questions 1 to 12 in Part 6.
- **If you have 2 hours:** add Part 3 (how the simulator works) and the four paper sections in Part 4 (just the "10 sentences you can say" boxes).
- **If you have all night:** read the pointed sections of the four papers (Part 4 tells you which pages), then skim Part 5 (30 papers) and the rest of Part 6.
- **Golden rule:** if you do not know something, say what the files show and say "I did not test that". The honest answers in this file are written so you can say them without risk.

**Stage names.** The repo docs call the work stages "Track A" to "Track I". Here: Stage A = Track A (first simulator, legacy energy), Stage D = Track D (buoyancy-pump energy), Stage E = Track E (observation and tuning study), Stage F = Track H (glide diagnosis), Stage G = Tracks I and I2 (residual RL, preliminary and final rerun). The Zhang look-ahead trial was Track G in the docs.

**File locations.** The repo is being tidied by another session; if a file in `docs/` is not where I say, look in `docs/dev-notes/`. Use the file name.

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
| Final test maps (Stage E, evaluated once) | seeds 500000-500199 (200 maps) | `docs/HANDOFF.md`, `results/e_summary.csv` |
| Success: energy-aware planner (same information) | 87.5% | `results/e_summary.csv` |
| Success: Plain RL (PPO), best tuned, 5 seeds | 67.5 +/- 2.9% | `results/e_summary.csv` |
| Success: straight line / compensated rule | 57.5% / 54.5% | `results/e_summary.csv` |
| Plain RL (PPO) vs planner, success difference | -20.0 points (CI -26.4 to -13.7) | `docs/HANDOFF.md` (Stage E), `results/e_paired.csv` |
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
  - Extensions recorded as "requested by the student through the main session": the glide-control diagnostics and the Hayes gate (`docs/ASSUMPTIONS.md`, Stage E, 23:30 UTC 28 Nov), the residual-RL experiment, and the larger rerun with 3 to 5 seeds and 2M steps (Stage G final rerun, `docs/EVAL_PROTOCOL.md`).
  - Several design decisions were taken by the assistant without you ("decisions taken without the student", `docs/ASSUMPTIONS.md`, Stage E and Stage G preliminary run headings).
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

## 1.5 Stage D: the buoyancy-pump energy redesign (28 Nov, Stage D)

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
  - **Trade-off is real for the planner and absent for RL.** Planner, energy weight ratio 0 versus 4, on the 82 maps both solve: 21.0 h and 206.9 kJ at ratio 0 versus 25.3 h and 157.8 kJ at ratio 4 (glide 27.0 deg versus 19.4 deg), `docs/HANDOFF.md` Stage D. The paired ratios (ratio 0 over ratio 4) are 0.844 for time and 1.315 for energy; HANDOFF phrases them as "15.6% slower, 31.5% less energy", which describes the ratios, so quote the absolute numbers instead (`deliverables/NOTES.md` flags this wording). RL stays at about 23 deg at every weight.

## 1.6 Stage E: observation study and tuning study (28-29 Nov, Stage E)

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

## 1.7 Stage F: the glide diagnosis (29 Nov, Stage F)

- Document `docs/GLIDE_IDEAS.md` (diagnosis on validation maps only, no test seeds). Plain-language findings:
  - **No bug** in the action path; the policy keeps exploring the glide.
  - **At the main weight there is almost nothing to learn from the glide:** a perfect glide is worth about 1 to 3% of J. The planner's lead over RL comes from route choice, not glide.
  - **Gradient signal is noise-dominated:** one reliable gradient sign needs about 189,000 to 356,000 steps while PPO updates on 2,048.
  - **Discount mismatch:** PPO uses gamma 0.99 but episodes are 150 to 400 steps; at weight 1 PPO's optimum points to the fastest glide (27 deg), but evaluation prefers about 20.7 deg.
  - **Proof of concept (gamma 0.999 alone, 1 seed, 1M steps):** glide moved only 0.18 deg between weights 0 and 4 (needed 3). So the discount alone is not the cause.
  - Recommendation: residual RL on the compensated rule + gamma-correct shaping.

## 1.8 Stage G: residual RL, preliminary run then the final rerun (29 Nov, Stage G (preliminary and final residual runs))

- **Stage G preliminary run:** pre-registered 10:05 UTC; residual RL (hybrid) following Johannink 2019: rule + learned correction (heading +/-15 deg per step, glide +/-4 deg), zero-initialised so the untrained agent IS the rule, gamma 0.999 and gamma-correct shaping. 1 seed, 1M steps (cut for time). The container restarted at about 10:20 UTC and killed seeds 1 and 2; one run was evaluated from a 400k-step checkpoint. Result on fresh3 (700000-700199): J ratio vs rule 0.970 (CI 0.949 to 0.991), success 57.5% vs 57.0%. The "glide learned" test passed on its letter but the rule alone already moves the glide 4.2 deg and the residual shifted it -1.0 / -0.0 deg, so that was not learning.
- **Stage G, final rerun (11 runs):** pre-registered 12:20 UTC, amended 12:38 UTC (full 2M steps, seeds 3 and 4 at the main weight). 11 runs finished 12:38 to 14:01 UTC (25 to 29 minutes each): weights 0, 1, 4 with seeds 0-2 each plus seeds 3-4 at weight 1. Evaluated once on fresh4 (800000-800199).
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
- **Container restart** killed runs in Stage G preliminary run.
- **Stage G preliminary run ablation (consistency fix on Plain RL, 1 seed):** glide moved 0.19 deg; no effect on the glide.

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
  - Why: used from Stage D on; Mecanna's recipe. Statistics are saved next to the model (`*_vecnorm.npz`).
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
  - Why: SB3 writes its logs (CSV and TensorBoard event files) into `results/runs/<run>/`; the repo figures read the CSVs, and the event files were removed from the repository as duplicates.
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
  - Why: 72 tests were reported passing at the last full count in `docs/STATUS.md` (Stage G preliminary run); they pin the physics, the planner and the legacy numbers (a parity test).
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

### Legacy model (Stage A; assumption)

- e_step = (e_hotel + e_turn |dh| / pi) x dt, with e_hotel = 0.5 W, e_turn = 5 W, dt = 600 s.
- **Worked example.** Straight step: 0.5 x 600 = 300 J. A 30 deg turn: |dh|/pi = 1/6, extra power 5/6 = 0.83 W, total 1.33 W x 600 = 800 J (2.7 times the hotel power for that step).
- **Limit:** energy about hotel x time, so saving time saves energy. No trade-off. That is why it was replaced.

### Buoyancy-pump model (Stage D; `energy.py`, `configs/buoyancy.yaml`)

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
| test (legacy) | 100000-100199 | Stage A final numbers |
| confirm | 200000-200199 | the `stable` variant check |
| fresh | 400000-400199 | Stage D (buoyancy) |
| fresh2 | 500000-500199 | Stage E (final numbers of the observation and tuning study) |
| fresh3 | 700000-700199 | Stage G, preliminary residual run (1 seed) |
| fresh4 | 800000-800199 | Stage G final rerun (residual rerun, 11 runs) |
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
| `scripts/` | analysis scripts per track (`track_e_*.py`, `i_*.py`, `i2_*.py`, `scripts/diagnostics/h_*.py`, `buoyancy_sanity.py`, `record_demos.py`) |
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



## 3.10 Supplementary: the small MATLAB/Octave simulation (`matlab/`)

**What it is.** A small add-on, not the project's core method (the core is the Python planning and RL work). About 150 lines of MATLAB/Octave re-implement the same stream-function current field, RK2 kinematics, the straight-line heading and the current-compensated heading, and print time, path length and the legacy energy proxy. It is an independent check in a second language. It has no RL, no planner, no buoyancy energy model and no evaluation protocol. Start with `matlab/README.md` (how to run it, the table mapping every parameter to its Python source, what is left out); `matlab/VIVA_NOTES.md` has 14 exam-style questions. There is one slide (the last one, "Supplementary: MATLAB/Octave check") and a subsection 4.6 in the report.

**Status you must state.** Run and verified with GNU Octave 8.4.0. **Not run in MATLAB** (no licence); it uses only core functions, so it should run, but that is untested. The eddy layout, drift, start and goal are hand-chosen inside the Python parameter ranges; the figure illustrates the physics and is not a statistic.

**What it confirms.** The field is divergence-free (largest divergence 2e-13 per second). On the same inputs the real Python code gives the same results: straight line 36.67 h, 41.31 km, 67.62 kJ; current-compensated 23.17 h, 33.43 km, 43.79 kJ (`matlab/results/python_reference.csv`); trajectories agree to 0.0005 m.

**Four questions you may get about it** (the full list is in `matlab/VIVA_NOTES.md`):

- *Why a MATLAB/Octave version at all?* An independent re-implementation of the same equations in a second language, as a cheap check that nothing is mistyped. It is an illustration, not the main simulator.
- *How do you know it is right, and did you run it in MATLAB?* Same field, start and goal through the Python code give identical time, path and energy; paths agree to 0.0005 m. Run in Octave 8.4.0; not run in MATLAB, so say "it should work, I have not tested it".
- *How did you check the divergence?* Central differences with a 1 m step: u and v match the stream-function derivatives to about 3e-9 m/s, divergence about 2e-13 per second (Python test limit 1e-6). Exact in theory because u = dpsi/dy and v = -dpsi/dx.
- *The compensated heading wins in the figure; does that prove it is better?* No. The layout was hand-chosen so that both reach the goal; the compensated law uses only the local current and did not always reach the goal in other layouts I tried. The real comparison is the 200-map Python evaluation.

# Part 4. HOW EACH PAPER WAS IMPLEMENTED

Four papers were implemented in the sense of "an idea from it became code and an experiment here" (`docs/WHAT_EACH_PAPER_DID.md`, `docs/PAPER_TO_BUILD.md`): **Leonard & Graver 2001**, **Gunnarson et al. 2021**, **Mecanna et al. 2025**, **Johannink et al. 2019**. For each there is: what the paper does, the key idea, what to read (with page numbers) and what to skip, ten sentences you can say, how it was implemented here, and what did not work.

**About the page numbers.** I downloaded the open-access PDFs and read them to give page pointers:

- **Leonard & Graver:** the Princeton author PDF, 13 PDF pages = journal pages 633 to 645 (PDF page n = journal page 632 + n).
- **Gunnarson:** the arXiv version 2102.10536v1, a 6-page Letter. **The published Nature Communications version (the one in the 30-paper list) is longer and its page and figure numbers differ.** The numbers I quote (1.3, 39.4, 47.2, 99.9 percent) are from the arXiv Letter and match `docs/PAPER_NOTES.md`; if you open the Nature Communications version, find the same results by name (naive, flow-blind, vorticity, velocity swimmer).
- **Mecanna:** arXiv 2505.05525, 23 pages, printed page = PDF page (the repo implemented from the arXiv text; the EPJ E published version may paginate differently).
- **Johannink:** arXiv 1812.03201, 8 pages plus a title page (the ICRA version is the same paper).

## 4.1 Leonard & Graver 2001: "Model-based feedback control of autonomous underwater gliders"

IEEE Journal of Oceanic Engineering 26(4), 633-645. Free PDF: `https://naomi.princeton.edu/wp-content/uploads/sites/744/2021/03/LeoGraJOE01.pdf`.

### What the paper does (simple words)

- It builds a physics model of a glider that dives and climbs using a buoyancy pump and a small movable mass inside the hull that tilts it.
- It works in the vertical plane only (depth and forward distance), including lift and drag from the body and wings.
- It finds the steady glides (constant angle and speed) the vehicle can sustain, checks that they can be controlled, and designs a linear feedback controller.
- The example is the lab-scale glider ROGUE built at Princeton.

### The key idea for us

- In a steady glide, the net buoyancy force is balanced by lift and drag. For a chosen glide angle there is exactly one angle of attack and one speed.
- So the glide angle sets the speed and the horizontal progress: the speed-versus-glide-angle curve (the "polar") that our energy model is built on.

### What to read (PDF pages; journal pages in brackets)

| Read | Where | Why |
|---|---|---|
| Abstract and Introduction | PDF p. 1-2 (633-634) | what a glider is and why a model is needed |
| Fig. 1 (ROGUE) and the frames/masses figures | PDF p. 2-4 | see the vehicle |
| II-B "Equations of motion in the vertical plane" and Fig. 5 (lift and drag) | PDF p. 6 (638) | the lift and drag model D = (K_D0 + K_D a^2) V^2, L = K_L a V^2 (K_L0 = 0 in our use) |
| III-A "Gliding equilibria", equations (33) to (42) | PDF p. 7-8 (639-640) | **the quadratic for the angle of attack (eq. 39-40), the feasibility condition (eq. 41) and the choice of the smaller root (eq. 42): this is the core of `energy.py`** |
| III-C: ROGUE parameters and **Table II** (four steady glide paths) | PDF p. 9-10 (641-642) | the numbers we reproduce in a test |
| Conclusions and future work | PDF p. 12 (644) | note: path planning is named as future work |

**Skip:** the movable-mass algebra (equations 19 to 32 and 43 to 50), linearisation and the controllability/observability rank conditions (III-B, III-C proofs), the controlled-gliding simulations of Section IV (PDF p. 11-12), and the references. Say plainly: "I used the steady-glide equations, not the controller."

### Ten sentences you can say

1. Leonard and Graver wrote a physics model of a buoyancy-driven glider in the vertical plane, with lift and drag on the body and wings.
2. A glider has no propeller; it changes its buoyancy to sink or rise, and its wings turn that vertical motion into forward motion.
3. In a steady glide the buoyancy force is balanced by lift and drag, so a glide angle fixes the angle of attack and the speed.
4. They give a quadratic equation for the angle of attack and a minimum glide angle below which no steady glide exists; with their lab vehicle that minimum is about 16 degrees in my code.
5. I used that glide polar to get speed against glide angle, and scaled its drag so the speed at the reference glide matches 0.26 metres per second from the Spray glider paper.
6. My code reproduces their Table II (angle of attack and speed at 30 and 45 degrees) within 1.6 percent; that checks my implementation, not the real ocean.
7. Their vehicle is an 11 kg-class laboratory glider, so I use only the shape of the curve, not the absolute coefficients, and that is an assumption.
8. Combining it with a dive-cycle energy model made a steeper glide faster but more expensive per kilometre, which gave a real time-energy trade-off.
9. I did not use their feedback controller, because my simulator works at ten-minute steps with a fixed heading.
10. Their paper is vertical-plane only, so currents, routing and turning cost are outside it; that is why my turning cost is zero and why I call the energy model physics-informed rather than validated.

*Check before saying sentence 7:* `docs/LEARN.md` calls ROGUE "an 11 kg lab vehicle" (from the repo's reading of the paper). If you are asked for the mass, open Section III-C on PDF p. 9 (the parameter list) or say "laboratory-scale".

### How it was implemented here

- **Design:** `GlideModel` in `src/glider_rl/energy.py` (module docstring has the equations). Solves the quadratic for the angle of attack, computes C_R, speed, cycle time and cycle energy; maps an action in [-1, 1] linearly to the glide angle.
- **Parameters:** K_D0 = 18, K_D = 109, K_L = 306 N s^2/m^2 (ROGUE), multiplied by a drag scale k = 0.834 (with B = 4 N) so that v_h = 0.26 m/s at the reference glide 20.67 deg. Allowed glide angles 18.87 to 27.19 deg (pitch limits 6 to 20 deg from Yang 2022).
- **Module and tests:** `src/glider_rl/energy.py`; `tests/test_energy.py` (18 test functions, includes the Table II reproduction and the legacy parity test).
- **Experiment:** every buoyancy-model experiment (Stages D, E and G). Sanity check: `scripts/buoyancy_sanity.py` writes `results/buoyancy_sanity.csv` and `results/buoyancy_sensitivity.csv`.
- **Result:** Table II reproduced (alpha 6.26 vs 6.3 deg and V 0.302 vs 0.30 m/s at 30 deg; alpha 3.44 vs 3.5 deg and V 0.368 vs 0.37 m/s at 45 deg). The planner shows a genuine time-energy trade-off through the glide angle (ratio 0 to 4: 21.0 h / 206.9 kJ versus 25.3 h / 157.8 kJ on 82 common maps).

### What did not work or is a limit

- The coefficients belong to a lab vehicle, not an ocean glider.
- Vertical plane only; no turning, no currents in the paper.
- Net buoyancy B drops out of the speed after calibration; it only enters pump energy.
- No battery source, so no mission range in km.

## 4.2 Gunnarson et al. 2021: "Learning efficient navigation in vortical flow fields"

arXiv 2102.10536; Nature Communications 12, 7143 (2021). Free.

### What the paper does

- A swimmer with a fixed speed (0.8 times the free stream) must cross an unsteady flow behind a cylinder (a von Karman vortex street at Reynolds number 400) to a random target; start, target and start time are random.
- It trains neural-network policies with deep reinforcement learning (V-RACER, with Remember-and-Forget experience replay).
- It compares what the swimmer is allowed to sense: only its position relative to the target ("flow-blind"), plus local vorticity, plus local velocity.
- It compares the best one with an optimal-control route computed with full knowledge of the flow.

### Key idea for us

- **What the agent observes decides whether it can learn to use the flow.** With local velocity it nearly always reaches the target; flow-blind it often fails.
- Use position relative to the target, not absolute position, so the agent cannot memorise where flow features are.
- Reward = minus time + 10 x progress shaping + a big goal bonus.

### What to read (arXiv v1 Letter, PDF pages)

| Read | Where | Why |
|---|---|---|
| Abstract | p. 1 | the whole message |
| Problem set-up, Fig. 1 | p. 2 | swimmer speed, start/target regions, success = within D/12 |
| "Navigation Using Deep RL": the observation choices, relative position | p. 2-3 | flow-blind / vorticity / velocity swimmers |
| **Reward, equation (3)** and total return eq. (4); Fig. 2 | p. 3 | r_n = -dt + 10 (|X_{n-1} - X_target| - |X_n - X_target|) / U_swim + bonus; bonus = 200 s (about 30 times a typical trajectory) |
| **Success rates**, Fig. 3 and Fig. 4 | p. 4 | naive 1.3 +/- 0.4%, flow-blind 39.4 +/- 5.8%, vorticity 47.2 +/- 8.7%, velocity 99.9 +/- 0.1% (12,500 episodes, 5 trainings each) |
| Why velocity works (the linear-dynamics remark) | p. 4 | local velocity nearly determines the next position |
| **Comparison with optimal control**, Fig. 5 and Fig. 6 | p. 5 | RL is slower than optimal by 16%, 15% and 23% on three examples (8.80 vs 7.38, 18.4 vs 15.6, 33.3 vs 25.7 in D/U units) |
| Conclusion | p. 6 | limits: 3-D flow, nonlinear dynamics, sensor errors |

**Skip:** the reference list (p. 6-7). The Letter is short: you can read all of it in 20 minutes.

### Ten sentences you can say

1. Gunnarson and colleagues trained a fixed-speed swimmer by deep reinforcement learning to cross an unsteady vortex street to a target.
2. Their main experiment changes only what the swimmer senses: position relative to the target, plus local vorticity, plus local velocity.
3. The success rate was 1.3 percent for the naive swim-towards-the-target policy, 39.4 percent flow-blind, 47.2 percent with vorticity and 99.9 percent with local velocity.
4. They explain it as follows: with their simple dynamics the local velocity almost determines where the swimmer will be next.
5. They give the swimmer its position relative to the target, not absolute position, so it cannot memorise where flow features are.
6. Their reward is minus time plus a progress term scaled by ten plus a large goal bonus, so maximising return means minimising travel time.
7. Compared with an optimal-control route that knows the whole flow, their local-sensing agent was 15 to 23 percent slower on three example start-target pairs; only three examples, not a distribution.
8. I copied the observation study on my own maps: flow-blind, plus local current, and full observation, with three seeds each.
9. I got the same order, 56.3, 60.8 and 64.8 percent, but with much smaller steps, probably because my straight-line baseline already reaches 57.5 percent and my currents are stronger than the glider only in parts of the map.
10. So I confirm the direction of their result, not its size, and, like them, I find that a learner that senses only locally stays behind a planner that knows the flow.

### How it was implemented here

- **Design:** `env.obs_variant` in `src/glider_rl/env.py`:
  - (a) `goal` flow-blind: distance and heading relative to the goal, goal bearing, elapsed time, energy used, last glide (9 entries); no absolute position;
  - (b) `goal_current`: (a) + local current at the glider (11 entries);
  - (c) `full`: (b) + 5 x 5 patch + absolute position + 11 x 11 coarse map (305 entries). **(c) adds three things to (b), so it is not a one-factor ablation.**
- **Reward scaling:** `env.reward.dense_scale` = 10 multiplies the time, energy and progress terms (the config `shape10`).
- **Experiment:** 3 seeds each, 2M steps, selected on validation maps, tested once on fresh2 (500000-500199). `scripts/track_e_analyze.py`.
- **Result** (`results/e_summary.csv`, `e_paired.csv`): success (a) 56.3 +/- 2.8%, (b) 60.8 +/- 4.6%, (c) 64.8 +/- 2.3%.
  - (b) vs (a): success +4.5 points (CI 2.0 to 7.0) but J ratio 1.020 (CI 1.004 to 1.035): better at reaching the goal, slightly worse on the objective.
  - (c) vs (b): success +4.0 points (CI 0.5 to 7.8); J 0.991 (CI 0.967 to 1.010).
  - (c) vs (a): success +8.5 points (CI 5.5 to 11.8); J 1.000 (CI 0.982 to 1.018).
  - `shape10`: validation return 2.927 vs reference 2.886 (seed std 0.255): no effect.

### What did not work or was not done

- The effect is far smaller than the paper's (39% to 100%).
- Vorticity variant not run; short-history variants not run.
- Different algorithm (PPO, not V-RACER), different flow, and an energy term the paper does not have.
- The agent did not learn to use the glide in any variant.

## 4.3 Mecanna, Loisy, Eloy 2025: "A critical assessment of reinforcement learning methods for microswimmer navigation in complex flows"

Eur. Phys. J. E 48, 58 (2025); arXiv 2505.05525. Free. Code: github.com/C0PEP0D/RLflow.

### What the paper does

- It defines a clean test: an agent that swims at a fixed speed in a partially observed flow must travel as far as possible in a fixed direction.
- A quasi-optimal analytic policy is known ("surfing", computed from local information only), so there is a strong baseline.
- It trains Q-learning, A2C and PPO in three flows (Taylor-Green vortices, ABC flow, 2-D turbulence), ten seeds each.
- It shows Q-learning and A2C do poorly or unreliably, and PPO matches the analytic policy, but only with a careful recipe and tuned hyper-parameters.

### Key idea for us

- **Compare the learner with a strong baseline that has the same information.** That is where our `compensated` rule comes from.
- **PPO needs a careful recipe:** vectorised environments, generalised advantage estimation, advantage and observation normalisation, fixed-length rollouts, learning-rate annealing, target KL, small clip, separate small networks, best agent kept.
- "Performance is highly sensitive" to some hyper-parameters (learning rates, GAE parameters).

### What to read (arXiv PDF, printed pages = PDF pages)

| Read | Where | Why |
|---|---|---|
| Abstract and Introduction | p. 1-2 | the message |
| 2.1 Statement of the problem, 2.2 Analytical baselines (naive and **surfing**) | p. 3-4 | the strong local baseline |
| 3 Reinforcement learning methods, esp. the PPO paragraph | p. 6-8 | the list of PPO techniques, ten seeds, "tuning is essential" |
| **Table 3** performance of the best policies | p. 8 | PPO 1.62 / 2.35 / 1.51 vs surfing 1.48 / 2.08 / 1.51 (TGV / ABC / TURB), A2C 1.13 / 2.32 / 1.20, Q-learning 1.22 / 1.90 / 1.17 |
| 4.1 Robustness over training trials, Fig. 4 | p. 8-12 | seed variance: Q-learning depends on a lucky seed |
| 5 Conclusions | p. 13-14 | PPO matches near-optimal behaviour in turbulence |
| **Appendix A: Table A1 and Table A2** | p. 16-17 | the actual hyper-parameters |

**Table A2 (PPO), confirmed from the arXiv text on p. 17:** learning rate actor 1e-4, critic 1e-3; annealed; discount 0.99; GAE lambda 1.0; 4 epochs; 5 minibatches; clip 0.1; entropy 0; target KL 0.02; rollout length 10 to 100. **Table A1 (p. 16):** actor 2 x 40 and critic 2 x 100, independent networks, ELU, von Mises-Fisher output. (This settles the "UNCONFIRMED" note in `docs/PAPER_NOTES.md`, which was based on an HTML fetch that was cut off.)

**Skip:** the flow definitions and figures of trajectories in 2.3 and 4.2-4.3 (p. 5, 9-13) beyond a glance, the surfing-policy derivation, the reference list.

### Ten sentences you can say

1. Mecanna and colleagues test reinforcement-learning methods on microswimmer navigation, where an analytic quasi-optimal local policy is known.
2. They compare Q-learning, A2C and PPO in three flows with ten random seeds each.
3. Q-learning and A2C do poorly or depend on a lucky seed, and PPO matches the analytic "surfing" policy.
4. The point of the paper is that PPO reaches that level only with vectorised environments, generalised advantage estimation, normalisation, learning-rate annealing, a small clip range and tuned hyper-parameters.
5. They write that tuning is essential because performance is highly sensitive to learning rates and GAE parameters.
6. I took three lessons: compare with a strong baseline that has the same information, use many seeds, and train PPO carefully.
7. So I built the compensated rule, which uses only the local current like the learner, and I added observation normalisation, learning-rate decay, a target KL of 0.02 and checkpoint selection on validation maps.
8. I then tried six documented tuning configurations and the best one improved validation return by 0.18, less than the 0.25 spread between seeds.
9. None of the configurations made the glide angle move away from the 23 degree midpoint.
10. So the paper's recipe helped PPO behave, but it did not close the gap to the planner or teach the glide.

### How it was implemented here

- **Design (Stage D, always on):** VecNormalize, linear learning-rate decay, target KL 0.02, validation checkpoint selection (every 200k steps on maps 10000-10099), 3 to 5 seeds, `compensated` baseline (`baselines.py`).
- **Stage E tuning set** (`experiments.py`, `E_TUNE`), judged on validation maps only:
  - `clip01`: clip range 0.1.
  - `ent`: entropy coefficient 0.005.
  - `std`: initial std 0.37 (the best, called `tune_std`).
  - `mecanna`: clip 0.1 + separate actor 2 x 40 and critic 2 x 100.
  - `shape10`: time, energy and progress terms x 10.
  - `gain3`: glide action gain x 3.
- **What I did not copy:** their separate learning rates (1e-4 actor, 1e-3 critic), GAE lambda 1.0, the von Mises-Fisher actor (we use a Gaussian over heading change and glide), the 10-seed protocol (we use 3 to 5).
- **Result** (`results/e_val_configs.csv`, `e_paired.csv`): validation return std 3.063, shape10 2.927, clip01 2.773, mecanna 2.744, ent 2.716, gain3 2.591, reference 2.886 +/- 0.255. Mean glide 22.8 to 23.3 deg in every config. Best config on test: 67.5 +/- 2.9% (5 seeds); J ratio vs the untuned reference 0.967 (CI 0.952 to 0.986); success +2.7 points (CI -0.3 to +5.7); planner 87.5%.

### What did not work

- No configuration moved the glide; the best gain is within seed noise.
- `split` diagnostic (RL sets only the glide): worse than the rule, success -4.5 points (CI -7.0 to -2.5), J ratio 1.055 (CI 1.044 to 1.064).
- Separate actor/critic learning rates were not tried.

## 4.4 Johannink et al. 2019: "Residual Reinforcement Learning for Robot Control"

ICRA 2019, pp. 6023-6029; arXiv 1812.03201. Free.

### What the paper does

- Many control problems have one part a hand-written controller solves well (move the arm to the right place) and one part that is hard to model (contact, friction, unstable blocks).
- The paper keeps the hand-engineered controller and trains an RL agent only for the **residual**: the final action is the sum of the controller's action and the learned correction.
- Shown on a real block-assembly task with a robot arm (and in simulation), where it needs far fewer samples than learning from scratch and copes with changes the controller alone cannot.

### Key idea for us

- **The learner starts from a decent controller and only learns an improvement.** Exploration is safer and the gradient does not have to find everything from nothing.
- In their notation the executed action is u' = pi_theta(s) + pi_H(s) (Algorithm 1, line 6).

### What to read (arXiv PDF pages)

| Read | Where | Why |
|---|---|---|
| Abstract, Introduction | p. 1 | the idea in a paragraph |
| II-B "Interpretation as a Reinforcement Learning Problem" | p. 2 | how the problem is cast |
| **III-A "Residual Reinforcement Learning" and Algorithm 1** | p. 3 | the superposition u' = u + pi_H(s); the key insight about f(s_m) and g(s_o); "our method is independent of the RL algorithm" |
| IV-A, V, VI-A to VI-C (sample efficiency, environment variation, control noise), Figs. 3 to 5 | p. 3-6 | the evidence |
| VIII Discussion | p. 7 | limits |

**Skip:** the details of the real-robot and simulated block-assembly set-up (IV and V), related work (VII), reference list. **Note:** the paper uses **TD3** (an off-policy algorithm) and a **real robot**; we used the residual idea with **PPO** in simulation. Say so.

### Ten sentences you can say

1. Johannink and colleagues split a control problem into a part a conventional controller solves and a residual that reinforcement learning solves.
2. The robot executes the sum of the controller's action and the learned residual.
3. They show it on a real block-assembly task with contacts and unstable objects, and it needs fewer samples than learning from scratch.
4. They use TD3, and they say the idea is independent of the RL algorithm.
5. I used the idea on my glider: the compensated rule is the hand-written controller, and PPO learns a bounded correction.
6. The correction is at most 15 degrees of heading and 4 degrees of glide per step, and the last layer is zero-initialised so the untrained agent is exactly the rule.
7. I call it residual RL (hybrid), because it is a hand-written rule plus a learned correction, not reinforcement learning from scratch.
8. With 5 seeds at the main weight it beats the rule by about 1.3 percent on the weighted cost, which misses my pre-registered 2 percent bar, and its success is 2.3 points higher.
9. It stays far behind the planner and 14 points below plain RL on success, because it inherits the rule's route.
10. The glide angle changes with the energy weight only because the rule does; the learned correction contributed nothing to that, so I do not claim it learned the glide.

### How it was implemented here

- **Design:** `env.action_mode: residual` (`src/glider_rl/env.py`, `_residual_action`). The environment computes the compensated rule's action (same reward weights), then adds the residual: heading change + a[0] x 15 deg (clipped to the 30 deg per step limit), glide + a[1] x 4 deg (clipped to 18.9 to 27.2 deg).
- **Zero init:** `ppo.zero_init_action` zeros the policy's last layer (`train.py`). Initial std 0.37.
- **Consistency fix:** gamma 0.999 and gamma-correct potential shaping `env.reward.potential_gamma`.
- **Experiments:**
  - Stage G preliminary run: 1 seed, 1M steps, maps 700000-700199: J ratio 0.970 (CI 0.949 to 0.991).
  - **Stage G final rerun:** 11 runs, 2M steps, weights 0 / 1 / 4 with 3 / 5 / 3 seeds, maps 800000-800199, evaluated once.
- **Parameters:** `configs/buoyancy.yaml` + overrides in `experiments.py` (groups `i_res`, `i_cons`, `i2_res`), scripts `scripts/i2_train.py`, `i2_analyze.py`, `i2_runs_doc.py`, tests in `tests/test_residual.py` (6 tests, e.g. the untrained agent equals the rule).
- **Result (Stage G final rerun, `results/i2_summary.csv`, `i2_criteria.csv`, `docs/RESIDUAL_RUNS.md`):**

| weight | J ratio vs rule [CI] | success vs rule | J ratio vs planner | success vs planner |
|---|---|---|---|---|
| 0 (time only) | 0.981 [0.962, 1.002] | +3.3 points | 1.142 | about -36 points |
| 1 (main) | 0.987 [0.972, 1.001] | +2.3 points | 1.177 | about -33 points |
| 4 (energy x 4) | 0.993 [0.979, 1.004] | +2.3 points | 1.233 | about -32 points |

  Over the 11 runs the J ratio vs the rule ranges 0.971 to 1.002 (nine below 1, one at 1.000, one at 1.002). Hybrid success at weight 1: 56.8 +/- 0.4%; Plain RL 70.8 +/- 3.5%; planner 90.0%; rule 54.5%.
- **"Glide learned": NO.** Gap in glide between weights 0 and 4: 3.6 deg, but the rule alone moves 4.1 deg and the learned correction reduced the gap by 0.5 deg. The main-weight J part (0.987 > 0.98) also fails.

### What did not work

- Not significant at the main weight (CI reaches 1.001), and below the pre-registered bar of 0.98.
- It does not beat the planner at any weight.
- It cannot fix the rule's route errors (+/- 15 deg per step is not a different route), which is where the planner's advantage lies.
- The preliminary one-seed result (0.970) was at the lucky end; five seeds corrected it.
- A residual on the planner (where the gap is) was not tried.
- Seeds for weights 0 and 4 are only 3.

## 4.5 Supporting or related papers that were not implemented: exactly what to say if asked

| Paper | Honest status | What to say |
|---|---|---|
| **Yang et al. 2022** (net buoyancy and pitch, China Ocean Eng.) | **Used as a supporting source** for the energy model: the cycle-energy structure (hotel x time + fixed + pump, their eq. 14), pitch limits (6 to 20 deg, eqs. 25-26), hotel-load range 0.5 to 3.5 W, Petrel-L cycle numbers (section 7) and Fig. 10a (range per energy). Read in the parts used only. | "I used Yang's structure and numbers to build and check the energy model; I did not implement their segmented control strategy; I read the parts I used, not the whole paper." |
| **Rudnick & Cole 2011** (sampling with gliders) | **Abstract only.** The paper is paywalled and was not read. The numbers 5.6 h, 5.3 km, 0.26 m/s, 1000 m come from its abstract and calibrate the speed. | "I calibrated my glide speed to the Spray numbers in the abstract; I did not read the full paper, so shallower dives and surface time are assumptions." |
| **Hayes et al. 2022** (multi-objective RL guide) | **Not applied.** Gated on a pre-registered "glide learned" test that failed: glide moved 0.24 and 0.30 deg between weights 0 and 4 (needed 3), `results/e_glide_criterion.csv`. Not run; the residual rerun also failed the test. | "A preference-conditioned policy can only trace a Pareto front if it changes behaviour with the weight; mine did not, so I did not run it. It is a next step." |
| **Zhang et al. 2025** (PPO + look-ahead state) | **Trial not completed.** Paper paywalled and not read. I found its public code (`piao233/FieldNav-LASS`, no licence, so I copied nothing), wrote my own look-ahead observation on branch `zhang-lass`, pre-registered it and started 9 runs; the session ended before any finished and nothing was evaluated. | "It is the closest method to my gap. I started a trial but did not complete it, so I report no result. It is the first thing I would finish." |
| **Braghin et al. 2026** (arXiv 2607.13553) | **Read in full on 18 Nov** (notes in `docs/PAPER_NOTES.md`, R10) but **not in the 30-paper list** and **not implemented** (title not recorded in the repo: TBD). TD3 agent in a parametric double gyre; observation sets naive ~49%, velocity ~60%, vorticity ~58%, vorticity history ~60%, velocity history ~71% (best); giving global gyre parameters lowered performance; 3 seeds, no planner baseline. | "It supports the observation-design idea (velocity, short history); I did not implement the history variant." |
| **Jing et al. 2025** (energy-optimised glider path planning, A*, MPC, RL) | **Abstract only** (paywalled). Plans paths maximising range per energy; more than 51% better than a non-optimised path (abstract); problem closest to mine. | "It is the closest published match to my design; I read only the abstract; their gain is against a non-optimised path, not against a strong planner." |
| **Zhou et al. 2026** (SAC with ocean-current forecasts, sea trials) | **Abstract not retrieved** (Elsevier). I only have the page-record summary: a Soft Actor-Critic variant with forecasts, a lightweight simulator with glider dynamics, simulations and sea trials. | "I know what the record page says, not the details; it shows RL glider planning with forecasts exists and has been tried at sea." |



# Part 5. THE 30 PAPERS

Source of the list: `literature/papers.csv` (30 rows) and `literature/literature_abstracts.docx` (abstracts). Citation counts, access notes and "helps / limitation" lines are from the repo records dated 28 Nov 2026 and will change.

**How honest this part is.**

- **Abstracts:** where an abstract was retrieved it is copied **verbatim** from `literature/literature_abstracts.docx`, with the source that file gives. Three papers (#4, #8, #17, all Elsevier) have **NOT RETRIEVED** abstracts; for those I give the plain summary from the page record only.
- **The plain-language explanations (4 to 6 sentences) are my own wording**, written from the abstracts and page records. **They are not from full-text reading** except for #1, #13, #14, #22 (the four implemented papers, read from the PDFs) and notes in `docs/PAPER_NOTES.md` for #13 and #14.
- **Reading status for the whole list:** 4 papers read in the parts used (Leonard & Graver #1, Gunnarson #13, Mecanna #14, and Johannink #22 as the idea), Yang 2022 (#2) in the parts used for the energy model; everything else = abstract or page record. If asked "did you read all 30": say so (question in Part 6).
- **Groups** are the five groups of the list: 1 = glider basics, 2 = glider path planning, energy and RL, 3 = RL navigation in flows and Zermelo, 4 = closing the gaps found by the build, 5 = RL tools.

## 1. Model-based feedback control of autonomous underwater gliders (Leonard 2001)

- **Full citation:** N.E. Leonard, J.G. Graver (2001). Model-based feedback control of autonomous underwater gliders. IEEE Journal of Oceanic Engineering 26(4), 633-645 (2001). DOI: 10.1109/48.972106.
- **Link:** <https://doi.org/10.1109/48.972106> (free copy: <https://naomi.princeton.edu/wp-content/uploads/sites/744/2021/03/LeoGraJOE01.pdf>)
- **Group:** 1. Basics of how underwater gliders work (3 papers); **role in the list:** Glider physics and control
- **Access:** Free: author copy at Princeton (published version; PDF checked by me, 13 pages)
- **Citations (as recorded):** 419 (OpenAlex)
- **Reading status for this project:** **Read in the parts used** (PDF checked; steady-glide equations, Table II reproduced in code). Implemented.

**Plain-language explanation (my words):**

Leonard and Graver build a physics model of a glider that dives and climbs by changing its buoyancy while a small mass moves inside the hull to tilt it. They work in the vertical plane only and include lift and drag on the body and wings. They find the steady glides the vehicle can hold, show that these can be controlled, and design a simple feedback controller, illustrated on their laboratory glider ROGUE. The most useful result for us is the force balance that links glide angle, angle of attack and speed: each glide angle has one speed. This is why a glider's speed is nearly constant and why a steeper glide goes faster horizontally.

**What it contributes to this project:** Source of the glide polar and the force balance (eqs. 39-42, Table II) behind `energy.py`; justifies a constant-speed model per glide setting; shows what a 2-D kinematic model leaves out (dynamics, vertical plane).

**Limitation noted in the record:** Vertical plane only; no horizontal routing or currents.

**Abstract (verbatim; source given in `literature_abstracts.docx`: OpenAlex):**

> We describe the development of feedback control for autonomous underwater gliders. Feedback is introduced to make the glider motion robust to disturbances and uncertainty. Our focus is on buoyancy-propelled, fixed-wing gliders with attitude controlled by means of active internal mass redistribution. We derive a nonlinear dynamic model of a nominal glider complete with hydrodynamic forces and coupling between the vehicle and the movable internal mass. We use this model to study stability and controllability of glide paths and to derive feedback control laws. For our analysis, we restrict to motion in the vertical plane and consider linear control laws. For illustration, we apply our methodology to a model of our own laboratory-scale underwater glider.

## 2. Optimal Matching Analysis of Net Buoyancy and Pitching Angle for Underwater Gliders (Yang 2022)

- **Full citation:** Ming Yang, Yan Liang, Yan-hui Wang, Shao-qiong Yang (2022). Optimal Matching Analysis of Net Buoyancy and Pitching Angle for Underwater Gliders. China Ocean Engineering 36(5): 697-706. DOI: 10.1007/s13344-022-0062-3.
- **Link:** <https://link.springer.com/article/10.1007/s13344-022-0062-3> (free copy: <https://files.sciengine.com/pdfs/0890-5487/992BA36A998649C5AF2B6BF266784EE8.pdf>)
- **Group:** 1. Basics of how underwater gliders work (3 papers); **role in the list:** Range, buoyancy and energy
- **Access:** Free: open-access PDF on SciEngine (published version; PDF checked by me, 10 pages)
- **Citations (as recorded):** 12 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** **Read in the parts used** for the energy model (structure, pitch limits, Petrel-L numbers, Fig. 10a). Supporting; not fully read.

**Plain-language explanation (my words):**

Yang and colleagues study how a glider's net buoyancy and its pitch angle together decide how far it can glide on a battery. They build a gliding-range model for the Petrel-L glider and show that choosing the buoyancy and the pitch together (a segmented control strategy) gives a longer range. The best settings depend on the hotel load, the constant power drawn by electronics. At a hotel load of 0.5 W the range grows by 10.47 percent (from the abstract). The paper shows that glider energy is more than time: it depends on how the glider is flown.

**What it contributes to this project:** Gives the cycle-energy structure (hotel x time + fixed + pump), the pitch limits that set our glide range (18.9 to 27.2 deg), the hotel-load range 0.5 to 3.5 W, the Petrel-L numbers used as an independent check, and the Fig. 10a data used to calibrate the non-hotel energy.

**Limitation noted in the record:** Range optimisation, not path planning.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Semantic Scholar / publisher page):**

> Control parameter optimization is an efficient way to improve the endurance of underwater gliders (UGs), which influences their gliding efficiency and energy consumption. This paper analyzes the optimal matching between the net buoyancy and the pitching angle and proposes a segmented control strategy of Petrel-L. The optimization of this strategy is established based on the gliding range model of UG, which is solved based on the approximate model, and the variations of the optimal control parameters with the hotel load are obtained. The optimization results indicate that the segmented control strategy can significantly increase the gliding range when the optimal matching between the net buoyancy and the pitching angle is reached, and the increase rate is influenced by the hotel load. The gliding range of the underwater glider can be increased by 10.47% at a hotel load of 0.5 W. The optimal matching analysis adopted in this study can be applied to other UGs to realize endurance improvement.

## 3. Energy Optimization Methodologies for Underwater Gliding Robots: A Comprehensive Review (Jing 2026)

- **Full citation:** Anyan Jing, Hui Zhang, Chenguang Yang, Yexin Fan, Jian Gao, Yaonan Wang (2026). Energy Optimization Methodologies for Underwater Gliding Robots: A Comprehensive Review. IEEE Transactions on Systems, Man, and Cybernetics: Systems 56(11): 6177-6189. DOI: 10.1109/TSMC.2026.3712142.
- **Link:** <https://ieeexplore.ieee.org/document/11618570/>
- **Group:** 1. Basics of how underwater gliders work (3 papers); **role in the list:** Overview of glider energy (review)
- **Access:** Paywalled: no free legal version found by Chrome (Unpaywall, Scholar, ResearchGate, web); needs IEEE access via your college
- **Citations (as recorded):** 1 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

This is a review of how to save energy in underwater gliding robots. It organises the field into design (hull shape, energy harvesting), control (from classical robust control to deep reinforcement learning) and mission level (flow-aware and information-driven path planning). It also analyses quantitative benchmarks and names open problems such as energy-balanced swarms. For a student it is a map of where this project sits: mission-level routing with a learned controller. It is paywalled, so only the abstract was available.

**What it contributes to this project:** Context: places the project at the mission level of the energy hierarchy and points to flow-aware planning and deep RL as the trend. Not used for numbers.

**Limitation noted in the record:** Broad scope, so planning is only one of three levels.

**Abstract (verbatim; source given in `literature_abstracts.docx`: OpenAlex):**

> Energy limitation remains the primary bottleneck restricting the operational longevity of underwater gliding robots. This article proposes a holistic “Design-Control-Mission” coupled optimization framework to systematically synthesize energy optimization methodologies. We review advancements across three critical dimensions: Design-Level, covering hydrodynamic shape optimization and energy harvesting; control-level, evolving from classical robust control to sparsity-induced strategies and deep reinforcement learning; and mission-level, shifting toward flow-aware and information-driven path planning. Furthermore, quantitative benchmarks are analyzed. Finally, emerging paradigms, such as multidisciplinary design optimization and energy-balanced swarms, are identified as the future frontier, guiding the development of next-generation cognitive ocean agents.

## 4. Recent advances in path planning for underwater gliders: A comprehensive review (Zhang 2024)

- **Full citation:** Runfeng Zhang, Bing He, Yanhui Wang, Wei Ma, Shaoqiong Yang (2024). Recent advances in path planning for underwater gliders: A comprehensive review. Ocean Engineering 299: 117166. DOI: 10.1016/j.oceaneng.2024.117166.
- **Link:** <https://www.sciencedirect.com/science/article/abs/pii/S0029801824005031>
- **Group:** 2. Glider path planning, energy and RL; **role in the list:** Glider planning review
- **Access:** Paywalled: no free legal version found by Chrome (Unpaywall, Scholar, ResearchGate, web); needs Elsevier (ScienceDirect) access via your college
- **Citations (as recorded):** 39 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

This is a review of recent path-planning work for underwater gliders. From the page record, it groups planning algorithms into three classes and separates the studies by whether an ocean-current field is used and whether planning is local or global. It then discusses key technologies and open directions. It was not available to read beyond the record, so it is only used as a way to see which baselines are standard. It supports the choice of a graph-search planner as the classical baseline.

**What it contributes to this project:** Context for the choice of baselines; records that glide path planning is usually split by whether currents are used and by local versus global planning. Not used for numbers.

**Limitation noted in the record:** The abstract gives no quantitative comparison between algorithm classes.

**Abstract: NOT RETRIEVED** (the publisher blocked automated retrieval; no abstract text exists in the repo). Plain summary from the page record only (the record is Claude-in-Chrome's reading of the page, not the authors' words):

> Reviews recent glider path-planning work and groups the algorithms into three classes. It further separates studies by whether an ocean-current field is considered and by local versus global planning, then discusses key technologies and open directions.

## 5. Online Navigation Planning for Long-term Autonomous Operation of Underwater Gliders (Darvariu 2026)

- **Full citation:** Victor-Alexandru Darvariu, Charlotte Z. Reed, Jan Stratmann, Bruno Lacerda, Benjamin Allsup, Stephen Woodward, Elizabeth Siddle, Trishna Saeharaseelan, Owain Jones, Dan Jones, Tobias Ferreira, Chloe Baker, Kevin Chaplin, James Kirk, Ashley Iceton-Morris, Ryan D. Patmore, Jeff Polton, Charlotte Williams, Christopher D. J. Auckland, Rob A. Hall, Alexandra Kokkinaki, Alvaro Lorenzo Lopez, Justin J. H. Buck, Nick Hawes (2026). Online Navigation Planning for Long-term Autonomous Operation of Underwater Gliders. arXiv preprint (v2, April 2026).
- **Link:** <https://arxiv.org/abs/2602.19315> (free copy: <https://arxiv.org/pdf/2602.19315>)
- **Group:** 2. Glider path planning, energy and RL; **role in the list:** Real deployments (MCTS planner)
- **Access:** Free (arXiv)
- **Citations (as recorded):** n/a (preprint)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Darvariu and colleagues built an online planner for real Slocum gliders in the North Sea. They treat navigation as a stochastic shortest-path problem and plan with Monte Carlo Tree Search, using a simulator calibrated on real glider data that includes uncertain execution and uncertain current forecasts. The system replans at every surfacing and ran in two deployments of about 3 months and 1000 km. Against straight-to-goal navigation it cut dive duration by up to 9.88 percent and path length by up to 16.51 percent, with a significant 9.55 percent path-length cut in the field (abstract). It shows that a planner, not a learned policy, already beats straight-line steering on real gliders.

**What it contributes to this project:** Defines the real-world baseline (straight-to-goal) and shows a planner beating it on real gliders; the stochastic shortest-path framing and calibrated simulator are ideas for future work (uncertain currents).

**Limitation noted in the record:** A planner, not a learned policy; North Sea specific.

**Abstract (verbatim; source given in `literature_abstracts.docx`: arXiv page):**

> Underwater glider robots have become indispensable for ocean sampling, yet fully autonomous long-term operation remains rare in practice. Although stakeholders are calling for tools to manage increasingly large fleets of gliders, existing methods have seen limited adoption due to their inability to account for environmental uncertainty and operational constraints. In this work, we demonstrate that uncertainty-aware online navigation planning can be deployed in real-world glider missions at scale. We formulate the problem as a stochastic shortest-path Markov Decision Process and propose a sample-based online planner based on Monte Carlo Tree Search. Samples are generated by a physics-informed simulator calibrated on real-world glider data that captures uncertain execution of controls and ocean current forecasts while remaining computationally tractable. Our methodology is integrated into an autonomous system for Slocum gliders that performs closed-loop replanning at each surfacing. The system was validated in two North Sea deployments totalling approximately 3 months and 1000 km, representing the longest fully autonomous glider campaigns in the literature to date. Results demonstrate improvements of up to 9.88% in dive duration and 16.51% in path length compared to standard straight-to-goal navigation, including a statistically significant path length reduction of 9.55% in a field deployment.

## 6. An Energy-Optimized Path Spatiotemporal Planning for Underwater Gliders (Jing 2025)

- **Full citation:** Anyan Jing, Jian Gao, Chengguo Liu, Longnan Li, Chenguang Yang (2025). An Energy-Optimized Path Spatiotemporal Planning for Underwater Gliders. IEEE Transactions on Control Systems Technology 33(6): 2121-2135. DOI: 10.1109/TCST.2025.3573585.
- **Link:** <https://ieeexplore.ieee.org/document/11032146/>
- **Group:** 2. Glider path planning, energy and RL; **role in the list:** Energy-aware glider planning (A*, MPC, RL)
- **Access:** Paywalled: no free legal version found by Chrome (Unpaywall, Scholar, ResearchGate, web); needs IEEE access via your college
- **Citations (as recorded):** 5 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Jing and colleagues plan glider paths that maximise range per unit of energy. They model the shear current in each profile with a Gaussian process and model the power of a single profile, then solve the planning problem with A*, model predictive control and reinforcement learning with three training strategies. They test with real-data current models and hardware-in-the-loop simulation. The range-to-energy ratio over 100 half-zigzag profiles improves by more than 51 percent over a non-optimised path (abstract). It is the closest published match to this project, with the caveat that the headline gain is against a path that was not optimised.

**What it contributes to this project:** Closest published design to ours (A*, MPC and RL on glider energy). Motivates an energy-to-range metric and the comparison of a planner with RL; not reproduced.

**Limitation noted in the record:** The headline gain is against a non-optimised path.

**Abstract (verbatim; source given in `literature_abstracts.docx`: OpenAlex):**

> In this article, a new spatiotemporal optimization method is proposed for a new underwater glider (UG) energy-optimized path-planning problem, with the objective of planning a UG to glide on the path with the largest range-to-energy ratio. The shear current velocity in profiles is treated as spatiotemporal sequence variables and modeled based on the windowed sparse online noisy input Gaussian process (GP). To design the objective function, the UG single-profile gliding power is modeled. The A* algorithm, the model predictive control (MPC) algorithm, and reinforcement learning (RL) algorithms based on three training strategies (offline learning, incremental learning, and deep learning) are designed to solve the proposed problem. The real data-based ocean current models and hardware-in-the-loop (HIL) simulations are applied to compare the results of the algorithms. It is shown that the proposed method can effectively improve the range-to-energy ratio of the UG. Specifically, the cumulative range-to-energy ratio within 100 half-zigzag profiles is improved by more than 51% over the nonoptimized path. In addition, the robustness performance of the five algorithms is good considering the prediction error of the ocean current model.

## 7. Path Planning for Transoceanic Underwater Glider Based on Hybrid Reinforcement Learning Algorithm (Li 2025)

- **Full citation:** Xiaolong Li, Runfeng Zhang, Jutao Wang, Bing He (2025). Path Planning for Transoceanic Underwater Glider Based on Hybrid Reinforcement Learning Algorithm. IEEE Internet of Things Journal 12(15): 32271-32282. DOI: 10.1109/JIOT.2025.3576911.
- **Link:** <https://ieeexplore.ieee.org/document/11026000/>
- **Group:** 2. Glider path planning, energy and RL; **role in the list:** Hybrid Dijkstra + Q-learning
- **Access:** Paywalled: no free legal version found by Chrome (Unpaywall, Scholar, ResearchGate, web); needs IEEE access via your college
- **Citations (as recorded):** 8 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Li and colleagues plan routes for transoceanic gliders by combining a classical and a learning method. Dijkstra gives a first route on long-term-average currents, then Q-learning refines segments using real-time current data, and a smoothing step makes the route flyable. The current model comes from the Global Ocean Physics Analysis and Forecast system. Case studies in the South China Sea, the Western Pacific and across oceans report better overall performance than the benchmarks, with a 35.946 percent hydrodynamic energy utilisation rate (abstract). It shows that a planner plus RL hybrid is a known idea at ocean scale.

**What it contributes to this project:** Example of a planner plus RL hybrid for gliders (Dijkstra then Q-learning); supports the hybrid idea behind our residual RL; Copernicus-type data are a future-work source.

**Limitation noted in the record:** Tabular Q-learning refinement tied to a Dijkstra prior; long-range scale.

**Abstract (verbatim; source given in `literature_abstracts.docx`: OpenAlex):**

> Underwater gliders (UGs) represent a class of autonomous underwater vehicles renowned for their extended operational endurance, capable of traversing thousands of kilometers. As the primary environmental factor influencing UG navigation, ocean currents profoundly affect path planning strategies, with temporal variability exhibiting significant regional disparities across marine domains. This study introduces a hybrid path-planning methodology for transoceanic UGs, synergizing classical algorithms with reinforcement learning techniques. The framework initiates by constructing a transoceanic current model through integration of multi-temporal hydrodynamic data from the Global Ocean Physics Analysis and Forecast system. Subsequently, the Dijkstra algorithm generates initial trajectory planning within a static current field derived from long-term averaged flow patterns. Leveraging these preliminary waypoints, a Q-learning algorithm performs segmented trajectory optimization using real-time current data. The refined path undergoes final processing through a smoothing algorithm to yield navigable routes compatible with UG operational constraints. Accompanying this methodology, a dedicated software platform, underwater glider path planning platform (UGPPP), facilitates path planning and performance evaluation. Validation through case studies in the South China Sea, Western Pacific, and transoceanic regions demonstrates the proposed method’s superior overall performance compared to benchmark approaches, achieving a 35.946% hydrodynamic energy utilization rate. This systematic approach establishes a foundational framework for optimizing long-range marine vehicle navigation in dynamic oceanic environments.

## 8. Reinforcement learning-based path planning for underwater gliders using ocean current forecasts (Zhou 2026)

- **Full citation:** Yatao Zhou, Yang Li, Rongshun Juan, Tianshu Wang, Zezhong Li, Shoufu Liu, Wei Ma, Zhongke Gao (2026). Reinforcement learning-based path planning for underwater gliders using ocean current forecasts. Ocean Engineering 353: 124736. DOI: 10.1016/j.oceaneng.2026.124736.
- **Link:** <https://www.sciencedirect.com/science/article/abs/pii/S0029801826005706>
- **Group:** 2. Glider path planning, energy and RL; **role in the list:** RL glider planner with forecasts
- **Access:** Paywalled: no free legal version found by Chrome (Unpaywall, Scholar, ResearchGate, web); needs Elsevier (ScienceDirect) access via your college
- **Citations (as recorded):** 8 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Zhou and colleagues train a reinforcement-learning glider planner that uses ocean-current forecasts. From the page record, they use a Soft Actor-Critic variant with added squeeze-and-excitation features and learning-rate decay, inside a lightweight simulator that includes glider dynamics. They report simulations and sea trials showing better task completion, safety, efficiency and generalisation. I could not retrieve the abstract, so I cannot give numbers. It shows that RL glider planning with forecasts is already being tried at sea.

**What it contributes to this project:** Shows RL glider planning with forecasts and a glider simulator is a current research line; a pointer for the forecast-input extension we did not do.

**Limitation noted in the record:** The abstract reports no numerical margins.

**Abstract: NOT RETRIEVED** (the publisher blocked automated retrieval; no abstract text exists in the repo). Plain summary from the page record only (the record is Claude-in-Chrome's reading of the page, not the authors' words):

> Combines a Soft Actor-Critic variant (added squeeze-and-excitation features and learning-rate decay) with ocean-current forecasts in a lightweight simulator that includes glider dynamics. Simulations and sea trials are reported to show better task completion, safety, efficiency and generalisation.

## 9. Sensitivity analysis and parameter optimization of energy consumption for underwater gliders (Song 2020)

- **Full citation:** Yang Song, Yanhui Wang, Shaoqiong Yang, Shuxin Wang, Ming Yang (2020). Sensitivity analysis and parameter optimization of energy consumption for underwater gliders. Energy 191, 116506 (2020). DOI: 10.1016/j.energy.2019.116506.
- **Link:** <https://doi.org/10.1016/j.energy.2019.116506>
- **Group:** 2. Glider path planning, energy and RL; **role in the list:** Glider energy model + field trial
- **Access:** Not checked for a free copy; you reported you have access to this paper through your college
- **Citations (as recorded):** 97 (OpenAlex)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Song and colleagues build an energy consumption model and a gliding range model for underwater gliders and check the energy model in a field trial in the South China Sea. They use a Sobol sensitivity analysis on fourteen parameters and find the glide angle is the most influential for energy, then velocity, diving depth and a drag coefficient. Optimising the parameters in simulation raises the gliding range by 11.97 percent over the actual sea trial at 1000 m average depth (abstract). It is the best source for rebuilding a glider energy model, and it says that glide angle is a real energy lever. It is paywalled and was not read; its equations are listed in `docs/NEEDS_FROM_USER.md` as a missing source.

**What it contributes to this project:** Would be the best source for the energy-model equations and parameters; the abstract's sensitivity ranking (glide angle first) supports using glide angle as a second action. Listed as missing in `docs/NEEDS_FROM_USER.md`.

**Limitation noted in the record:** One prototype glider; the abstract gives no energy-per-profile figures, so the equations and tables must be read in the full text.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Semantic Scholar / OpenAlex):**

> Most underwater gliders (UGs) operate on battery power, making energy a decisive factor for their duration and gliding range. Therefore, low power consumption technology is of great significance for enhancing the performance of UGs. In this paper, an accurate energy consumption model (ECM) and a gliding range model (GRM) of UGs are established. A field trial was conducted in the South China Sea to verify the accuracy of the ECM. To quantify the impact of different parameters on the ECM and GRM, the first-order and total sensitivity indexes of fourteen parameters are calculated through the Sobol sensitivity analysis method. The results indicate that gliding angle is the most influencing parameter on ECM, followed by velocity, diving depth, and drag coefficient KD0. For the GRM, the order is diving depth, velocity, KD0 and gliding angle. Based on a prototype UG, several simulations are performed to determine the optimal parameters leading to the maximum profile number and gliding range. The results demonstrate that with the same average diving depth of 1000 m, the optimal gliding range can increase by 11.97% compared with the gliding range in the actual sea trial.

## 10. Energy consumption prediction method based on LSSVM-PSO model for autonomous underwater gliders (Song 2021)

- **Full citation:** Yang Song, Xudong Xie, Yanhui Wang, Shaoqiong Yang, Wei Ma, Peng Wang (2021). Energy consumption prediction method based on LSSVM-PSO model for autonomous underwater gliders. Ocean Engineering 230, 108982 (2021). DOI: 10.1016/j.oceaneng.2021.108982.
- **Link:** <https://doi.org/10.1016/j.oceaneng.2021.108982>
- **Group:** 2. Glider path planning, energy and RL; **role in the list:** Glider energy from sea-trial data
- **Access:** Not checked for a free copy; you reported you have access to this paper through your college
- **Citations (as recorded):** 58 (OpenAlex)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Song and colleagues predict a glider's energy use with a machine-learning model (least-squares support vector machine tuned by particle swarm optimisation) trained on sea-trial data. They motivate it by the fact that gliders mostly use primary lithium batteries whose charge is hard to measure, so energy forecasts are hard and some missions have failed. The radial-basis-function version is the most accurate, and it beats a conventional mathematical energy model when the training set is large enough (abstract). It is evidence that physics-only energy models are imperfect. It is paywalled and was not read.

**What it contributes to this project:** Supports the limitation statement that glider energy is hard to model and that a physics model is an approximation; sea-trial data would be the right validation, which we do not have.

**Limitation noted in the record:** Prediction for one glider type; the abstract does not say whether the data are public; it does not plan paths.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Semantic Scholar / OpenAlex):**

> Currently, most autonomous underwater gliders (AUGs) operate on primary lithium batteries. As the state of charge of a primary lithium battery and the influence of marine environment on the glider are difficult to measure, it is hard to forecast the energy consumption of a glider accurately, which has caused the failure of many glider missions. For the purpose of safely deploying the AUG mission and effectively optimizing the motion parameters to increase the endurance, it is very important to make an accurate energy consumption prediction model of the AUG. In this paper, a novel model based on the least squares support vector machine (LSSVM) and particle swarm optimization (PSO) algorithm, namely the LSSVM-PSO model, is proposed to forecast the energy consumption of the AUG. Considering that the kernel function and the LSSVM related parameters have a great influence on the performance of the prediction model, several LSSVM models based on different kernel functions for energy consumption prediction are established, and the parameters are optimized by the PSO algorithm. The performance of LSSVM-PSO models with different kernel functions are compared based on the sea trial data. The results indicate that the LSSVM-PSO model with a radial basis kernel function has a higher accuracy than other models for energy consumption prediction. Moreover, the performance of the LSSVM-PSO model trained by different sample sizes and that of the conventional mathematical energy consumption prediction model are compared. The results demonstrate that the LSSVM-PSO model is superior with a large enough training sample size.

## 11. Buoyancy engine developed for underwater gliders (Asakawa 2016)

- **Full citation:** Kenichi Asakawa, Kensuke Watari, Hidetoshi Ohuchi, Masahiko Nakamura, Tadahiro Hyakudome, Yasuhisa Ishihara (2016). Buoyancy engine developed for underwater gliders. Advanced Robotics 30(1), 41-49 (2016). DOI: 10.1080/01691864.2015.1102647.
- **Link:** <https://doi.org/10.1080/01691864.2015.1102647>
- **Group:** 2. Glider path planning, energy and RL; **role in the list:** Buoyancy-pump hardware
- **Access:** Not checked for a free copy; you reported you have access to this paper through your college
- **Citations (as recorded):** 25 (OpenAlex)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Asakawa and colleagues developed a buoyancy engine, the pump that changes a glider's buoyancy, using a swashplate axial-piston pump. They tested it in a hyperbaric chamber: oil could be pushed out stably up to 21 MPa, and drawn in up to 10 MPa, with the motor acting as a generator while drawing under pressure. They infer the system works up to 21 MPa, which corresponds to about 2100 m depth (abstract). The paper shows that pump energy depends on pressure and that some energy can be regenerated. It was not read; our pump energy is a simple assumption (2 B d / eta).

**What it contributes to this project:** Explains why pump energy depends on pressure and why regeneration exists; our 'oil intake at the surface is free' and linear pump-energy assumptions are simplifications of this.

**Limitation noted in the record:** Hardware paper for one vehicle (2100 m class); the abstract gives no power numbers, so read the full text.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Semantic Scholar / OpenAlex):**

> A buoyancy engine with a swashplate-type axial piston pump was developed. Its oil extrusion and drawing properties under high hydraulic pressure were evaluated. This buoyancy engine is now installed in an underwater glider that will achieve long-term monitoring of ocean environments up to 2100 m depth in a designated area with lower operational costs. This bidirectionally functioning pump can control the amount of oil in extrusion and draw operations. When drawing oil under high pressure, the hydraulic pump and the electric motor, respectively, act as a hydraulic motor and an electric generator. The generated electric power is absorbed by a damping resistor. The oil-drawing and extrusion properties were measured using a large hyperbaric chamber that is able to produce an almost identical environment to that of actual operations. Results confirmed stable oil extrusion operations up to 21 MPa. Regarding oil-drawing properties, although it was measured only up to 10 MPa in the hyperbaric chamber, it can be inferred that the system can draw the oil and can control the buoyancy precisely up to 21 MPa by replacing the two-way ball valve with an electromagnetic latching solenoid valve.

## 12. On sampling the ocean using underwater gliders (Rudnick 2011)

- **Full citation:** Daniel L. Rudnick, Sylvia T. Cole (2011). On sampling the ocean using underwater gliders. Journal of Geophysical Research 116(C8), C08010 (2011). DOI: 10.1029/2010jc006849.
- **Link:** <https://doi.org/10.1029/2010jc006849>
- **Group:** 2. Glider path planning, energy and RL; **role in the list:** Real dive-cycle numbers (Spray glider)
- **Access:** Not checked for a free copy; you reported you have access to this paper through your college
- **Citations (as recorded):** 168 (OpenAlex)
- **Reading status for this project:** **Abstract only** (paywalled). The abstract's numbers (5.6 h, 5.3 km, 0.26 m/s) calibrate the glide model.

**Plain-language explanation (my words):**

Rudnick and Cole compare a Spray glider with a ship-towed vehicle (SeaSoar) along a line north of Hawaii. A Spray dive from the surface to 1000 m and back took 5.6 h and covered 5.3 km, a horizontal speed of 0.26 m/s, while SeaSoar moved at 3.9 m/s. Because the glider is slow, high-frequency ocean variability such as internal waves gets smeared into the spatial data, so some quantities are valid only at wavelengths longer than about 30 km. For this project the useful part is the real dive-cycle numbers. They anchor the speed (0.26 m/s) and range (5.3 km per 1000 m cycle) of the simulated glider.

**What it contributes to this project:** Provides the calibration targets: 1000 m dive in 5.6 h covering 5.3 km at 0.26 m/s. The glide model reproduces speed and range exactly by construction and cycle time to +1.1% (`results/buoyancy_sanity.csv`).

**Limitation noted in the record:** An oceanographic sampling paper; it says nothing about energy or path planning.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Semantic Scholar / OpenAlex):**

> [1] The sampling characteristics of an underwater glider are addressed through comparison with contemporaneous measurements from a ship survey using a towed vehicle. The comparison uses the underwater glider Spray and the towed vehicle SeaSoar north of Hawaii along 158°W between 22.75°N and 34.5°N. A Spray dive from the surface to 1000 m and back took 5.6 h and covered 5.3 km, resulting in a horizontal speed of 0.26 m s−1. SeaSoar undulated between the surface and 400 m, completing a cycle in 11 min while covering 2.6 km, for a speed of 3.9 m s−1. Adjacent profiles of temperature and salinity are compared between the two platforms to prove that each is accurate. Spray and SeaSoar data are compared through sections, isopycnal spatial series, and wave number spectra. The relative slowness of the glider results in the projection of high-frequency oceanic variability, such as internal waves, onto spatial structure. The projection is caused by Doppler smearing because of finite speed and aliasing due to discrete sampling. The projected variability is apparent in properties measured on depth surfaces or in isopycnal depth. No projected variability is seen in observations of properties on constant density surfaces because internal waves are intrinsically filtered. Wave number spectra suggest that projected variability affects properties at constant depth at wavelengths shorter than 30 km. These results imply that isobaric quantities, like geostrophic shear, are valid at wavelengths longer than 30 km, while isopycnal quantities, like spice, may be analyzed for scales as small as a glider measures.

## 13. Learning efficient navigation in vortical flow fields (Gunnarson 2021)

- **Full citation:** Peter Gunnarson, Ioannis Mandralis, Guido Novati, Petros Koumoutsakos, John O. Dabiri (2021). Learning efficient navigation in vortical flow fields. Nature Communications 12(1), 7143 (2021). DOI: 10.1038/s41467-021-27015-y.
- **Link:** <https://doi.org/10.1038/s41467-021-27015-y> (free copy: <https://www.nature.com/articles/s41467-021-27015-y.pdf>)
- **Group:** 3. RL navigation in flows and the Zermelo problem; **role in the list:** Closest method paper
- **Access:** Free
- **Citations (as recorded):** 145 (OpenAlex)
- **Reading status for this project:** **Read** (arXiv v1 Letter, full; deep read 18 Nov). Implemented as the observation study.

**Plain-language explanation (my words):**

Gunnarson and colleagues use deep reinforcement learning to steer a fixed-speed swimmer through an unsteady vortex street to a target. Their main experiment changes only what the swimmer senses: relative position only, plus vorticity, or plus local velocity. Local velocity sensing gave near 100 percent success and clearly beat the vorticity (a bio-mimetic cue) and the flow-blind agent, while approaching the time of optimal-control routes. They also point out that planners need the whole flow in advance, while the learned agent uses only local information. It is the template for our observation design and for the RL-versus-optimal-control comparison.

**What it contributes to this project:** Template for the observation study (flow-blind, local velocity, full), the reward form with scaled progress shaping, and the expectation that local-sensing RL ends up behind a planner that knows the flow. Implemented (Stage E).

**Limitation noted in the record:** Time objective only; one flow family.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Crossref/Semantic Scholar/OpenAlex):**

> Efficient point-to-point navigation in the presence of a background flow field is important for robotic applications such as ocean surveying. In such applications, robots may only have knowledge of their immediate surroundings or be faced with time-varying currents, which limits the use of optimal control techniques. Here, we apply a recently introduced Reinforcement Learning algorithm to discover time-efficient navigation policies to steer a fixed-speed swimmer through unsteady two-dimensional flow fields. The algorithm entails inputting environmental cues into a deep neural network that determines the swimmer’s actions, and deploying Remember and Forget Experience Replay. We find that the resulting swimmers successfully exploit the background flow to reach the target, but that this success depends on the sensed environmental cue. Surprisingly, a velocity sensing approach significantly outperformed a bio-mimetic vorticity sensing approach, and achieved a near 100% success rate in reaching the target locations while approaching the time-efficiency of optimal navigation trajectories.

## 14. A critical assessment of reinforcement learning methods for microswimmer navigation in complex flows (Mecanna 2025)

- **Full citation:** Selim Mecanna, Aurore Loisy, Christophe Eloy (2025). A critical assessment of reinforcement learning methods for microswimmer navigation in complex flows. The European Physical Journal E 48(10-12), 58 (2025). DOI: 10.1140/epje/s10189-025-00522-2.
- **Link:** <https://doi.org/10.1140/epje/s10189-025-00522-2> (free copy: <https://arxiv.org/pdf/2505.05525>)
- **Group:** 3. RL navigation in flows and the Zermelo problem; **role in the list:** PPO in flows
- **Access:** Free
- **Citations (as recorded):** 12 (OpenAlex)
- **Reading status for this project:** **Read** (arXiv, deep read 18 Nov; Table A2 re-checked 29 Nov). Implemented as the PPO recipe and the strong local baseline.

**Plain-language explanation (my words):**

Mecanna, Loisy and Eloy check how good the reinforcement-learning methods used in flow navigation really are. They define a task for which a quasi-optimal policy is known, then show that simple Q-learning and A2C perform poorly and unreliably in several flows. PPO matches the quasi-optimal policy in turbulence, but only after using vectorised environments, generalised advantage estimation and hyper-parameter tuning. The lesson is that algorithm choice, implementation details and tuning decide whether RL looks smart. It is the reason this project uses PPO with a careful recipe and a strong local baseline.

**What it contributes to this project:** Template for the PPO recipe and the principle of comparing with a strong local baseline (our compensated rule); basis of the six tuning configurations. Implemented (Stages D and E).

**Limitation noted in the record:** Microswimmer directional task; no energy objective or planner baseline.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Crossref/Semantic Scholar/OpenAlex):**

> Navigating in a fluid flow while being carried by it, using only information accessible from on-board sensors, is a problem commonly faced by small planktonic organisms. It is also directly relevant to autonomous robots deployed in the oceans. In the last ten years, the fluid mechanics community has widely adopted reinforcement learning, often in the form of its simplest implementations, to address this challenge. But it is unclear how good are the strategies learned by these algorithms. In this paper, we perform a quantitative assessment of reinforcement learning methods applied to navigation in partially observable flows. We first introduce a well-posed problem of directional navigation for which a quasi-optimal policy is known analytically. We then report on the poor performance and robustness of commonly used algorithms (Q-Learning, Advantage Actor Critic) in flows regularly encountered in the literature: Taylor-Green vortices, Arnold–Beltrami–Childress flow, and two-dimensional turbulence. We show that they are vastly surpassed by PPO (Proximal Policy Optimization), a more advanced algorithm that has established dominance across a wide range of benchmarks in the reinforcement learning community. In particular, our custom implementation of PPO matches the theoretical quasi-optimal performance in turbulent flow and does so in a robust manner. Reaching this result required the use of several additional techniques, such as vectorized environments and generalized advantage estimation, as well as hyperparameter optimization. This study demonstrates the importance of algorithm selection, implementation details, and fine-tuning for discovering truly smart autonomous navigation strategies in complex flows.

## 15. Optimal navigation in two-dimensional flows: Control theory and reinforcement learning (Parfenyev 2026)

- **Full citation:** Vladimir Parfenyev (2026). Optimal navigation in two-dimensional flows: Control theory and reinforcement learning. Physical Review E 114(1), 015104 (2026). DOI: 10.1103/8gbr-vp2r.
- **Link:** <https://doi.org/10.1103/8gbr-vp2r> (free copy: <https://arxiv.org/pdf/2512.08766>)
- **Group:** 3. RL navigation in flows and the Zermelo problem; **role in the list:** RL versus optimal control
- **Access:** Free
- **Citations (as recorded):** 1 (OpenAlex)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Parfenyev studies the fastest route (the Zermelo problem) for an agent that self-propels at a fixed speed, smaller than or comparable to the flow, in several 2-D flows from simple rotation to turbulence. Optimal-control routes become unstable in chaotic flows, so he trains Q-learning and a one-step actor-critic. The mean travel time is within 3 to 10 percent of the optimal-control solution in regular flows but 35 to 75 percent worse in time-dependent turbulent flows. Agents trained on coarse-grained turbulence generalise to the full field. It sets expectations for how close a learner can get to optimal as flows get messier.

**What it contributes to this project:** Sets the expectation that learned agents stay near optimal in regular flows but fall behind in turbulent ones, and that agents trained on coarse flow generalise; supports the use of a coarse map in the observation.

**Limitation noted in the record:** Simple RL algorithms; time-only objective.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Crossref/Semantic Scholar/OpenAlex):**

> Zermelo's navigation problem seeks the trajectory of minimal travel time between two points in a fluid flow. We address this problem for an agent-such as a floating drone or active particle-that is advected by a two-dimensional flow, self-propels at a fixed speed smaller than or comparable to the characteristic flow velocity, and can steer its direction. The flows considered span increasing levels of complexity, from steady solid-body rotation and time-dependent sink-vortex to the Taylor-Green flow and turbulence in the inverse energy cascade regime. Although optimal-control theory provides time-minimizing trajectories, these solutions become unstable in chaotic regimes characterized by positive finite-time Lyapunov exponents. To design robust navigation strategies, we apply reinforcement learning and compare Q-learning with a one-step actor-critic algorithm. Both methods achieve successful navigation, yielding mean travel times within 3-10% of optimal-control solutions in regular flows, while the discrepancy increases to 35-75% in time-dependent turbulent flows. Finally, we show that agents trained on coarse-grained turbulent flows generalize to the full velocity field. This robustness to incomplete flow information is essential for practical navigation in real-world oceanic and atmospheric environments.

## 16. Sensing flow gradients is necessary for learning autonomous underwater navigation (Jiao 2025)

- **Full citation:** Yusheng Jiao, Haotian Hang, Josh Merel, Eva Kanso (2025). Sensing flow gradients is necessary for learning autonomous underwater navigation. Nature Communications 16(1), 3044 (2025). DOI: 10.1038/s41467-025-58125-6.
- **Link:** <https://doi.org/10.1038/s41467-025-58125-6> (free copy: <https://www.nature.com/articles/s41467-025-58125-6.pdf>)
- **Group:** 3. RL navigation in flows and the Zermelo problem; **role in the list:** What to observe
- **Access:** Free
- **Citations (as recorded):** 37 (OpenAlex)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Jiao and colleagues ask whether a swimmer can learn to reach a destination using only on-board sensors in its own body frame, without any global position. They find that sensing local flow velocity is enough if the agent also knows its global position, but egocentric navigation also needs local flow gradients. Egocentric strategies obey rotational symmetry and are more robust in unfamiliar flows. For us it supports the goal-aligned observation frame and the idea that a patch of currents (a gradient-like signal) is useful.

**What it contributes to this project:** Supports the goal-aligned (egocentric) observation frame and the 5 x 5 current patch as a gradient-like signal; our first world-frame observation failed (5%), which agrees with their rotational-symmetry point.

**Limitation noted in the record:** Idealised flows; no energy model or glider constraints.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Crossref/Semantic Scholar/OpenAlex):**

> Aquatic animals are much better at underwater navigation than robotic vehicles. Robots face major challenges in deep water because of their limited access to global positioning signals and flow maps. These limitations, and the changing nature of water currents, support the use of reinforcement learning approaches, where the navigator learns through trial-and-error interactions with the flow environment. But is it feasible to learn underwater navigation in the agent’s Umwelt, without any land references? Here, we tasked an artificial swimmer with learning to reach a specific destination in unsteady flows by relying solely on egocentric observations, collected through on-board flow sensors in the agent’s body frame, with no reference to a geocentric inertial frame. We found that while sensing local flow velocities is sufficient for geocentric navigation, successful egocentric navigation requires additional information of local flow gradients. Importantly, egocentric navigation strategies obey rotational symmetry and are more robust in unfamiliar conditions and flows not experienced during training. Our work expands underwater robot-centric learning, helps explain why aquatic organisms have arrays of flow sensors that detect gradients, and provides physics-based guidelines for transfer learning of learned policies to unfamiliar and diverse flow environments. Aquatic animals outperform robotic vehicles in underwater navigation due to robots’ limited access to GPS and flow maps in deep water. The authors report that to successfully learn navigation, an agent must sense both local flows and flow gradients, enabling adaptable and robust policies under unfamiliar conditions.

## 17. Efficient navigation in vortical flows based on reinforcement learning and flow field prediction (Zhang 2025)

- **Full citation:** Yuanpeng Zhang, Shizhan Zheng, Chao Xu, Shengze Cai (2025). Efficient navigation in vortical flows based on reinforcement learning and flow field prediction. Ocean Engineering 327: 120937. DOI: 10.1016/j.oceaneng.2025.120937.
- **Link:** <https://www.sciencedirect.com/science/article/abs/pii/S002980182500650X>
- **Group:** 3. RL navigation in flows and the Zermelo problem; **role in the list:** Closest to our gap (PPO + look-ahead)
- **Access:** Paywalled: no free legal version found by Chrome (Unpaywall, Scholar, ResearchGate, web); needs Elsevier (ScienceDirect) access via your college
- **Citations (as recorded):** 11 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** **Not read** (paywalled; abstract NOT RETRIEVED). Public code was looked at; trial on branch `zhang-lass` not completed.

**Plain-language explanation (my words):**

Zhang and colleagues use PPO for Zermelo-type navigation of an agent that is slower than the flow. From the page record, they add a look-ahead state built from the true or the predicted flow (the prediction uses an LSTM with transposed convolutions). The look-ahead raises the success rate, and optimal control is only marginally faster while PPO is much cheaper to run online. The abstract could not be retrieved, so this is only the record summary. It is the closest method to the gap we found (RL with local sensing loses to a planner), and its code is public.

**What it contributes to this project:** The closest method to the gap we found and the source of the 'look-ahead' idea; a trial was started on branch `zhang-lass` but not completed, so it contributes ideas only, no result.

**Limitation noted in the record:** Flow faster than the agent; no energy objective mentioned in the abstract.

**Abstract: NOT RETRIEVED** (the publisher blocked automated retrieval; no abstract text exists in the repo). Plain summary from the page record only (the record is Claude-in-Chrome's reading of the page, not the authors' words):

> Solves Zermelo point-to-point navigation with PPO for an agent slower than the flow, adding a look-ahead state built from true or predicted flow (LSTM with transposed convolutions). Look-ahead raises success rates; optimal control is marginally faster but PPO is much cheaper to compute online.

## 18. Zermelo’s problem: Optimal point-to-point navigation in 2D turbulent flows using reinforcement learning (Biferale 2019)

- **Full citation:** L. Biferale, F. Bonaccorso, M. Buzzicotti, P. Clark Di Leoni, K. Gustavsson (2019). Zermelo’s problem: Optimal point-to-point navigation in 2D turbulent flows using reinforcement learning. Chaos: An Interdisciplinary Journal of Nonlinear Science 29(10), 103138 (2019). DOI: 10.1063/1.5120370.
- **Link:** <https://doi.org/10.1063/1.5120370> (free copy: <https://arxiv.org/pdf/1907.08591>)
- **Group:** 3. RL navigation in flows and the Zermelo problem; **role in the list:** Zermelo + RL (foundation)
- **Access:** Free
- **Citations (as recorded):** 149 (OpenAlex)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Biferale and colleagues pose Zermelo's problem, the fastest route between two points in a flow, for a vessel with fixed slip speed in a 2-D turbulent sea, and solve it with actor-critic reinforcement learning. The learned routes are quasi-optimal for both frozen and chaotically evolving flows. The classical optimal-navigation solution is unstable over a typical trip, while the RL solutions are robust to small changes and noise, even when the vessel is much slower than the maximum flow speed. This is the founding 'Zermelo by RL' paper and the reason a learned policy is worth testing against exact optimal control.

**What it contributes to this project:** Founding paper for 'Zermelo's problem solved by RL' and for the argument that a learned policy can be more robust than an exact optimal route; context for the whole project.

**Limitation noted in the record:** Time objective only; one policy per flow and start/end pair.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Crossref/Semantic Scholar/OpenAlex):**

> To find the path that minimizes the time to navigate between two given points in a fluid flow is known as Zermelo’s problem. Here, we investigate it by using a Reinforcement Learning (RL) approach for the case of a vessel that has a slip velocity with fixed intensity, Vs, but variable direction and navigating in a 2D turbulent sea. We show that an Actor-Critic RL algorithm is able to find quasioptimal solutions for both time-independent and chaotically evolving flow configurations. For the frozen case, we also compared the results with strategies obtained analytically from continuous Optimal Navigation (ON) protocols. We show that for our application, ON solutions are unstable for the typical duration of the navigation process and are, therefore, not useful in practice. On the other hand, RL solutions are much more robust with respect to small changes in the initial conditions and to external noise, even when Vs is much smaller than the maximum flow velocity. Furthermore, we show how the RL approach is able to take advantage of the flow properties in order to reach the target, especially when the steering speed is small.

## 19. Optimal control of point-to-point navigation in turbulent time dependent flows using reinforcement learning (Buzzicotti 2021)

- **Full citation:** Michele Buzzicotti, Luca Biferale, Fabio Bonaccorso, Patricio Clark di Leoni, Kristian Gustavsson (2021). Optimal control of point-to-point navigation in turbulent time dependent flows using reinforcement learning. AIxIA 2020, Springer LNCS 12414, pp. 223-234 (2021); preprint arXiv:2103.00329. DOI: 10.1007/978-3-030-77091-4_14.
- **Link:** <https://doi.org/10.1007/978-3-030-77091-4_14> (free copy: <https://arxiv.org/pdf/2103.00329>)
- **Group:** 3. RL navigation in flows and the Zermelo problem; **role in the list:** Time-vs-energy objective
- **Access:** Free via arXiv
- **Citations (as recorded):** 30 (OpenAlex)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Buzzicotti and colleagues extend the Zermelo-by-RL work to time-dependent turbulent flows. Besides the pure time-minimising case, they let the engine switch off and optimise a combination of total navigation time and total engine-off time, so that riding the flow saves energy. Actor-critic RL finds quasi-optimal routes in both steady and chaotic flows, where deterministic optimal-navigation solutions become unstable. It is the closest precedent for a weighted time-versus-energy objective in an RL Zermelo problem, which is what our reward weights do.

**What it contributes to this project:** Closest precedent for a weighted time and energy objective in an RL Zermelo problem; supports the w_time and w_energy reward weights and the Pareto sweep.

**Limitation noted in the record:** Short proceedings paper; engine-off time is only a proxy for energy.

**Abstract (verbatim; source given in `literature_abstracts.docx`: arXiv page (preprint of the same paper)):**

> We present theoretical and numerical results concerning the problem to find the path that minimizes the time to navigate between two given points in a complex fluid under realistic navigation constraints. We contrast deterministic Optimal Navigation (ON) control with stochastic policies obtained by Reinforcement Learning (RL) algorithms. We show that Actor-Critic RL algorithms are able to find quasi-optimal solutions in the presence of either time-independent or chaotically evolving flow configurations. For our application, ON solutions develop unstable behavior within the typical duration of the navigation process, and are therefore not useful in practice. We first explore navigation of turbulent flow using a constant propulsion speed. Based on a discretized phase-space, the propulsion direction is adjusted with the aim to minimize the time spent to reach the target. Further, we explore a case where additional control is obtained by allowing the engine to power off. Exploiting advection of the underlying flow, allows the target to be reached with less energy consumption. In this case, we optimize a linear combination between the total navigation time and the total time the engine is switched off. Our approach can be generalized to other setups, for example, navigation under imperfect environmental forecast or with different models for the moving vessel.

## 20. Navigating Underactuated Agents by Hitchhiking Forecast Flows (Wiggert 2022)

- **Full citation:** Marius Wiggert, Manan Doshi, Pierre F.J. Lermusiaux, Claire J. Tomlin (2022). Navigating Underactuated Agents by Hitchhiking Forecast Flows. IEEE CDC 2022, pp. 2417-2424. DOI: 10.1109/CDC51059.2022.9992375.
- **Link:** <https://ieeexplore.ieee.org/document/9992375/> (free copy: <https://escholarship.org/content/qt0jk2f1v1/qt0jk2f1v1.pdf?v=lg>)
- **Group:** 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation); **role in the list:** Forecast-driven planner vs learning
- **Access:** Free: eScholarship PDF (opens in your browser, confirmed by you; the server blocks automated fetches, so I did not check the version)
- **Citations (as recorded):** 21 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Wiggert and colleagues treat agents that mostly drift with the flow and use only a little propulsion to nudge themselves into favourable currents. Because only forecasts are available and they can differ a lot from the true currents, they propose closed-loop control that replans at every step using a Multi-Time Hamilton-Jacobi reachability value function, with one computation per forecast. On multi-day missions in the Gulf of Mexico with realistic forecast errors it clearly beats baselines on success rate at low computational cost. It suggests the next test for this project: give both the planner and the learner only a noisy forecast.

**What it contributes to this project:** Suggests a forecast-error test (planner and PPO on the same noisy forecast); not run. Also a reminder that real routing is closed-loop.

**Limitation noted in the record:** Time/reachability objective; no energy figure seen.

**Abstract (verbatim; source given in `literature_abstracts.docx`: OpenAlex):**

> In dynamic flow fields such as winds and ocean currents an agent can navigate by going with the flow, only using minimal propulsion to nudge itself into beneficial flows. This navigation paradigm of hitchhiking flows is highly energy-efficient. However, reliable navigation in this setting remains challenging as typically only forecasts are available which differ significantly from the true currents and the forecast error can be larger than can be handled by the actuation of the agent. In this paper, we propose a novel control method for reliable navigation of underactuated agents hitchhiking flows based on imperfect forecasts. In the spirit of Model Predictive Control our method allows for time-optimal replanning at every time step with only one computation per forecast. Using the recent Multi-Time Hamilton-Jacobi Reachability formulation we obtain a value function which is then used for closed-loop control. We evaluate the reliability of our method empirically over a large set of multi-day start-target missions in the ocean currents of the Gulf of Mexico with realistic forecast errors. Our method outperforms the baselines significantly, achieving high reliability, measured as the success rate of navigating from start to target, at low computational cost.

## 21. ODARRL: Obstacle- and Disturbance-Aware End-to-End Residual Reinforcement Learning for Underwater Robot Trajectory Tracking with Obstacle Avoidance (Meng 2026)

- **Full citation:** Linghan Meng, Zebin Huang, Qingfeng Yao, Yunxiu Zhang, Qifeng Zhang (2026). ODARRL: Obstacle- and Disturbance-Aware End-to-End Residual Reinforcement Learning for Underwater Robot Trajectory Tracking with Obstacle Avoidance. Journal of Marine Science and Engineering 14(16): 1501. DOI: 10.3390/jmse14161501.
- **Link:** <https://www.mdpi.com/2077-1312/14/16/1501> (free copy: <https://www.mdpi.com/2077-1312/14/16/1501>)
- **Group:** 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation); **role in the list:** Hybrid: residual RL (marine)
- **Access:** free
- **Citations (as recorded):** not captured (Google Scholar robot check) (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Meng and colleagues propose ODARRL, residual reinforcement learning for an underwater robot (a BlueROV2) that must follow a trajectory and avoid obstacles in currents. A three-stage curriculum starts from model-predictive-control demonstrations, then learns disturbance-robust tracking under random currents, and finally adds obstacles; an attention-based encoder reads short and long histories of the current. It reduces mean tracking error by 25.8 to 73.0 percent relative to the baselines listed in the abstract. It is a marine example of residual RL, but for low-level thruster control, not long-range routing.

**What it contributes to this project:** Another example of residual RL in the marine field, with a curriculum from demonstrations; supports the hybrid idea; its low-level thruster setting differs from ours.

**Limitation noted in the record:** Thruster-driven ROV, low-level tracking.

**Abstract (verbatim; source given in `literature_abstracts.docx`: OpenAlex):**

> ROVs are essential for marine exploration and underwater operations, yet conventional teleoperation relies heavily on skilled human operators, and many autonomous methods stop at high-level planning rather than low-level actuation, limiting robustness in disturbed and cluttered environments. This paper proposes ODARRL, an obstacle- and disturbance-aware sensor-to-thruster (ST) end-to-end residual reinforcement learning framework for safe trajectory execution of underwater robots. Using a three-stage curriculum, ODARRL first acquires a basic policy from MPC demonstrations in a static obstacle-free environment, then improves disturbance-robust tracking under random currents, and finally extends to scenarios involving both currents and obstacles. A Dual-Horizon Attention Disturbance Encoder is further designed to capture current-related features from long- and short-term histories, which are fused with robot states and reference information as the input to the ST end-to-end policy. Experiments in Marine Gym with BlueROV2 Heavy demonstrate that ODARRL achieves more stable and robust trajectory tracking under random currents, reducing the mean total tracking error by 69.3%, 31.9%, 45.8%, 73.0% and 25.8% relative to the MPC-imitation policy, PPO, SAC, A2C and VNRS-SAC, respectively. With obstacles introduced, curriculum-initialized policies also exhibit higher path progress and more stable task completion during obstacle-avoidance training.

## 22. Residual Reinforcement Learning for Robot Control (Johannink 2019)

- **Full citation:** Tobias Johannink, Shikhar Bahl, Ashvin Nair, Jianlan Luo, Avinash Kumar, Matthias Loskyll, Juan Aparicio Ojea, Eugen Solowjow, Sergey Levine (2019). Residual Reinforcement Learning for Robot Control. ICRA 2019, pp. 6023-6029 (IEEE); preprint arXiv:1812.03201. DOI: 10.1109/ICRA.2019.8794127.
- **Link:** <https://ieeexplore.ieee.org/document/8794127/> (free copy: <https://arxiv.org/pdf/1812.03201>)
- **Group:** 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation); **role in the list:** Hybrid: residual RL (original)
- **Access:** Free: arXiv preprint v2 (same title and authors; PDF checked by me, 8 pages)
- **Citations (as recorded):** (see Google Scholar)
- **Reading status for this project:** **Read as an idea** (arXiv PDF checked: Algorithm 1 on p. 3). Implemented as residual RL (hybrid).

**Plain-language explanation (my words):**

Johannink and colleagues split a control problem into a part a conventional controller solves well and a residual part solved by reinforcement learning. The final action is the superposition of the two. They demonstrate it on a real-world block-assembly task with contacts and unstable objects. The method lets the learner start from a decent controller instead of from scratch. This is the origin of our residual RL (hybrid): the compensated rule is the controller and PPO learns a small bounded correction.

**What it contributes to this project:** Source of the residual RL idea; implemented as `env.action_mode: residual` (Stage G (preliminary and final residual runs)).

**Limitation noted in the record:** Manipulation task, not navigation.

**Abstract (verbatim; source given in `literature_abstracts.docx`: arXiv page (preprint of the same paper)):**

> Conventional feedback control methods can solve various types of robot control problems very efficiently by capturing the structure with explicit models, such as rigid body equations of motion. However, many control problems in modern manufacturing deal with contacts and friction, which are difficult to capture with first-order physical modeling. Hence, applying control design methodologies to these kinds of problems often results in brittle and inaccurate controllers, which have to be manually tuned for deployment. Reinforcement learning (RL) methods have been demonstrated to be capable of learning continuous robot controllers from interactions with the environment, even for problems that include friction and contacts. In this paper, we study how we can solve difficult control problems in the real world by decomposing them into a part that is solved efficiently by conventional feedback control methods, and the residual which is solved with RL. The final control policy is a superposition of both control signals. We demonstrate our approach by training an agent to successfully perform a real-world block assembly task involving contacts and unstable objects.

## 23. Energy-Optimal Trajectory Planning for Autonomous Underwater Vehicles Using Pontryagin's Maximum Principle (Young 2026)

- **Full citation:** Raymond Young, F. Hunter Akins, Sophia T. Merrifield (2026). Energy-Optimal Trajectory Planning for Autonomous Underwater Vehicles Using Pontryagin's Maximum Principle. IEEE Journal of Oceanic Engineering 51(3): 1747-1766. DOI: 10.1109/JOE.2026.3692006.
- **Link:** <https://ieeexplore.ieee.org/document/11556408/> (free copy: <https://ieeexplore.ieee.org/document/11556408/>)
- **Group:** 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation); **role in the list:** Energy-optimal reference (time-energy)
- **Access:** free
- **Citations (as recorded):** 1 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Young, Akins and Merrifield use Pontryagin's Maximum Principle to compute energy-optimal paths for an autonomous underwater vehicle in known, deterministic flows, by solving a two-point boundary-value problem with a shooting method. They test it on analytic flows and on high-resolution ocean-simulation currents. In a multiday Southern California Bight transit it predicts over 20 percent savings relative to a straight line, and they analyse the time-energy trade-off for speeds from 0.25 to 2.0 m/s (abstract). It shows that the straight-line versus energy-optimal comparison is already published for vehicles and gives an optimal-control reference.

**What it contributes to this project:** Provides an optimal-control reference for the time-energy trade-off and the published precedent that energy-optimal routes beat the straight line (over 20 percent on one transit); assumes known flows, like our planner.

**Limitation noted in the record:** Assumes deterministic, known flows.

**Abstract (verbatim; source given in `literature_abstracts.docx`: OpenAlex):**

> Pontryagin’s Maximum Principle, a classical tool from optimal control theory, is used to compute energy-optimal trajectories for an autonomous underwater vehicle (AUV) navigating in deterministic, complex flows. This approach reformulates the optimal control problem as a two-point boundary value problem (TPBVP) for ordinary differential equations (ODEs) and offers computational benefits compared to alternative solutions which require the solution of partial differential equations (PDEs). This study introduces a numerical framework using pure shooting to solve the associated TPBVP and demonstrates its efficacy for trajectory optimization through analytic flows and current fields from high-resolution ocean simulations. The method is tested on two case studies: first, a multiday transit through the Southern California Bight, where ocean currents are dominated by mesoscale eddies and tidal variability, and energy-optimal planning predicts over 20% of savings relative to a straight-line transit, and second, a multihour transit off the coast of Ram Head, St. John, U.S. Virgin Islands, where the flow is dominated by energetic tidal vortices and energy consumption varies by up to 50% within a 6 h launch window. In both cases, the tradeoff between time and energy is analyzed for a wide range of AUVs that are parameterized by their nominal speed through water, between 0.25 and 2.0 m/s.

## 24. Going with the flow: a graph based approach to optimal path planning in general flows (Kularatne 2018)

- **Full citation:** Dhanushka Kularatne, Subhrajit Bhattacharya, M. Ani Hsieh (2018). Going with the flow: a graph based approach to optimal path planning in general flows. Autonomous Robots 42(7): 1369-1387. DOI: 10.1007/s10514-018-9741-6.
- **Link:** <https://link.springer.com/article/10.1007/s10514-018-9741-6> (free copy: <https://scalar.seas.upenn.edu/wp-content/uploads/2019/04/Kularatne_AURO2018.pdf>)
- **Group:** 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation); **role in the list:** Energy planner baseline (graph search)
- **Access:** Free: author-site copy at UPenn, publisher layout (PDF checked by me, 19 pages)
- **Citations (as recorded):** 83 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Kularatne, Bhattacharya and Hsieh plan time-optimal and energy-optimal paths for ocean vehicles in static and time-varying flows by graph search. They also use topological tools to find optimal paths in different homotopy classes, so several robots can explore different routes. They validate with analytic flows, ocean data and a laboratory tank, and they give a Riemannian-metric alternative that gives smoother paths in static flows. It is the classical graph-search baseline that our Dijkstra planner follows, and it needs the flow to be known.

**What it contributes to this project:** Reference for graph-search planning with time and energy costs; our Dijkstra planner with (cell, direction) nodes and glide choice per edge is in this tradition.

**Limitation noted in the record:** Needs the flow field to be known.

**Abstract (verbatim; source given in `literature_abstracts.docx`: Semantic Scholar / publisher page):**

> Autonomous surface and underwater vehicles (ASVs and AUVs) used for ocean monitoring are typically deployed for long periods of time and must operate with limited energy budgets. Coupled with the increased accessibility to ocean flow data, there has been a significant interest in developing energy efficient motion plans for these vehicles that leverage the dynamics of the surrounding flow. In this paper, we present a graph search based method to plan time and energy optimal paths in static and time-varying flow fields. We also use tools from topological path planning to generate optimal paths in different homotopy classes to facilitate simultaneous exploration of the environment by multi-robot teams. The proposed strategy is validated using analytical flow models, actual ocean data, and in experiments using an indoor laboratory testbed capable of creating flows with ocean-like features. We also present an alternative approach using a Riemannian metric based approximation for the cost functions in the static flow case for computing time and energy optimal paths. The Riemannian approximation results in smoother trajectories in contrast to the graph based strategy while requiring less computational time.

## 25. Regularizing Action Policies for Smooth Control with Reinforcement Learning (Mysore 2021)

- **Full citation:** Siddharth Mysore, Bassel Mabsout, Renato Mancuso, Kate Saenko (2021). Regularizing Action Policies for Smooth Control with Reinforcement Learning. ICRA 2021, pp. 1810-1816. DOI: 10.1109/ICRA48506.2021.9561138.
- **Link:** <https://ieeexplore.ieee.org/document/9561138/> (free copy: <https://arxiv.org/pdf/2012.06644>)
- **Group:** 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation); **role in the list:** Smooth steering / reward
- **Access:** Free: arXiv preprint v2, marked accepted to ICRA 2021 (PDF checked by me, 7 pages)
- **Citations (as recorded):** 228 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Mysore and colleagues observe that policies learned by deep RL often give jittery control signals, which waste power and wear the system. They propose CAPS, a regularisation that rewards smooth actions over time and across similar states. On a real quadrotor it cut power consumption by almost 80 percent while still giving flight-worthy controllers (abstract). For this project it suggests a cure for the jittery steering we saw under noisy observations, such as a penalty on changes of the heading action. It was not applied.

**What it contributes to this project:** Idea for a smoothness penalty on heading actions to reduce the noise-induced extra turning; not implemented.

**Limitation noted in the record:** The power saving is for quadrotor motors and will not transfer in size to a glider.

**Abstract (verbatim; source given in `literature_abstracts.docx`: OpenAlex):**

> A critical problem with the practical utility of controllers trained with deep Reinforcement Learning (RL) is the notable lack of smoothness in the actions learned by the RL policies. This trend often presents itself in the form of control signal oscillation and can result in poor control, high power consumption, and undue system wear. We introduce Conditioning for Action Policy Smoothness (CAPS), an effective yet intuitive regularization on action policies, which offers consistent improvement in the smoothness of the learned state-to-action mappings of neural network controllers, reflected in the elimination of high-frequency components in the control signal. Tested on a real system, improvements in controller smoothness on a quadrotor drone resulted in an almost 80% reduction in power consumption while consistently training flight-worthy controllers. Project website: http://ai.bu.edu/caps

## 26. A practical guide to multi-objective reinforcement learning and planning (Hayes 2022)

- **Full citation:** Conor F. Hayes, Roxana Rădulescu, Eugenio Bargiacchi, Johan Källström, Matthew Macfarlane, Mathieu Reymond, Timothy Verstraeten, Luisa M. Zintgraf, Richard Dazeley, Fredrik Heintz, Enda Howley, Athirai A. Irissappane, Patrick Mannion, Ann Nowé, Gabriel Ramos, Marcello Restelli, Peter Vamplew, Diederik M. Roijers (2022). A practical guide to multi-objective reinforcement learning and planning. Autonomous Agents and Multi-Agent Systems 36(1). DOI: 10.1007/s10458-022-09552-y.
- **Link:** <https://link.springer.com/article/10.1007/s10458-022-09552-y> (free copy: <https://link.springer.com/content/pdf/10.1007/s10458-022-09552-y.pdf>)
- **Group:** 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation); **role in the list:** Pareto / multi-objective
- **Access:** Free: Springer open access (opened by Chrome, 59 pages; my fetch returned an HTML page)
- **Citations (as recorded):** 1050 (Google Scholar, as seen by Chrome 2026-11-28)
- **Reading status for this project:** **Abstract and record only.** Considered but not applied (gate test failed).

**Plain-language explanation (my words):**

Hayes and colleagues give a practical guide to multi-objective decision making. They argue that many real problems trade off several goals and that a single linear weighting can oversimplify the problem and give poor results. The paper explains what factors influence the desired solution and shows by examples how that affects the design of a multi-objective system. For us it says the time-energy result should be reported as a Pareto set, and it motivates a preference-conditioned policy (not applied because the glide gate failed).

**What it contributes to this project:** Justification for reporting a time-energy Pareto set and the idea of a preference-conditioned policy; considered, not applied (gate failed).

**Limitation noted in the record:** General guide, not marine.

**Abstract (verbatim; source given in `literature_abstracts.docx`: OpenAlex):**

> Real-world sequential decision-making tasks are generally complex, requiring trade-offs between multiple, often conflicting, objectives. Despite this, the majority of research in reinforcement learning and decision-theoretic planning either assumes only a single objective, or that multiple objectives can be adequately handled via a simple linear combination. Such approaches may oversimplify the underlying problem and hence produce suboptimal results. This paper serves as a guide to the application of multi-objective methods to difficult problems, and is aimed at researchers who are already familiar with single-objective reinforcement learning and planning methods who wish to adopt a multi-objective perspective on their research, as well as practitioners who encounter multi-objective decision problems in practice. It identifies the factors that may influence the nature of the desired solution, and illustrates by example how these influence the design of multi-objective decision-making systems for complex problems.

## 27. What Matters for On-Policy Deep Actor-Critic Methods? A Large-Scale Study (Andrychowicz 2021)

- **Full citation:** Marcin Andrychowicz, Anton Raichuk, Piotr Stanczyk, Manu Orsini, Sertan Girgin, Raphael Marinier, Leonard Hussenot, Matthieu Geist, Olivier Pietquin, Marcin Michalski, Sylvain Gelly, Olivier Bachem (2021). What Matters for On-Policy Deep Actor-Critic Methods? A Large-Scale Study. ICLR 2021 (preprint titled 'What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study', arXiv:2006.05990).
- **Link:** <https://openreview.net/forum?id=nIAxjsniDzg> (free copy: <https://arxiv.org/pdf/2006.05990>)
- **Group:** 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation); **role in the list:** PPO training practice
- **Access:** Free
- **Citations (as recorded):** 390 (Google Scholar, as seen by Chrome)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Andrychowicz and colleagues ran a large empirical study of more than 50 implementation choices in on-policy reinforcement learning, training over 250,000 agents on continuous-control tasks. They give practical recommendations for things such as observation normalisation, initial action standard deviation and GAE settings. The message is that these 'small' choices strongly affect results. It supports tuning the PPO settings one at a time, as we did in the six-configuration tuning study, but its tasks are robot locomotion, not navigation.

**What it contributes to this project:** Supports the practice of changing PPO settings one at a time (normalisation, initial std); our tuning study follows its spirit on a small scale.

**Limitation noted in the record:** Locomotion benchmarks, not navigation.

**Abstract (verbatim; source given in `literature_abstracts.docx`: arXiv page (earlier version of the same work)):**

> In recent years, on-policy reinforcement learning (RL) has been successfully applied to many different continuous control tasks. While RL algorithms are often conceptually simple, their state-of-the-art implementations take numerous low- and high-level design decisions that strongly affect the performance of the resulting agents. Those choices are usually not extensively discussed in the literature, leading to discrepancy between published descriptions of algorithms and their implementations. This makes it hard to attribute progress in RL and slows down overall progress [Engstrom'20]. As a step towards filling that gap, we implement >50 such ``choices'' in a unified on-policy RL framework, allowing us to investigate their impact in a large-scale empirical study. We train over 250'000 agents in five continuous control environments of different complexity and provide insights and practical recommendations for on-policy training of RL agents.

## 28. Deep Reinforcement Learning at the Edge of the Statistical Precipice (Agarwal 2021)

- **Full citation:** Rishabh Agarwal, Max Schwarzer, Pablo Samuel Castro, Aaron Courville, Marc G. Bellemare (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. NeurIPS 2021 (Advances in Neural Information Processing Systems 34); arXiv:2108.13264.
- **Link:** <https://proceedings.neurips.cc/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html> (free copy: <https://arxiv.org/pdf/2108.13264>)
- **Group:** 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation); **role in the list:** Evaluation statistics
- **Access:** Free
- **Citations (as recorded):** 1796 (Google Scholar, as seen by Chrome)
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Agarwal and colleagues argue that comparing reinforcement-learning methods by a point estimate from a few runs is risky. Using the Atari 100k benchmark, they show that conclusions drawn from point estimates differ from a more careful statistical analysis. They recommend interval estimates, performance profiles and robust aggregates such as the interquartile mean, and they release the library rliable. It supports our habit of reporting several seeds and bootstrap confidence intervals, and it explains why the one-seed residual result was optimistic.

**What it contributes to this project:** Justification for several seeds, bootstrap CIs and not trusting point estimates; relevant to the optimistic one-seed residual result.

**Limitation noted in the record:** Written for multi-task benchmarks.

**Abstract (verbatim; source given in `literature_abstracts.docx`: arXiv page):**

> Deep reinforcement learning (RL) algorithms are predominantly evaluated by comparing their relative performance on a large suite of tasks. Most published results on deep RL benchmarks compare point estimates of aggregate performance such as mean and median scores across tasks, ignoring the statistical uncertainty implied by the use of a finite number of training runs. Beginning with the Arcade Learning Environment (ALE), the shift towards computationally-demanding benchmarks has led to the practice of evaluating only a small number of runs per task, exacerbating the statistical uncertainty in point estimates. In this paper, we argue that reliable evaluation in the few run deep RL regime cannot ignore the uncertainty in results without running the risk of slowing down progress in the field. We illustrate this point using a case study on the Atari 100k benchmark, where we find substantial discrepancies between conclusions drawn from point estimates alone versus a more thorough statistical analysis. With the aim of increasing the field's confidence in reported results with a handful of runs, we advocate for reporting interval estimates of aggregate performance and propose performance profiles to account for the variability in results, as well as present more robust and efficient aggregate metrics, such as interquartile mean scores, to achieve small uncertainty in results. Using such statistical tools, we scrutinize performance evaluations of existing algorithms on other widely used RL benchmarks including the ALE, Procgen, and the DeepMind Control Suite, again revealing discrepancies in prior comparisons. Our findings call for a change in how we evaluate performance in deep RL, for which we present a more rigorous evaluation methodology, accompanied with an open-source library rliable, to prevent unreliable results from stagnating the field.

## 29. Proximal Policy Optimization Algorithms (Schulman 2017)

- **Full citation:** John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, Oleg Klimov (2017). Proximal Policy Optimization Algorithms. arXiv:1707.06347.
- **Link:** <https://arxiv.org/abs/1707.06347> (free copy: <https://arxiv.org/pdf/1707.06347>)
- **Group:** 5. RL tools; **role in the list:** The algorithm we use (PPO)
- **Access:** Free
- **Citations (as recorded):** n/a
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Schulman and colleagues introduce PPO, a family of policy-gradient methods that alternate between collecting experience and optimising a clipped surrogate objective with several epochs of minibatch updates. It keeps some benefits of trust-region methods but is much simpler to implement. On locomotion and Atari tasks it outperformed other online policy-gradient methods and struck a good balance between sample efficiency, simplicity and run time (abstract). It is the algorithm used in this project; its clipping explains the clip-fraction and KL numbers we watched when training became unstable.

**What it contributes to this project:** The algorithm. Explains the clipped objective, clip fraction and KL used to diagnose the unstable 6M-step run.

**Limitation noted in the record:** Benchmarks are not navigation tasks.

**Abstract (verbatim; source given in `literature_abstracts.docx`: arXiv page):**

> We propose a new family of policy gradient methods for reinforcement learning, which alternate between sampling data through interaction with the environment, and optimizing a "surrogate" objective function using stochastic gradient ascent. Whereas standard policy gradient methods perform one gradient update per data sample, we propose a novel objective function that enables multiple epochs of minibatch updates. The new methods, which we call proximal policy optimization (PPO), have some of the benefits of trust region policy optimization (TRPO), but they are much simpler to implement, more general, and have better sample complexity (empirically). Our experiments test PPO on a collection of benchmark tasks, including simulated robotic locomotion and Atari game playing, and we show that PPO outperforms other online policy gradient methods, and overall strikes a favorable balance between sample complexity, simplicity, and wall-time.

## 30. Stable-Baselines3: Reliable Reinforcement Learning Implementations (Raffin 2021)

- **Full citation:** Antonin Raffin, Ashley Hill, Adam Gleave, Anssi Kanervisto, Maximilian Ernestus, Noah Dormann (2021). Stable-Baselines3: Reliable Reinforcement Learning Implementations. Journal of Machine Learning Research 22(268):1-8.
- **Link:** <https://jmlr.org/papers/v22/20-1364.html> (free copy: <https://www.jmlr.org/papers/volume22/20-1364/20-1364.pdf>)
- **Group:** 5. RL tools; **role in the list:** The implementation we use (SB3)
- **Access:** Free
- **Citations (as recorded):** n/a
- **Reading status for this project:** abstract / page record only

**Plain-language explanation (my words):**

Raffin and colleagues describe Stable-Baselines3, an open-source PyTorch library of tested implementations of deep-RL algorithms with a common interface and documentation. The implementations have been benchmarked against reference code and its unit tests cover 95 percent of the code (abstract). It is the implementation of PPO used here, with its default settings as the starting point. The paper is a software description and its defaults are not tuned for navigation, which is why we tuned and normalised.

**What it contributes to this project:** The software used to run PPO; its defaults were the starting point, and we added normalisation, LR decay, target KL and checkpoint selection.

**Limitation noted in the record:** Software paper; defaults are not tuned for navigation.

**Abstract (verbatim; source given in `literature_abstracts.docx`: JMLR page):**

> Stable-Baselines3 provides open-source implementations of deep reinforcement learning (RL) algorithms in Python. The implementations have been benchmarked against reference codebases, and automated unit tests cover 95% of the code. The algorithms follow a consistent interface and are accompanied by extensive documentation, making it simple to train and compare different RL algorithms. Our documentation, examples, and source-code are available at https://github.com/DLR-RM/stable-baselines3.


# Part 6. TEACHER QUESTIONS: 78 likely questions with answers

How to use: each answer is 3 to 8 bullets you can say in your own words. Numbers are from the files named in brackets. Questions marked **(tricky)** are the ones teachers use to test understanding or honesty. Where I say "say:" the bullet is close to a script.

**Three rules for the Q&A.**

- If the number is not in this file, say you would check the results file (`results/...`) rather than guess.
- Admit limits first; teachers respect "I did not test that".
- It is a simulation. Never say the glider "would" do something in the ocean.

## 6.1 Objective and motivation

### Q1. What is your project in one sentence?

- I studied, in simulation, whether a learned policy (PPO) can steer an underwater glider through synthetic ocean currents faster and with less energy than a straight-line heading, a local rule and a classical Dijkstra planner.
- The answer is mostly no: with the same information the planner wins (87.5% vs 67.5% success on the final fresh maps), and the learned policy never learned to use the glide angle.
- The contribution is an open, CPU-reproducible benchmark with pre-registered tests and an honest negative result.
- Limits: 2-D simulation, synthetic currents, partly assumed energy model, no real-glider validation.

### Q2. Why gliders and why ocean currents?

- A glider has no propeller; it moves at about 0.25 to 0.3 m/s, which is the same order as typical currents (our eddies peak at 0.1 to 0.5 m/s). So the route matters a lot.
- Gliders run for months on a battery, so energy is a hard constraint; two real North Sea deployments in the literature totalled about 3 months and 1000 km (Darvariu et al. 2026, abstract).
- Planning with currents already beats straight-to-goal on real gliders (9.55% significant path-length reduction in a field deployment, same paper), so there is a real problem to study.
- RL is attractive because a learned policy reacts to what it senses; planners need the current field in advance.

### Q3. What exactly was your research question and what did you expect?

- Question: under a glider-scale energy model, can a learned policy that controls heading and glide reach the goal faster and with less energy than straight line and energy-aware planners that get the same information? (`literature/revised_objective.md`)
- Expectation, written before the buoyancy study: not guaranteed; the revised objective says "a better energy model creates a trade-off but does not guarantee that RL wins. We report whichever happens."
- Outcome: the planner wins; RL beats the straight line on success but not on the weighted objective.

### Q4. What is the Zermelo problem, and why not just use a planner?

- Zermelo's problem: the fastest route for a vehicle that moves at a fixed speed relative to a flow (an airship in wind; a glider in currents).
- A planner is excellent when the whole flow is known in advance and fixed. Real gliders have forecasts that are wrong and currents that change, so a policy that reacts to local measurements is attractive (Gunnarson et al. abstract).
- Here the planner is the strong baseline to beat; the project tests whether RL can match or beat it, and it cannot (yet).

### Q5. Why simulation and why synthetic currents?

- No hardware, no field data, no budget; the assignment is a 2-day laptop project (`docs/PROJECT_CONTEXT.md`).
- Synthetic fields come from stream functions, so they are exactly divergence-free and fully reproducible from an integer seed; thousands of different maps can be generated for training and for fresh test sets.
- The price: synthetic eddies and jets are not real ocean data. Real currents have 3-D structure, tides and forecast error.

## 6.2 Glider physics

### Q6. How does an underwater glider work?

- It changes its buoyancy with an oil pump to become slightly lighter or heavier than the water, so it rises or sinks.
- Its wings turn this vertical motion into forward motion along a slanted path (the glide angle). It tilts by moving an internal mass or by adjusting the buoyancy.
- A typical dive cycle (Spray, Rudnick & Cole): 1000 m down and back in 5.6 h, covering 5.3 km, so about 0.26 m/s horizontally (abstract).
- Energy goes to the pump (mostly), and to the electronics ("hotel load").

### Q7. What is the glide angle and why does it matter for energy?

- The glide angle is the angle of the glide path below the horizontal. Our model allows 18.9 to 27.2 degrees (pitch limits 6 to 20 deg through the glide polar).
- Steeper glide: faster horizontally (0.243 to 0.297 m/s, +22%) but each kilometre needs more dive cycles, so more pump work (7.08 to 9.23 kJ per km, +30%) (computed from `energy.py`).
- That is the time-energy trade-off the legacy model lacked.
- Song et al. 2020 (abstract only) report the glide angle as the most influential parameter on energy, which supports this design.

### Q8. What is a dive cycle and why do you average over it?

- A dive cycle is one dive to depth and climb back, hours long (5.66 h at the nominal glide).
- Our control step is 10 minutes, far shorter. So each step uses the cycle-averaged speed and power at the current glide angle.
- This is an idealisation: in reality the glide angle changes mostly at the turning points and the heading changes at the surface, so a 10-minute control is optimistic. Say so.

### Q9. What is the hotel load and why does it matter?

- The constant power of electronics, sensors and the controller, drawn regardless of motion. We use 0.5 W (Yang et al. 2022 range 0.5 to 3.5 W).
- A large hotel load favours fast glides (time costs energy). At 3.5 W the advantage of shallow glides disappears (`results/buoyancy_sensitivity.csv`).
- So our trade-off depends on a low hotel load; that is a real limit.

### Q10. Why do you say the glider speed is "nearly constant"?

- In a steady glide the speed is fixed by the force balance for a given glide angle and buoyancy (Leonard & Graver 2001): each glide angle has one speed.
- Over our allowed glide range the horizontal speed varies only between 0.243 and 0.297 m/s.
- So a constant-speed kinematic model per glide setting is a reasonable abstraction, but it ignores the vehicle dynamics (the paper's vertical-plane equations) and acceleration.

## 6.3 Mathematics

### Q11. What is a stream function and why divergence-free?

- psi is a scalar field; the current is u = d(psi)/dy, v = -d(psi)/dx.
- Divergence du/dx + dv/dy = psi_yx - psi_xy = 0 because mixed partial derivatives are equal. Water is not created or destroyed.
- Checked numerically: finite-difference divergence about 1e-15 in my example (round-off), and tests check every field.
- Example: an eddy psi = s A exp(-r^2 / 2R^2) with A = peak R sqrt(e) has swirl speed that peaks at r = R equal to `peak`; for peak 0.4 m/s and R = 8 km the speed at 16 km is 0.179 m/s.

### Q12. Why RK2 and not Euler?

- RK2 (midpoint) evaluates the current at the midpoint of the step, which is second-order accurate. Euler is first-order and drifts in curving flow.
- In my check in an eddy (one 600 s step, one sub-step) Euler is off by 3.6 m and RK2 by 0.02 m; the repo uses 2 sub-steps per step.
- The test `tests/test_fields_dynamics.py` requires RK2 error < 10% of Euler's.

### Q13. Derive the crab heading.

- Let V be the speed through water, c the current, d the unit vector of the wanted ground track. We need V h = s d - c with |h| = 1.
- Split c into along-track c.d and cross-track c x d. The cross part must be cancelled: V sin(angle) = cross.
- Ground speed s = c.d + sqrt(V^2 - (c x d)^2); possible only if |c x d| <= V and s > 0.
- Example: V = 0.26, cross-current 0.2: s = 0.166 m/s, so a 1 km edge takes 6020 s instead of 3846 s; along-current 0.2: s = 0.46 m/s.
- This is the edge cost of the planner and the heading of the compensated rule.

### Q14. Explain the reward function.

- r = -w_time dt / T_scale - w_energy e_step / E_scale + k (d_prev - d_now) / d0, plus +5 at the goal, -5 for leaving the domain, -5 on timeout.
- T_scale = d0 / V (still-water time), E_scale = P_nominal T_scale, so with weight 1 the time and energy terms are of the same size.
- k = 5. Example: a 150 m closing step costs 0.0058 + 0.0058 and gains 5 x 150 / 27,000 = 0.0278, net +0.0162.
- Return = -(weighted time + energy) + shaping + terminal. Maximising it is minimising J, plus avoiding failure.

### Q15. What is potential-based shaping, and why does it not change the best policy?

- A shaping term F = g Phi(s') - Phi(s) with Phi = -d/d0 (negative distance). Ng, Harada and Russell (1999) showed such terms do not change the optimal policy.
- In the undiscounted case the terms telescope: the sum over an episode is k (1 - d_final/d0), so circling gains nothing.
- With discount gamma = 0.99 the term k(d_prev - d_now) is not exactly potential-based; Stage G preliminary run corrected it to k (gamma Phi' - Phi) with gamma 0.999.
- In the corrected version the terminal state keeps its true potential so leaving the domain is never rewarded.

### Q16. What does PPO actually optimise?

- It collects a batch with the current policy, estimates advantages (GAE), then maximises the clipped surrogate objective: min(r A, clip(r, 1-eps, 1+eps) A), where r is the new/old action-probability ratio.
- Clipping (eps = 0.2) stops one update from changing the policy too much; target KL 0.02 stops an epoch early if the policy moved too far.
- In the 6M-step legacy run, clip fraction rose from 0.05 to 0.2 to 0.29 and KL spiked to 0.57: updates were large and unstable, and policy std collapsed 0.77 to 0.04.
- LR decay + target KL fixed that (std settled near 0.22, clip fraction about 0.02).

### Q17. What is J and why use it?

- J = w_time T / T_scale + w_energy E / E_scale per episode: the weighted, normalised time + energy cost, equal to minus the time and energy parts of the return. Lower is better.
- It puts time and energy on one scale so that methods can be compared by one number, with the weights chosen up front (1 and 1 at the main weight).
- It is compared as a per-map ratio on maps both methods solve, so a failed episode cannot make a method look cheap.
- Weakness: the weights are a modelling choice; the Pareto sweep shows other weights.

## 6.4 Energy model

### Q18. What was your first energy model and why did you replace it?

- Legacy: e_step = (0.5 W + 5 W x |heading change| / pi) x 600 s. Straight step 300 J; a 30 degree turn 800 J.
- Energy was about hotel x time, so saving time saved energy: no real trade-off. The Pareto sweep showed little; any positive energy weight only suppressed turning (RL energy 57.5 +/- 7.9 kJ at weight 0 vs 45.2 to 46.3 kJ at all positive ratios).
- Real glider energy is dominated by the buoyancy pump and the hotel load, not turning. So I replaced it with a buoyancy-pump model where the glide angle sets speed and energy per km.

### Q19. Explain the buoyancy-pump model.

- Steady glide (Leonard & Graver): quadratic K_D a^2 - K_L tan(g) a + K_D0 = 0 gives the angle of attack a; speed from B = C_R V^2; horizontal speed v_h = V cos g.
- Cycle: time = 2 d / (V sin g), range = 2 d / tan g, energy = hotel x time + fixed + pump (2 B d / eta).
- Calibrated so v_h = 0.26 m/s and range 5.3 km at 20.67 deg; non-hotel energy per cycle 29.4 kJ from Yang's Fig. 10a.
- Example (20.67 deg): cycle 5.66 h, 39.6 kJ per cycle, 7.47 kJ per km, 1.94 W.
- Steeper glide: faster, more kJ per km.

### Q20. Which parameters are sourced and which are assumed?

- Sourced: polar shape (L&G ROGUE), glide limits (Yang pitch limits), hotel range, 1000 m depth and 0.26 m/s / 5.3 km (Rudnick & Cole abstract), Fig. 10a points.
- Calibrated: drag scale 0.834, fixed energy 8.8 kJ, implied pump efficiency 0.39.
- **Assumed:** net buoyancy 4 N, pump share 0.7, surface time 0, turning cost 0, depth-averaged currents, free oil intake.
- Full table: `docs/ASSUMPTIONS.md`. Missing papers (Song 2019/2021, Asakawa 2016) are in `docs/NEEDS_FROM_USER.md`.

### Q21. How did you validate the energy model?

- Not against a real glider. Against published numbers in two papers.
- Code check: L&G Table II reproduced within 1.6%.
- Calibration (not independent): Spray speed and range exact by construction; cycle time +1.1%.
- Independent check: Petrel-L (a different glider): cycle time +9.1% vs Yang's model and -4.0% vs sea-trial average; speed -8.3% and +4.1%.
- Fitted (not independent): range per energy 10.7% below Yang's Fig. 10a at 0.5 W.
- Say: "It is a physics-informed, partly assumed model; I can say it is consistent with the published numbers I used, not that it is correct for a real glider."

### Q22. Is the time-energy trade-off robust?

- It survives changes in polar, calibration speed, depth and pump share, and shrinks as hotel load rises (+20% energy per km at 1 W, +8% at 2 W) and vanishes at 3.5 W (`docs/STATUS.md`, Stage D step 3; `results/buoyancy_sensitivity.csv`).
- For the planner it is real: weight 0 to 4 gives 21.0 h / 206.9 kJ vs 25.3 h / 157.8 kJ on 82 common maps.
- So the claim is "under a low hotel load".

### Q23. Why is the turning cost zero?

- No turning-cost source was read (Mahmoudian et al. 2010/2013 were not read).
- Turning in a real glider costs little energy but can cost time and needs a surfacing or a roll manoeuvre, which I do not model.
- A consequence: RL can steer jittery paths for free. In the legacy model (turning cost > 0) noisy observations raised the energy ratio to 1.64.

## 6.5 RL and PPO

### Q24. Why PPO and not SAC, TD3 or DQN?

- PPO is simple, stable and available in Stable-Baselines3; Mecanna et al. found PPO matched a strong analytic policy in flows while Q-learning and A2C did not.
- Actions are continuous (heading change and glide), which rules out plain DQN.
- I did not compare algorithms; SAC/TD3 were not tried, and that is a limit. (Johannink uses TD3, Gunnarson V-RACER, Zhou SAC.)

### Q25. What does the agent observe and why in the goal frame?

- Legacy 62 numbers (goal distance, heading relative to goal, local current, 5 x 5 patch of currents over 8 x 8 km, time, energy, position, goal bearing); buoyancy adds the last glide and an 11 x 11 coarse current map of the whole domain (5 km spacing): 305 entries.
- Goal frame because the first world-frame version learned only about 5% success in 300k steps; goal-frame gave about 75 to 77%.
- The coarse map is the same information the planner plans on (fairness).

### Q26. Which PPO settings did you use and why?

- 8 environments x 256 steps per update, batch 256, 10 epochs, learning rate 3e-4 decaying linearly, target KL 0.02, clip 0.2, gamma 0.99 (0.999 for residual), GAE 0.95, net 128 x 128, 2M steps (`configs/default.yaml`, `buoyancy.yaml`).
- Reasons: SB3 defaults as a start; LR decay and KL limit after the 6M-step instability; VecNormalize and validation checkpointing from Mecanna's recipe.
- Tuning was limited to six configurations on validation maps.

### Q27. Why 2M steps and why 5 seeds?

- 2M steps: about 20 to 30 minutes per run on one CPU core; the 300k quick check showed learning; 6M was worse in the legacy model.
- In the buoyancy model validation success plateaued at 0.62 to 0.71 from 200k steps and many selected checkpoints are early, so more steps were not obviously helpful (longer training in the buoyancy model was not tried).
- 5 seeds at the main weight, 3 elsewhere because of CPU time; Agarwal et al. recommend reporting uncertainty with few runs, which is what the bootstrap and seed std do.

### Q28. What is VecNormalize and validation checkpoint selection?

- VecNormalize rescales observations with running mean and std (statistics saved with the model).
- Every 200k steps the deterministic policy is run on 100 validation maps; the best-return checkpoint is kept. The test maps are never used for this.
- This avoids reporting the last model when an earlier one was better and avoids choosing on test.

### Q29. What are clip fraction and KL and what did they tell you?

- Clip fraction = share of samples where the ratio was clipped; KL = how far the new policy moved from the old.
- Healthy runs: clip fraction about 0.02, KL below 0.02. In the 6M-step run clip fraction 0.2 to 0.29 and KL up to 0.57 with policy std 0.04 (collapsed exploration): unstable updates, not lack of budget.
- This led to LR decay + target KL (85.0 +/- 2.6% vs 80.4 +/- 2.7%, exploratory; confirmed 85.6 vs 82.4 on fresh maps).

## 6.6 Reward design

### Q30. Why these reward scales and weights?

- Time and energy are divided by their still-water scales so both are of order 1; progress shaping k = 5 and bonuses of 5 keep the terminal terms comparable.
- Main weight w_time = w_energy = 1; Pareto weights normalised to w_time + w_energy = 2 so that large energy weights do not make leaving the domain attractive.
- These are choices; Gunnarson used a similar form (-dt + 10 x progress + bonus 200 s).

### Q31. How do you prevent the agent from circling or standing still?

- The glider always moves at speed V through the water, so it cannot stand still.
- Progress shaping telescopes, so circling gains nothing and costs time and energy every step.
- Leaving the domain or timeout costs 5.
- A unit test checks that circling gives a negative return (`tests/test_env.py`).

### Q32. Did you test other reward designs?

- Yes, once: `shape10` multiplied the time, energy and progress terms by 10 (Gunnarson's scale): validation return 2.927 vs 2.886 for the reference (seed std 0.255), glide still 22.8 deg: no effect.
- Gamma 0.999 and gamma-correct shaping (Stage G preliminary run): glide moved 0.19 deg in plain RL; the proof of concept in Stage F gave 0.18 deg.
- A per-step glide reward (idea #2 in `GLIDE_IDEAS.md`) was not tried.

### Q33. Why did Pareto weights 0, 0.25, 1, 4, 16 give the same point for 4 and 16?

- At weight ratios 4 and 16 the planner already flies almost the shallowest allowed glide (mean 19.4 and 19.3 deg, `results/b_glide.csv`; limit 18.9 deg), so the two ratios give the same point (HANDOFF: "Ratios 4 and 16 are the same point").
- It shows that the glide range limit bounds the trade-off.

## 6.7 Planner

### Q34. How does the planner work?

- Grid with 1 km spacing; each cell connects to 16 neighbours; a node is (cell, arrival direction), so turning can be charged.
- Edge cost: time from the crab-heading ground speed, weighted with energy for each of 5 glide levels; the cheapest glide per edge is kept.
- SciPy's Dijkstra finds the cheapest route; a path follower with a 2 km look-ahead flies it using the local current.
- It plans on the 11 x 11 coarse map (same information as RL) in the main comparison.

### Q35. Why Dijkstra and not A*?

- Same optimum; A* only explores fewer nodes. The graph is small enough for SciPy's sparse Dijkstra to run in a fraction of a second per plan (about 0.3 s per plan, `docs/GLIDE_IDEAS.md`).
- The spec said "Dijkstra / A*"; the code implements Dijkstra. Say so if asked.

### Q36. **(tricky)** Why does the planner win?

- It searches the whole map for the cheapest route; RL has to approximate that search with a network that reads 305 numbers.
- It chooses the glide per edge from the same energy model that scores it; it knows the model exactly. RL has to discover it by trial and error.
- Information is not the explanation: with the same coarse map the planner reaches 90.0% (400000 split) and with the true field 94.0%; RL with that map reaches 69.4%. The difference is the route and the glide, not the information.
- Stage F: the planner's lead is route choice. On validation maps at weight 1, the planner flying RL's 23 degree glide is even better on the training objective (return 6.57 vs 6.03) than with a free glide (`docs/GLIDE_IDEAS.md`).
- Prior literature: Gunnarson found RL 15 to 23% slower than optimal control on three examples; Parfenyev found 3 to 10% in regular flows and 35 to 75% in turbulent ones. The ordering "planner better" matches.

### Q37. **(tricky)** Is the comparison fair?

- Information: yes by design. Both get the 11 x 11 coarse map and the local current; both use the same 5 glide levels (or action range), energy model, dynamics, turn limit, maps and objective. The privileged planner (true field) is a separate labelled experiment.
- Not equal: the planner is given the exact energy model and cost function to search; RL has to learn them from reward. Also the planner uses a global search with no training budget.
- Our fields are static (eddies, jet), so a snapshot plan is almost exact; in time-varying flows or forecast error the planner's advantage could shrink (Wiggert et al.; not tested).
- Say: "fair in information, not in prior knowledge of the model."

### Q38. Is the planner always better than the straight line?

- No. Legacy validation: planner slower than straight on 15 of 65 shared maps, using more energy on 44 of 65 because its follower turns about 5 times more.
- In the buoyancy study the planner (energy) is 87.5% to 90.0% vs straight 57.5% to 63.0% on success and has a lower J on maps both solve.
- Four of 100 validation maps defeat every method.

## 6.8 Evaluation and statistics

### Q39. Why separate splits and pre-registration?

- Training maps are used to learn, validation maps to choose design and checkpoints, fresh maps only once for the final number. A test used for tuning gives optimistic numbers.
- I wrote the decision rules in `docs/EVAL_PROTOCOL.md` before the evaluations, and each fresh split was used once; new questions got new splits (400000, 500000, 700000, 800000).
- Where I broke the order I said so: the `stable` variant was designed after seeing test results, so it is exploratory and was re-checked on 200000-200199.

### Q40. What is a bootstrap confidence interval and what does "CI excludes 1" mean?

- Resample the 200 maps with replacement 2000 times, recompute the statistic, take the 2.5% and 97.5% quantiles.
- It reflects uncertainty from which maps were drawn. Example: per-map times 20, 22, 30 give mean 24; resamples give 23.3 or 27.3.
- J ratio 1.171 (CI 1.164 to 1.240) means RL is worse than the planner, and the CI excludes 1, so the difference is unlikely to be map luck.
- CI does not include training-seed uncertainty; that is the seed std.

### Q41. Why are time and energy compared only on maps all methods solve?

- Otherwise a method that fails hard maps looks faster because it is averaged over easy maps (survivorship bias).
- The cost: fewer maps (64 to 120), and the ones left are easy; so success rate is reported separately.

### Q42. What is the difference between the std over seeds and the CI over maps?

- Std over seeds = how much the result depends on the random training run (5 trainings).
- CI over maps = how much it depends on the sample of 200 maps.
- Both matter. For Plain RL at the main weight: 67.5 +/- 2.9% (std over 5 seeds), CI 61.5 to 73.0 (map bootstrap).

### Q43. **(tricky)** Did you correct for multiple comparisons?

- No. I fixed the comparisons and decision rules in advance, but I did not adjust CIs for the many comparisons across the tables.
- The main conclusions (planner better than RL: -20.0 points, CI -26.4 to -13.7) are far from borderline, so correction would not change them.
- Borderline ones (hybrid vs rule, CI 0.972 to 1.001) should be called "small and not significant".

### Q44. Is 5 seeds enough? What about 3 seeds elsewhere?

- 5 seeds give a rough estimate of training variation (seed std 2.3 to 3.5 points). For headline claims I used 5; for weights 0 and 4 and ablations 3.
- Agarwal et al. say report uncertainty rather than hide it. The one-seed residual result shows the risk: 0.970 became 0.987 with 5 seeds.
- The big gaps (20 points) are well outside seed noise; the small ones (1 to 2%) are not.

## 6.9 Results and negative results

### Q45. What are your main results?

| Method (fresh2 500000-500199, `results/e_summary.csv`) | Success |
|---|---|
| Energy-aware planner (same info) | 87.5% |
| Time planner | 89.5% |
| Plain RL (PPO), best tuned, 5 seeds | 67.5 +/- 2.9% |
| Straight line | 57.5% |
| Compensated rule | 54.5% |

- Plain RL vs planner: success -20.0 points (CI -26.4 to -13.7), J ratio 1.171 (CI 1.164 to 1.240).
- Plain RL vs straight and vs compensated: no significant J difference (1.016 and 1.011), more success (+10.0 and +13.0 points), more energy (ratio 1.097 vs straight).
- Residual RL (hybrid): J 0.987 vs the rule (CI 0.972 to 1.001), planner far better.
- Plain RL never uses the glide (23 deg at every weight).

### Q46. Did RL beat anything?

- On success, yes: it beat straight line and the compensated rule by 10.0 and 13.0 points (fresh2), and in the legacy model it beat the straight line 80.4% vs 65.5%.
- On the weighted objective, no significant difference vs straight and compensated. On the first buoyancy split, straight line was better on J (1.04, CI 1.02 to 1.06).
- It beats the random policy trivially (random 3.0% on fresh2).
- RL clearly depends on seeing the currents: without current observation it is at straight-line level (66.8% vs 65.5%, legacy ablation).

### Q47. **(tricky)** How can RL succeed more often but have a worse objective than the straight line?

- J is computed only on maps both methods solve and combines time and energy. RL reaches the goal on more maps (+6.4 points, CI 3.2 to 9.8 on the first buoyancy split) and is 2.1% faster, but uses 10.3% more energy (steeper glide on average than the straight line's 20.7 deg).
- So the objective is worse (J 1.04) although success is better. Success and efficiency are different questions.
- Same pattern in the observation study: (b) beats (a) on success by +4.5 points but J ratio is 1.020.

### Q48. What are your negative results, and why report them?

- Plain RL loses to the planner everywhere; it never learned the glide; six tuning ideas did nothing; Hayes could not be applied; residual RL gives 1 to 2%; Zhang trial not completed; 6M steps worse in the legacy model.
- A negative result is informative here: it says where the learning problem is (credit assignment for the glide, route choice), not where the information is.
- The pre-registered design means I did not tune until RL won.

### Q49. What about the held-out double gyre?

- Buoyancy model (first split): straight 88.0%, compensated 87.0%, planner 98.0%, Plain RL 91.9 +/- 0.7%; RL beats compensated (J 0.94, CI 0.91 to 0.97) but loses to the planner (J 1.17, CI 1.15 to 1.22).
- Legacy: straight 96.0%, planner 99.5 to 100%, RL 98.8 +/- 0.6%.
- The gyre is easier for every method, and RL generalised to a field type it never saw.
- It is descriptive only (no decision rule).

### Q50. How robust is the policy to noisy observations?

- Legacy model, noise on the observed currents 0.05, 0.1, 0.2, 0.3 m/s: success 80.7, 81.0, 81.0, 80.6% (unchanged), energy ratio 1.15, 1.30, 1.51, 1.64.
- So the policy averages the 26 noisy samples well enough to find the goal but reacts to noise with extra turning.
- Asymmetric: baselines read the true current, so the test perturbs RL only. Not retested in the buoyancy model.

## 6.10 The glide diagnosis

### Q51. **(tricky)** Why does Plain RL (PPO) ignore the glide angle?

- Short answer: the glide gives it almost nothing to learn at the main weight, and the little signal there is, is buried in noise. It is not a bug and not missing information (`docs/GLIDE_IDEAS.md`, validation maps only).
- **Little to gain:** in still water at weight 1 the cost curve is flat: every glide from 18.9 to 23 deg is within 0.9% of the best; on real maps a perfect glide is worth about 2.5% of J.
- **Noise:** the policy-gradient signal for the glide needs about 189,000 to 356,000 steps for one reliable sign; PPO updates on 2,048 steps. Outcomes (+5 / -5) and later steps swamp a per-step energy difference of about 0.003.
- **Start point:** the Gaussian policy starts at mean action 0 = 23.0 deg, and it never moves; mean glide 22.8 to 23.3 deg in every configuration.
- **Discount mismatch:** gamma 0.99 vs 150 to 400 step episodes points PPO towards the fastest glide at weight 1 while the evaluation prefers about 20.7 deg; but fixing gamma alone did not help (0.18 deg change between weights 0 and 4; 3 needed).
- Say: "I found where the problem is, I did not fix it."

### Q52. What exactly did you test about the glide?

- Six tuning configurations on validation maps (3 seeds each): clip 0.1, entropy 0.005, initial std 0.37, Mecanna networks, shaping x10, glide gain x3. Mean glide stayed 22.8 to 23.3 deg; the best config's gain (+0.18) is below the 0.25 seed std.
- Two diagnostics at your request: `split` (RL chooses only the glide, heading from the rule) and `discrete` (13 x 5 levels): glide changed 0.24 and 0.30 deg between weights 0 and 4; the threshold was 3.
- `split` is worse than the rule it borrows its heading from (success -4.5 points, J 1.055, CI 1.044 to 1.064): PPO's glide choices are worse than a one-line local rule.
- Stage F: action-path code reading (no bug), still-water cost curves, discount analysis, gradient SNR, a gamma 0.999 proof of concept (1 seed, 1M steps).
- Not tested: reward rescaling for the glide, a CNN on the map, a per-step glide reward, longer training, other algorithms.

### Q53. Could there be a bug in how the glide action is applied?

- I checked: the glide action goes through a linear map to the glide angle (no tanh squash, no stuck clipping); both speed and power depend smoothly on it over the whole range (`results/h_action_map.csv`).
- VecNormalize touches observations only, not actions or rewards.
- The policy keeps exploring the glide (the glide-dimension std is as large as the heading std in every saved model, 0.15 to 1.08 action units).
- The planner uses the same functions and moves its glide by 8 deg, and the compensated rule varies its glide with the local current, so the dynamics respond to the glide.
- A design issue, not a bug: action 0 is the range midpoint 23.03 deg, 2.4 deg steeper than nominal.

### Q54. Why do you say the glide is "worth little" at the main weight and what does that mean for your conclusion?

- With w_time = w_energy = 1 the normalisation makes the nominal glide the still-water optimum (E_scale = P_nominal T_scale), so there is little to gain by changing it (J ratio 1.009 at 23 deg vs the best).
- At weights 0 and 4 the midpoint costs 7 to 8% of still-water J, and the planner moves its glide a lot; that is where a learned glide should show up and it did not.
- Conclusion: the 20-point gap between planner and RL is a route problem, not a glide problem. The glide is a symptom of the learning difficulty.

## 6.11 Residual RL (hybrid)

### Q55. What is residual RL and how is it different from Plain RL?

- **Plain RL (PPO):** the network outputs the heading change and the glide angle itself and learns from scratch.
- **Residual RL (hybrid):** the compensated rule proposes the action; the network adds a correction (heading +/-15 deg per step, glide +/-4 deg). The last layer is zero-initialised, so the untrained agent is exactly the rule.
- It is a hybrid of a hand-written rule and a learned correction, not RL from scratch (Johannink et al. 2019).
- Motivation: the rule already has a state-dependent glide; the learner then only needs small corrections, so the noisy gradient starts at a good point.

### Q56. **What are the final residual RL results and why did the preliminary number change?**

- Final (Stage G final rerun, 11 runs, 2M steps, fresh maps 800000-800199, evaluated once): main weight J ratio vs rule 0.987 (CI 0.972 to 1.001), success +2.3 points (CI +0.2 to +4.6). At weight 0: 0.981; at weight 4: 0.993.
- Preliminary (1 seed, 1M steps, 700000-700199): J ratio 0.970 (CI 0.949 to 0.991). With 5 seeds single runs range from 0.971 to 1.002, so the first seed was at the lucky end.
- Pre-registered bar: J ratio <= 0.98 with the CI upper bound below 1. At the main weight 0.987 misses it.
- J ratios over the 11 runs: 0.971 to 1.002 (nine below 1, one at 1.000, one at 1.002); every run succeeds at least as often as the rule (+0.5 to +4.0 points), so the gain is small and mostly consistent, about 1 to 2%.
- Lesson: one seed is not a result.

### Q57. Why does the hybrid succeed less often than Plain RL (56.8% vs 70.8%)?

- The hybrid is tied to the rule's route. A correction of +/-15 deg per step lets it steer around slightly, but it learned only small corrections, so it inherits the rule's failures where a direct crab route is blocked by currents.
- Plain RL learned its own routes: 70.8 +/- 3.5% at the main weight on the same maps (fresh4), 14 points above the hybrid.
- On maps both solve the J ratio hybrid / Plain RL is 1.003 (no difference): Plain RL reaches more goals, but not at lower cost on the shared maps.
- The hybrid never reaches the planner's 90.0%: the gap is route choice.

### Q58. Did the residual learn the glide?

- No. The pre-registered "glide learned" test (glide gap between weights 0 and 4 at least 3 deg and the main-weight J part) failed. The gap was 3.6 deg, which passes the 3 deg threshold, but the J ratio 0.987 does not pass.
- And the gap is the rule's: the rule alone moves its glide 4.1 deg; the learned correction changed the gap by -0.5 deg (shifts -0.55, -0.20 and -0.05 deg at weights 0, 1, 4).
- So I do not claim the hybrid learned the glide, and Hayes 2022 is still not applied.

## 6.12 Papers and literature

### Q59. **(tricky)** Did you read all 30 papers fully?

- **No.** Say: "I read the abstracts of all 30 and read four papers in the parts I used: Leonard and Graver, Gunnarson, Mecanna, and Johannink; plus Braghin in full on 18 November, and Yang 2022 in the parts used for the energy model."
- The three papers for the deep read, per `docs/PAPER_NOTES.md`: Gunnarson, Mecanna and Braghin (the survey planned first was paywalled).
- Six papers are paywalled with no free legal version (#3, #4, #6, #7, #8, #17); the abstracts of #4, #8 and #17 could not be retrieved at all; #9 to #12 I did not read in full.
- The explanations in Part 5 are written from abstracts and page records and say so.

### Q60. What did you take from each of the four main papers?

- **Leonard and Graver 2001:** the steady-glide force balance and the speed-versus-glide-angle curve in `energy.py`; Table II reproduced within 1.6%.
- **Gunnarson 2021:** the observation study (flow-blind, plus local current, full): 56.3 / 60.8 / 64.8%; the reward form; the expectation that RL stays behind a planner with global knowledge.
- **Mecanna 2025:** the PPO recipe (normalisation, LR decay, target KL, checkpoint on validation), the six tuning configurations and the strong local baseline (the compensated rule).
- **Johannink 2019:** residual RL, implemented as a hybrid with PPO (the paper uses TD3 on a real robot).

### Q61. Why did you not apply Hayes et al. 2022?

- Hayes' guide motivates a preference-conditioned policy: one network for all time/energy weights, tracing a Pareto front.
- I wrote a gate in advance: the glide must change by at least 3 deg between weights 0 and 4 and J must not be worse than the rule. The two diagnostics failed (0.24 and 0.30 deg), and the residual rerun failed the same kind of test.
- A policy that does not change behaviour with the weight cannot trace a front, so applying it would have been wasted compute. It is a next step once a weight-dependent glide is learned.

### Q62. Why was the Zhang et al. 2025 trial not completed?

- Zhang's PPO with a look-ahead state is the closest method to my gap; the paper is paywalled and I did not read it.
- I read the public code README and key files (no licence file, so no code copied), implemented my own look-ahead observation on branch `zhang-lass` (9 tests), pre-registered it and started 9 runs at 23:37 UTC on 28 Nov.
- The container ended before any run finished, and no result was evaluated. I report nothing from it. The handover note is `docs/ZHANG_TRIAL_HANDOVER.md` on that branch.
- Say: "I would finish it first with more time; the look-ahead idea attacks the information-and-route problem."

### Q63. How do your results compare with the papers?

- **Gunnarson:** flow-blind 39% to velocity 99.9%; mine 56.3% to 64.8%. Same order, smaller steps; my straight-line baseline already gets 57.5%.
- **Gunnarson (RL vs optimal):** RL 15 to 23% slower on three examples; mine: RL J 1.17 times the planner's, success 20 points lower. Same direction.
- **Parfenyev:** within 3 to 10% in regular flows, 35 to 75% in turbulent flows; not directly comparable.
- **Mecanna:** PPO matches the local heuristic after tuning; mine does not beat the compensated rule on J (1.011, CI 0.980 to 1.044). Different task and objective.
- **Darvariu:** a planner beats straight-to-goal on real gliders; mine too (planner 87.5% vs 57.5%).
- Say that setups differ and the numbers are not directly comparable.

## 6.13 Novelty and what is new

### Q64. **What is new in your work?**

- Not the idea of RL for gliders, not RL for Zermelo, not a new algorithm.
- What I can claim (`literature/novelty_check.md`): an open, CPU-reproducible benchmark that combines glider-scale parameters, an explicit buoyancy-pump energy model with a time-energy sweep, energy-aware classical planner baselines on paired held-out maps with the same information, multiple training seeds and bootstrap CIs, plus a pre-registered negative result and a diagnosis of why PPO ignores the glide.
- Suggested wording: "I did not find a public repository that combines these ingredients."

### Q65. Isn't RL for glider path planning already done?

- Yes: Jing et al. 2025 (A*, MPC, RL for glider energy), Li et al. 2025 (Dijkstra + Q-learning), Zhou et al. 2026 (SAC with forecasts and sea trials), and several others listed in `literature/novelty_check.md`. I cannot say "first".
- My search was limited: GitHub searches were done on 17 and 18 Nov and not repeated; Elsevier and IEEE papers were seen through abstracts or records only; their code was not found, and their overlap may be larger than their abstracts show.
- My difference is the benchmark rigour and the honest negative result, not a better method.

## 6.14 Limitations

### Q66. What are the main limitations?

- 2-D depth-averaged model with a cycle-averaged speed; no 3-D structure, no tides, no forecast error; synthetic eddies and jets, static except the held-out double gyre.
- Energy model partly assumed (pump share, net buoyancy, turning cost 0, surface time 0); sanity-checked against published numbers, not a real glider; the trade-off vanishes at a hotel load of 3.5 W.
- 10-minute control step, whereas real gliders choose headings at the surface every few hours.
- No mission range in km (no battery source).
- Plain RL and the residual have few seeds (5 and 3 to 5); one algorithm (PPO); tuning limited to six configurations.
- Papers: only four read in the parts used; several energy papers paywalled.
- Many decisions were made by AI assistants without me; I have to take responsibility and explain them.

### Q67. **(tricky)** What real glider data would you use?

- For the energy model: sea-trial energy per profile, pump energy versus pressure, hotel load and battery capacity from the papers I could not read (Song et al. 2019 and 2021, Asakawa et al. 2016; list in `docs/NEEDS_FROM_USER.md`), or from a public glider dataset if one has battery or pump energy (none confirmed: HANDOFF says "none confirmed").
- For the currents: forecast and reanalysis products (for example a Copernicus Marine-type current product, which Li et al. 2025 use in a similar role) and measured depth-averaged currents from glider surfacing positions. This is a suggestion; I have not tried it.
- For validation: a real mission with logged time, position and energy against my model's prediction for the same route.
- Say clearly that I have not used any of it yet.

### Q68. **(tricky)** How would this transfer to a real glider?

- Not directly. First, the energy model would need the real vehicle's polar, pump and hotel numbers.
- Second, a real glider gets GPS and new commands only at the surface (once per dive cycle, about 5.6 h in the Spray numbers; Darvariu's planner replans at each surfacing), so the controller would act every few hours, not every 10 minutes.
- Third, the controller would see forecast currents (with errors) rather than the true field. Wiggert et al. show forecast error is the main difficulty; I did not test it.
- Fourth, safety: depth and collision limits, communications, low battery.
- The practical path: validate the energy model on logged data, then test a planner and a policy on hindcasts with forecast errors in simulation, before any at-sea trial.

## 6.15 Reproducibility and code

### Q69. Can I reproduce your results?

- Setup: `python -m venv .venv`, `pip install -r requirements.txt`, `pip install -e . --no-deps`. CPU only; tested versions in `requirements.txt`.
- `pytest -q` (about 10 s). `python run_all.py` regenerates all tables, figures and animations from the saved raw results in about 1 minute without any trained model.
- A trained model per headline result is committed in `results/models/` (the five best Plain RL seeds and three residual models) so the demo runs without retraining.
- Retraining is slow: one 2M-step run takes about 20 to 30 minutes; the residual rerun took about 85 minutes on 4 cores (`docs/HANDOFF.md`).
- Every per-episode result is in `results/eval/*.csv`; every number in the docs comes from there or from the summary CSVs.

### Q70. How do you know the numbers in your report are right?

- They are generated from the CSVs by scripts; missing values are written TBD, not invented.
- A master check of docs versus results was added by a separate session (commit "Add master check of docs vs results").
- Known discrepancies were listed rather than hidden: `docs/HANDOFF.md` says 9 of 17 selected checkpoints are from 200k or 400k steps, while the recomputation in `deliverables/NOTES.md` gives 12 of 17; the planner trade-off is described as "15.6% slower, 31.5% less energy" but the paired ratios are 0.844 and 1.315 (ratio 0 over ratio 4).
- Say that when two files differ you quote the CSV. `docs/MASTER_CHECK.md` is the later full audit (72 tests pass, `run_all.py` reproduces every CSV byte for byte).

### Q71. What tests do you have?

- 72 pytest tests were reported passing at the last full count (`docs/STATUS.md`, Stage G preliminary run step 0): fields (divergence, spin sign, determinism), dynamics (zero current arrives at exactly d / V, vector sum, RK2 accuracy, energy never negative), planner, environment (`check_env`, reward bookkeeping, shaping telescopes, circling gives a negative return), energy (L&G Table II, **legacy parity test** pinning the Stage A numbers) and residual mode (untrained agent equals the rule).
- Tests protect the physics and the old results from regressions; they do not validate the model against the real ocean.

### Q72. How is randomness controlled?

- Every map comes from an integer seed through `numpy.random.default_rng([seed, stream])` (separate streams for field kind, field, start and goal). The same seed gives the same map.
- Training seeds fix network initialisation and sampling; evaluation uses deterministic (mean) actions.
- Because maps are generated by seed, the splits are just seed ranges (`configs/default.yaml`).
- The TensorBoard event files of the first 5 main runs were incomplete (a git autostash replaced open files mid-run); the CSV logs were recovered in full and are what the figures use. The event files were later removed from the repository (duplicates of `progress.csv`, see `docs/MASTER_CHECK.md`).

## 6.16 AI-tool use and academic integrity

### Q73. **(tricky)** Who wrote the code?

- **Say honestly:** "AI coding assistants (Claude Code) wrote most of the code and ran the experiments, under my direction. I chose the topic and the research question, asked for specific extensions (the glide diagnostics and the Hayes gate, the residual-RL experiment and its larger rerun), and reviewed the results."
- Be exact about what you personally did; only claim what is true for you. The repository records that several design decisions were taken by the assistant while you were not available (`docs/ASSUMPTIONS.md`, Stage E and Stage G preliminary run).
- Then show understanding: be ready to explain the stream function, the crab heading, the glide polar, the reward, the planner and the evaluation protocol from this file.

### Q74. Did AI write the report and slides? How did you verify them?

- Yes, drafting of the report, slides, study guide and Q&A was done with AI tools; they are generated from the result files by scripts so that numbers are copied, not retyped (`deliverables/NOTES.md`).
- The notes themselves tell you to read through them and change anything that does not match what you did.
- Verification: numbers traced to files; a master check of docs against results; visual checks of the slides and report pages described in `deliverables/NOTES.md`.
- The report has an "Acknowledgements and use of AI tools" paragraph; keep it unless your course says otherwise.

### Q75. **(tricky)** Is that not academic misconduct?

- It depends on the course policy; check it and follow it. The project discloses the use of AI openly, in the report and in this answer.
- The scientific content is checkable: every number traces to a file, every comparison was pre-registered, negative results are reported.
- What I can defend: I understand the model, the methods and the results; I know their limits.
- If asked about specific code: say you can walk through the file and the equation, and show the test that checks it.

## 6.17 What would you do next

### Q76. What would you do next?

- Finish the Zhang-style look-ahead trial (information and route problem), and a residual on the planner (where the gap is).
- A CNN or other architecture to read the 11 x 11 map; longer training in the buoyancy model; other algorithms (SAC, TD3).
- A forecast-error test: planner and learner both see only a noisy forecast (Wiggert et al.).
- A per-step glide reward as a labelled ablation, and only if a weight-dependent glide is learned, Hayes 2022.
- Calibrate the energy model on real data (the papers in `docs/NEEDS_FROM_USER.md`), add a turning cost and a mission range.

### Q77. If you had one more week, what is the most valuable single thing?

- A planner-plus-learner hybrid: residual RL on the planner's heading, evaluated at 3 to 5 seeds on a new fresh split, with the pre-registered rule.
- Reason: the gap is route choice (Stage F) and the planner already has the best routes; the residual starts at 87.5% to 90.0% success and can only improve.
- Expected risk: it may merely reproduce the planner (small gains), which is itself the lesson from the rule-residual result.

### Q78. What would convince you that RL can beat the planner here?

- A learned policy with the same information whose J ratio against the planner has a CI entirely below 1 and whose success is not lower, on a fresh split, with at least 5 seeds (the pre-registered rule).
- A setting where the planner's advantage is weakened: forecast error, time-varying currents, a replanning cost.
- So far the evidence is the opposite: the best hybrid is 1.14 to 1.23 times the planner's J, and plain RL 1.17 times.
