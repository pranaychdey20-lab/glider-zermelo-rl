# Assumptions and deviations from docs/BUILD_SPEC.md

Every modelling choice that is not dictated by the spec, and every deviation, is listed here.

## Environment / tooling
- **torch wheel**: the PyTorch CPU index (download.pytorch.org) is blocked by this container's network policy, so torch 2.15.0 was installed from PyPI (CUDA build). It runs on CPU only (`torch.cuda.is_available() == False`). The `.venv` is 5.7 GB because of the unused CUDA libraries. On a laptop, `pip install torch --index-url https://download.pytorch.org/whl/cpu` is the lighter option.
- Python 3.13 (spec: 3.10+).

## Model
- **Energy model is an ASSUMPTION**: `e_step = (e_hotel + e_turn*|dh|/pi) * dt` with e_hotel = 0.5 W, e_turn = 5 W (so a 30 deg turn in one step costs 0.83 W extra, i.e. 2.7x the hotel power for that step). Units: W and J (reported in kJ). Real glider energy is dominated by the buoyancy pump and hotel load; heading changes are cheap. Consequence: in this model energy ~ hotel*time + turning, so energy and time are strongly correlated and the time/energy trade-off is mainly "how much turning".
- Initial heading points straight at the goal for every method (same start state).
- Heading changes are applied instantaneously at the start of a step; position is integrated with RK2 (midpoint), 2 sub-steps per 600 s step. A test shows RK2 error is < 10% of Euler's against a fine reference in a strong eddy.
- Goal reached = end-of-step position within 1 km. The glider moves <= ~520 m per step, so it cannot jump over the 2 km-wide goal disc.
- **Stream-function sign**: spec convention u = dpsi/dy, v = -dpsi/dx. With it, a positive psi bump spins counter-clockwise; `spin=+1` means counter-clockwise (positive vorticity). Tested.
- Eddies: Gaussian psi; "peak" is the maximum swirl speed (reached at r = R). Eddy centres are drawn in [-5, 55] km so eddies can sit partly outside the domain. Uniform drift magnitude uniform in [0, 0.05] m/s.
- Jet: meandering tanh-profile jet, core speed 0.2-0.5 m/s, width 3-6 km, random direction, meander amplitude <= 6 km, wavelength 20-50 km, centre line within +-10 km of the domain centre.
- Map mixture for train/val/test: 70% eddies, 30% jet, chosen from the map seed. Double gyre (Shadden-type, period 2 days, eps 0.1-0.3, peak 0.2-0.4 m/s, random phase and sign) is used ONLY as a held-out test field.
- Stream functions are evaluated analytically everywhere, including outside the domain (needed for the observation patch near walls).

## Environment / observation
- Observation adds **normalised position (x/L, y/L)** to the spec's list, because leaving the domain is a failure and the agent otherwise cannot see the walls. 62 entries total (after the goal-frame change below); layout documented in `src/glider_rl/env.py`.
- Patch: 5x5 samples, 2 km spacing (8 km x 8 km window), axes aligned with the goal direction (see below).
- Reward scales: T_scale = d0/V (still-water straight-line time of this episode), E_scale = e_hotel*T_scale. With w_time = w_energy = 1 the hotel energy term equals the time term numerically, so the energy term adds ~"time + turning".
- Shaping uses the spec's form k*(d_prev - d_now)/d0 (telescopes exactly in the undiscounted return), k = 5, goal bonus 5, out-of-domain and timeout penalty 5.
- "Straight-line" baseline = point the nose at the goal every step (subject to the 30 deg/step turn limit), no current compensation. This is the naive strategy the project wants to beat.

## Planner
- Grid 1 km, 16-connected, nodes kept >= 1 km from the walls; node state = (cell, arrival direction) so turning can be charged. Ground speed on an edge uses the current at the edge midpoint and the crab heading that cancels the cross-current; edges with |cross-current| > V or non-positive ground speed are removed.
- Energy-aware cost = w_time*T + w_energy*(T + (e_turn/e_hotel)*dt*|dh|/pi): the same time+energy objective as the RL reward. Turning is measured between the crab headings of consecutive edges (approximation).
- Execution: a look-ahead (2 km) path follower that computes the crab heading from the true local current (privileged information the RL agent only sees through its observation), subject to the same turn limit, dynamics and energy model as RL.
- Time-varying fields (double gyre): planned on a frozen snapshot, re-planned every `planner.replan_every` steps (only for time-varying fields).

## Changes made during the build (with reason)
- **Goal-frame observation (stage 3).** First quick PPO run (300k steps, world-frame observation) reached only ~5% training success (straight-line gets 65% on validation). Switching to a goal-aligned frame (heading relative to the goal bearing, currents as along/across-track components, patch axes aligned with the goal direction) gave ~75% training success within 200k steps. The observation still contains everything the spec lists (goal vector relative to the glider as distance + relative bearing, heading, local current, 5x5 patch, time, energy), plus world position and bearing so the walls are visible. 62 entries. Diagnostic logs kept in results/runs/diag_*.
- **Path-follower look-ahead** kept at 2 km: 3 km and 4 km were tried on VALIDATION maps; turning energy dropped only ~10% and success dropped (96% -> 94-95%).
- **PPO budget**: 2M steps per run (spec: "scale" after the 300k check). 8 envs (DummyVecEnv, single process), 1 torch thread per run, 4-5 runs in parallel on 4 cores. SB3 defaults otherwise, net [128,128], log_std_init 0 (log_std_init -1 was tried in the 300k check on validation and was not better: 73% vs 77% success).
- **Pareto sweep weights**: w_energy/w_time in {0, 0.25, 1, 4, 16} with w_time + w_energy = 2, so the total cost scale stays comparable to the progress shaping and terminal terms (otherwise large w_energy would make leaving the domain early attractive). Ratio 1 is the main config (w_time = w_energy = 1), so main seeds 0-2 are reused as that Pareto point.
- **Ablation "no energy term"** = main config with w_energy = 0 (w_time = 1); it differs from the Pareto ratio-0 point (w_time = 2) only by the time-weight scale.
- **Fixed-map ablation** trains on train map seed 0 only.
- **Evaluation uses 1 torch thread** per process (multi-threaded inference on 4 shared cores was ~10x slower); this does not change any result (deterministic actions).
- **Extra experiments** (pre-registered in EVAL_PROTOCOL.md): `long` (6M steps) and `stable` (linear LR decay + target_kl 0.02). Config defaults (`ppo.lr_schedule: constant`, `ppo.target_kl: null`) keep the main runs exactly as trained.
- **Paired RL-vs-baseline ratios** (`results/paired_ratios.csv`): per-map ratio on maps both solve, mean +/- std over training seeds, bootstrap CI over maps of the seed-averaged per-map ratio (same recipe as the energy ratio in the summary).

## Track D: buoyancy-pump energy model (added 2026-11-28; `energy_model: buoyancy`)
The legacy model above is unchanged and still the default (`configs/default.yaml`, `energy_model: legacy`); a parity test (`tests/test_energy.py::test_legacy_numbers_unchanged`) pins Track A numbers. The new model is selected by `configs/buoyancy.yaml` (inherits default.yaml). Equations: `src/glider_rl/energy.py` docstring.

**What was actually read (full text):** Leonard & Graver 2001 (Princeton PDF) and Yang, Liang, Wang, Yang 2022, *Optimal matching analysis of net buoyancy and pitching angle* (China Ocean Eng. 36(5), SciEngine PDF). **Not read (paywalled):** Song 2019/2021, Asakawa 2016, Rudnick & Cole 2011 full text; for R&C only the numbers quoted from its abstract in `literature/*.md` are used.

### Parameters: sourced vs assumed
| parameter | value | status / source |
|---|---|---|
| steady-glide force balance, angle-of-attack quadratic, minimum glide angle | L&G eqs. 39-42 | SOURCED (L&G 2001, read) |
| polar shape K_D0, K_D, K_L (K_L0 = 0) | 18, 109, 306 N s^2/m^2 | SOURCED: L&G ROGUE values (lab vehicle, 11 kg). Used for the SHAPE of speed vs glide angle only; the test suite reproduces L&G Table II (alpha 6.3 deg / V 0.30 m/s at 30 deg; 3.5 deg / 0.37 m/s at 45 deg). Applying a lab-vehicle polar shape to an ocean glider is an ASSUMPTION. |
| drag scale k (multiplies the K's) | 0.83 (with B = 4 N) | CALIBRATED: horizontal speed 0.26 m/s at the reference glide (R&C, from abstract) |
| reference glide angle (nominal setting) | atan(2 km / 5.3 km) = 20.7 deg | from R&C abstract numbers (1000 m and back over 5.3 km) |
| dive depth | 1000 m | from R&C abstract and Yang 2022 (both reference cycles are 1000 m) |
| allowed glide-angle range | 18.9-27.2 deg | SOURCED pitch limits 6 deg < abs(pitch) < 20 deg (Yang 2022 eqs. 25-26) mapped through the polar (pitch = gamma - alpha) |
| hotel load | 0.5 W | SOURCED range 0.5-3.5 W (Yang 2022); 0.5 W also = legacy e_hotel |
| non-hotel energy per 1000-m cycle E0 | 29.4 kJ | DERIVED: least-squares line through four points read off Yang 2022 Fig. 10a (Petrel-L curve: 0.150/0.110/0.078/0.058 m/J at 0.5/1/2/3.5 W; reading error about +-0.005 m/J) times the Petrel-L cycle range 5463 m (Yang 2022 sec. 7). The line fits the reads within 0.01 m/J and implies a Petrel-L horizontal speed of 0.288 m/s (sea-trial model: 5463 m / 327 min = 0.278 m/s), so the "hotel x time + constant per cycle" structure is consistent with that figure. |
| pump share of E0 | 0.7 | ASSUMED (range 0.5-0.9; sensitivity in `results/buoyancy_sanity.csv`) |
| net buoyancy B | 4 N | ASSUMED (Yang 2022 range 1-10 N). B does not change speed (calibration absorbs it); with the pump share it fixes the implied pump efficiency eta = 2 B d / E_pump = 0.39 |
| pump energy vs depth and B | E_pump = 2 B d / eta | PHYSICS (work p dV against hydrostatic pressure, dV = 2B/(rho g)); oil intake at the surface taken as free (Yang 2022 sec. 4 says the diving-preparation pump energy is much smaller than the climbing-preparation one) |
| surface time per cycle, communications per surfacing | inside E_fixed = 8.8 kJ; time 0 | ASSUMED |
| turning cost | 0 W | ASSUMED (no turning-cost paper read; Mahmoudian 2010/2013 not read) |
| net-buoyancy loss with depth, density / temperature variation (Yang eq. 9) | ignored | ASSUMED (Yang 2022 also ignores it in its matching analysis, sec. 4) |
| currents | depth-averaged, the same 2-D fields as legacy | ASSUMED (the glider sees the same horizontal current over the whole dive) |

### Modelling choices
- **Cycle averaging.** A 1000 m cycle takes 3.7-6.7 h; the 10-min control step is far shorter, so each step uses the cycle-averaged horizontal speed v_h(gamma) and power P(gamma). Changing the glide angle mid-cycle is therefore idealised (in reality the angle can be changed at any time via pitch, but the pump strokes happen at the turning points).
- **Action.** Buoyancy mode: 2 actions in [-1, 1]: heading change (as before, 30 deg/step limit) and glide setting mapped LINEARLY onto [gamma_lo, gamma_hi] = [18.9, 27.2] deg. Over that range v_h = 0.243-0.297 m/s and energy per km = 7.08-9.23 kJ/km (power 1.72-2.74 W); steeper is faster and more expensive per km (tested). Above about 35 deg v_h falls again, so steeper glides would be dominated anyway.
- **Reward.** Same form as legacy; T_scale = d0 / v_h(nominal), E_scale = P(nominal) * T_scale.
- **Observation (buoyancy).** Legacy 62 entries (currents divided by v_h(nominal)) + last glide setting + an 11 x 11 coarse world-frame current map of the whole domain (5 km spacing, 242 entries) = 305.
- **Fairness (main comparison).** The planner plans on exactly that 11 x 11 map (bilinear interpolation, `fields.CoarseSnapshot`), chooses the glide per edge from 5 evenly spaced angles in the same range with the same energy model, and its path follower uses the local current at the glider (which RL also observes). The privileged planner on the true 1 km field (`planner_*_full`) is reported as a separately labelled experiment.
- **Baselines.** `straight` = nose at goal, nominal glide. `compensated` (PAPER_TO_BUILD row 6; local information only) = Zermelo crab heading towards the goal from the local current, glide chosen from the planner's 5 levels to minimise (w_time + w_energy P/P_nom) / ground speed towards the goal; `compensated_nom` = same at the nominal glide.

### Track D evaluation notes (2026-11-28 23:10 UTC, written after the fresh-split evaluation; no protocol deviation)
- **Paired-ratio "mean" vs CI.** In `results/b_paired.csv` and `b_tradeoff.csv` the `*_ratio_mean` is the mean over training seeds of each seed's average per-map ratio, taken over the maps THAT seed solved. The CI is a bootstrap over maps of the seed-averaged per-map ratio. These are slightly different estimands, and the ratios are skewed, so a mean can sit at or just outside its CI. Example: RL / planner_time J ratio 1.073, CI 1.073-1.176. The pre-registered verdicts use the CIs, as written in the protocol. No verdict is near a boundary.
- **`compensated_nom` glide.** When the nominal glide cannot make headway against the local current, the heuristic falls back to the steepest glide, as for `compensated`. Its mean glide is therefore 22.9 deg, not 20.7 deg.
- **`planner_energy_r0` equals `planner_time`** by construction (w_energy = 0). It is listed under both names.
- Checkpoint selection used validation maps only; seeds 100000-100199 and 200000-200199 were not used. Each final model was evaluated once on 400000-400199; `run_all.py --evaluate-b` skips existing CSVs.

## Track E: observation study and glide-focused tuning (added 2026-11-28; decisions taken without the student, who was not available)
- **2026-11-28 23:05 UTC, tooling.** This container had no installed packages. torch 2.15.0 was installed from the PyTorch CPU index (download.pytorch.org/whl/cpu now works here); all other packages as in requirements.txt. Track D's trained models (`*.zip`, git-ignored) were not in the fresh clone, so variant (c) is retrained (seeds 0-2, same config as Track D `b_main_s0-2`), not reused.
- **2026-11-28 23:10 UTC, observation variants** (before training). Gunnarson's flow-blind agent sees only the position relative to the target. Our equivalent is distance + heading relative to the goal + goal bearing (together = the relative position vector and own heading), plus elapsed time, energy used and the last glide setting, which carry no flow information. Absolute position is dropped from (a) and (b), as in Gunnarson (so the agent cannot memorise where flow features are); it also means (a) and (b) cannot see the walls. (c) is the unchanged Track D observation, so (c) - (b) mixes three additions (patch, absolute position, global map).
- **2026-11-28 23:10 UTC, tuning set** (before training). Six configurations (EVAL_PROTOCOL.md Track E). "Reward-shaping scale x10" is implemented as multiplying the time, energy and progress terms by 10 (terminal bonus/penalties unchanged): this keeps the time/energy weighting of the objective and only changes the size of the dense signal relative to the terminal terms, which is how Gunnarson's x10 acts. A separate lower learning rate was not included, to keep the set at six; `mecanna` (separate small actor/critic + clip 0.1) covers "separate networks".
- **2026-11-28 23:15 UTC, deviation from the Track E pre-registration (before any Track E result existed).** The pre-registered selection metric was "the validation return of each run's selected checkpoint from val_log.csv". For `shape10` that return is computed with the x10 dense reward and is not comparable with the others. The metric is therefore the mean validation return of the selected checkpoint re-evaluated on maps 10000-10099 with the reference reward (dense_scale = 1) for every configuration (scripts/track_e_analyze.py `val`, `tune`). Checkpoint selection inside each run is unchanged (shape10 runs select on their own scaled return).
- **2026-11-28 23:30 UTC, scope extension.** The glide diagnostics and the Hayes 2022 gate were requested by the student through the orchestrating Claude session (a message to this session, not typed here). They were run at lower priority, after the observation study and tuning, and pre-registered at 23:35 UTC before training.
  - `split`: heading = Zermelo crab heading from the local current at the chosen glide's speed. That is the compensated rule's heading, but with the glide RL picks.
  - `discrete`: 13 heading levels instead of a continuous turn, so it changes both actions, not only the glide.
- **2026-11-28 23:35 UTC, housekeeping (no effect on results).** The first validation pass wrote four validation CSVs from 200k-step checkpoints of runs still training. They were deleted unread, except that seed-0 success was printed once. They were regenerated from the finished runs' selected checkpoints. Only validation maps were involved.
- **2026-11-29 02:10 UTC, evaluation notes.**
  - The pre-registered observation-study rule defines only "X better than Y". `verdict_obs_rule` in results/e_paired.csv applies the mirror image for "Y better" (success CI entirely below 0, or J CI entirely above 1 with success CI not entirely above 0).
  - `rl_best` vs `obs_c_full` pairs 5 tuned seeds with 3 reference seeds (seed means per map).
  - The protocol's `b_verdict` rule judges every RL-vs-baseline row. For (b) vs (a) the two rules disagree: better on success, worse on J. Both are reported.
- **2026-11-29 02:40 UTC, Hayes gate.** The criterion (i) uses seed-0 runs at weights 0 and 4. It failed by a factor of about 10 (0.24 and 0.30 deg vs 3 deg). The main-weight seeds still training could not change (i), so Hayes was declared not applied before they finished.
- **Demo models.** `results/models/e_best_tune_std_s{0..4}.zip` (1.4 MB each) are the validation-selected checkpoints of the best configuration, with their observation-normalisation files (`*_vecnorm.npz`) and the run config (`e_best_tune_std_config.yaml`). `results/figures/e_demo_val10006.gif` was rendered from seed 0 on a validation map.

## Track I: residual RL on the compensated rule + objective-consistency fix (added 2026-11-29; decisions taken without the student)
- **2026-11-29 10:05 UTC, residual definition.** Johannink et al. 2019 add the residual to the base controller's action. Here the base is the unchanged `compensated` rule (baselines.py), computed inside the env with the run's own reward weights. Heading residual = a[0] x 15 deg added to the rule's heading CHANGE this step (the result is then clipped to the 30 deg/step turn limit, so near the limit the effective residual is smaller). Glide residual = a[1] x 4 deg added to the rule's glide angle, clipped to 18.9-27.2 deg. The rule's glide is chosen from its 5 discrete levels (about 2.1 deg apart), so +/-4 deg can reach the neighbouring levels and anything in between. Zero-initialised policy mean (SB3 `action_net` weights and bias = 0), so deterministic actions start exactly at the rule (test: tests/test_residual.py). The residual observation is unchanged (the agent does not see the rule's action explicitly; the rule is a deterministic function of the observed local current and goal direction).
- **2026-11-29 10:05 UTC, shaping.** Gamma-correct potential shaping k (g Phi(s') - Phi(s)), Phi = -d/d0, with g = ppo.gamma = 0.999. The terminal state keeps its true potential (not 0): setting Phi(terminal) = 0 would pay up to k d/d0 (about +5-10) for leaving the domain, more than the fail penalty. The remaining deviation from exact policy invariance is the bounded term g^N Phi(s_N).
- **2026-11-29 10:05 UTC, budget cut.** 1M PPO steps per run instead of the requested 2M, fixed in the pre-registration before training: 11 runs on 4 cores at ~13 min per 1M steps would not finish 2M before the 11:00 UTC training deadline. The Track E best plain RL used 2M steps, so the comparison with it favours plain RL in budget.
- **2026-11-29 10:05 UTC, ablation std.** The `i_cons` ablation (plain continuous RL + consistency fix) also uses initial std 0.37 (Track E best `tune_std`), so it differs from Track E's best plain RL only in gamma, shaping and budget.
- **2026-11-29 10:05 UTC, Track H files.** docs/GLIDE_IDEAS.md, GLIDE_IDEAS_PREREG.md, scripts/h_*.py and results/h_*.csv were copied from branch `glide-ideas` into main unchanged (nothing else from that branch).
